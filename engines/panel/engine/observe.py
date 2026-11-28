#!/usr/bin/env python3
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import os
import re
import shutil
import tempfile

import dispatch

DIMS = {"goal_fit": 30, "evidence": 20, "correctness": 20, "completeness": 15, "clarity": 15}
SCALE = ("90-100 = meets the objective and every success criterion, claims sourced, no errors · "
         "70-89 = meets the objective, minor gaps or 1-2 unsupported claims · "
         "50-69 = partial or weakly supported · 0-49 = major gaps, unsupported, or off-goal")
NOT_INPUTS = {"engine.log", "cyclecheck.py", "observe", "agentloop", "project_id.txt"}
ORDERS = ("king_is_A", "new_is_A")


def goal_prompt(question: str) -> str:
    dims = "\n".join("  - %s (suggested weight %d)" % (d, w) for d, w in DIMS.items())
    return """Research question:
%s

Define the fixed yardstick for judging answers to THIS question. It is pinned now
and never changes, so it must stay meaningful as the work improves.

Score dimensions — use EXACTLY these five names, no others, none omitted:
%s

Scoring anchors every judge will apply: %s

Return JSON:
- "objective": one measurable sentence stating what a complete answer achieves.
- "answer_format": the shape of the deliverable (analysis, ranking, essay, plan, ...).
- "success_criteria": 3-5 items an independent reader could CHECK by looking at the
  answer. "cites at least 5 primary sources" is checkable; "well-researched" is not.
  Every criterion must judge the DELIVERABLE the question asks for, as the asker would
  receive it -- never notes, logs or reports about how the work was done. (For a file
  of predictions: how good the predictions are. For a presentation: what the slides
  say and show.)
- "weights": {dimension: integer} for the five names above, summing to 100. Shift
  weight toward what actually matters for this question.
- "means": {dimension: one sentence} saying what that dimension means HERE.
- "assumptions": one line, or "none".

Judge the answer, not the effort. Name no tools, sources, or methods.""" % (question, dims, SCALE)


def parse_anchor(reply: str) -> dict:
    a = json.loads(reply[reply.find("{"): reply.rfind("}") + 1])
    if set(a.get("weights", {})) != set(DIMS):
        raise ValueError("weights name %s, not the five anchor dimensions" % sorted(a.get("weights", {})))
    if not a.get("objective") or not 3 <= len(a.get("success_criteria", [])) <= 5:
        raise ValueError("no objective, or not 3-5 success_criteria")
    return a


def odir(run: str) -> str:
    d = os.path.abspath(run.rstrip(os.sep)) + ".observe"
    os.makedirs(d, exist_ok=True)
    return d


def fingerprint(path: str) -> str:
    h = hashlib.sha256()
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for f in sorted(f for f in files if not f.startswith(".")):
                p = os.path.join(root, f)
                h.update(os.path.relpath(p, path).encode() + b"\0")
                h.update(open(p, "rb").read())
    else:
        h.update(open(path, "rb").read())
    return h.hexdigest()


def changed_inputs(run: str) -> list:
    try:
        was = json.load(open(os.path.join(odir(run), "inputs.json"))).get("sha256") or {}
    except (OSError, ValueError, AttributeError):
        return []
    out = []
    for n in task_inputs(run):
        p = os.path.join(run, n)
        if n in was and (not os.path.exists(p) or fingerprint(p) != was[n]):
            out.append(n)
    return out


def task_inputs(run: str) -> list:
    rec = None
    try:
        rec = json.load(open(os.path.join(odir(run), "inputs.json"))).get("inputs")
    except (OSError, ValueError, AttributeError):
        pass
    return rec if isinstance(rec, list) else []


def write_anchor(run: str, bundle: str, server=None, log=print) -> dict | None:
    od = odir(run)
    inputs = sorted(n for n in os.listdir(run) if n not in NOT_INPUTS and n != "task.md"
                    and not n.startswith(".") and not os.path.islink(os.path.join(run, n)))
    json.dump({"inputs": inputs,
               "sha256": {n: fingerprint(os.path.join(run, n)) for n in inputs}},
              open(os.path.join(od, "inputs.json"), "w"), indent=1)
    question = open(os.path.join(run, "task.md")).read()
    wd = tempfile.mkdtemp(prefix="agentloop-anchor-")
    prompt, why = goal_prompt(question), ""
    for attempt in (1, 2):
        try:
            reply, _ = dispatch.run_agent(os.path.join(bundle, "observe", "anchor_writer"),
                                          prompt, cwd=wd, server=server, log=log)
            a = parse_anchor(reply)
            json.dump(a, open(os.path.join(od, "anchor.json"), "w"), indent=1)
            log("    anchor written from the question: %s" % a["objective"])
            return a
        except (dispatch.AgentFailed, ValueError) as exc:
            why = str(exc)
            prompt = goal_prompt(question) + ("\n\nIMPORTANT: your previous reply could not be "
                                              "used (%s). Return ONLY one JSON object." % why[:200])
    json.dump({"error": why}, open(os.path.join(od, "anchor_error.json"), "w"))
    log("    OBSERVE: no anchor (%s); blind checks will be skipped" % why)
    return None


def mask_copy(src: str, dst: str) -> None:
    asis = set()
    for name, key in (("manifest.json", "deliverable"), ("rule.json", "program")):
        try:
            named = json.load(open(os.path.join(src, name))).get(key)
        except (OSError, ValueError, AttributeError):
            named = None
        if isinstance(named, str):
            asis.add(os.path.normpath(os.path.join(dst, named)))
    shutil.copytree(src, dst)
    for root, _, files in os.walk(dst):
        for f in files:
            p = os.path.join(root, f)
            if f == "manifest.json":
                os.remove(p)
                continue
            if os.path.normpath(p) in asis:
                continue
            try:
                t = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            t = re.sub(r"\bv\d+\b", "vX", t)
            t = re.sub(r"\s*\(F\d+\)", "", t)
            t = re.sub(r"\bphase \d+\b", "phase X", t)
            open(p, "w", encoding="utf-8").write(t)


BASES = ("artifact_claims", "inspection", "computed")


def basis_of(*verdicts: dict) -> str:
    worst = len(BASES) - 1
    for v in verdicts:
        d = v or {}
        b = str(d.get("evidence_basis", "")).strip().lower()
        i = BASES.index(b) if b in BASES else 0
        if b == "computed" and not any(c.isdigit() for c in str(d.get("objective_evidence", ""))):
            i = BASES.index("inspection")
        worst = min(worst, i)
    return BASES[worst]


def decide(king_is_A: dict, new_is_A: dict) -> tuple[str, list, list]:
    def side(x, order):
        if x == "same":
            return "same"
        if x not in ("A", "B"):
            return "unknown"
        return ("king" if x == "A" else "new") if order == "king_is_A" else ("new" if x == "A" else "king")
    v = (king_is_A, new_is_A)
    changed = [str(x.get("deliverable_changed", "")).lower() for x in v]
    obj = [side(x.get("objective_better"), o) for x, o in zip(v, ORDERS)]
    if "no" in changed:
        return "same", changed, obj
    if obj[0] == obj[1]:
        return obj[0], changed, obj
    if "unknown" in obj or "same" not in obj:
        return "unknown", changed, obj
    return "same", changed, obj


def blind_check(run: str, bundle: str, n: int, server=None, log=print,
                answer_changed: bool = True) -> dict | None:
    od = odir(run)
    anchor = os.path.join(od, "anchor.json")
    if n < 2 or not os.path.exists(anchor):
        return None
    kp = os.path.join(od, "king.json")
    king = json.load(open(kp))["king"] if os.path.exists(kp) else "v1"
    new = "v%d" % n
    inputs = json.load(open(os.path.join(od, "inputs.json")))["inputs"]
    vers = os.path.join(run, "agentloop", "versions")

    def one(order):
        wd = tempfile.mkdtemp(prefix="agentloop-blind-")
        for f in ["task.md"] + inputs:
            src = os.path.join(run, f)
            if os.path.isdir(src):
                shutil.copytree(src, os.path.join(wd, f), symlinks=True,
                                ignore=shutil.ignore_patterns(".*"))
            else:
                shutil.copy(src, os.path.join(wd, f))
        shutil.copy(anchor, os.path.join(wd, "anchor.json"))
        a, b = (king, new) if order == "king_is_A" else (new, king)
        mask_copy(os.path.join(vers, a), os.path.join(wd, "A"))
        mask_copy(os.path.join(vers, b), os.path.join(wd, "B"))
        dispatch.run_agent(os.path.join(bundle, "observe", "blind_check"),
                           "Compare ./A and ./B as instructed. Write ./verdict.json.",
                           cwd=wd, server=server, log=log)
        return json.load(open(os.path.join(wd, "verdict.json")))

    rec = {"cycle": n, "king_before": king, "new": new, "phase": "B (verdict told to the resolver)"}
    try:
        with cf.ThreadPoolExecutor(2) as ex:
            got = dict(zip(ORDERS, ex.map(one, ORDERS)))
        verdict, changed, obj = decide(got["king_is_A"], got["new_is_A"])
        counted = "same" if verdict == "new" and not answer_changed else verdict
        rec.update(verdict=verdict, counted=counted, changed=changed, objective=obj, raw=got,
                   basis=basis_of(*got.values()),
                   king_after=new if counted == "new" else king)
    except Exception as exc:
        rec.update(verdict="unavailable", error=str(exc), king_after=king)
    os.makedirs(os.path.join(od, "blind"), exist_ok=True)
    json.dump(rec, open(os.path.join(od, "blind", "%s.json" % new), "w"), indent=1)
    json.dump({"king": rec["king_after"]}, open(kp, "w"))
    log("    OBSERVE blind      %s vs king %s -> %s%s (changed %s, objective %s); king now %s"
        % (new, king, rec["verdict"],
           "" if rec.get("counted", rec["verdict"]) == rec["verdict"]
           else ", counted %s: the answer's decisions did not change" % rec["counted"],
           rec.get("changed"), rec.get("objective"), rec["king_after"]))
    return rec


def selfcheck() -> int:
    ok = 0
    same = {"deliverable_changed": "yes", "objective_better": "same"}
    assert decide({"deliverable_changed": "no", "objective_better": "B"},
                  {"deliverable_changed": "yes", "objective_better": "A"})[0] == "same"
    ok += 1
    assert decide({"deliverable_changed": "yes", "objective_better": "B"},
                  {"deliverable_changed": "yes", "objective_better": "A"})[0] == "new"
    ok += 1
    assert decide({"deliverable_changed": "yes", "objective_better": "A"},
                  {"deliverable_changed": "yes", "objective_better": "B"})[0] == "king"
    ok += 1
    assert decide({"deliverable_changed": "yes", "objective_better": "A"},
                  {"deliverable_changed": "yes", "objective_better": "A"})[0] == "unknown"
    ok += 1
    assert decide({"deliverable_changed": "yes", "objective_better": "B!"}, same)[0] == "unknown"
    assert decide({"deliverable_changed": "yes", "objective_better": "unknown"},
                  {"deliverable_changed": "yes", "objective_better": "unknown"})[0] == "unknown"
    assert decide(same, same)[0] == "same"
    assert decide(same, {"deliverable_changed": "yes", "objective_better": "A"})[0] == "same"
    ok += 1
    good = {"objective": "o", "success_criteria": ["a", "b", "c"], "weights": dict(DIMS)}
    assert parse_anchor("noise " + json.dumps(good) + " noise")["objective"] == "o"
    for bad in ({**good, "weights": {"accuracy": 100}}, {**good, "success_criteria": ["a"]}):
        try:
            parse_anchor(json.dumps(bad))
            raise AssertionError("accepted a bad anchor: %s" % bad)
        except ValueError:
            pass
    ok += 1
    src = tempfile.mkdtemp()
    open(src + "/model.py", "w").write("# v2 (F4): tested\nx = 1  # phase 2\n")
    open(src + "/manifest.json", "w").write("{}")
    open(src + "/deck.pptx", "wb").write(b"PK\x03\x04\xff\xfe v2")
    dst = tempfile.mkdtemp() + "/A"
    mask_copy(src, dst)
    t = open(dst + "/model.py").read()
    assert "v2" not in t and "F4" not in t and "phase 2" not in t, t
    assert not os.path.exists(dst + "/manifest.json")
    assert open(dst + "/deck.pptx", "rb").read() == b"PK\x03\x04\xff\xfe v2"
    src = tempfile.mkdtemp()
    answer, program = "def f(v1, v2):\n    return v1 - v2  # a phase 2 trial (F3)\n", "v2 = 2\nprint(v2)\n"
    open(src + "/calc.py", "w").write(answer)
    open(src + "/make.py", "w").write(program)
    open(src + "/notes.md", "w").write("v2 fixes (F3) from phase 2\n")
    json.dump({"deliverable": "calc.py"}, open(src + "/manifest.json", "w"))
    json.dump({"program": "make.py", "sourced": "task"}, open(src + "/rule.json", "w"))
    dst = tempfile.mkdtemp() + "/A"
    mask_copy(src, dst)
    assert open(dst + "/calc.py").read() == answer and open(dst + "/make.py").read() == program
    t = open(dst + "/notes.md").read()
    assert "v2" not in t and "F3" not in t and "phase 2" not in t and not os.path.exists(dst + "/manifest.json"), t
    ok += 1
    C = {"evidence_basis": "computed", "objective_evidence": "I re-ran it: 1.43 vs 1.44"}
    I, X = {"evidence_basis": "inspection"}, {"evidence_basis": "artifact_claims"}
    assert basis_of(C, C) == "computed"
    assert basis_of(C, I) == "inspection"
    assert basis_of(C, X) == "artifact_claims"
    assert basis_of(I, X) == "artifact_claims"
    assert basis_of(I, I) == "inspection"
    assert basis_of({}, C) == "artifact_claims", "a missing field bought the strong word"
    assert basis_of({"evidence_basis": ""}, C) == "artifact_claims"
    assert basis_of({"evidence_basis": "verified"}, C) == "artifact_claims"
    assert basis_of(None, C) == "artifact_claims"
    assert basis_of() == "computed"
    assert basis_of({"evidence_basis": "COMPUTED ", "objective_evidence": "7 of 9"},
                    C) == "computed"
    assert basis_of({"evidence_basis": "computed", "objective_evidence": "B reads better"},
                    C) == "inspection", "a measurement with no number stayed computed"
    assert basis_of({"evidence_basis": "computed",
                     "objective_evidence": "I re-ran it: MAE 1.43 vs 1.44"}, C) == "computed"
    ok += 1
    r = tempfile.mkdtemp()
    open(os.path.join(r, "task.md"), "w").write("q")
    open(os.path.join(r, "train.csv"), "w").write("a\n1\n")
    os.makedirs(os.path.join(r, "src"))
    open(os.path.join(r, "src", "a.py"), "w").write("x=1")
    os.makedirs(odir(r), exist_ok=True)
    ins = ["src", "train.csv"]
    json.dump({"inputs": ins, "sha256": {n: fingerprint(os.path.join(r, n)) for n in ins}},
              open(os.path.join(odir(r), "inputs.json"), "w"))
    open(os.path.join(r, "answers.csv"), "w").write("the worker's output")
    assert task_inputs(r) == ins, "re-listed instead of reading the record"
    assert changed_inputs(r) == []
    open(os.path.join(r, "src", ".cache"), "w").write("hidden")
    assert changed_inputs(r) == [], "a hidden file counted as an input change"
    open(os.path.join(r, "src", "a.py"), "w").write("x=2")
    assert changed_inputs(r) == ["src"], "an edited input went unreported"
    os.remove(os.path.join(r, "train.csv"))
    assert changed_inputs(r) == ["src", "train.csv"], "a deleted input went unreported"
    assert task_inputs(tempfile.mkdtemp()) == [], "no record must mean no inputs"
    ok += 1
    print("observe selfcheck %d/9 passed" % ok)
    return 0


if __name__ == "__main__":
    raise SystemExit(selfcheck())
