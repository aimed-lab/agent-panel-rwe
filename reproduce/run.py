#!/usr/bin/env python3
"""Start the runs a matrix file lists, with the study's own runner scripts. Standard library only.

A matrix file (JSON) names arms and, per task, how many runs each arm gets. An arm is a
runner script (study_scripts/dyn_arm.py or dyn_arm_mw.py), the letter that script takes,
and the environment values it reads (MAXC, EXECUTOR, D_TARGET, D_ROUNDS). This program
copies the task folder into a fresh run folder, adds the files the matrix says every run
folder carries, and starts the runner with ENGINE set to engines/panel.

    run.py --matrix M --list
        print every command and the number of runs; start nothing
    run.py --matrix M --task NAME=FOLDER [--task ...] --runs-dir R
           [--only-task NAME] [--only-arm ARM] [--only-run N] [--dry-run]
        start the runs one after another; a run folder that exists is skipped

Each run is one process and one run folder, R/<task>-<arm><nn>/work. The engine keeps
its own records beside it, in R/<task>-<arm><nn>/work.observe.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH_VALUES = ("EXECUTOR",)


def command(arm: dict, run: str, root: str) -> tuple[list[str], dict]:
    env = {"ENGINE": os.path.join(root, "engines", "panel")}
    for key, value in (arm.get("env") or {}).items():
        env[key] = os.path.join(root, value) if key in PATH_VALUES else str(value)
    return [sys.executable, os.path.join(root, arm["driver"]), arm["letter"], run], env


def runs(matrix: dict):
    for task, t in matrix["tasks"].items():
        for arm, n in t["runs"].items():
            settings = dict(matrix["arms"][arm])
            settings["env"] = dict(settings.get("env") or {}, **(t.get("arm_env") or {}).get(arm, {}))
            for i in range(1, n + 1):
                yield task, arm, i, settings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--task", action="append", default=[], metavar="NAME=FOLDER")
    ap.add_argument("--runs-dir")
    ap.add_argument("--only-task")
    ap.add_argument("--only-arm")
    ap.add_argument("--only-run", type=int)
    ap.add_argument("--root", default=ROOT, help="the repository root")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    matrix = json.load(open(a.matrix))
    folders = dict(t.split("=", 1) for t in a.task)
    todo = [r for r in runs(matrix)
            if a.only_task in (None, r[0]) and a.only_arm in (None, r[1]) and a.only_run in (None, r[2])]

    def show(argv, env):
        return " ".join(["%s=%s" % kv for kv in sorted(env.items())] + argv[1:])

    if a.list:
        for task, arm, i, s in todo:
            print(show(*command(s, "<runs>/%s-%s%02d/work" % (task, arm, i), "<root>")))
        print("%d runs" % len(todo))
        return 0
    if not a.runs_dir:
        ap.error("--runs-dir is needed to start runs")
    missing = sorted({t for t, *_ in todo} - set(folders))
    if missing:
        ap.error("no --task folder given for: %s" % ", ".join(missing))
    failed = 0
    for task, arm, i, s in todo:
        name = "%s-%s%02d" % (task, arm, i)
        run = os.path.join(os.path.abspath(a.runs_dir), name, "work")
        if os.path.exists(os.path.dirname(run)):
            print(name, "exists, skipped")
            continue
        argv, env = command(s, run, a.root)
        if a.dry_run:
            print(name, show(argv, env))
            continue
        shutil.copytree(folders[task], run, symlinks=True)
        for rel in matrix.get("copy_into_run") or []:
            shutil.copy(os.path.join(a.root, rel), run)
        with open(os.path.dirname(run) + "/command.json", "w") as f:
            json.dump({"task": task, "arm": arm, "run": i, "argv": argv, "env": env}, f, indent=1)
        with open(os.path.dirname(run) + "/console.out", "w") as out:
            rc = subprocess.run(argv, stdout=out, stderr=subprocess.STDOUT, cwd=a.root, env=dict(os.environ, **env)).returncode
        started = os.path.exists(os.path.join(run, "engine.log"))
        print(name, "exit", rc, "" if started else "(did not start: see console.out)")
        failed += rc not in (0, 2) or not started
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
