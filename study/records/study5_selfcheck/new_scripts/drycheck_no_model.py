"""Dry check of arm B in dyn_arm_mw.py: no model, no cluster. The real engine files are imported;
only langgraph (not installed here) and the agent call are stubbed. usage: drytest.py <engine dir> <dyn_arm_mw.py>"""
import os, sys, tempfile, types, json, runpy
ENG, MW = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
lg = types.ModuleType("langgraph"); lgg = types.ModuleType("langgraph.graph")
lgg.StateGraph, lgg.END = object, "END"; sys.modules.update({"langgraph": lg, "langgraph.graph": lgg, "yaml": types.ModuleType("yaml")})
sys.path.insert(0, ENG); sys.path.insert(0, ENG + "/engine")
import graph, dispatch, validate  # noqa: E402

run = tempfile.mkdtemp(prefix="mwdry-") + "/work"
os.makedirs(run + "/panel/versions/v1"); os.makedirs(run + "/.venv")
open(run + "/task.md", "w").write("t"); open(run + "/panel/versions/v1/a.txt", "w").write("x")
sent = []


def fake(agent, prompt, **kw):                    # stands where the model call is; makes no file, so the engine nudges, then retries
    sent.append((agent, dispatch._preface(agent) + prompt, kw.get("session"))); return "said", "f" * 32


dispatch.run_agent = fake
os.environ["ENGINE"] = ENG
out = {}


def main():                                       # in place of graph.main: drive only the node arm B replaced
    st = {"run": run, "bundle": ENG, "server": None, "cycle": 1, "max_cycles": 2, "worker_session": "f" * 32,
          "decision": "", "gate": "", "halted": False, "why": "", "last_ok": 0, "rewind_to": 0, "closed": 0,
          "closing_turn": {}, "closing_enabled": False}
    for sub in ("observe/anchor_writer", "agents/assessor", "agents/assessor/agents/judge_correctness", "agents/resolver", "observe/blind_check"):
        try: dispatch.run_agent(os.path.join(ENG, sub), "p", cwd=run); raise SystemExit("NOT REFUSED: " + sub)
        except dispatch.AgentFailed: pass
    out.update(graph.judges_node(st)); return 0


graph.main = main
sys.argv = [MW, "B", run]
try: runpy.run_path(MW, run_name="__main__")
except SystemExit: pass
SELF = ("Run CYCLE 2 only, then stop and report.\n"
        "No reviewer has looked at your work and there are no review files. Re-read ./task.md. Check your deliverable against every requirement, "
        "test it where you can, and fix anything wrong. Build on ./panel/versions/v1. Seal as v2. If nothing needs fixing, say so and seal the same outputs as v2.")
ENV = ("\nIf you write a program, this run has its own Python environment at ./.venv. Install what the task needs with ./.venv/bin/pip and run your "
       "program with ./.venv/bin/python. The runner re-runs your program with that same interpreter to check it, so anything you install anywhere else "
       "(/tmp, your home directory) will not be there when it does.")
assert sent, "nothing was sent"
assert all(a == ENG and s == "f" * 32 for a, _, s in sent), "a non-worker agent or a fresh session was used"
assert sent[0][1] == dispatch.TOOLS_LINE + SELF + ENV, sent[0][1]
kinds = []
for _, p, _ in sent:
    body = p[len(dispatch.TOOLS_LINE):]
    kinds.append("first" if body.startswith("Run CYCLE 2") else "nudge" if body.startswith("Your last turn ended") else "retry" if body.startswith("Your CYCLE 2 seal was refused") else "?")
    assert "panel/assess" not in p and "resolver" not in p and "adjudicate" not in p, p
    if "Run CYCLE 2 only" in p: assert SELF + ENV in p, p
assert "?" not in kinds and "nudge" in kinds, kinds
assert out.get("halted") is True, out
assert not os.path.exists(run + "/panel/assess")
print("OK: %d worker prompts sent %s; first is section 3 + environment note exactly; 5 other agents refused; halted: %s" % (len(sent), kinds, out.get("why")))
