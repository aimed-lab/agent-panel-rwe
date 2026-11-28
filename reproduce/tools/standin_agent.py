#!/usr/bin/env python3
"""A stand-in for the agent runtime's command, for the offline check only.

It answers the two calls the engine makes (`host status` and `run <agent> ... --prompt <text>`)
and writes the files a real agent would write, using the engine's own test stand-ins
(engine/test_graph.py). It calls no model and knows no task: the "work" is a two-row
made-up table. It proves that commands, folders and records wire up; it says nothing
about answer quality.

Environment: STANDIN_ENGINE = the engine folder; STANDIN_STATE = a file where the
stand-in remembers which run folder the worker last worked in.
"""
import hashlib
import json
import os
import sys


def main() -> int:
    args = sys.argv[1:]
    if args[:2] == ["host", "status"]:
        print("host=online")
        return 0
    if args[:1] != ["run"]:
        return 0
    agent = args[1]
    opt = dict(zip(args[2::2], args[3::2]))
    prompt, resume, cwd = opt["--prompt"], opt.get("--resume"), os.getcwd()
    session = resume or hashlib.md5((agent + prompt).encode()).hexdigest()
    place = os.path.basename(os.path.dirname(os.path.realpath(agent)))
    is_panel_role = place in ("agents", "observe") or os.path.isdir(os.path.join(agent, "agents"))
    state = os.environ["STANDIN_STATE"]
    if not is_panel_role:
        if not os.path.exists("answer.txt"):
            open("answer.txt", "w").write("a made-up answer\n")
        reply = "done"
    else:
        sys.path.insert(0, os.environ["STANDIN_ENGINE"])
        import test_graph as T
        if place not in ("agents", "observe"):
            open(state, "w").write(cwd)
            contract = os.path.join(cwd, "agentloop", "contract.json")
            if not os.path.exists(contract):
                os.makedirs(os.path.dirname(contract), exist_ok=True)
                json.dump({"task_class": "CHECKABLE", "task_asks": ["produce choices.csv"],
                           "required_judges": sorted(T.JUDGES)}, open(contract, "w"))
        run = open(state).read() if os.path.exists(state) else cwd
        stub = T.Stub(run)
        versions = os.path.join(run, "agentloop", "versions")
        done = [int(v[1:]) for v in os.listdir(versions) if v[1:].isdigit()] if os.path.isdir(versions) else []
        stub.cycle = max(done, default=0)
        reply, _ = stub(agent, prompt, cwd=cwd, session=resume)
    print(reply)
    print("Omnigent session: http://stand-in/c/%s" % session, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
