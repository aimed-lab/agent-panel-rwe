#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import time

OK, REJECT, CANNOT_TELL = "OK", "REJECT", "CANNOT_TELL"


class Result:
    __slots__ = ("verdict", "check", "why")

    def __init__(self, verdict: str, check: str, why: str = ""):
        self.verdict, self.check, self.why = verdict, check, why

    @property
    def passed(self) -> bool:
        return self.verdict == OK

    def __repr__(self):
        return "%s(%s: %s)" % (self.verdict, self.check, self.why)


def _load(path: str):
    if not os.path.exists(path):
        return None, "missing: " + os.path.basename(path)
    try:
        with open(path) as f:
            return json.load(f), ""
    except (ValueError, OSError) as exc:
        return None, "unreadable (%s): %s" % (type(exc).__name__, os.path.basename(path))


def sha256_of(path: str) -> str | None:
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _lens(name: str) -> str:
    n = str(name).strip().lower().replace(" ", "_")
    if n.startswith("judge_"):
        n = n[len("judge_"):]
    return n.split("-", 1)[0]


def _panel_rows(man: dict) -> dict:
    rows: dict[str, str | None] = {}
    judges = man.get("judges")
    if isinstance(judges, dict):
        for name, v in judges.items():
            if isinstance(v, dict):
                if v.get("returned") is False:
                    continue
                rows[_lens(name)] = v.get("hash_seen") or v.get("hash")
            elif v:
                rows[_lens(name)] = None
    for name in (man.get("judges_returned") or []):
        rows.setdefault(_lens(name), (man.get("hash_seen_by") or {}).get(name))
    return rows


def panel_complete(run: str, cycle: int) -> Result:
    man, why = _load("%s/agentloop/assess/v%d_manifest.json" % (run, cycle))
    if man is None:
        return Result(CANNOT_TELL, "panel_complete", why or "no manifest")
    con, cwhy = _load("%s/agentloop/contract.json" % run)
    if con is None:
        return Result(CANNOT_TELL, "panel_complete", cwhy or "no contract")

    if man.get("complete") is not True:
        return Result(REJECT, "panel_complete", "manifest says complete=%r: %s"
                      % (man.get("complete"), str(man.get("reason", ""))))

    required = [_lens(j) for j in (con.get("required_judges") or [])]
    if not required:
        return Result(CANNOT_TELL, "panel_complete",
                      "contract names no required_judges, so completeness is undefined")
    rows = _panel_rows(man)
    if not rows:
        return Result(CANNOT_TELL, "panel_complete",
                      "manifest records no per-judge rows in any shape I can read")
    missing = [j for j in required if j not in rows]
    if missing:
        return Result(REJECT, "panel_complete", "judges did not return: %s"
                      % ", ".join(missing))
    unread = [j for j in required
              if not any(isinstance(_load("%s/agentloop/assess/%s_v%d.json" % (run, n, cycle))[0], dict)
                         for n in (j, "judge_" + j))]
    if unread:
        return Result(REJECT, "panel_complete", "no readable judge output on disk for: %s"
                      % ", ".join(unread))

    byte_check = sealed_hash_matches(run, cycle)
    if byte_check.verdict != OK:
        return Result(byte_check.verdict, "panel_complete",
                      "cannot bind the panel to bytes: " + byte_check.why)
    vman, _ = _load("%s/agentloop/versions/v%d/manifest.json" % (run, cycle))
    sealed = (vman or {}).get("sha256")
    if not sealed:
        return Result(CANNOT_TELL, "panel_complete",
                      "the sealed version records no sha256 to bind the panel to")
    return Result(OK, "panel_complete", "%d judges, panel bound to the sealed %s"
                  % (len(required), str(sealed)[:12]))


def sealed_hash_matches(run: str, cycle: int) -> Result:
    vdir = "%s/agentloop/versions/v%d" % (run, cycle)
    vman, why = _load(vdir + "/manifest.json")
    if vman is None:
        return Result(CANNOT_TELL, "sealed_hash", why or "no version manifest")
    name = vman.get("deliverable")
    if not name:
        return Result(CANNOT_TELL, "sealed_hash", "version manifest names no deliverable")
    actual = sha256_of(os.path.join(vdir, name))
    if actual is None:
        return Result(REJECT, "sealed_hash", "sealed deliverable %r is not there" % name)
    claimed = vman.get("sha256")
    if not claimed:
        return Result(CANNOT_TELL, "sealed_hash", "version manifest records no sha256")
    if not isinstance(claimed, str):
        return Result(REJECT, "sealed_hash", "manifest sha256 is a %s, not one hash string "
                      "of %s" % (type(claimed).__name__, name))
    if claimed != actual:
        return Result(REJECT, "sealed_hash",
                      "manifest says %s, bytes are %s" % (claimed[:12], actual[:12]))
    return Result(OK, "sealed_hash", actual[:12])


def stamp_seal(run: str, cycle: int) -> None:
    vdir = "%s/agentloop/versions/v%d" % (run, cycle)
    vman, _ = _load(vdir + "/manifest.json")
    name = vman.get("deliverable") if isinstance(vman, dict) else None
    if not isinstance(name, str) or name != os.path.basename(name):
        return
    actual = sha256_of(os.path.join(vdir, name))
    if actual is None:
        return
    vman["sha256"] = actual
    with open(vdir + "/manifest.json", "w") as f:
        json.dump(vman, f, indent=1)


_SEALS: dict[tuple[str, int], dict] = {}


def fingerprint(path: str) -> dict:
    out = {}
    for d, dirs, files in os.walk(path):
        for name in dirs + files:
            p = os.path.join(d, name)
            rel = os.path.relpath(p, path)
            if os.path.islink(p):
                out[rel] = "link:" + os.readlink(p)
            elif os.path.isdir(p):
                out[rel] = "dir"
            elif os.path.isfile(p):
                out[rel] = sha256_of(p) or "unreadable"
            else:
                out[rel] = "special"
    return out


def _fp_diff(was: dict, now: dict) -> list[str]:
    return sorted(["added " + k for k in now.keys() - was.keys()]
                  + ["removed " + k for k in was.keys() - now.keys()]
                  + ["changed " + k for k in was.keys() & now.keys() if was[k] != now[k]])


def _sealed_dir(run: str) -> str:
    return os.path.join(side_dir(run), "sealed")


def keep_seal(run: str, n: int) -> None:
    run = os.path.abspath(run)
    vdir = "%s/agentloop/versions/v%d" % (run, n)
    fp = fingerprint(vdir)
    keep = os.path.join(_sealed_dir(run), "v%d" % n)
    shutil.rmtree(keep, ignore_errors=True)
    shutil.copytree(vdir, keep, symlinks=True)
    if fingerprint(keep) != fp:
        raise OSError("the runner's copy of v%d does not match the version" % n)
    with open(keep + ".json", "w") as f:
        json.dump(fp, f, indent=1, sort_keys=True)
    _SEALS[(run, n)] = fp


def forget_seal(run: str, n: int) -> None:
    run = os.path.abspath(run)
    _SEALS.pop((run, n), None)
    keep = os.path.join(_sealed_dir(run), "v%d" % n)
    shutil.rmtree(keep, ignore_errors=True)
    try:
        os.remove(keep + ".json")
    except OSError:
        pass


class Restored(str):
    taints = True


def restore_sealed(run: str, when: str) -> tuple[list[Restored], str | None]:
    run = os.path.abspath(run)
    events = []
    for (r, n), fp in sorted(_SEALS.items()):
        if r != run:
            continue
        vdir = "%s/agentloop/versions/v%d" % (run, n)
        now = fingerprint(vdir) if os.path.isdir(vdir) else {}
        if now == fp:
            continue
        what = _fp_diff(fp, now) if now else ["the whole folder is gone"]
        keep = os.path.join(_sealed_dir(run), "v%d" % n)
        if not os.path.isdir(keep) or fingerprint(keep) != fp:
            return events, ("sealed v%d changed (%s) and the runner's own copy changed "
                            "too, so it cannot be restored" % (n, "; ".join(what[:5])))
        tmp = os.path.join(_sealed_dir(run), ".restoring-v%d" % n)
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(keep, tmp, symlinks=True)
        moved = None
        if os.path.lexists(vdir):
            base = os.path.join(side_dir(run), "tampered")
            os.makedirs(base, exist_ok=True)
            k = 1
            while os.path.lexists(os.path.join(base, "v%d-%d" % (n, k))):
                k += 1
            moved = os.path.join(base, "v%d-%d" % (n, k))
            os.replace(vdir, moved)
        os.replace(tmp, vdir)
        only_added = bool(now) and all(w.startswith("added ") for w in what)
        ev = Restored("sealed v%d %s (%s); the runner %s"
                      % (n, "gained files it was not sealed with" if only_added else "was changed",
                         "; ".join(what[:5]) + (" ..." if len(what) > 5 else ""),
                         "removed them" if only_added else "restored it"))
        ev.taints = not only_added
        events.append(ev)
        p = os.path.join(side_dir(run), "integrity.json")
        try:
            rec = json.load(open(p))
        except Exception:
            rec = []
        rec.append({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "found": when,
                    "version": "v%d" % n, "changes": what, "changed_copy_kept_at": moved})
        with open(p, "w") as f:
            json.dump(rec, f, indent=1)
    return events, None


def parent_of(run: str, n: int) -> int:
    if n <= 1:
        return 0
    rec, _ = _load(os.path.join(side_dir(run), "lineage.json"))
    p = (rec or {}).get(str(n)) if isinstance(rec, dict) else None
    return p if isinstance(p, int) and not isinstance(p, bool) and 1 <= p < n else n - 1


def side_dir(run: str) -> str:
    return os.path.abspath(run.rstrip(os.sep)) + ".observe"


def task_inputs_file(run: str) -> str:
    return os.path.join(side_dir(run), "inputs.json")


def replay_cache(run: str) -> str:
    return os.path.join(side_dir(run), "replay")


GATE = "cyclecheck.py"
CONFINED = False


def _sha(path: str):
    try:
        return hashlib.sha256(open(path, "rb").read()).hexdigest()
    except OSError:
        return None


def seal_gate(run: str) -> None:
    p = os.path.join(side_dir(run), "gate_seal.json")
    if not os.path.exists(p):
        os.makedirs(side_dir(run), exist_ok=True)
        with open(p, "w") as f:
            json.dump({"sha256": _sha(os.path.join(run, GATE))}, f)


def gate_trusted(run: str) -> str | None:
    rec, _ = _load(os.path.join(side_dir(run), "gate_seal.json"))
    if not isinstance(rec, dict):
        return "the run has no record of the checking program it started with" if CONFINED else None
    if rec.get("sha256") is None:
        return "%s was not in the run folder when the run started" % GATE
    if _sha(os.path.join(run, GATE)) != rec["sha256"]:
        return "%s has changed since the run started" % GATE
    return None


def _gate_module(run: str, tag: str):
    why = gate_trusted(run)
    if why:
        raise PermissionError(why + "; not run")
    import importlib.util
    spec = importlib.util.spec_from_file_location("_gate_%s" % tag, os.path.join(run, "cyclecheck.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if hasattr(mod, "REPLAY_CACHE"):
        mod.REPLAY_CACHE = replay_cache(run)
    if hasattr(mod, "TASK_INPUTS"):
        mod.TASK_INPUTS = task_inputs_file(run)
    return mod


def adopt_outputs(run: str, cycle: int) -> Result:
    if not os.path.exists(os.path.join(run, "cyclecheck.py")):
        return Result(OK, "adopt_outputs", "no cyclecheck.py in the run dir; nothing adopted")
    if gate_trusted(run):
        return Result(OK, "adopt_outputs", gate_trusted(run) + "; nothing adopted")
    try:
        mod = _gate_module(run, "adopt_%d" % cycle)
        if not hasattr(mod, "adopt_program_outputs"):
            return Result(OK, "adopt_outputs", "this run's cyclecheck.py predates adoption; nothing adopted")
        rv, why = mod.adopt_program_outputs("%s/agentloop/versions/v%d" % (run, cycle))
    except Exception as e:
        return Result(CANNOT_TELL, "adopt_outputs", "%s: %s" % (type(e).__name__, e))
    if rv in ("ADOPTED", "NOT_PROGRAM"):
        return Result(OK, "adopt_outputs", "%s: %s" % (rv, why))
    return Result(REJECT, "adopt_outputs", "%s: %s" % (rv, why))


def seal_replays(run: str, cycle: int) -> Result:
    gate = os.path.join(run, "cyclecheck.py")
    if not os.path.exists(gate):
        return Result(CANNOT_TELL, "seal_replays", "no cyclecheck.py in the run dir")
    try:
        mod = _gate_module(run, "seal_%d" % cycle)
        rv, why = mod.replay("%s/agentloop/versions/v%d" % (run, cycle))
    except Exception as e:
        return Result(CANNOT_TELL, "seal_replays",
                      "could not run the gate's own replay: %s: %s" % (type(e).__name__, e))
    if rv in ("REPLAY_UNAVAILABLE", "REPLAY_MISMATCH"):
        return Result(REJECT, "seal_replays", "%s: %s" % (rv, why))
    return Result(OK, "seal_replays", "%s: %s" % (rv, why))


def seal_is_new(run: str, cycle: int) -> Result:
    vdir = "%s/agentloop/versions/v%d" % (run, cycle)
    if os.path.isdir(vdir) and os.listdir(vdir):
        return Result(REJECT, "seal_is_new", "v%d already sealed" % cycle)
    return Result(OK, "seal_is_new", "v%d is free" % cycle)


_HEX64 = re.compile(r"[0-9a-f]{64}")
_SAFE_ID = re.compile(r"^(?=.*[A-Za-z])[A-Za-z0-9_.:-]{4,}$")


def changes_were_named(run: str, cycle: int) -> Result:
    if cycle <= 1:
        return Result(OK, "changes_were_named", "cycle 1 has no parent")
    cur, w1 = _load("%s/agentloop/versions/v%d/decisions.json" % (run, cycle))
    par, w2 = _load("%s/agentloop/versions/v%d/decisions.json" % (run, parent_of(run, cycle)))
    if cur is None or par is None:
        return Result(CANNOT_TELL, "changes_were_named", w1 or w2)

    changed = [k for k in set(cur) | set(par) if cur.get(k) != par.get(k)]
    if not changed:
        return Result(OK, "changes_were_named", "no decision changed")

    unsafe = [k for k in changed if not _SAFE_ID.match(str(k))]
    if unsafe:
        return Result(CANNOT_TELL, "changes_were_named",
                      "item ids are not searchable as tokens, e.g. %r" % unsafe[0])

    assess, w3 = _load("%s/agentloop/assess/v%d.json" % (run, cycle - 1))
    if assess is None:
        return Result(CANNOT_TELL, "changes_were_named", w3)
    if isinstance(assess, dict) and isinstance(assess.get("panel"), dict):
        assess = dict(assess, panel={k: v for k, v in assess["panel"].items() if k != "candidates"})
    blob = json.dumps(assess)
    tok = lambda k: re.search(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(str(k)), blob)
    items = set(cur) | set(par)
    if not any(tok(k) for k in items):
        return Result(CANNOT_TELL, "changes_were_named",
                      "no finding uses any of this answer's %d item names, so naming cannot be read" % len(items))
    unnamed = sorted(k for k in changed if not tok(k))
    return Result(OK, "changes_were_named", "%d changed: %d named by a finding, %d named by no finding%s"
                  % (len(changed), len(changed) - len(unnamed), len(unnamed),
                     " (%s)" % ", ".join(unnamed[:5]) if unnamed else ""))


_FACT = re.compile(r"[^\s|,;\"]*\d[^\s|,;\"]*")


def _facts(path: str) -> set[str] | None:
    try:
        with open(path, "rb") as f:
            text = f.read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    out = set()
    for t in _FACT.findall(text):
        t = t.strip(".,;:!?()[]{}'\"<>")
        if any(c.isdigit() for c in t):
            out.add(t)
    return out


def _explained(entry) -> bool:
    if not isinstance(entry, dict):
        return bool(str(entry).strip())
    return any(k != "token" and isinstance(v, str) and v.strip()
               for k, v in entry.items())


def losses_accounted(run: str, cycle: int) -> Result:
    if cycle <= 1:
        return Result(OK, "losses_accounted", "cycle 1 has no parent")
    vman, why = _load("%s/agentloop/versions/v%d/manifest.json" % (run, cycle))
    if vman is None:
        return Result(CANNOT_TELL, "losses_accounted", why)
    name = vman.get("deliverable")
    if not name:
        return Result(CANNOT_TELL, "losses_accounted", "manifest names no deliverable")

    cur = _facts("%s/agentloop/versions/v%d/%s" % (run, cycle, name))
    par = _facts("%s/agentloop/versions/v%d/%s" % (run, parent_of(run, cycle), name))
    if cur is None or par is None:
        return Result(CANNOT_TELL, "losses_accounted",
                      "could not read both versions of %r as text to compare" % name)
    lost = par - cur

    dropped = vman.get("dropped_tokens")
    if dropped is None:
        return Result(REJECT, "losses_accounted",
                      "no dropped_tokens field -- nobody checked for losses")
    if not isinstance(dropped, list):
        return Result(CANNOT_TELL, "losses_accounted",
                      "dropped_tokens is %s, not a list" % type(dropped).__name__)

    accounted = {str(d.get("token") if isinstance(d, dict) else d): d
                 for d in dropped}

    def entry(t):
        if t in accounted:
            return accounted[t]
        whole = re.compile(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(t))
        return next((d for name, d in accounted.items() if whole.search(name)), None)

    silent = sorted(t for t in lost if entry(t) is None)
    if silent:
        return Result(REJECT, "losses_accounted",
                      "%d fact tokens vanished and were not mentioned: %s"
                      % (len(silent), ", ".join(silent[:5])))
    bare = sorted(t for t in lost if not _explained(entry(t)))
    if bare:
        return Result(REJECT, "losses_accounted",
                      "%d lost fact tokens with no reason given: %s"
                      % (len(bare), ", ".join(bare[:5])))
    return Result(OK, "losses_accounted",
                  "%d fact tokens lost, all accounted (%d listed)"
                  % (len(lost), len(dropped)))


DECISIONS = ("continue", "raise_bar", "rewind", "stop")


def resolver_decided(run: str, cycle: int) -> Result:
    res, why = _load("%s/agentloop/resolve/v%d.json" % (run, cycle))
    if res is None:
        return Result(CANNOT_TELL, "resolver_decided", why)
    d = res.get("decision")
    if d not in DECISIONS:
        return Result(REJECT, "resolver_decided", "decision is %r" % d)
    if d == "rewind" and not res.get("rewind_to"):
        return Result(REJECT, "resolver_decided", "rewind names no version")
    return Result(OK, "resolver_decided", d)


GATE_BLOCKING = ("INVALID", "UNAUDITABLE")
GATE_NO_PROGRESS = ("NO_DELTA", "NO_OUTPUT_DELTA")


def gate_obeyed(run: str, cycle: int, verdict: str | None = None) -> Result:
    if cycle <= 1:
        return Result(OK, "gate_obeyed", "cycle 1 has no parent to compare")
    if verdict is None:
        v, why = _load("%s/agentloop/gate/v%d.json" % (run, cycle))
        if v is None:
            return Result(CANNOT_TELL, "gate_obeyed", why or "no gate record")
        verdict = v.get("verdict")
    if not verdict:
        return Result(CANNOT_TELL, "gate_obeyed", "gate recorded no verdict")
    res, why = _load("%s/agentloop/resolve/v%d.json" % (run, cycle))
    if res is None:
        return Result(CANNOT_TELL, "gate_obeyed", why)
    decision = res.get("decision")
    if verdict in GATE_BLOCKING and decision not in ("rewind", "stop"):
        return Result(REJECT, "gate_obeyed",
                      "gate said %s but the resolver decided %r" % (verdict, decision))
    if verdict in GATE_NO_PROGRESS and decision == "continue":
        return Result(REJECT, "gate_obeyed",
                      "gate said %s -- nothing improved -- so the resolver may not "
                      "decide 'continue'; raise_bar, rewind or stop" % verdict)
    return Result(OK, "gate_obeyed", "%s / %s" % (verdict, decision))


def inputs_traceable(run: str, cycle: int) -> Result:
    gate = os.path.join(run, "cyclecheck.py")
    vdir = "%s/agentloop/versions/v%d" % (run, cycle)
    if not os.path.exists(gate):
        return Result(CANNOT_TELL, "inputs_traceable", "no cyclecheck.py in the run dir")
    if gate_trusted(run):
        return Result(CANNOT_TELL, "inputs_traceable", gate_trusted(run) + "; not run")
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("_gate_%d" % cycle, gate)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        n_ok, why = mod.evidence_backed(vdir)
    except Exception as e:
        return Result(CANNOT_TELL, "inputs_traceable",
                      "could not run the gate's own check: %s: %s" % (type(e).__name__, e))
    if n_ok is None:
        if "untraceable" in str(why):
            return Result(REJECT, "inputs_traceable",
                          "%s -- the cycle cannot be SUBSTANTIVE, so any gain it "
                          "claims is unverified" % str(why))
        return Result(CANNOT_TELL, "inputs_traceable", str(why))
    return Result(OK, "inputs_traceable", "%s items trace to a stored quote" % n_ok)


def alternative_was_measured(run: str, cycle: int) -> Result:
    vdir = "%s/agentloop/versions/v%d" % (run, cycle)
    obj, why = _load(os.path.join(vdir, "alternatives.json"))
    if why:
        return Result(REJECT, "alternative_was_measured",
                      "%s -- nothing scored the simpler answer, so \'better than the "
                      "obvious alternative\' is an assumption, not a finding" % why)
    try:
        how = str((obj or {}).get("how_measured") or "").strip()
        cands = (obj or {}).get("candidates")
        rows = [c for c in cands if isinstance(c, dict)] if isinstance(cands, list) else []
        named = [c for c in rows if str(c.get("name") or "").strip()
                 and str(c.get("result") or "").strip()]
        chosen = [c for c in rows if c.get("chosen") is True]
    except Exception as exc:
        return Result(CANNOT_TELL, "alternative_was_measured",
                      "the comparison is not an object with candidates: %s"
                      % type(exc).__name__)
    if not how:
        return Result(REJECT, "alternative_was_measured",
                      "no how_measured: two results scored different ways are not a "
                      "comparison")
    if len(named) < 2:
        return Result(REJECT, "alternative_was_measured",
                      "%d candidate(s) carry both a name and a result; a comparison "
                      "needs two, one of them the simpler answer" % len(named))
    if len(chosen) != 1:
        return Result(REJECT, "alternative_was_measured",
                      "%d candidates marked chosen, expected exactly one" % len(chosen))
    return Result(OK, "alternative_was_measured",
                  "%d candidates scored the same way (%s)" % (len(named), how))


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^0-9a-z]+", " ", str(s).lower()).split())


def goal_kept(run: str, cycle: int) -> Result:
    try:
        con, why = _load("%s/agentloop/contract.json" % run)
        asks = con.get("task_asks") if isinstance(con, dict) else None
        if why or not isinstance(asks, list) or not [a for a in asks if str(a).strip()]:
            return Result(REJECT, "goal_kept",
                          "contract.json lists no task_asks, so nothing shows the contract "
                          "kept every measure and requirement task.md names")
        task = _norm(open(os.path.join(run, "task.md"), encoding="utf-8", errors="replace").read())
        off = [str(a).strip() for a in asks if str(a).strip() and _norm(a) not in task]
        if off:
            return Result(REJECT, "goal_kept",
                          "%d of %d task_asks are not task.md's own words (e.g. %r): a "
                          "reworded requirement may be a narrowed one"
                          % (len(off), len(asks), off[0][:120]))
        return Result(OK, "goal_kept", "%d task_asks, each word for word in task.md" % len(asks))
    except Exception as exc:
        return Result(CANNOT_TELL, "goal_kept", "could not compare: %s" % type(exc).__name__)


TRADEOFF = "TRADE-OFF"


def beats_simpler(run: str, cycle: int) -> Result:
    try:
        obj, why = _load("%s/agentloop/versions/v%d/alternatives.json" % (run, cycle))
        rows = obj.get("vs_simpler") if isinstance(obj, dict) else None
        won, lost, n = [], [], 0
        for r in rows if isinstance(rows, list) else []:
            if not isinstance(r, dict) or not isinstance(r.get("higher_is_better"), bool):
                continue
            a, b = r.get("chosen"), r.get("simpler")
            if isinstance(a, bool) or isinstance(b, bool) or not all(
                    isinstance(x, (int, float)) and x == x and abs(x) != float("inf") for x in (a, b)):
                continue
            n += 1
            gain = (a - b) if r["higher_is_better"] else (b - a)
            name = str(r.get("measure") or "?").strip()[:60]
            (won if gain > 0 else lost if gain < 0 else []).append(name)
        if not n:
            return Result(CANNOT_TELL, "beats_simpler",
                          "alternatives.json has no vs_simpler numbers, so the chosen answer "
                          "was not compared with its simpler alternative in a form code can read")
        if lost and not won:
            return Result(REJECT, "beats_simpler",
                          "the chosen answer does worse than its simpler alternative on %s "
                          "and better on nothing" % ", ".join(lost))
        if lost:
            return Result(CANNOT_TELL, "beats_simpler",
                          "%s: better than the simpler alternative on %s, worse on %s"
                          % (TRADEOFF, ", ".join(won), ", ".join(lost)))
        return Result(OK, "beats_simpler",
                      "no worse than the simpler alternative on %d measure(s)" % n)
    except Exception as exc:
        return Result(CANNOT_TELL, "beats_simpler", "could not compare: %s" % type(exc).__name__)


def stamp_refs(run: str, cycle: int, names) -> None:
    used, done = set(), set()
    for nm in names:
        lens = nm[len("judge_"):] if nm.startswith("judge_") else nm
        for cand in ("judge_" + lens, lens):
            p = "%s/agentloop/assess/%s_v%d.json" % (run, cand, cycle)
            if os.path.exists(p) and p not in done:
                break
        else:
            continue
        done.add(p)
        pre = lens if lens not in used else "%s~%d" % (lens, len(used))
        used.add(pre)
        d, _ = _load(p)
        if not isinstance(d, dict) or not isinstance(d.get("findings"), list):
            continue
        for k, f in enumerate(d["findings"], 1):
            f = f if isinstance(f, dict) else {"claim": f}
            f["ref"] = "%s#%d" % (pre, k)
            d["findings"][k - 1] = f
        json.dump(d, open(p, "w"), indent=1)
    os.makedirs(side_dir(run), exist_ok=True)
    json.dump(sorted(done), open(os.path.join(side_dir(run), "judges_v%d.json" % cycle), "w"))


ADVICE_KEYS = ("proposed_fix", "why_it_matters", "severity")


MUST_SETTLE = ("critical", "major")


def must_settle(run: str, k: int) -> list:
    files, _ = _load(os.path.join(side_dir(run), "judges_v%d.json" % k))
    out = []
    for p in files if isinstance(files, list) else []:
        d, _ = _load(p)
        for f in (d.get("findings") or []) if isinstance(d, dict) else []:
            if isinstance(f, dict) and f.get("ref") and str(f.get("severity")).strip().lower() in MUST_SETTLE:
                out.append({"ref": f["ref"], "lens": d.get("lens"),
                            **{key: f.get(key) for key in ("severity", "claim", "items", "quote", "source", "proposed_fix")}})
    return out


def write_must_settle(run: str, k: int) -> list:
    need = must_settle(run, k)
    if need:
        json.dump(need, open("%s/agentloop/assess/must_settle_v%d.json" % (run, k), "w"), indent=1)
    return need


def _text_of(path: str) -> str:
    import gzip
    with (gzip.open if path.endswith(".gz") else open)(path, "rt", errors="replace") as f:
        return f.read()


def must_settled(run: str, cycle: int) -> Result:
    need = must_settle(run, cycle - 1) if cycle > 1 else []
    if not need:
        return Result(OK, "must_settled", "no critical or major finding to settle")
    ans, why = _load("%s/agentloop/settle/v%d.json" % (run, cycle))
    if not isinstance(ans, dict):
        return Result(REJECT, "must_settled", "%d critical or major findings are not settled: agentloop/settle/v%d.json %s"
                      % (len(need), cycle, why or "is not a JSON object"))
    root, still, fixed = os.path.realpath(run), [], 0
    for f in need:
        a = ans.get(f["ref"])
        status = str(a.get("status")).strip().lower() if isinstance(a, dict) else ""
        if status == "fixed":
            fixed += 1
            if not str(a.get("where") or "").strip():
                still.append("%s: fixed, but 'where' is empty" % f["ref"])
        elif status == "disproved":
            quote, path = _norm(a.get("quote") or ""), os.path.realpath(os.path.join(run, str(a.get("source") or "")))
            try:
                found = bool(quote) and path.startswith(root + os.sep) and quote in _norm(_text_of(path))
            except OSError:
                found = False
            if not found:
                still.append("%s: disproved, but the quote was not found in %s" % (f["ref"], a.get("source")))
        else:
            still.append("%s: no answer (status must be fixed or disproved)" % f["ref"])
    if fixed and not still:
        def sha(k):
            vdir = "%s/agentloop/versions/v%d" % (run, k)
            man, _ = _load(vdir + "/manifest.json")
            name = man.get("deliverable") if isinstance(man, dict) else None
            return sha256_of(os.path.join(vdir, os.path.basename(name))) if isinstance(name, str) else None
        if sha(cycle) is not None and sha(cycle) == sha(parent_of(run, cycle)):
            still.append("%d finding(s) are marked fixed, but the answer is byte-for-byte the one it was built on" % fixed)
    if still:
        return Result(REJECT, "must_settled", "%d of %d critical or major findings are not settled: %s"
                      % (len(still), len(need), "; ".join(still[:12])))
    return Result(OK, "must_settled", "%d critical or major findings settled (%d fixed, %d disproved)"
                  % (len(need), fixed, len(need) - fixed))


def _refs_by_id(run: str, cycle: int) -> dict:
    out = {}
    paths, _ = _load(os.path.join(side_dir(run), "judges_v%d.json" % cycle))
    for p in paths if isinstance(paths, list) else []:
        d, _ = _load(p)
        for f in (d or {}).get("findings") or [] if isinstance(d, dict) else []:
            if isinstance(f, dict) and isinstance(f.get("ref"), str):
                out[f["ref"]] = f
    return out


def _candidates(run: str, cycle: int) -> list:
    out = []
    paths, _ = _load(os.path.join(side_dir(run), "judges_v%d.json" % cycle))
    for p in paths if isinstance(paths, list) else []:
        d, _ = _load(p)
        lens = re.sub(r"^judge_|_v\d+\.json$", "", os.path.basename(p))
        got = d.get("candidates") if isinstance(d, dict) else None
        k = 0
        for c in got if isinstance(got, list) else []:
            if k < CANDIDATE_CAP and _lead_ok(run, cycle, c):
                k += 1
                out.append(dict(c, ref="%s#c%d" % (lens, k)))
    return out


def _lead_ok(run: str, cycle: int, c) -> bool:
    if not (isinstance(c, dict) and isinstance(c.get("items"), list) and c["items"]
            and all(isinstance(x, str) and x.strip() for x in c["items"])
            and all(isinstance(c.get(f), str) and c[f].strip() for f in ("quote", "check", "source"))):
        return False
    kind, _, rest = c["source"].strip().partition("/")
    rest = rest.split()[0] if rest.split() else ""
    if kind == "retrieved" and not rest:
        return True
    if not rest or ".." in rest.split("/"):
        return False
    if kind == "evidence":
        return os.path.isfile("%s/agentloop/evidence/%s" % (run, rest))
    if kind == "lookup":
        return os.path.isfile("%s/agentloop/assess/lookups/v%d/%s" % (run, cycle, rest))
    if kind == "input":
        rec, _ = _load(task_inputs_file(run))
        base = os.path.basename(rest)
        for name in (rec or {}).get("inputs") or [] if isinstance(rec, dict) else []:
            full = os.path.join(run, str(name))
            if os.path.basename(str(name).rstrip("/")) == base and os.path.exists(full):
                return True
            if os.path.isdir(full) and any(base in fs for _, _, fs in os.walk(full)):
                return True
    return False


CANDIDATE_CAP = 50


def fill_from_refs(run: str, cycle: int) -> None:
    path = "%s/agentloop/assess/v%d.json" % (run, cycle)
    a, _ = _load(path)
    refs = _refs_by_id(run, cycle)
    union = ((a or {}).get("panel") or {}).get("findings_union") if isinstance(a, dict) else None
    if not isinstance(union, list):
        return
    a["panel"]["candidates"] = _candidates(run, cycle)
    for u in union:
        if not isinstance(u, dict):
            continue
        src = [refs[r] for r in u.get("from") or [] if r in refs]
        items, sources = [], []
        for f in src:
            for it in f.get("items") or []:
                if it not in items:
                    items.append(it)
            s = f.get("source")
            if s and s not in sources:
                sources.append(s)
        u["items"], u["source"] = items, sources
        u["advice"] = [dict({"ref": f["ref"]}, **{k: f[k] for k in ADVICE_KEYS if f.get(k)})
                       for f in src if any(f.get(k) for k in ADVICE_KEYS)]
        own = "%s\n%s" % (u.get("claim") or "", u.get("quote") or "")
        said = [dict({"ref": f["ref"]}, **{k: f[k] for k in ("claim", "quote")
                                           if isinstance(f.get(k), str) and f[k].strip() and f[k].strip() not in own})
                for f in src]
        u["judge_said"] = [d for d in said if len(d) > 1]
    json.dump(a, open(path, "w"), indent=1)


def repair_refs(run: str, cycle: int) -> list:
    path = "%s/agentloop/assess/v%d.json" % (run, cycle)
    a, _ = _load(path)
    refs = _refs_by_id(run, cycle)
    panel = a.get("panel") if isinstance(a, dict) else None
    if not refs or not isinstance(panel, dict):
        return []
    fixes, seen = [], []
    for key in ("findings_union", "findings_dropped"):
        kept = []
        for e in panel.get(key) if isinstance(panel.get(key), list) else []:
            fr = e.get("from") if isinstance(e, dict) else None
            good = []
            for r in fr if isinstance(fr, list) else []:
                if r not in refs:
                    fixes.append("unknown ref %r removed" % (r,))
                elif r in seen:
                    fixes.append("%s listed twice, kept in its first entry" % r)
                else:
                    good.append(r); seen.append(r)
            if good:
                e["from"] = good; kept.append(e)
            else:
                fixes.append("%s entry with no judge ref removed" % key)
        panel[key] = kept
    for r in sorted(set(refs) - set(seen)):
        panel["findings_union"].append({"claim": refs[r].get("claim"), "from": [r],
                                        "added_by_runner": True})
        fixes.append("%s was in no entry, kept as its own union entry" % r)
    if fixes:
        panel["runner_repairs"] = fixes
        json.dump(a, open(path, "w"), indent=1)
    return fixes


def findings_accounted(run: str, cycle: int) -> Result:
    a, why = _load("%s/agentloop/assess/v%d.json" % (run, cycle))
    if a is None:
        return Result(CANNOT_TELL, "findings_accounted", why or "no assessment to read")
    panel = a.get("panel")
    if not isinstance(panel, dict):
        return Result(CANNOT_TELL, "findings_accounted",
                      "the assessment records no panel object")
    union, dropped = panel.get("findings_union"), panel.get("findings_dropped")
    if not isinstance(union, list) or not isinstance(dropped, list):
        return Result(CANNOT_TELL, "findings_accounted",
                      "panel.findings_union and panel.findings_dropped must both be "
                      "lists, so every finding can be accounted for")
    con, cwhy = _load("%s/agentloop/contract.json" % run)
    required = [_lens(j) for j in ((con or {}).get("required_judges") or [])]
    if not required:
        return Result(CANNOT_TELL, "findings_accounted",
                      cwhy or "the contract names no required_judges")
    wrote, unread = 0, []
    for j in required:
        for nm in (j, "judge_" + j):
            d, _w = _load("%s/agentloop/assess/%s_v%d.json" % (run, nm, cycle))
            if isinstance(d, dict):
                f = d.get("findings")
                wrote += len(f) if isinstance(f, list) else 0
                break
        else:
            unread.append(j)
    if unread:
        return Result(CANNOT_TELL, "findings_accounted",
                      "no readable judge output for: " + ", ".join(unread))
    refs = _refs_by_id(run, cycle)
    if refs:
        seen, empty, unknown, twice = [], 0, [], []
        for e in union + dropped:
            fr = e.get("from") if isinstance(e, dict) else None
            if not isinstance(fr, list) or not fr:
                empty += 1
                continue
            for r in fr:
                (twice if r in seen else seen).append(r)
                if r not in refs:
                    unknown.append(r)
        missing = sorted(set(refs) - set(seen))
        if empty or unknown or twice or missing:
            return Result(REJECT, "findings_accounted",
                          "every judge finding has a `ref`; list each ref in exactly one "
                          "union or dropped entry's `from`. Problems: %d entries with no "
                          "`from`; unknown %s; listed twice %s; not accounted for %s"
                          % (empty, unknown[:5], twice[:5], missing[:5]))
        return Result(OK, "findings_accounted",
                      "%d findings by ref: %d union, %d dropped entries"
                      % (len(refs), len(union), len(dropped)))
    got = len(union) + len(dropped)
    if got != wrote:
        return Result(REJECT, "findings_accounted",
                      "the judges wrote %d findings and %d are accounted for "
                      "(%d kept in the union, %d dropped with a reason). Account for "
                      "every one: keep it, or list it in findings_dropped with why -- "
                      "merging it into another finding counts as that. Never add a "
                      "finding of your own to the judges' union."
                      % (wrote, got, len(union), len(dropped)))
    return Result(OK, "findings_accounted",
                  "%d findings: %d kept, %d dropped with a reason" % (wrote, len(union), len(dropped)))


HARD_AFTER_WORKER = (sealed_hash_matches,)
SOFT_AFTER_WORKER = (changes_were_named, losses_accounted, inputs_traceable,
                     alternative_was_measured, goal_kept, beats_simpler)
AFTER_PANEL = (panel_complete, findings_accounted)
AFTER_RESOLVER = (resolver_decided, gate_obeyed)


def check(stage, run: str, cycle: int) -> tuple[bool, list[Result]]:
    out = []
    for fn in stage:
        try:
            out.append(fn(run, cycle))
        except Exception as exc:
            out.append(Result(CANNOT_TELL, getattr(fn, "__name__", "check"),
                              "the check raised %s: %s" % (type(exc).__name__, exc)))
    return all(r.passed for r in out), out


def selfcheck() -> int:
    import shutil
    import tempfile
    ok = 0
    root = tempfile.mkdtemp(prefix="validate-")

    def mk(cycle, *, deliverable="answers.csv", body=b"a,1\n", sha=None,
           dropped=None, decisions=None, manifest=True):
        v = "%s/agentloop/versions/v%d" % (root, cycle)
        os.makedirs(v, exist_ok=True)
        with open(os.path.join(v, deliverable), "wb") as f:
            f.write(body)
        if decisions is not None:
            json.dump(decisions, open(v + "/decisions.json", "w"))
        if manifest:
            m = {"deliverable": deliverable,
                 "sha256": sha if sha is not None else sha256_of(os.path.join(v, deliverable))}
            if dropped is not None:
                m["dropped_tokens"] = dropped
            json.dump(m, open(v + "/manifest.json", "w"))
        return v

    def panel(cycle, *, complete=True, returned=("a", "b"), scored=None, seen=None,
              required=("a", "b"), shape="flat"):
        os.makedirs("%s/agentloop/assess" % root, exist_ok=True)
        json.dump({"required_judges": list(required)},
                  open(root + "/agentloop/contract.json", "w"))
        if scored is None:
            vman, _ = _load("%s/agentloop/versions/v%d/manifest.json" % (root, cycle))
            scored = (vman or {}).get("sha256")
        m = {"complete": complete}
        if shape == "flat":
            m["artifact_hash"] = scored
            m["judges_returned"] = list(returned)
            m["hash_seen_by"] = seen if seen is not None else {j: scored for j in returned}
        else:
            m["artifact_sha256"] = scored
            m["judges"] = {j: {"returned": True,
                               "hash_seen": (seen or {}).get(j, "not reported")}
                           for j in returned}
        json.dump(m, open("%s/agentloop/assess/v%d_manifest.json" % (root, cycle), "w"))
        for j in returned:
            json.dump({"findings": []},
                      open("%s/agentloop/assess/judge_%s_v%d.json" % (root, _lens(j), cycle), "w"))

    mk(1)
    panel(1)
    assert panel_complete(root, 1).verdict == OK; ok += 1
    os.remove("%s/agentloop/assess/judge_b_v1.json" % root)
    r = panel_complete(root, 1); assert r.verdict == REJECT and "on disk" in r.why, r; ok += 1
    open("%s/agentloop/assess/judge_b_v1.json" % root, "w").write("{not json")
    r = panel_complete(root, 1); assert r.verdict == REJECT and "on disk" in r.why, r; ok += 1
    panel(1)
    panel(1, complete=False)
    assert panel_complete(root, 1).verdict == REJECT; ok += 1
    panel(1, returned=("a",))
    assert panel_complete(root, 1).verdict == REJECT; ok += 1
    panel(1, seen={"a": "not reported", "b": "n/a"})
    assert panel_complete(root, 1).verdict == OK; ok += 1
    panel(1, seen={"a": "0" * 64, "b": "not reported"})
    assert panel_complete(root, 1).verdict == OK; ok += 1
    panel(1, scored="")
    assert panel_complete(root, 1).verdict == OK; ok += 1
    mk(1)
    panel(1)
    with open("%s/agentloop/versions/v1/answers.csv" % root, "wb") as f:
        f.write(b"a,999\n")
    r = panel_complete(root, 1)
    assert not r.passed, r
    assert "bytes" in r.why, r.why
    ok += 1
    mk(1)
    panel(1)

    _gate_src = os.environ.get("CYCLECHECK_PY") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", "..", "lg-evidence", "cyclecheck.py")
    if os.path.exists(_gate_src):
        shutil.copy(_gate_src, root + "/cyclecheck.py")
        v = mk(1)
        os.makedirs(root + "/evidence", exist_ok=True)
        json.dump({"text": "warfarin label names major bleeding as a risk"},
                  open(root + "/evidence/EVaa11.json", "w"))
        json.dump({"field": "names_it", "op": "==", "value": True,
                   "then": "DO_NOT_TRUST", "else": "TRUST",
                   "inputs_from": "inputs.json", "sourced": None},
                  open(v + "/rule.json", "w"))
        json.dump({"CASE_001": {"names_it": True, "receipt": "EVaa11",
                                "quote": "names major bleeding as a risk"}},
                  open(v + "/inputs.json", "w"))
        assert inputs_traceable(root, 1).verdict == OK, inputs_traceable(root, 1)
        ok += 1
        json.dump({"CASE_001": {"names_it": True, "label_receipt": "EVaa11"}},
                  open(v + "/inputs.json", "w"))
        r = inputs_traceable(root, 1)
        assert r.verdict == REJECT and "untraceable" in r.why, r
        ok += 1
        json.dump({"CASE_001": {"names_it": True, "receipt": "EVaa11",
                                "quote": "names major bleeding as risks"}},
                  open(v + "/inputs.json", "w"))
        assert inputs_traceable(root, 1).verdict == REJECT; ok += 1
        os.remove(v + "/rule.json")
        assert inputs_traceable(root, 1).verdict == CANNOT_TELL; ok += 1
        os.remove(root + "/cyclecheck.py")
    else:
        print("  !! 4 inputs_traceable cases SKIPPED: no cyclecheck.py at %s."
              "\n     Set CYCLECHECK_PY to run them." % _gate_src)

    os.remove(root + "/agentloop/assess/v1_manifest.json")
    r = panel_complete(root, 1)
    assert r.verdict == CANNOT_TELL and not r.passed; ok += 1

    panel(1, shape="nested", returned=("correctness", "completeness", "groundedness"),
          required=("correctness-grounded", "completeness-challenge", "groundedness"))
    r = panel_complete(root, 1)
    assert r.verdict == OK, r
    ok += 1
    panel(1, scored="f" * 64)
    assert panel_complete(root, 1).verdict == OK; ok += 1
    panel(1, shape="nested", returned=("judge_correctness",), required=("correctness",))
    assert panel_complete(root, 1).verdict == OK; ok += 1

    def assess(cycle, *, union=1, dropped=0, wrote=(1, 0), panel_key=True, lists=True):
        panel(cycle, returned=("a", "b"), required=("a", "b"))
        for j, k in zip(("a", "b"), wrote):
            json.dump({"findings": [{"id": "f%d" % i} for i in range(k)]},
                      open("%s/agentloop/assess/judge_%s_v%d.json" % (root, j, cycle), "w"))
        body = {"findings_union": [{"id": "u%d" % i} for i in range(union)],
                "findings_dropped": [{"id": "d%d" % i, "why": "quote did not resolve"}
                                     for i in range(dropped)]}
        if not lists:
            body["findings_union"] = union
        json.dump({"panel": body} if panel_key else dict(body),
                  open("%s/agentloop/assess/v%d.json" % (root, cycle), "w"))

    assess(1, union=1, dropped=0, wrote=(1, 0))
    assert findings_accounted(root, 1).verdict == OK; ok += 1
    assess(1, union=2, dropped=1, wrote=(2, 1))
    assert findings_accounted(root, 1).verdict == OK; ok += 1
    assess(1, union=0, dropped=0, wrote=(0, 0))
    assert findings_accounted(root, 1).verdict == OK; ok += 1
    assess(1, union=1, dropped=0, wrote=(2, 1))
    r = findings_accounted(root, 1)
    assert r.verdict == REJECT and "3 findings and 1 are accounted" in r.why, r; ok += 1
    assess(1, union=1, dropped=2, wrote=(2, 1))
    assert findings_accounted(root, 1).verdict == OK; ok += 1
    assess(1, union=3, dropped=0, wrote=(1, 0))
    r = findings_accounted(root, 1)
    assert r.verdict == REJECT and "1 findings and 3 are accounted" in r.why, r; ok += 1
    assess(1, panel_key=False)
    assert findings_accounted(root, 1).verdict == CANNOT_TELL; ok += 1
    assess(1, lists=False)
    assert findings_accounted(root, 1).verdict == CANNOT_TELL; ok += 1
    os.remove("%s/agentloop/assess/judge_b_v1.json" % root)
    assert findings_accounted(root, 1).verdict == CANNOT_TELL; ok += 1
    assess(1)

    assert sealed_hash_matches(root, 1).verdict == OK; ok += 1
    mk(2, sha="deadbeef")
    assert sealed_hash_matches(root, 2).verdict == REJECT; ok += 1
    mk(2, sha={"answers.csv": sha256_of(root + "/agentloop/versions/v1/answers.csv")})
    assert sealed_hash_matches(root, 2).verdict == REJECT; ok += 1

    assert seal_is_new(root, 1).verdict == REJECT; ok += 1
    assert seal_is_new(root, 99).verdict == OK; ok += 1

    shutil.rmtree(root + "/agentloop/versions")
    mk(1, decisions={"CASE_001": "TRUST", "CASE_002": "TRUST"})
    mk(2, decisions={"CASE_001": "DO_NOT_TRUST", "CASE_002": "TRUST"})
    os.makedirs(root + "/agentloop/assess", exist_ok=True)
    named = {"panel": {"findings_union": [{"claim": "CASE_001 is wrong"}]}}
    json.dump(named, open(root + "/agentloop/assess/v1.json", "w"))
    r = changes_were_named(root, 2)
    assert r.verdict == OK and r.why == "1 changed: 1 named by a finding, 0 named by no finding", r; ok += 1
    NOBODY = "1 changed: 0 named by a finding, 1 named by no finding (CASE_001)"
    json.dump({"panel": {"findings_union": [{"claim": "CASE_002 is right"}]}},
              open(root + "/agentloop/assess/v1.json", "w"))
    r = changes_were_named(root, 2)
    assert r.verdict == OK and r.why == NOBODY, r; ok += 1
    json.dump({"panel": {"findings_union": [{"claim": "CASE_777 is wrong", "items": ["the second paragraph"]}]}},
              open(root + "/agentloop/assess/v1.json", "w"))
    r = changes_were_named(root, 2)
    assert r.verdict == CANNOT_TELL and not r.passed and "2 item names" in r.why, r; ok += 1
    json.dump({"panel": {"findings_union": [{"claim": "CASE_002 is right"}], "candidates": [{"items": ["CASE_001"]}]}},
              open(root + "/agentloop/assess/v1.json", "w"))
    assert changes_were_named(root, 2).why == NOBODY; ok += 1
    json.dump({"panel": {"findings_union": [{"claim": "CASE_0010 is wrong, CASE_002 is right"}]}},
              open(root + "/agentloop/assess/v1.json", "w"))
    assert changes_were_named(root, 2).why == NOBODY; ok += 1
    shutil.rmtree(root + "/agentloop/versions")
    mk(1, decisions={"CASE_001": "TRUST"})
    mk(2, decisions={"CASE_001": "TRUST"})
    assert changes_were_named(root, 2).verdict == OK; ok += 1
    shutil.rmtree(root + "/agentloop/versions")
    mk(1, decisions={"1": "a"}); mk(2, decisions={"1": "b"})
    r = changes_were_named(root, 2)
    assert r.verdict == CANNOT_TELL and not r.passed, r; ok += 1

    def pair(before, after, dropped=None):
        shutil.rmtree(root + "/agentloop/versions", ignore_errors=True)
        mk(1, body=before)
        mk(2, body=after, dropped=dropped)

    pair(b"a EV111 b 987\n", b"a EV111 b 987 extra\n", dropped=[])
    assert losses_accounted(root, 2).verdict == OK; ok += 1
    pair(b"a EV111\n", b"a EV111\n", dropped=None)
    assert losses_accounted(root, 2).verdict == REJECT; ok += 1
    pair(b"keep EV111 lose EV222\n", b"keep EV111\n", dropped=[])
    r = losses_accounted(root, 2)
    assert r.verdict == REJECT and "EV222" in r.why, r; ok += 1
    pair(b"keep EV111 lose EV222\n", b"keep EV111\n", dropped=[{"token": "EV222"}])
    assert losses_accounted(root, 2).verdict == REJECT; ok += 1
    for key in ("why", "explanation", "reason", "restored"):
        pair(b"keep EV111 lose EV222\n", b"keep EV111\n",
             dropped=[{"token": "EV222", key: "replaced by EV333, re-derived"}])
        assert losses_accounted(root, 2).verdict == OK, key
        ok += 1
    pair(b"keep EV111 thrice EV222 EV222 EV222\n", b"keep EV111 twice EV222 EV222\n",
         dropped=[{"token": "EV222", "explanation": "one of three occurrences"}])
    assert losses_accounted(root, 2).verdict == OK; ok += 1
    pair(b"keep EV111 EV222 EV222\n", b"keep EV111 EV222\n", dropped=[])
    assert losses_accounted(root, 2).verdict == OK; ok += 1
    pair(b"the quick brown EV111\n", b"the EV111\n", dropped=[])
    assert losses_accounted(root, 2).verdict == OK; ok += 1
    pair(b"keep,EV111\ndrop,EV222\n", b"keep,EV111\n", dropped=[{"token": "drop:EV222", "why": "no evidence in the inputs"}])
    r = losses_accounted(root, 2)
    assert r.verdict == OK, r; ok += 1
    pair(b"keep,EV111\ndrop,EV222\n", b"keep,EV111\n", dropped=[{"token": "drop:EV222"}])
    assert losses_accounted(root, 2).verdict == REJECT; ok += 1
    pair(b"keep,EV111\ndrop,EV222\n", b"keep,EV111\n", dropped=[{"token": "XEV2229", "why": "another item"}])
    r = losses_accounted(root, 2)
    assert r.verdict == REJECT and "EV222" in r.why, r; ok += 1

    for name, body in (("report.docx", b"PK\x03\x04binary-ish\x00\xff"),
                       ("deck.pptx", b"PK\x03\x04\x00\x01"),
                       ("essay.md", "# Essay\n\u00e9\u00e8 accents\n".encode()),
                       ("notes.txt", b"plain\n")):
        shutil.rmtree(root + "/agentloop/versions", ignore_errors=True)
        mk(1, deliverable=name, body=body,
           decisions={"SLIDE_01": "keep"})
        mk(2, deliverable=name, body=body + b"x", dropped=[],
           decisions={"SLIDE_01": "cut"})
        assert sealed_hash_matches(root, 2).verdict == OK, name
        assert losses_accounted(root, 2).verdict == (CANNOT_TELL if b"\xff" in body else OK), name
        json.dump({"panel": {"findings_union": [{"claim": "SLIDE_01 is unsupported"}]}},
                  open(root + "/agentloop/assess/v1.json", "w"))
        assert changes_were_named(root, 2).why == "1 changed: 1 named by a finding, 0 named by no finding", name
        ok += 1
    import zipfile
    shutil.rmtree(root + "/agentloop/versions", ignore_errors=True)
    for n, sentence in ((1, "Costs fell last year on"), (2, "Costs rose sharply last year on")):
        mk(n, deliverable="deck.pptx", body=b"", decisions={"SLIDE_03": "keep"}, **({"dropped": []} if n > 1 else {}))
        with zipfile.ZipFile("%s/agentloop/versions/v%d/deck.pptx" % (root, n), "w", zipfile.ZIP_DEFLATED) as z:
            for i in range(1, 9):
                z.writestr("ppt/slides/slide%d.xml" % i,
                           "<a:t>%s slide %d of the talk, said again and again</a:t>" % (sentence if i == 3 else "The same", i) * 20)
    assert losses_accounted(root, 2).verdict == CANNOT_TELL, losses_accounted(root, 2); ok += 1

    os.makedirs(root + "/agentloop/resolve", exist_ok=True)
    for d, want in (("continue", OK), ("stop", OK), ("sure, go on", REJECT), (None, REJECT)):
        json.dump({"decision": d}, open(root + "/agentloop/resolve/v1.json", "w"))
        assert resolver_decided(root, 1).verdict == want, (d, want); ok += 1
    json.dump({"decision": "rewind"}, open(root + "/agentloop/resolve/v1.json", "w"))
    assert resolver_decided(root, 1).verdict == REJECT; ok += 1
    json.dump({"decision": "rewind", "rewind_to": "v1"},
              open(root + "/agentloop/resolve/v1.json", "w"))
    assert resolver_decided(root, 1).verdict == OK; ok += 1

    os.makedirs(root + "/agentloop/gate", exist_ok=True)
    def gate(cycle, verdict, decision, rewind_to=None):
        json.dump({"verdict": verdict},
                  open("%s/agentloop/gate/v%d.json" % (root, cycle), "w"))
        d = {"decision": decision}
        if rewind_to:
            d["rewind_to"] = rewind_to
        json.dump(d, open("%s/agentloop/resolve/v%d.json" % (root, cycle), "w"))
    for v in ("INVALID", "UNAUDITABLE"):
        gate(2, v, "continue")
        assert gate_obeyed(root, 2).verdict == REJECT, v
        ok += 1
        gate(2, v, "rewind", rewind_to="v1")
        assert gate_obeyed(root, 2).verdict == OK, v
        ok += 1
        gate(2, v, "stop")
        assert gate_obeyed(root, 2).verdict == OK, v
        ok += 1
    gate(2, "SUBSTANTIVE", "continue")
    assert gate_obeyed(root, 2).verdict == OK; ok += 1
    gate(2, "CONSISTENT_ONLY", "continue")
    assert gate_obeyed(root, 2).verdict == OK; ok += 1
    for v in ("NO_DELTA", "NO_OUTPUT_DELTA"):
        gate(2, v, "continue")
        r = gate_obeyed(root, 2)
        assert r.verdict == REJECT and "nothing improved" in r.why, (v, r); ok += 1
        for d in ("raise_bar", "rewind", "stop"):
            gate(2, v, d, rewind_to="v1" if d == "rewind" else None)
            assert gate_obeyed(root, 2).verdict == OK, (v, d); ok += 1
    assert set(GATE_NO_PROGRESS) == {"NO_DELTA", "NO_OUTPUT_DELTA"}, GATE_NO_PROGRESS
    ok += 1
    os.remove(root + "/agentloop/gate/v2.json")
    r = gate_obeyed(root, 2)
    assert r.verdict == CANNOT_TELL and not r.passed; ok += 1
    assert gate_obeyed(root, 1).verdict == OK; ok += 1

    def boom(run, cycle):
        raise TypeError("'list' object has no attribute 'get'")

    passed, results = check((boom,), root, 1)
    assert passed is False and results[0].verdict == CANNOT_TELL
    assert "raised TypeError" in results[0].why, results[0]
    ok += 1

    mk(2, sha="deadbeef")
    stamp_seal(root, 2)
    assert sealed_hash_matches(root, 2).verdict == OK; ok += 1
    v = mk(2, manifest=False)
    json.dump({"deliverable": "answers.csv"}, open(v + "/manifest.json", "w"))
    stamp_seal(root, 2)
    assert sealed_hash_matches(root, 2).verdict == OK; ok += 1
    json.dump({"deliverable": "not-there.csv"}, open(v + "/manifest.json", "w"))
    stamp_seal(root, 2)
    assert sealed_hash_matches(root, 2).verdict == REJECT; ok += 1
    json.dump({"deliverable": "../v1/answers.csv"}, open(v + "/manifest.json", "w"))
    stamp_seal(root, 2)
    assert "sha256" not in json.load(open(v + "/manifest.json")); ok += 1

    if os.path.exists(_gate_src):
        shutil.copy(_gate_src, root + "/cyclecheck.py")
        v = mk(2, decisions={"A": 2.0})
        for f in ("rule.json", "make.py"):
            if os.path.exists(os.path.join(v, f)):
                os.remove(os.path.join(v, f))
        r = seal_replays(root, 2); assert r.verdict == REJECT and "REPLAY_UNAVAILABLE" in r.why, r; ok += 1
        open(v + "/make.py", "w").write("import json; json.dump({'A': 2.0}, open('decisions.json', 'w'))\n")
        json.dump({"program": "agentloop/versions/v2/make.py"}, open(v + "/rule.json", "w"))
        r = seal_replays(root, 2); assert r.verdict == REJECT and "inside the version dir" in r.why, r; ok += 1
        json.dump({"program": "make.py"}, open(v + "/rule.json", "w"))
        r = seal_replays(root, 2); assert r.verdict == REJECT and "unreadable" in r.why, r
        os.makedirs(side_dir(root), exist_ok=True)
        json.dump({"inputs": []}, open(task_inputs_file(root), "w"))
        r = seal_replays(root, 2); assert r.verdict == OK, r; ok += 1
        open(root + "/engine.log", "a").write("line 1\n")
        open(v + "/make.py", "w").write(
            "import json, os\nassert not os.path.exists('engine.log')\n"
            "json.dump({'A': 2.0}, open('decisions.json', 'w'))\n")
        r = seal_replays(root, 2); assert r.verdict == OK and "already" not in r.why, r
        open(root + "/engine.log", "a").write("line 2\n")
        r = seal_replays(root, 2); assert r.verdict == OK and "already replayed" in r.why, r
        ok += 1
        open(v + "/make.py", "w").write(
            "open('answers.csv', 'w').write('case_id,verdict\\nA,2.0\\n')\n")
        open(v + "/answers.csv", "w").write("case_id,verdict\nA,99\n")
        json.dump({"note": "prose, not items"}, open(v + "/decisions.json", "w"))
        json.dump({"deliverable": "answers.csv"}, open(v + "/manifest.json", "w"))
        r = adopt_outputs(root, 2); assert r.verdict == OK and "ADOPTED" in r.why, r
        assert not os.path.exists(v + "/decisions.json")
        assert open(v + "/answers.csv").read() == "case_id,verdict\nA,2.0\n"
        assert seal_replays(root, 2).verdict == OK; ok += 1
        open(v + "/make.py", "w").write("raise SystemExit(4)\n")
        r = adopt_outputs(root, 2); assert r.verdict == REJECT and "exited 4" in r.why, r
        assert open(v + "/answers.csv").read() == "case_id,verdict\nA,2.0\n"
        json.dump({"kind": "written"}, open(v + "/rule.json", "w"))
        r = adopt_outputs(root, 2); assert r.verdict == OK and "NOT_PROGRAM" in r.why, r; ok += 1
        shutil.rmtree(side_dir(root))
    else:
        print("SKIPPED seal_replays: no cyclecheck.py beside the engine")
    os.remove(root + "/cyclecheck.py") if os.path.exists(root + "/cyclecheck.py") else None
    assert seal_replays(root, 2).verdict == CANNOT_TELL; ok += 1
    assert adopt_outputs(root, 2).verdict == OK; ok += 1

    av = "%s/agentloop/versions/v9" % root
    os.makedirs(av, exist_ok=True)
    ap = av + "/alternatives.json"
    assert alternative_was_measured(root, 9).verdict == REJECT; ok += 1
    open(ap, "w").write("{not json")
    assert alternative_was_measured(root, 9).verdict == REJECT; ok += 1
    two = [{"name": "ridge", "result": "29.3% within-20%", "chosen": True},
           {"name": "one constant = training median", "result": "43.0% within-20%"}]
    json.dump({"how_measured": "5-fold CV on train.csv", "candidates": two}, open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == OK; ok += 1
    json.dump({"candidates": two}, open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == REJECT; ok += 1
    json.dump({"how_measured": "cv", "candidates": two[:1]}, open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == REJECT; ok += 1
    json.dump({"how_measured": "cv", "candidates": [dict(c, chosen=True) for c in two]},
              open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == REJECT; ok += 1
    json.dump({"how_measured": "cv", "candidates": [{"name": "ridge", "result": "29.3%"},
                                                    {"name": "constant", "result": "43.0%"}]},
              open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == REJECT; ok += 1
    json.dump({"how_measured": "read both against the brief",
               "candidates": [{"name": "full draft", "result": "covers all 4 asks",
                               "chosen": True},
                              {"name": "outline only", "result": "misses 3 of 4"}]},
              open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == OK; ok += 1
    json.dump(["ridge", "constant"], open(ap, "w"))
    assert alternative_was_measured(root, 9).verdict == CANNOT_TELL; ok += 1

    lr = tempfile.mkdtemp(prefix="lineage-")
    assert parent_of(lr, 1) == 0 and parent_of(lr, 3) == 2; ok += 1
    os.makedirs(side_dir(lr))
    json.dump({"2": 1, "3": 1}, open(os.path.join(side_dir(lr), "lineage.json"), "w"))
    assert parent_of(lr, 3) == 1 and parent_of(lr, 4) == 3; ok += 1
    shutil.rmtree(lr); shutil.rmtree(side_dir(lr))

    fr = tempfile.mkdtemp(prefix="refs-")
    os.makedirs(fr + "/agentloop/assess")
    json.dump({"required_judges": ["judge_correctness", "judge_completeness"]},
              open(fr + "/agentloop/contract.json", "w"))
    json.dump({"findings": [{"claim": "a", "items": ["P1", "P2"], "source": "input/x.csv"},
                            {"claim": "b", "items": ["P3"], "ref": "forged#9"}]},
              open(fr + "/agentloop/assess/judge_correctness_v1.json", "w"))
    json.dump({"findings": [{"claim": "a again", "items": ["P2", "P4"],
                             "source": "versions/v1/out.csv",
                             "proposed_fix": "check P4", "severity": "major"}]},
              open(fr + "/agentloop/assess/judge_completeness_v1.json", "w"))
    stamp_refs(fr, 1, ["judge_correctness", "judge_completeness"])
    json.dump({"findings": [{"claim": "planted", "ref": "correctness#9"}]},
              open(fr + "/agentloop/assess/extra_v1.json", "w"))
    assert sorted(_refs_by_id(fr, 1)) == ["completeness#1", "correctness#1",
                                          "correctness#2"]; ok += 1
    ap = fr + "/agentloop/assess/v1.json"

    def panel(union, dropped):
        json.dump({"panel": {"findings_union": union, "findings_dropped": dropped}},
                  open(ap, "w"))
    panel([{"claim": "a", "from": ["correctness#1", "completeness#1"]}],
          [{"from": ["correctness#2"], "claim": "b", "why": "quote did not resolve"}])
    assert findings_accounted(fr, 1).verdict == OK; ok += 1
    fill_from_refs(fr, 1)
    u = json.load(open(ap))["panel"]["findings_union"][0]
    assert u["items"] == ["P1", "P2", "P4"], u; ok += 1
    assert u["source"] == ["input/x.csv", "versions/v1/out.csv"], u; ok += 1
    assert u["advice"] == [{"ref": "completeness#1", "proposed_fix": "check P4",
                            "severity": "major"}], u; ok += 1
    assert u["judge_said"] == [{"ref": "completeness#1", "claim": "a again"}], u; ok += 1
    panel([{"claim": "correctness#1 (minor)", "quote": "see judge file", "from": ["correctness#1"]}], [])
    jc1 = fr + "/agentloop/assess/judge_correctness_v1.json"
    d = json.load(open(jc1)); d["findings"][0]["quote"] = "P1,TRUST"; json.dump(d, open(jc1, "w"))
    fill_from_refs(fr, 1)
    assert json.load(open(ap))["panel"]["findings_union"][0]["judge_said"] == [
        {"ref": "correctness#1", "claim": "a", "quote": "P1,TRUST"}]; ok += 1
    d["findings"][0].pop("quote"); json.dump(d, open(jc1, "w"))
    panel([{"claim": "a", "from": ["correctness#1", "completeness#1"]}],
          [{"from": ["correctness#2"], "claim": "b", "why": "quote did not resolve"}])
    fill_from_refs(fr, 1)
    assert json.load(open(ap))["panel"]["candidates"] == [], "no judge listed any"; ok += 1
    os.makedirs(fr + "/agentloop/evidence"); open(fr + "/agentloop/evidence/e.txt", "w").write("x")
    os.makedirs(fr + "/data"); open(fr + "/data/x.csv", "w").write("x")
    open(fr + "/data/out.csv", "w").write("x")
    os.makedirs(os.path.dirname(task_inputs_file(fr)), exist_ok=True)
    json.dump({"inputs": ["data"]}, open(task_inputs_file(fr), "w"))
    good = {"items": ["P9"], "quote": "q", "check": "c"}
    jc = fr + "/agentloop/assess/judge_correctness_v1.json"
    d = json.load(open(jc))
    d["candidates"] = [dict(good, source="input/x.csv"),
                       dict(good, source="evidence/e.txt"),
                       dict(good, source="input/nope.csv"),
                       dict(good, source="input/../agentloop/versions/v1/out.csv"),
                       dict(good, source="artifact"), dict(good, source="evidence/none.txt"),
                       dict(good, items=[]), dict(good, items=[""]), dict(good, quote=""),
                       {"items": ["P7"], "source": "input/x.csv"}, "P6"]
    json.dump(d, open(jc, "w"))
    fill_from_refs(fr, 1)
    got = json.load(open(ap))["panel"]["candidates"]
    assert [(c["source"], c["ref"]) for c in got] == [("input/x.csv", "correctness#c1"),
                                                      ("evidence/e.txt", "correctness#c2")], got; ok += 1
    fill_from_refs(fr, 1)
    assert json.load(open(ap))["panel"]["candidates"] == got; ok += 1
    for union, dropped in (
            ([{"claim": "a", "from": ["correctness#1", "completeness#1"]}], []),
            ([{"claim": "a", "from": ["correctness#1", "completeness#1"]}],
             [{"from": ["correctness#2", "judge#7"], "why": "x"}]),
            ([{"claim": "a", "from": ["correctness#1", "completeness#1"]},
              {"claim": "b", "from": ["correctness#2", "correctness#1"]}], []),
            ([{"claim": "a", "from": ["correctness#1", "completeness#1"]},
              {"claim": "b", "from": ["correctness#2"]}, {"claim": "mine"}], []),
    ):
        panel(union, dropped)
        assert findings_accounted(fr, 1).verdict == REJECT, (union, dropped); ok += 1
        assert repair_refs(fr, 1) and findings_accounted(fr, 1).verdict == OK; ok += 1
        got = json.load(open(ap))["panel"]
        refs_now = [r for e in got["findings_union"] + got["findings_dropped"] for r in e["from"]]
        assert sorted(refs_now) == ["completeness#1", "correctness#1", "correctness#2"], got
    json.dump({"findings": ["just a string"]},
              open(fr + "/agentloop/assess/correctness_v1.json", "w"))
    json.dump({"findings": [{"claim": "v"}]},
              open(fr + "/agentloop/assess/validity_v1.json", "w"))
    stamp_refs(fr, 1, ["judge_correctness", "correctness", "judge_completeness", "validity"])
    ids = sorted(_refs_by_id(fr, 1))
    assert ids == ["completeness#1", "correctness#1", "correctness#2",
                   "correctness~1#1", "validity#1"], ids; ok += 1
    shutil.rmtree(fr); shutil.rmtree(side_dir(fr))

    shutil.rmtree(root)
    print("validate selfcheck %d/%d passed" % (ok, ok))
    return 0


if __name__ == "__main__":
    raise SystemExit(selfcheck())
