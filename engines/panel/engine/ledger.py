from __future__ import annotations

import os

import validate

ASK = 320
REPORT = 500
VERDICTS = ("helped", "hurt", "no observed effect", "confounded")


def _side(run: str, name: str) -> str:
    return os.path.join(validate.side_dir(run), name)


def path_of(run: str) -> str:
    return _side(run, "ledger.md")


def _obj(path: str) -> dict:
    obj, _ = validate._load(path)
    return obj if isinstance(obj, dict) else {}


def _clip(text, n: int) -> str:
    t = " ".join(str(text or "").split())
    return t if len(t) <= n else t[:n].rstrip() + " ..."


def _changed(run: str, k: int) -> str:
    vdir = "%s/agentloop/versions/v%d" % (run, k)
    if not os.path.isdir(vdir):
        return "version not on disk"
    parent = validate.parent_of(run, k)
    now = validate.fingerprint(vdir)
    was = validate.fingerprint("%s/agentloop/versions/v%d" % (run, parent)) if parent else {}
    files = {r for r, h in now.items() if h != "dir"}
    old = {r for r, h in was.items() if h != "dir"}
    add, gone = sorted(files - old), sorted(old - files)
    diff = sorted(r for r in files & old if now[r] != was[r])
    if not parent:
        return "first version: %d files" % len(files)
    names = ", ".join((add + diff)[:4])
    return "built on v%d: %d added, %d removed, %d changed%s" % (
        parent, len(add), len(gone), len(diff), (" (" + names + ")") if names else "")


def build(run: str, n: int, max_cycles: int, outside_word=lambda run, k: None) -> str:
    out = ["LEDGER, written by the runner from the saved records of cycles 1..%d. No agent "
           "wrote or edited it." % (n - 1),
           "This is cycle %d of at most %d." % (n, max_cycles)]
    for k in range(1, n):
        res = _obj("%s/agentloop/resolve/v%d.json" % (run, k))
        gate = _obj("%s/agentloop/gate/v%d.json" % (run, k)).get("verdict") or "none recorded"
        word = outside_word(run, k) or ("none on cycle 1" if k == 1 else "none recorded")
        ask = _clip(res.get("fix_first"), ASK)
        graded = res.get("last_fix_verdict")
        graded = graded.get("verdict") if isinstance(graded, dict) else graded
        out.append("")
        out.append("cycle %d: version v%d, %s." % (k, k, _changed(run, k)))
        out.append("  gate %s; outside check %s." % (gate, word))
        out.append("  you then decided %s and asked for: %s" % (res.get("decision") or "?", ask or "(nothing)"))
        if k > 1:
            out.append("  your verdict on the ask before it: %s" % (graded or "not given"))
        say = _obj_text(_side(run, "reports/v%d.txt" % k))
        if say:
            out.append("  the worker's own report (its words, not evidence): %s" % _clip(say, REPORT))
    return "\n".join(out) + "\n"


def _obj_text(path: str) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def write(run: str, n: int, max_cycles: int, outside_word=lambda run, k: None) -> str:
    text = build(run, n, max_cycles, outside_word)
    path = path_of(run)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    return text


def save_report(run: str, n: int, reply) -> None:
    if not reply:
        return
    path = _side(run, "reports/v%d.txt" % n)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(str(reply))


def fix_graded(run: str, cycle: int):
    if cycle <= 1:
        return validate.Result(validate.OK, "fix_graded", "cycle 1 has no earlier ask")
    g = _obj("%s/agentloop/resolve/v%d.json" % (run, cycle)).get("last_fix_verdict")
    v = g.get("verdict") if isinstance(g, dict) else g
    if v in VERDICTS:
        return validate.Result(validate.OK, "fix_graded", str(v))
    return validate.Result(validate.CANNOT_TELL, "fix_graded",
                           "last_fix_verdict is %r, not one of %s" % (v, ", ".join(VERDICTS)))
