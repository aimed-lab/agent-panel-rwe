#!/usr/bin/env python3
"""A free check that the rerun commands wire up end to end. No model, no network,
no benchmark data: a stand-in agent runtime and a made-up task.

    python reproduce/offline_check.py            (from the repository root, in the engine's environment)

What it does:
  1. runs the self-tests of the engine files and of the gate program, and the data-tool tests;
  2. builds a made-up task folder and a made-up matrix with one run of every mode
     (single pass, self-review loop, worker alone, full panel, panel with the judges
     on another harness, worker with one self-check turn);
  3. starts them through reproduce/run.py and the study's runner scripts,
     with the stand-in in place of the agent runtime;
  4. checks what each run left on disk;
  5. lists the study's matrix and checks the run count.

A pass means the commands, folders and records fit together on this machine. It does
not mean any result of the paper was reproduced.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGINE = os.path.join(ROOT, "engines", "panel", "engine")
GATE = os.path.join(ROOT, "engines", "lg-evidence", "cyclecheck.py")
SELF_TESTS = (("box.py",), ("dispatch.py",), ("validate.py",), ("observe.py",), ("meter.py", "--selfcheck"),
              ("executor_profile.py", "selfcheck"), ("test_graph.py",))


def main() -> int:
    tmp = tempfile.mkdtemp(prefix="offline-check-")
    j = lambda *p: os.path.join(tmp, *p)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HOME=tmp, OMNIGENT_BIN=j("omnigent"), CYCLECHECK_PY=GATE,
               STANDIN_ENGINE=ENGINE, STANDIN_STATE=j("state"))
    open(j("omnigent"), "w").write('#!/bin/sh\nexec "%s" "%s" "$@"\n' % (
        sys.executable, os.path.join(HERE, "tools", "standin_agent.py")))
    os.chmod(j("omnigent"), 0o755)

    def sh(*argv, cwd=ROOT, extra=None):
        p = subprocess.run([sys.executable] + list(argv), cwd=cwd, env=dict(env, **(extra or {})), capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    done = []

    def check(what, ok, detail=""):
        done.append(ok)
        print("%s  %s%s" % ("ok  " if ok else "FAIL", what, "" if ok else "\n      " + detail[-800:]))

    for t in SELF_TESTS:
        rc, out = sh(*t, cwd=ENGINE, extra={"HOME": os.environ.get("HOME", tmp)})
        check("engine self-test: %s (%s)" % (" ".join(t), out.strip().splitlines()[-1][:60] if out.strip() else ""), rc == 0, out)
    rc, out = sh(GATE, "--selfcheck")
    check("gate program self-test (%s)" % (out.strip().splitlines()[-1][:60] if out.strip() else ""), rc == 0, out)
    rc, out = sh("reproduce/tools/datatools.py", "selfcheck")
    check("data-tool tests (reproduce/tools/datatools.py selfcheck)", rc == 0, out)

    os.makedirs(j("task"))
    open(j("task", "task.md"), "w").write("A made-up task: fill in choices.csv for the two items in notes.txt.\n")
    open(j("task", "notes.txt"), "w").write("ITEM_001 and ITEM_002 each take OPTION_A or OPTION_B.\n")
    json.dump({"roles": {"judges": {"harness": "codex", "model": "stand-in-2", "sandbox_type": "none"}}},
              open(j("map.json"), "w"))
    old, new = "study_scripts/dyn_arm.py", "study_scripts/dyn_arm_mw.py"
    json.dump({"copy_into_run": ["engines/lg-evidence/cyclecheck.py"],
               "arms": {"single": {"driver": old, "letter": "S", "env": {"MAXC": 2}},
                        "review": {"driver": old, "letter": "R", "env": {"MAXC": 2, "D_ROUNDS": 6}},
                        "draft": {"driver": old, "letter": "F", "env": {"MAXC": 2}},
                        "panel": {"driver": old, "letter": "N", "env": {"MAXC": 2}},
                        "mixed": {"driver": old, "letter": "N", "env": {"MAXC": 2, "EXECUTOR": j("map.json")}},
                        "check": {"driver": new, "letter": "B", "env": {"MAXC": 2}}},
               "tasks": {"madeup": {"runs": {a: 1 for a in ("single", "review", "draft", "panel", "mixed", "check")}}}},
              open(j("matrix.json"), "w"))
    rc, out = sh("reproduce/run.py", "--matrix", j("matrix.json"), "--task", "madeup=" + j("task"), "--runs-dir", j("runs"))
    check("reproduce/run.py started six runs of the made-up task", rc == 0, out)

    def run(arm, *p):
        return j("runs", "madeup-%s01" % arm, *p)

    def log(arm):
        try:
            return open(run(arm, "work", "engine.log")).read()
        except OSError:
            return ""

    def agents(arm):
        try:
            return {json.loads(l).get("agent") for l in open(run(arm, "work.observe", "sessions.jsonl")) if l.strip()}
        except OSError:
            return set()

    sealed = lambda arm, n: os.path.exists(run(arm, "work.observe", "sealed", "v%d.json" % n))
    check("single pass: one call, an answer, a cost record",
          os.path.exists(run("single", "work", "answer.txt")) and log("single").count("dispatch ") == 1
          and os.path.exists(run("single", "work.observe", "cost.json")), log("single"))
    check("self-review loop: stopped after two rounds that changed nothing",
          "two rounds in a row changed nothing" in log("review") and log("review").count("dispatch ") == 3, log("review"))
    check("worker alone: first version sealed, no judge called",
          sealed("draft", 1) and not sealed("draft", 2) and "judge " not in log("draft"), log("draft"))
    for arm in ("panel", "mixed"):
        sel = run(arm, "work", "selection.json")
        check("full panel%s: two cycles, a version selected and delivered" % (" with judges on another harness" if arm == "mixed" else ""),
              sealed(arm, 2) and os.path.exists(sel) and "halted=False" in log(arm), log(arm))
    try:
        rec = json.load(open(run("mixed", "work.observe", "executor.json")))
    except OSError:
        rec = {}
    check("the role map was recorded with the run", (rec.get("roles") or {}).get("judges", {}).get("model") == "stand-in-2", str(rec))
    check("worker with one self-check turn: two versions sealed, no other agent reached",
          sealed("check", 2) and "group B prompt sent" in log("check") and agents("check") == {"panel"}
          and not os.path.exists(run("check", "work", "selection.json")), log("check"))

    rc, out = sh("reproduce/run.py", "--matrix", "reproduce/matrix.json", "--list")
    want = json.load(open(os.path.join(HERE, "matrix.json")))["total_runs"]
    check("the study's matrix lists %d runs" % want, rc == 0 and out.strip().endswith("%d runs" % want), out)

    shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s: %d of %d checks passed. No model was called and no result of the paper was reproduced."
          % ("PASS" if all(done) else "FAIL", sum(done), len(done)))
    return 0 if all(done) else 1


if __name__ == "__main__":
    raise SystemExit(main())
