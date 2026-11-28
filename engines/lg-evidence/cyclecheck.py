#!/usr/bin/env python3
import csv, hashlib, json, os, sys

def rows(p):
    with open(p, newline="") as f:
        r = list(csv.reader(f))
    head, body = r[0], r[1:]
    return head, {x[0]: x for x in body if x}

def answers(p):
    _, b = rows(p)
    return {k: v[1] for k, v in b.items()}

def decisions(vdir):
    dj = os.path.join(vdir, "decisions.json")
    if os.path.exists(dj):
        return {str(k): v for k, v in json.load(open(dj)).items()}
    a = os.path.join(vdir, "answers.csv")
    return answers(a) if os.path.exists(a) else {}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))

def h(o):
    return hashlib.sha256(canon(o).encode()).hexdigest()[:16]

def rule_of(vdir):
    p = os.path.join(vdir, "rule.json")
    return json.load(open(p)) if os.path.exists(p) else None

def state(vdir):
    r = rule_of(vdir) or {}
    inp = os.path.join(vdir, r["inputs_from"]) if r.get("inputs_from") else None
    newev = os.path.join(vdir, "newevidence.txt")
    return {
        "rule": h({k: r.get(k) for k in ("field", "op", "value", "then", "else")}),
        "provenance": h(r.get("sourced")),
        "evidence": h(open(inp).read() if inp and os.path.exists(inp) else None),
        "new_evidence_declared": h(open(newev).read().strip() if os.path.exists(newev) else None),
    }

REPLAY_TIMEOUT = 600
REPLAY_CACHE = os.environ.get("AGENTLOOP_REPLAY_CACHE") or None
TASK_INPUTS = os.environ.get("AGENTLOOP_TASK_INPUTS") or None


def _root_inputs(run):
    if not TASK_INPUTS:
        return [f for f in sorted(os.listdir(run)) if os.path.isfile(os.path.join(run, f))]
    try:
        names = json.load(open(TASK_INPUTS)).get("inputs")
    except Exception:
        return None
    ok = lambda n: (isinstance(n, str) and n == os.path.basename(n)
                    and n not in ("", ".", "..") and not n.startswith("."))
    if not isinstance(names, list) or not all(ok(n) for n in names):
        return None
    return names + ["task.md"]

def _tree_hash(*dirs):
    g = hashlib.sha256()
    for d in dirs:
        for root, subs, files in os.walk(d):
            subs.sort()
            for sd in subs:
                if os.path.islink(os.path.join(root, sd)):
                    g.update(os.path.relpath(os.path.join(root, sd), d).encode()
                             + b"\0->" + os.readlink(os.path.join(root, sd)).encode())
            for f in sorted(files):
                p = os.path.join(root, f)
                g.update(os.path.relpath(p, d).encode() + b"\0")
                if os.path.islink(p):
                    g.update(os.readlink(p).encode())
                elif os.path.isfile(p):
                    g.update(open(p, "rb").read())
                g.update(b"\1")
        g.update(b"\2")
    return g.hexdigest()

def _same(a, b):
    if str(a) == str(b):
        return True
    try:
        return abs(float(a) - float(b)) <= 1e-6
    except (TypeError, ValueError):
        return False

def _deliverable(vdir):
    try:
        name = json.load(open(os.path.join(vdir, "manifest.json"))).get("deliverable")
    except Exception:
        return None
    ok = isinstance(name, str) and name == os.path.basename(name) and name not in ("", ".", "..")
    return name if ok else None

def _deliverable_moved(parent, child):
    def digest(vdir):
        name = _deliverable(vdir)
        p = name and os.path.join(vdir, name)
        if not p or not os.path.isfile(p):
            return None
        return hashlib.sha256(open(p, "rb").read()).hexdigest()
    a, b = digest(parent), digest(child)
    return "unknown" if a is None or b is None else ("yes" if a != b else "no")

def _prepare(vdir, r):
    import shutil, tempfile
    prog = r.get("program")
    extra = sorted(set(r) - {"program", "sourced", "inputs_from"})
    if extra:
        return None, None, None, ("REPLAY_UNAVAILABLE",
                                  "the program form allows only program/sourced/inputs_from, got %s" % extra)
    vreal = os.path.realpath(vdir)
    p = os.path.realpath(os.path.join(vdir, prog)) if isinstance(prog, str) else ""
    if (not isinstance(prog, str) or os.path.isabs(prog)
            or not p.startswith(vreal + os.sep) or not os.path.isfile(p)):
        return None, None, None, ("REPLAY_UNAVAILABLE",
                                  "program must be a file inside the version dir: %r" % (prog,))
    run = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(vdir))))
    names = _root_inputs(run)
    if names is None:
        return None, None, None, ("REPLAY_UNAVAILABLE",
                                  "the recorded task input list %s is unreadable" % TASK_INPUTS)
    tmp = tempfile.mkdtemp(prefix="cyclecheck-")
    work = os.path.join(tmp, "v")
    shutil.copytree(vdir, work, symlinks=True)
    for f in names:
        src, dst = os.path.join(run, f), os.path.join(work, f)
        if os.path.lexists(dst) or os.path.islink(src):
            continue
        if os.path.isdir(src):
            shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns(".*"))
        elif os.path.isfile(src):
            shutil.copy(src, dst)
    for f in filter(None, (_deliverable(vdir), "decisions.json")):
        if os.path.lexists(os.path.join(work, f)):
            os.remove(os.path.join(work, f))
    return tmp, work, os.path.relpath(p, vreal), None


RUN_ENV = ".venv"


def _run_python(vdir):
    run = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(vdir))))
    p = os.path.join(run, RUN_ENV, "bin", "python")
    return p if os.path.isfile(p) else "python3"


def _run_program(work, prog, py="python3"):
    import subprocess
    try:
        pr = subprocess.run([py, "-I", prog], cwd=work,
                            capture_output=True, timeout=REPLAY_TIMEOUT)
    except subprocess.TimeoutExpired:
        return "REPLAY_MISMATCH", "program did not finish in %ds" % REPLAY_TIMEOUT
    except OSError as e:
        return "REPLAY_MISMATCH", "program could not start: %s" % e
    if pr.returncode != 0:
        return "REPLAY_MISMATCH", "program exited %d: %s" % (
            pr.returncode, (pr.stderr or b"").decode("utf-8", "replace").strip()[-200:])
    return None


def _file_sha(p):
    if not os.path.isfile(p):
        return None
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _put(src, dst):
    import shutil
    stage = dst + ".adopting"
    shutil.copy2(src, stage)
    os.replace(stage, dst)


def adopt_program_outputs(vdir):
    import shutil
    r = rule_of(vdir)
    if not isinstance(r, dict) or "program" not in r:
        return "NOT_PROGRAM", "no program declared; nothing to adopt"
    name = _deliverable(vdir)
    if not name:
        return "REPLAY_UNAVAILABLE", "the version's manifest names no deliverable"
    tmp, work, prog, err = _prepare(vdir, r)
    if err:
        return err
    try:
        ran = _run_program(work, prog, _run_python(vdir))
        if ran:
            return ran
        made = os.path.join(work, name)
        if not os.path.isfile(made):
            return "REPLAY_MISMATCH", "the program did not write the deliverable %r" % name
        targets = (name, "decisions.json")
        backup = os.path.join(tmp, "backup")
        os.makedirs(backup)
        for t in targets:
            if os.path.lexists(os.path.join(vdir, t)):
                shutil.copy2(os.path.join(vdir, t), os.path.join(backup, t))
        dj_made, dj = os.path.join(work, "decisions.json"), os.path.join(vdir, "decisions.json")
        def said(was, now):
            return ("same bytes" if was == now else
                    "replaced (differed)" if was else "written (was missing)")
        try:
            was = _file_sha(os.path.join(vdir, name))
            _put(made, os.path.join(vdir, name))
            parts = ["%s: %s" % (name, said(was, _file_sha(os.path.join(vdir, name))))]
            if os.path.isfile(dj_made):
                was = _file_sha(dj)
                _put(dj_made, dj)
                parts.append("decisions.json: %s" % said(was, _file_sha(dj)))
            elif os.path.lexists(dj):
                os.remove(dj)
                parts.append("decisions.json: removed (the program does not write one)")
            note = "; ".join(parts)
        except OSError as e:
            for t in targets:
                b, d = os.path.join(backup, t), os.path.join(vdir, t)
                try:
                    if os.path.exists(b):
                        shutil.copy2(b, d)
                    elif os.path.lexists(d):
                        os.remove(d)
                except OSError:
                    pass
            return "REPLAY_MISMATCH", "could not adopt the program's outputs, version left as it was: %s" % e
        return "ADOPTED", "outputs re-made by %s: %s" % (prog, note)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def replay_program(vdir, r):
    import shutil
    tmp, work, prog, err = _prepare(vdir, r)
    if err:
        return err
    try:
        memo = (os.path.join(REPLAY_CACHE, _tree_hash(work, vdir) + ".json")
                if REPLAY_CACHE else None)
        if memo and os.path.exists(memo):
            try:
                m = json.load(open(memo))
                if m.get("verdict") == "REPLAY_OK":
                    return "REPLAY_OK", m.get("detail", "") + " (same bytes already replayed)"
            except Exception:
                pass
        ran = _run_program(work, prog, _run_python(vdir))
        if ran:
            return ran
        try:
            got = decisions(work)
        except Exception as e:
            return "REPLAY_MISMATCH", "program output unreadable: %s" % type(e).__name__
        want = decisions(vdir)
        if set(got) != set(want):
            return "REPLAY_MISMATCH", "program regenerated %d items, version has %d (missing %d, extra %d)" % (
                len(got), len(want), len(set(want) - set(got)), len(set(got) - set(want)))
        bad = [k for k in want if not _same(got[k], want[k])]
        if bad:
            return "REPLAY_MISMATCH", "%d of %d outputs differ on re-run (e.g. %s: %s vs %s)" % (
                len(bad), len(want), bad[0], got[bad[0]], want[bad[0]])
        detail = "%d outputs regenerated by re-running %s" % (len(want), prog)
        if memo:
            try:
                os.makedirs(REPLAY_CACHE, exist_ok=True)
                json.dump({"verdict": "REPLAY_OK", "detail": detail}, open(memo, "w"))
            except OSError:
                pass
        return "REPLAY_OK", detail
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def replay_written(vdir):
    c = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(vdir))), "contract.json")
    try:
        tc = json.load(open(c)).get("task_class")
    except Exception:
        tc = None
    if tc != "CRAFT":
        return "REPLAY_UNAVAILABLE", "the written form needs task_class CRAFT in contract.json, got %r" % (tc,)
    return "REPLAY_WRITTEN", "written deliverable: nothing to re-run, judges only"

def replay(vdir):
    r = rule_of(vdir)
    if not r:
        return "REPLAY_UNAVAILABLE", "no rule.json: the rule was never declared"
    if "program" in r:
        return replay_program(vdir, r)
    if r == {"kind": "written"}:
        return replay_written(vdir)
    need = ("inputs_from", "field", "op", "value", "then", "else")
    if not all(k in r for k in need):
        return "REPLAY_UNAVAILABLE", "rule.json lacks " + ",".join(k for k in need if k not in r)
    src = os.path.join(vdir, r["inputs_from"]) if not os.path.isabs(r["inputs_from"]) else r["inputs_from"]
    if not os.path.exists(src):
        return "REPLAY_UNAVAILABLE", "declared inputs missing: %s" % r["inputs_from"]
    try:
        data = json.load(open(src))
    except Exception as e:
        return "REPLAY_UNAVAILABLE", "declared inputs %r are not JSON: %s" % (r["inputs_from"], type(e).__name__)
    if isinstance(data, dict):
        data = [dict(v, case_id=k) if isinstance(v, dict) else {"case_id": k, r["field"]: v}
                for k, v in data.items()]
    ops = {">=": lambda a, b: a >= b, ">": lambda a, b: a > b,
           "<=": lambda a, b: a <= b, "<": lambda a, b: a < b,
           "==": lambda a, b: a == b, "!=": lambda a, b: a != b}
    if r["op"] not in ops:
        return "REPLAY_UNAVAILABLE", "unsupported op %r" % r["op"]
    got = decisions(vdir)
    bad = []
    for row in data:
        cid = row.get("case_id")
        if cid not in got:
            continue
        try:
            want = r["then"] if ops[r["op"]](float(row[r["field"]]), float(r["value"])) else r["else"]
        except (KeyError, TypeError, ValueError):
            return "REPLAY_UNAVAILABLE", "field %r missing or non-numeric for %s" % (r["field"], cid)
        if got[cid] != want:
            bad.append((cid, got[cid], want))
    if not bad:
        return "REPLAY_OK", "%d outputs reproduce from the declared rule" % len(data)
    ex = "; ".join("%s wrote %s rule says %s" % b for b in bad[:3])
    return "REPLAY_MISMATCH", "%d of %d do not follow the declared rule (%s)" % (len(bad), len(data), ex)

def ev_store(vdir):
    d = os.path.abspath(vdir)
    fallback = None
    for _ in range(5):
        d = os.path.dirname(d)
        cand = os.path.join(d, "evidence")
        if os.path.isdir(cand):
            if any(f.startswith("EV") and f.endswith(".json")
                   for f in os.listdir(cand)):
                return cand
            if fallback is None:
                fallback = cand
    return fallback or os.environ.get("EV_DIR", "./evidence")

def evidence_backed(vdir):
    r = rule_of(vdir)
    src = os.path.join(vdir, r["inputs_from"]) if (r or {}).get("inputs_from") else None
    if not src or not os.path.exists(src):
        return None, "no inputs file to trace"
    try:
        data = json.load(open(src))
    except Exception as e:
        return None, "inputs are not JSON: %s" % type(e).__name__
    if not isinstance(data, dict):
        return None, "inputs must be keyed by item id to be traceable"
    ev, bad, n = ev_store(vdir), [], 0
    for cid, rec in data.items():
        if not isinstance(rec, dict):
            bad.append((cid, "no receipt/quote for this item")); continue
        rc, quote = str(rec.get("receipt", "")), str(rec.get("quote", "")).strip()
        if not rc or not quote:
            bad.append((cid, "missing receipt or quote")); continue
        rp = os.path.join(ev, rc + ".json")
        if not os.path.exists(rp):
            bad.append((cid, "receipt %s not in the store" % rc)); continue
        if quote not in open(rp, "rb").read().decode("utf-8", "replace"):
            bad.append((cid, "quote is not in that receipt")); continue
        n += 1
    if bad:
        return None, "%d of %d items untraceable (e.g. %s: %s)" % (
            len(bad), len(data), bad[0][0], bad[0][1])
    return n, None

def compare(parent, child):
    rv, rd = replay(child)
    if rv == "REPLAY_MISMATCH":
        return "INVALID", rd
    if rv == "REPLAY_UNAVAILABLE":
        return "UNAUDITABLE", rd
    n, why = evidence_backed(child)
    traced = n is not None
    ps, cs = state(parent), state(child)
    pd_, cd_ = decisions(parent), decisions(child)
    nverd = sum(1 for k in set(pd_) | set(cd_)
                if k not in pd_ or k not in cd_
                or not (pd_[k] == cd_[k] or _same(pd_[k], cd_[k])))
    moved = (["outputs"] if nverd else []) + [
        k for k in ("rule", "provenance", "evidence") if ps[k] != cs[k]]
    declared_only = (not moved) and ps["new_evidence_declared"] != cs["new_evidence_declared"]
    note = "verdicts changed=%d; deliverable bytes changed=%s; state moved=%s; %s: %s" % (
        nverd, _deliverable_moved(parent, child),
        ",".join(moved) or ("declaration only" if declared_only else "nothing"), rv, rd)
    if not moved:
        return "NO_DELTA", note
    if "outputs" not in moved:
        return "NO_OUTPUT_DELTA", note
    if rv == "REPLAY_WRITTEN":
        return "JUDGE_ONLY", note
    if not traced:
        return "CONSISTENT_ONLY", note + "; inputs not traced to source: " + why
    return "SUBSTANTIVE", note + "; %d items traced to receipts" % n

def selfcheck():
    import shutil, tempfile
    d = tempfile.mkdtemp()
    ok = 0

    def mk(name, verdicts, rule, counts):
        p = os.path.join(d, name); os.makedirs(p, exist_ok=True)
        with open(os.path.join(p, "answers.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["case_id", "verdict"])
            for k, v in verdicts.items(): w.writerow([k, v])
        if rule is not None:
            rule = dict(rule, inputs_from="counts.json")
            json.dump(rule, open(os.path.join(p, "rule.json"), "w"))
        if counts is not None:
            json.dump(counts, open(os.path.join(p, "counts.json"), "w"))
        return p

    R30 = {"field": "n", "op": ">=", "value": 30, "then": "YES", "else": "NO", "sourced": None}
    C = {"a": 50, "b": 10}
    V30 = {"a": "YES", "b": "NO"}

    v1 = mk("v1", V30, R30, C)
    v2 = mk("v2", V30, R30, C)
    r, n = compare(v1, v2); assert r == "NO_DELTA", (r, n); ok += 1
    R5 = dict(R30, value=5, sourced="standards.md")
    v3 = mk("v3", {"a": "YES", "b": "YES"}, R5, C)
    r, n = compare(v1, v3); assert r == "CONSISTENT_ONLY" and "verdicts changed=1" in n, (r, n); ok += 1
    R29 = dict(R30, value=29, sourced="standards.md")
    v4 = mk("v4", V30, R29, C)
    r, n = compare(v1, v4); assert r == "NO_OUTPUT_DELTA" and "verdicts changed=0" in n, (r, n); ok += 1
    v5 = mk("v5", {"a": "NO", "b": "NO"}, R30, C)
    r, n = compare(v1, v5); assert r == "INVALID", (r, n); ok += 1
    v6 = mk("v6", V30, dict(R30, sourced="standards.md"), C)
    r, n = compare(v1, v6); assert r == "NO_OUTPUT_DELTA", (r, n); ok += 1
    v7 = mk("v7", V30, None, None)
    rv, _ = replay(v7); assert rv == "REPLAY_UNAVAILABLE", rv; ok += 1
    r, n = compare(v1, v7); assert r == "UNAUDITABLE", (r, n); ok += 1
    v8 = mk("v8", V30, R30, None)
    rv, _ = replay(v8); assert rv == "REPLAY_UNAVAILABLE", rv; ok += 1

    v9 = mk("v9", V30, R30, {"a": 50, "b": 10, "c": 99})
    r, n = compare(v1, v9)
    assert r == "NO_OUTPUT_DELTA" and "evidence" in n and "verdicts changed=0" in n, (r, n); ok += 1
    v10 = mk("v10", V30, R30, C)
    r, n = compare(v1, v10); assert r == "NO_DELTA", (r, n); ok += 1

    v14 = mk("v14", V30, R30, C)
    open(os.path.join(v14, "script.py"), "w").write("print('hi')\n")
    json.dump(dict(R30, inputs_from="script.py"), open(os.path.join(v14, "rule.json"), "w"))
    rv, why = replay(v14)
    assert rv == "REPLAY_UNAVAILABLE" and "not JSON" in why, (rv, why); ok += 1
    r, n = compare(v1, v14); assert r == "UNAUDITABLE", (r, n); ok += 1

    v13 = mk("v13", {"a": "NO", "b": "NO"}, None, None)
    json.dump({"field": "n", "op": "regex-ish", "value": 30, "then": "YES",
               "else": "NO", "sourced": "x", "inputs_from": "counts.json"},
              open(os.path.join(v13, "rule.json"), "w"))
    json.dump(C, open(os.path.join(v13, "counts.json"), "w"))
    r, n = compare(v1, v13)
    assert r == "UNAUDITABLE", (r, n); ok += 1

    v11 = mk("v11", V30, R30, C)
    open(os.path.join(v11, "newevidence.txt"), "w").write("a second source of evidence")
    r, n = compare(v1, v11)
    assert r == "NO_DELTA" and "declaration only" in n, (r, n); ok += 1
    v12 = mk("v12", V30, R30, {"a": 50, "b": 10, "c": 7})
    open(os.path.join(v12, "newevidence.txt"), "w").write("a second source of evidence")
    r, n = compare(v1, v12)
    assert r == "NO_OUTPUT_DELTA" and "evidence" in n and "declaration only" not in n, (r, n); ok += 1

    v17 = mk("v17", {"a": "YES", "b": "YES"}, None, None)
    json.dump(dict(R5, inputs_from="traced.json"),
              open(os.path.join(v17, "rule.json"), "w"))
    evd = os.path.join(d, "evidence"); os.makedirs(evd, exist_ok=True)
    open(os.path.join(evd, "EVaaa.json"), "w").write('{"text":"names the outcome"}')
    json.dump({"a": {"n": 50, "receipt": "EVaaa", "quote": "names the outcome"},
               "b": {"n": 10, "receipt": "EVaaa", "quote": "names the outcome"}},
              open(os.path.join(v17, "traced.json"), "w"))
    r, n = compare(v1, v17); assert r == "SUBSTANTIVE", (r, n); ok += 1
    json.dump({"a": {"n": 50, "receipt": "EVaaa", "quote": "invented text"},
               "b": {"n": 10, "receipt": "EVaaa", "quote": "names the outcome"}},
              open(os.path.join(v17, "traced.json"), "w"))
    r, n = compare(v1, v17); assert r == "CONSISTENT_ONLY", (r, n); ok += 1

    shutil.rmtree(d)
    def mkd(name, dmap, rule, counts):
        q = os.path.join(d, name); os.makedirs(q, exist_ok=True)
        json.dump(dmap, open(os.path.join(q, "decisions.json"), "w"))
        if rule is not None:
            json.dump(dict(rule, inputs_from="counts.json"),
                      open(os.path.join(q, "rule.json"), "w"))
        if counts is not None:
            json.dump(counts, open(os.path.join(q, "counts.json"), "w"))
        return q

    s1 = mkd("s1", {"slide_1": "revenue grew", "slide_2": "churn fell"}, None, None)
    assert decisions(s1) == {"slide_1": "revenue grew", "slide_2": "churn fell"}; ok += 1
    s1b = mkd("s1b", {"x": "A"}, None, None)
    with open(os.path.join(s1b, "answers.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "v"]); w.writerow(["x", "IGNORED"])
    assert decisions(s1b) == {"x": "A"}, decisions(s1b); ok += 1

    E = {"n": 30}
    s2 = mkd("s2", {"slide_1": "revenue grew"}, R30, E)
    s3 = mkd("s3", {"slide_1": "revenue grew"}, R30, dict(E, extra="label text"))
    r, n = compare(s2, s3)
    assert r == "NO_OUTPUT_DELTA" and "verdicts changed=0" in n, (r, n); ok += 1

    s4 = mkd("s4", {"slide_1": "revenue fell"}, R30, E)
    r, n = compare(s2, s4); assert "outputs" in n and "verdicts changed=1" in n, (r, n); ok += 1

    s5 = mkd("s5", {"slide_1": "revenue grew", "slide_9": "new claim"}, R30, E)
    r, n = compare(s2, s5); assert "verdicts changed=1" in n, (r, n); ok += 1
    r, n = compare(s5, s2); assert "verdicts changed=1" in n, (r, n); ok += 1
    n1 = mkd("n1", {"a": "3.0", "b": 5}, R30, E)
    n2 = mkd("n2", {"a": 3.0, "b": 5.0}, R30, E)
    r, n = compare(n1, n2); assert r == "NO_DELTA" and "verdicts changed=0" in n, (r, n); ok += 1
    n3 = mkd("n3", {"a": 3.5, "b": 5.0}, R30, E)
    r, n = compare(n2, n3); assert "outputs" in n and "verdicts changed=1" in n, (r, n); ok += 1

    def mkdel(name, text, manifest=True):
        q = mkd(name, {"slide_1": "revenue grew"}, R30, E)
        open(os.path.join(q, "report.md"), "w").write(text)
        if manifest:
            json.dump({"deliverable": "report.md"}, open(os.path.join(q, "manifest.json"), "w"))
        return q
    t1, t2, t3 = mkdel("t1", "Revenue > 2.9"), mkdel("t2", "Revenue > 2.85"), mkdel("t3", "Revenue > 2.9")
    r, n = compare(t1, t2)
    assert r == "NO_DELTA" and "deliverable bytes changed=yes" in n, (r, n); ok += 1
    r, n = compare(t1, t3); assert "deliverable bytes changed=no" in n, (r, n); ok += 1
    r, n = compare(t1, mkdel("t4", "x", manifest=False))
    assert "deliverable bytes changed=unknown" in n, (r, n); ok += 1


    import tempfile as _tf

    _root = _tf.mkdtemp()

    _v = os.path.join(_root, "agentloop", "versions", "v1")

    os.makedirs(_v)

    os.makedirs(os.path.join(_root, "agentloop", "evidence"))

    os.makedirs(os.path.join(_root, "evidence"))

    open(os.path.join(_root, "evidence", "EVdeadbeef.json"), "w").write("{}")

    _got = ev_store(_v)

    assert _got == os.path.join(_root, "evidence"), (

        "ev_store picked %r; an EMPTY evidence dir shadowed the real store" % _got)

    ok += 1


    os.remove(os.path.join(_root, "evidence", "EVdeadbeef.json"))

    assert ev_store(_v).endswith("evidence")

    ok += 1

    global REPLAY_TIMEOUT
    REPLAY_TIMEOUT = 5
    run = tempfile.mkdtemp()
    os.makedirs(os.path.join(run, "agentloop", "versions"))
    open(os.path.join(run, "inp.csv"), "w").write("a,2\nb,3\n")

    def mkv(name, dec, rule, prog=None, task_class="CHECKABLE"):
        p = os.path.join(run, "agentloop", "versions", name); os.makedirs(p)
        json.dump(dec, open(os.path.join(p, "decisions.json"), "w"))
        json.dump(rule, open(os.path.join(p, "rule.json"), "w"))
        if prog is not None:
            open(os.path.join(p, "make.py"), "w").write(prog)
        json.dump({"task_class": task_class}, open(os.path.join(run, "agentloop", "contract.json"), "w"))
        return p

    DOUBLE = ("import csv, json\n"
              "json.dump({k: float(v) * 2 for k, v in csv.reader(open('inp.csv'))},"
              " open('decisions.json', 'w'))\n")
    P = {"program": "make.py"}
    p1 = mkv("p1", {"a": 4, "b": 6}, P, DOUBLE)
    rv, why = replay(p1); assert rv == "REPLAY_OK", (rv, why); ok += 1
    p0 = mkv("p0", {"a": 1, "b": 1}, P, DOUBLE.replace("* 2", "* 0 + 1"))
    r, n = compare(p0, p1); assert r == "CONSISTENT_ONLY", (r, n); ok += 1
    p2 = mkv("p2", {"a": 4, "b": 7}, P, DOUBLE)
    r, n = compare(p1, p2); assert r == "INVALID" and "differ" in n, (r, n); ok += 1
    p3 = mkv("p3", {"a": 4, "b": 6, "c": 0}, P, DOUBLE)
    rv, why = replay(p3); assert rv == "REPLAY_MISMATCH" and "extra" in why, (rv, why); ok += 1
    p4 = mkv("p4", {"a": 4, "b": 6.0000001}, P, DOUBLE)
    assert replay(p4)[0] == "REPLAY_OK"; ok += 1
    p5 = mkv("p5", {"a": 4, "b": 6.01}, P, DOUBLE)
    assert replay(p5)[0] == "REPLAY_MISMATCH"; ok += 1
    p6 = mkv("p6", {"a": 4, "b": 6}, P, "raise SystemExit(3)\n")
    assert replay(p6)[0] == "REPLAY_MISMATCH"; ok += 1
    p6c = mkv("p6c", {"a": 4, "b": 6}, P, "open('decisions.json', 'w').write('{not json')\n")
    rv, why = replay(p6c); assert rv == "REPLAY_MISMATCH" and "unreadable" in why, (rv, why); ok += 1
    p6b = mkv("p6b", {"a": 4, "b": 6}, P, DOUBLE + "raise SystemExit(1)\n")
    rv, why = replay(p6b); assert rv == "REPLAY_MISMATCH" and "exited" in why, (rv, why); ok += 1
    p7 = mkv("p7", {"a": 4, "b": 6}, P, "while True: pass\n")
    rv, why = replay(p7); assert rv == "REPLAY_MISMATCH" and "finish" in why, (rv, why); ok += 1
    p8 = mkv("p8", {"a": 4, "b": 6}, P, "import shutil; shutil.copy('decisions.json', 'x')\n")
    assert replay(p8)[0] == "REPLAY_MISMATCH"; ok += 1
    READBACK = ("import json\n"
                "json.dump({l.split('=')[0]: float(l.split('=')[1]) for l in open('report.md').read().split()},"
                " open('decisions.json', 'w'))\n")
    p8b = mkv("p8b", {"a": 4, "b": 6}, P, READBACK)
    open(os.path.join(p8b, "report.md"), "w").write("a=4 b=6\n")
    json.dump({"deliverable": "report.md"}, open(os.path.join(p8b, "manifest.json"), "w"))
    assert replay(p8b)[0] == "REPLAY_MISMATCH", replay(p8b); ok += 1
    p9 = mkv("p9", {"a": 20, "b": 30}, P, DOUBLE.replace("* 2", "* 1"))
    open(os.path.join(p9, "inp.csv"), "w").write("a,20\nb,30\n")
    assert replay(p9)[0] == "REPLAY_OK"; ok += 1
    pc = mkv("pc", {"a": 4, "b": 6}, dict(P, inputs_from="inputs.json"), DOUBLE)
    json.dump({"a": {"n": 2}, "b": {"n": 3}}, open(os.path.join(pc, "inputs.json"), "w"))
    assert replay(pc)[0] == "REPLAY_OK", replay(pc)
    r, n = compare(p0, pc); assert r == "CONSISTENT_ONLY", (r, n)
    pd = mkv("pd", {"a": 4, "b": 6}, dict(P, field="x"), DOUBLE)
    rv, why = replay(pd); assert rv == "REPLAY_UNAVAILABLE" and "field" in why, (rv, why); ok += 1
    for i, bad in enumerate(("/bin/echo", "../p1/make.py")):
        pb = mkv("pb%d" % i, {"a": 4, "b": 6}, {"program": bad})
        assert replay(pb)[0] == "REPLAY_UNAVAILABLE", bad
    ok += 1
    W = {"kind": "written"}
    w1 = mkv("w1", {"s1": "claim A"}, W, task_class="CRAFT")
    w2 = mkv("w2", {"s1": "claim B"}, W, task_class="CRAFT")
    r, n = compare(w1, w2); assert r == "JUDGE_ONLY", (r, n); ok += 1
    w3 = mkv("w3", {"s1": "claim B"}, W, task_class="CRAFT")
    r, n = compare(w2, w3); assert r == "NO_DELTA", (r, n); ok += 1
    w4 = mkv("w4", {"s1": "claim C"}, W, task_class="CHECKABLE")
    r, n = compare(w3, w4); assert r == "UNAUDITABLE", (r, n); ok += 1
    w5 = mkv("w5", {"s1": "claim C"}, {"kind": "written", "x": 1}, task_class="CRAFT")
    assert replay(w5)[0] == "REPLAY_UNAVAILABLE"; ok += 1
    global REPLAY_CACHE
    REPLAY_CACHE = tempfile.mkdtemp()
    rv, why = replay(p1); assert rv == "REPLAY_OK" and "already" not in why, why
    rv, why = replay(p1); assert rv == "REPLAY_OK" and "already replayed" in why, why
    open(os.path.join(run, "inp.csv"), "w").write("a,2\nb,4\n")
    rv, why = replay(p1); assert rv == "REPLAY_MISMATCH", (rv, why)
    open(os.path.join(run, "inp.csv"), "w").write("a,2\nb,3\n")
    n0 = len(os.listdir(REPLAY_CACHE))
    for _ in range(2):
        assert replay(p6)[0] == "REPLAY_MISMATCH"
    assert len(os.listdir(REPLAY_CACHE)) == n0, "a failed replay was remembered"
    da, db = tempfile.mkdtemp(), tempfile.mkdtemp()
    os.symlink(da, os.path.join(p1, "data"))
    assert replay(p1)[0] == "REPLAY_OK"
    assert "already" in replay(p1)[1]
    os.remove(os.path.join(p1, "data")); os.symlink(db, os.path.join(p1, "data"))
    assert "already" not in replay(p1)[1], "a repointed folder link reused the memo"
    shutil.rmtree(REPLAY_CACHE); REPLAY_CACHE = None; ok += 1
    global TASK_INPUTS
    REPLAY_CACHE = tempfile.mkdtemp()
    lst = os.path.join(REPLAY_CACHE, "..", os.path.basename(REPLAY_CACHE) + "-inputs.json")
    json.dump({"inputs": ["inp.csv", "data"]}, open(lst, "w"))
    TASK_INPUTS = lst
    os.makedirs(os.path.join(run, "data"), exist_ok=True)
    open(os.path.join(run, "data", "k.txt"), "w").write("3\n")
    FOLDER = ("import csv, json\n"
              "k = float(open('data/k.txt').read())\n"
              "json.dump({a: float(v) * k for a, v in csv.reader(open('inp.csv'))},"
              " open('decisions.json', 'w'))\n")
    pf = mkv("pf", {"a": 6, "b": 9}, P, FOLDER)
    assert replay(pf)[0] == "REPLAY_OK", replay(pf)
    open(os.path.join(run, "engine.log"), "a").write("a log line\n")
    assert "already replayed" in replay(pf)[1], "a log line broke the memo"
    SPY = ("import json, os\nassert not os.path.exists('engine.log')\n" + DOUBLE)
    ps = mkv("ps", {"a": 4, "b": 6}, P, SPY)
    assert replay(ps)[0] == "REPLAY_OK", replay(ps)
    open(lst, "w").write("{broken")
    assert replay(ps)[0] == "REPLAY_UNAVAILABLE"
    json.dump({"inputs": ["inp.csv", "../secret"]}, open(lst, "w"))
    assert replay(ps)[0] == "REPLAY_UNAVAILABLE"
    TASK_INPUTS = None; os.remove(lst)
    shutil.rmtree(REPLAY_CACHE); REPLAY_CACHE = None; ok += 1

    TABLE = ("import csv\n"
             "w = csv.writer(open('answers.csv', 'w', newline=''))\n"
             "w.writerow(['id', 'v'])\n"
             "[w.writerow([k, float(v) * 2]) for k, v in csv.reader(open('inp.csv'))]\n")
    t1 = mkv("t1", {"policy_note": "doubled everything", "x": 1, "y": 2}, P, TABLE)
    open(os.path.join(t1, "answers.csv"), "w").write("id,v\na,999\nb,6.0\n")
    json.dump({"deliverable": "answers.csv"}, open(os.path.join(t1, "manifest.json"), "w"))
    rv, why = replay(t1); assert rv == "REPLAY_MISMATCH", (rv, why)
    rv, why = adopt_program_outputs(t1)
    assert rv == "ADOPTED" and "answers.csv: replaced (differed)" in why \
        and "decisions.json: removed" in why, (rv, why)
    assert not os.path.exists(os.path.join(t1, "decisions.json"))
    assert decisions(t1) == {"a": "4.0", "b": "6.0"}, decisions(t1)
    assert replay(t1)[0] == "REPLAY_OK", replay(t1); ok += 1
    REPORT = DOUBLE + "open('report.md', 'w').write('doubled\\n')\n"
    t2 = mkv("t2", {"stale": 0}, P, REPORT)
    open(os.path.join(t2, "report.md"), "w").write("hand-written\n")
    json.dump({"deliverable": "report.md"}, open(os.path.join(t2, "manifest.json"), "w"))
    rv, why = adopt_program_outputs(t2)
    assert rv == "ADOPTED" and "report.md: replaced (differed)" in why \
        and "decisions.json: replaced (differed)" in why, (rv, why)
    assert open(os.path.join(t2, "report.md")).read() == "doubled\n"
    assert decisions(t2) == {"a": 4.0, "b": 6.0}, decisions(t2)
    assert replay(t2)[0] == "REPLAY_OK"
    rv, why = adopt_program_outputs(t2)
    assert "report.md: same bytes" in why and "decisions.json: same bytes" in why, why; ok += 1
    t3 = mkv("t3", {"a": 4}, P, "raise SystemExit(2)\n")
    json.dump({"deliverable": "answers.csv"}, open(os.path.join(t3, "manifest.json"), "w"))
    open(os.path.join(t3, "answers.csv"), "w").write("keep\n")
    rv, why = adopt_program_outputs(t3); assert rv == "REPLAY_MISMATCH" and "exited" in why, (rv, why)
    assert open(os.path.join(t3, "answers.csv")).read() == "keep\n"
    assert json.load(open(os.path.join(t3, "decisions.json"))) == {"a": 4}
    t4 = mkv("t4", {"a": 4}, P, DOUBLE)
    json.dump({"deliverable": "answers.csv"}, open(os.path.join(t4, "manifest.json"), "w"))
    rv, why = adopt_program_outputs(t4); assert rv == "REPLAY_MISMATCH" and "did not write" in why, (rv, why)
    assert json.load(open(os.path.join(t4, "decisions.json"))) == {"a": 4}; ok += 1
    t6 = mkv("t6", {"stale": 1}, P, TABLE)
    open(os.path.join(t6, "answers.csv"), "w").write("hand\n")
    json.dump({"deliverable": "answers.csv"}, open(os.path.join(t6, "manifest.json"), "w"))
    real_remove = os.remove
    def refuse(p, *a, **k):
        if p.endswith(os.path.join("t6", "decisions.json")):
            raise PermissionError("read-only")
        return real_remove(p, *a, **k)
    os.remove = refuse
    try:
        rv, why = adopt_program_outputs(t6)
    finally:
        os.remove = real_remove
    assert rv == "REPLAY_MISMATCH" and "left as it was" in why, (rv, why)
    assert open(os.path.join(t6, "answers.csv")).read() == "hand\n"
    assert json.load(open(os.path.join(t6, "decisions.json"))) == {"stale": 1}; ok += 1
    t5 = mkv("t5", {"a": 1}, {"kind": "written"})
    import subprocess as _sp, sysconfig as _sc
    venv = os.path.join(run, RUN_ENV)
    _sp.run([sys.executable, "-m", "venv", "--without-pip", venv], check=True, capture_output=True)
    site = os.path.join(venv, "lib", "python%d.%d" % sys.version_info[:2], "site-packages")
    os.makedirs(site, exist_ok=True)
    open(os.path.join(site, "only_here.py"), "w").write("VALUE = 4\n")
    NEEDS_LIB = ("import json, only_here\n"
                 "json.dump({'a': only_here.VALUE}, open('decisions.json', 'w'))\n")
    t7 = mkv("t7", {"a": 4}, P, NEEDS_LIB)
    assert _run_python(t7) == os.path.join(venv, "bin", "python"), _run_python(t7)
    assert replay(t7)[0] == "REPLAY_OK", replay(t7)
    os.rename(venv, venv + ".gone")
    assert _run_python(t7) == "python3"
    rv, why = replay(t7)
    assert rv == "REPLAY_MISMATCH" and "only_here" in why, (rv, why)
    os.rename(venv + ".gone", venv)
    assert replay(t7)[0] == "REPLAY_OK"; ok += 1
    assert adopt_program_outputs(t5)[0] == "NOT_PROGRAM"
    assert json.load(open(os.path.join(t5, "decisions.json"))) == {"a": 1}; ok += 1

    shutil.rmtree(run, ignore_errors=True)

    print("selfcheck %d/%d passed" % (ok, ok))

if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck()
    else:
        if len(sys.argv) < 3:
            sys.exit("usage: cyclecheck.py <parent_version_dir> <child_version_dir> | --selfcheck")
        v, note = compare(sys.argv[1], sys.argv[2])
        print("%s: %s" % (v, note))
        sys.exit(0 if v not in ("INVALID", "UNAUDITABLE", "CONSISTENT_ONLY",
                                "NO_OUTPUT_DELTA", "JUDGE_ONLY") else 2)
