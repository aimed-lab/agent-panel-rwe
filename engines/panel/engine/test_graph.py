#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import os
import shutil
import sys
import tempfile
import time
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dispatch
import graph as G
import validate

CYCLECHECK_CANDIDATES = (
    os.environ.get("CYCLECHECK_PY"),
    os.path.expanduser("~/artifacts/"
                       "lg-evidence/cyclecheck.py"),
    "/tmp/scratch/shim/cyclecheck.py",
)


def cyclecheck_py() -> str:
    for c in CYCLECHECK_CANDIDATES:
        if c and os.path.exists(c):
            return c
    raise SystemExit(
        "cannot find cyclecheck.py, and without it every cycle after the "
        "first is UNAUDITABLE, so these tests would fail for a reason that "
        "has nothing to do with the engine.\nLooked in:\n  %s\n"
        "Set CYCLECHECK_PY to its path."
        % "\n  ".join(c for c in CYCLECHECK_CANDIDATES if c))


LONG_OBJECTIVE = ("deliver a plausible answer for every item, " * 4) + "END-OF-OBJECTIVE"


class Stub:
    def __init__(self, run, *, decisions=None, panel_complete=True,
                 fail_on=None, no_session=False, seal=True, rule=True,
                 unnamed=False, bad_hash=False, judge_out="ok", blind="prefer_new",
                 blind_basis="computed",
                 flaky=(), judge_none_at=None, lose_findings=False,
                 unchecked=True, flat=False, reworded=False, open_claims=False, adjudicated=True,
                 fix=None, grade=False, severity=None, settle=None):
        self.run = run
        self.severity = severity
        self.settle = settle
        self.fix = fix or {}
        self.grade = grade
        self.flaky = set(flaky)
        self.judge_none_at = judge_none_at
        self.lose_findings = lose_findings
        self.unchecked = unchecked
        self.flat = flat
        self.reworded = reworded
        self.open_claims = open_claims
        self.adjudicated = adjudicated
        self.tries: dict = {}
        self.blind = blind
        self.blind_basis = blind_basis
        self.blind_cwds: list[str] = []
        self.judge_out = judge_out
        self.judge_calls: list[tuple[int, str, str, str | None]] = []
        self.calls: list[str] = []
        self.resolver_prompts: dict = {}
        self.assessor_prompts: dict = {}
        self.worker_prompts: dict = {}
        self.lock = threading.Lock()
        self.active = self.peak = 0
        self.decisions = decisions or {}
        self.panel_complete = panel_complete
        self.fail_on = fail_on or set()
        self.no_session = no_session
        self.seal = seal
        self.rule = rule
        self.unnamed = unnamed
        self.bad_hash = bad_hash
        self.cycle = 0
        self.worker_sessions: list[str | None] = []
        self.delivered = None

    def __call__(self, agent, prompt, *, cwd, session=None, server=None,
                 timeout=None, log=None):
        who = os.path.basename(agent)
        if who == "anchor_writer":
            self.calls.append("anchor-c%d" % self.cycle)
            if "anchor_writer" in self.fail_on:
                raise dispatch.AgentFailed("stub was told to fail: anchor_writer")
            return json.dumps({"objective": LONG_OBJECTIVE, "success_criteria": ["a", "b", "c"],
                               "weights": dict(G.observe.DIMS)}), "a" * 32
        if who == "blind_check":
            self.calls.append("blind-c%d" % self.cycle)
            self.blind_cwds.append(cwd)
            if self.blind == "fail":
                raise dispatch.AgentFailed("stub was told to fail: blind_check")
            f = "notes.md" if self.reworded else "answers.csv"
            new = open("%s/agentloop/versions/v%d/%s" % (self.run, self.cycle, f)).read()
            a_is_new = open(cwd + "/A/" + f).read() == new
            pick = ("A" if self.blind == "biased" else
                    self.blind if self.blind in ("same", "unknown") else
                    ("B" if a_is_new else "A") if self.blind == "prefer_king" else
                    ("A" if a_is_new else "B"))
            same_bytes = open(cwd + "/A/" + f).read() == open(cwd + "/B/" + f).read()
            box = {"deliverable_changed": "no" if same_bytes else "yes", "objective_better": pick,
                   "objective_evidence": "I re-ran both: 0.42 vs 0.37"}
            if self.blind_basis is not None:
                box["evidence_basis"] = self.blind_basis
            json.dump(box,
                      open(cwd + "/verdict.json", "w"))
            return "ok", "b" * 32
        if who.startswith("judge_"):
            with self.lock:
                self.active += 1
                self.peak = max(self.peak, self.active)
            time.sleep(0.05)
            with self.lock:
                self.active -= 1
            self.calls.append("%s-c%d" % (who, self.cycle))
            self.judge_calls.append((self.cycle, who, prompt, session))
            if who in self.fail_on:
                raise dispatch.AgentFailed("stub was told to fail: %s" % who)
            out = os.path.join(self.run, re.search(r"Your output path: (\S+?\.json)", prompt).group(1))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            first = self._first(who)
            if who == "judge_correctness" and (self.judge_none_at == self.cycle or
                                               ("judge" in self.flaky and first)):
                return "I could not write the file", "j" * 32
            if self.judge_out == "ok":
                mine = [dict(self._finding(), **({"severity": self.severity} if self.severity else {}))] \
                    if who == "judge_correctness" else []
                if self.lose_findings and who == "judge_completeness":
                    mine = [{"id": "f2", "claim": "a second lens found this too",
                             "quote": "CASE_002,TRUST"}]
                cnc = ["%s could not reach its source" % who] if self.unchecked else []
                leads = [{"items": ["P9"], "quote": "q", "check": "c",
                          "source": "retrieved"}] if getattr(self, "leads", False) else []
                json.dump({"findings": mine, "could_not_check": cnc, "candidates": leads},
                          open(out, "w"))
            elif self.judge_out == "bad":
                open(out, "w").write("{not json")
            return "ok", "j" * 32
        if "DELIVER step" in prompt:
            who = "deliver"
        elif who not in ("assessor", "resolver"):
            who = "worker"
            self.cycle = int(prompt.split("CYCLE ")[1].split()[0])
            self.worker_prompts.setdefault(self.cycle, prompt)
        self.calls.append("%s-c%d" % (who, self.cycle))
        if who == "resolver":
            self.resolver_prompts[self.cycle] = prompt
        if who == "assessor":
            self.assessor_prompts[self.cycle] = prompt
        if who == "worker":
            self.worker_sessions.append(session)
        if who in self.fail_on:
            raise dispatch.AgentFailed("stub was told to fail: %s" % who)
        getattr(self, "_" + who)()
        if who == "worker" and self.settle and self.cycle > 1:
            os.makedirs(self.run + "/agentloop/settle", exist_ok=True)
            json.dump({"correctness#1": {"fixed": {"status": "fixed", "where": "the CASE_001 row"},
                                         "disproved": {"status": "disproved", "quote": "CASE_001",
                                                       "source": "agentloop/versions/v1/answers.csv"},
                                         "bare": {"status": "disproved", "quote": "no such words anywhere",
                                                  "source": "agentloop/versions/v1/answers.csv"}}[self.settle]},
                      open("%s/agentloop/settle/v%d.json" % (self.run, self.cycle), "w"))
        say = "worker report for cycle %d" % self.cycle if who == "worker" else "ok"
        return say, (None if self.no_session else (session or "s" * 32))

    def _first(self, step):
        k = (step, self.cycle)
        self.tries[k] = self.tries.get(k, 0) + 1
        return self.tries[k] == 1

    def _worker(self):
        n = self.cycle
        slip = "seal" in self.flaky and self._first("worker")
        if not self.seal:
            return
        v = "%s/agentloop/versions/v%d" % (self.run, n)
        os.makedirs(v, exist_ok=True)
        dec = {"CASE_001": "TRUST", "CASE_002": "TRUST"}
        if n > 1 and not self.flat:
            dec["CASE_001"] = "DO_NOT_TRUST" if n % 2 == 0 else "TRUST"
        json.dump(dec, open(v + "/decisions.json", "w"))
        body = ("case_id,verdict\nCASE_001,%s\nCASE_002,TRUST\n" % dec["CASE_001"])
        open(v + "/answers.csv", "w").write(body)
        if self.reworded:
            open(v + "/notes.md", "w").write("the same answer, said " + "better " * n + "\n")
        if self.rule and not ("replay" in self.flaky and self._first("replay")):
            json.dump({"field": "f", "op": "==", "value": True,
                       "then": dec["CASE_001"], "else": "TRUST",
                       "inputs_from": "inputs.json", "sourced": "task"},
                      open(v + "/rule.json", "w"))
            json.dump({k: {"f": (v2 != "TRUST")} for k, v2 in dec.items()},
                      open(v + "/inputs.json", "w"))
        m = {"deliverable": "not-there.csv" if (self.bad_hash or slip) else "answers.csv",
             "parent": "v%d" % (n - 1) if n > 1 else None}
        if n > 1:
            m["dropped_tokens"] = []
        json.dump(m, open(v + "/manifest.json", "w"))
        os.makedirs("%s/agentloop/claims" % self.run, exist_ok=True)
        json.dump([], open("%s/agentloop/claims/v%d.json" % (self.run, n), "w"))

    def _finding(self):
        return ({"id": "f1", "claim": "the rule mis-fires on incidental mentions",
                 "quote": "level 3 by omission"} if self.unnamed else
                {"id": "f1", "claim": "CASE_001 is wrong", "quote": "CASE_001,TRUST"})

    def _assessor(self):
        n = self.cycle
        os.makedirs("%s/agentloop/assess" % self.run, exist_ok=True)
        if self.adjudicated:
            os.makedirs("%s/agentloop/adjudicate" % self.run, exist_ok=True)
            json.dump({"claims": [{"id": "C0", "rule": "supported"}] +
                                 ([{"id": "C1", "rule": "insufficient"}] if self.open_claims else [])},
                      open("%s/agentloop/adjudicate/v%d.json" % (self.run, n), "w"))
        try:
            refs = [f["ref"] for f in json.load(open("%s/agentloop/assess/judge_correctness_v%d.json" % (self.run, n)))["findings"]]
        except (OSError, ValueError, KeyError, TypeError):
            refs = []
        json.dump({"panel": {"findings_union": [dict(self._finding(),
                                                     **{"from": refs or ["correctness#1"]})],
                             "findings_dropped": []},
                   "driver_total": 70 + n},
                  open("%s/agentloop/assess/v%d.json" % (self.run, n), "w"))
        complete = self.panel_complete and not ("panel" in self.flaky and self._first("assessor"))
        json.dump({"complete": complete,
                   "judges_returned": ["judge_correctness", "judge_completeness",
                                       "judge_groundedness"],
                   },
                  open("%s/agentloop/assess/v%d_manifest.json" % (self.run, n), "w"))

    def _resolver(self):
        n = self.cycle
        os.makedirs("%s/agentloop/resolve" % self.run, exist_ok=True)
        d = self.decisions.get(n, "continue")
        if "resolver" in self.flaky and self._first("resolver"):
            d = "sure, go on"
        out = {"decision": d}
        if n in self.fix:
            out["fix_first"] = self.fix[n]
        if self.grade and n > 1:
            out["last_fix_verdict"] = {"verdict": "confounded", "why": "stub"}
        if d == "rewind":
            out["rewind_to"] = getattr(self, "rewind_target", "v%d" % max(1, n - 1))
        json.dump(out, open("%s/agentloop/resolve/v%d.json" % (self.run, n), "w"))

    def _deliver(self):
        self.delivered = json.load(
            open("%s/selection.json" % self.run))["selected_id"]


def fresh_run():
    d = tempfile.mkdtemp(prefix="agentloop-lg-test-")
    open(d + "/task.md", "w").write("produce answers.csv\n")
    json.dump({"task_class": "CHECKABLE", "task_asks": ["produce answers.csv"],
               "required_judges": ["judge_correctness", "judge_completeness",
                                   "judge_groundedness"]},
              open(d + "/agentloop_contract_tmp", "w"))
    os.makedirs(d + "/agentloop", exist_ok=True)
    shutil.move(d + "/agentloop_contract_tmp", d + "/agentloop/contract.json")
    shutil.copy(cyclecheck_py(), d + "/cyclecheck.py")
    return d


JUDGES = ("judge_completeness", "judge_correctness", "judge_groundedness")
BUNDLE = tempfile.mkdtemp(prefix="agentloop-lg-bundle-")
for _j in JUDGES:
    os.makedirs("%s/agents/assessor/agents/%s" % (BUNDLE, _j))
    open("%s/agents/assessor/agents/%s/config.yaml" % (BUNDLE, _j), "w").write("name: %s\n" % _j)


def drive(stub, run, max_cycles=3, bundle=BUNDLE, **state):
    real = dispatch.run_agent
    G.dispatch.run_agent = stub
    try:
        return G.build().invoke(
            {"run": run, "bundle": bundle, "server": None, "cycle": 1,
             "max_cycles": max_cycles, "worker_session": None, "decision": "",
             "gate": "", "halted": False, "why": "", "last_ok": 0, "rewind_to": 0, **state},
            {"recursion_limit": 6 * max_cycles + 8})
    finally:
        G.dispatch.run_agent = real


def seals(run):
    d = run + "/agentloop/versions"
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def main() -> int:
    ok = 0

    run = fresh_run()
    s = Stub(run)
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    assert seals(run) == ["v1", "v2", "v3"], seals(run)
    assert s.calls.count("worker-c1") == 1, s.calls
    assert s.calls[-1] == "deliver-c3", s.calls
    assert os.path.exists(run + "/selection.json")
    assert s.delivered == "v3", s.delivered
    ok += 1
    assert s.worker_sessions[0] is None, s.worker_sessions
    later = s.worker_sessions[1:]
    assert later and all(x == later[0] and x for x in later), s.worker_sessions
    ok += 1
    for c in (1, 2, 3):
        i = s.calls.index("worker-c%d" % c)
        assert sorted(s.calls[i + 1:i + 4]) == ["%s-c%d" % (j, c) for j in JUDGES], s.calls
        assert s.calls[i + 4] == "assessor-c%d" % c, s.calls
    assert s.peak == len(JUDGES), s.peak
    assert all(sess is None for _, _, _, sess in s.judge_calls), s.judge_calls
    ok += 1
    for c, who, p, _ in s.judge_calls:
        assert ("project_id" in p) == (who == "judge_correctness"), (who, p)
        assert ("Parent version" in p) == (c > 1), (c, p)
        assert "./agentloop/assess/%s_v%d.json" % (who, c) in p, p
        assert "DELIVERABLE" in p and "manifest.json" in p, (who, p)
        assert "NOT the deliverable" in p, (who, p)
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, decisions={2: "stop"})
    out = drive(s, run, 5)
    assert not out["halted"], out["why"]
    assert seals(run) == ["v1", "v2"], seals(run)
    assert s.calls[-1] == "deliver-c2", s.calls
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    out = drive(Stub(run), run, 2)
    assert seals(run) == ["v1", "v2"], seals(run)
    assert not out["halted"]
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, fail_on={"worker"})
    out = drive(s, run, 3)
    assert out["halted"] and "worker failed" in out["why"], out["why"]
    assert not any(c.startswith("assessor") for c in s.calls), s.calls
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, panel_complete=False)
    out = drive(s, run, 3)
    assert out["halted"] and "no valid score" in out["why"], out["why"]
    assert not any(c.startswith("resolver") for c in s.calls), s.calls
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, lose_findings=True)
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    assert s.calls.count("assessor-c1") == 2, s.calls
    p1 = json.load(open(run + "/agentloop/assess/v1.json"))["panel"]
    assert any(e["from"] == ["completeness#1"] and e.get("added_by_runner")
               for e in p1["findings_union"]), p1
    ok += 1
    shutil.rmtree(run)

    for kw, why in (({"fail_on": {"judge_correctness"}}, "judge judge_correctness failed"),
                    ({"judge_out": "none"}, "no readable JSON"),
                    ({"judge_out": "bad"}, "no readable JSON")):
        run = fresh_run()
        s = Stub(run, **kw)
        out = drive(s, run, 3)
        assert out["halted"] and why in out["why"], (kw, out["why"])
        assert not any(c.startswith("assessor") for c in s.calls), (kw, s.calls)
        shutil.rmtree(run)
    ok += 1
    run = fresh_run()
    s = Stub(run)
    out = drive(s, run, 3, bundle=tempfile.mkdtemp())
    assert out["halted"] and "no judges" in out["why"], out["why"]
    assert not any(c.startswith("assessor") for c in s.calls), s.calls
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, fail_on={"resolver"})
    out = drive(s, run, 3)
    assert out["halted"] and "resolver failed" in out["why"], out["why"]
    assert not any(c.startswith("deliver") for c in s.calls), s.calls
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    out = drive(Stub(run, no_session=True), run, 3)
    assert out["halted"] and "session" in out["why"], out["why"]
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    out = drive(Stub(run, seal=False), run, 3)
    assert out["halted"], out["why"]
    assert seals(run) == [], seals(run)
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, bad_hash=True)
    out = drive(s, run, 2)
    assert out["halted"] and "sealed_hash" in out["why"], out["why"]
    assert not any(c.startswith("assessor") for c in s.calls), s.calls
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, unnamed=True)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    assert seals(run) == ["v1", "v2"], seals(run)
    k = json.load(open(run + "/agentloop/kernel/v2.json"))
    checks = {o["check"]: o for o in k["observations"]}
    named = checks.get("changes_were_named") or {}
    assert named.get("verdict") == "CANNOT_TELL" and "item names" in named.get("detail", ""), checks
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, rule=False)
    out = drive(s, run, 3)
    assert out["halted"], "an unreplayable cycle was carried past"
    assert "gate" in out["why"] or "UNAUDITABLE" in out["why"], out["why"]
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, rule=False, decisions={2: "rewind", 3: "rewind"})
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, flat=True, decisions={2: "continue", 3: "continue"})
    out = drive(s, run, 3)
    assert out["halted"], "a cycle that improved nothing was carried past"
    assert "nothing improved" in out["why"], out["why"]
    assert s.calls.count("resolver-c2") == 2, ("the resolver must be given exactly one "
                                              "retry before the run halts", s.calls)
    assert os.path.exists(run + "/answers.csv"), "the halt lost the deliverable"
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, flat=True, open_claims=True, decisions={2: "raise_bar", 3: "raise_bar"})
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    assert seals(run) == ["v1", "v2", "v3"], seals(run)
    g2 = json.load(open(run + "/agentloop/gate/v2.json"))
    assert g2["verdict"] in ("NO_DELTA", "NO_OUTPUT_DELTA"), g2
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, blind="biased", open_claims=True)
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    assert s.calls[0] == "anchor-c0" and s.calls.count("anchor-c0") == 1, s.calls
    assert [c for c in s.calls if c.startswith("blind")] == ["blind-c2"] * 2 + ["blind-c3"] * 2, s.calls
    assert json.load(open(G.observe.odir(run) + "/inputs.json"))["inputs"] == [], "engine files counted as task inputs"
    assert not [d for d, _, fs in os.walk(run) if "anchor.json" in fs], "the anchor is inside the run"
    for c in s.blind_cwds:
        assert not c.startswith(run), "the checker ran inside the run dir: it could read the scores"
        assert not os.path.exists(c + "/agentloop") and not os.path.exists(c + "/A/manifest.json"), c
        assert sorted(os.listdir(c)) == ["A", "B", "anchor.json", "task.md", "verdict.json"], os.listdir(c)
    for v, want in (("v2", "unknown"), ("v3", "same")):
        assert json.load(open(G.observe.odir(run) + "/blind/%s.json" % v))["verdict"] == want, v
    assert json.load(open(G.observe.odir(run) + "/king.json"))["king"] == "v1"
    sel = json.load(open(run + "/selection.json"))
    assert s.delivered == "v1" and sel["cycles_run"] == 3 and "best version so far" in sel["basis"], sel
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, blind="prefer_new", decisions={2: "continue"})
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    assert [json.load(open(G.observe.odir(run) + "/blind/v%d.json" % c))["king_before"] for c in (2, 3)] == ["v1", "v2"]
    assert json.load(open(G.observe.odir(run) + "/king.json"))["king"] == "v3"
    assert s.delivered == "v3" and out["decision"] == "continue", (s.delivered, out["decision"])
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run, blind="fail")
    out = drive(s, run, 3)
    assert not out["halted"] and s.delivered == "v3", out["why"]
    assert json.load(open(G.observe.odir(run) + "/blind/v2.json"))["verdict"] == "unavailable"
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, fail_on={"anchor_writer"})
    out = drive(s, run, 3)
    assert not out["halted"] and s.delivered == "v3", out["why"]
    assert s.calls.count("anchor-c0") == 2 and not any(c.startswith("blind") for c in s.calls), s.calls
    ok += 1
    shutil.rmtree(run)

    for step, who in (("seal", "worker"), ("judge", "judge_correctness"),
                      ("panel", "assessor"), ("resolver", "resolver")):
        run = fresh_run()
        s = Stub(run, flaky={step})
        out = drive(s, run, 2)
        assert not out["halted"], (step, out["why"])
        assert seals(run) == ["v1", "v2"], (step, seals(run))
        assert s.calls.count("%s-c1" % who) == 2, (step, s.calls)
        assert s.delivered == "v2", (step, s.delivered)
        log = open(run + "/engine.log").read()
        assert log.count("RETRY") == 2 and "told why" in log, (step, log[-400:])
        if step == "seal":
            assert s.worker_sessions[1] and s.worker_sessions[1] == s.worker_sessions[2], s.worker_sessions
        if step == "judge":
            again = [p for c, w, p, _ in s.judge_calls if c == 1 and w == who][1]
            assert "Your previous attempt wrote no readable JSON" in again, again
        shutil.rmtree(run)
    ok += 1
    run = fresh_run()
    s = Stub(run)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    for c in (1, 2):
        man = json.load(open("%s/agentloop/versions/v%d/manifest.json" % (run, c)))
        assert man["sha256"] == G.validate.sha256_of("%s/agentloop/versions/v%d/answers.csv" % (run, c)), man
        gate = json.load(open("%s/agentloop/gate/v%d.json" % (run, c)))
        assert gate["verdict"] in s.resolver_prompts[c], (c, s.resolver_prompts[c])
        assert "cyclecheck.py yourself" not in s.resolver_prompts[c], s.resolver_prompts[c]
    assert "FIRST_CYCLE" in s.resolver_prompts[1], s.resolver_prompts[1]
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, flaky={"replay"})
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    assert s.calls.count("worker-c1") == 2 and s.calls.count("worker-c2") == 2, s.calls
    log = open(run + "/engine.log").read()
    assert "cannot be re-run from its own rule.json" in log, log[-600:]
    assert "anchor written from the question: " + LONG_OBJECTIVE + "\n" in log, log[:800]
    assert json.load(open(run + "/agentloop/gate/v2.json"))["verdict"] not in ("INVALID", "UNAUDITABLE")
    shutil.rmtree(run)
    ok += 1
    for mode, want, inflated in (("same", "says: SAME", True), ("biased", "says: UNKNOWN", False),
                                 ("prefer_new", "says: BETTER", False),
                                 ("prefer_king", "says: WORSE", True), ("fail", "UNAVAILABLE", False)):
        run = fresh_run()
        s = Stub(run, blind=mode, open_claims=True)
        out = drive(s, run, 3)
        assert not out["halted"], (mode, out["why"])
        assert "no earlier version" in s.resolver_prompts[1], s.resolver_prompts[1]
        for c in (2, 3):
            p = s.resolver_prompts[c]
            repeat = c == 3 and mode in ("prefer_king", "biased")
            w = "says: SAME" if repeat else want
            assert w in p, (mode, c, p)
            assert ("this is inflation" in p) == (inflated or repeat), (mode, c, p)
            assert "anchor" not in p.split("outside check")[-1], p
            assert s.calls.index("assessor-c%d" % c) < s.calls.index("blind-c%d" % c) < s.calls.index("resolver-c%d" % c), s.calls
            assert "keep, fix_first and aim" in s.worker_prompts[c], s.worker_prompts[c]
        if mode == "same":
            assert "The inside rubric moved 71 -> 72." in s.resolver_prompts[2], s.resolver_prompts[2]
        if mode == "biased":
            assert "not evidence of no progress" in s.resolver_prompts[2], s.resolver_prompts[2]
        if mode == "prefer_king":
            assert "The best version so far is v1." in s.resolver_prompts[2], s.resolver_prompts[2]
        shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="prefer_new", decisions={2: "rewind", 3: "raise_bar"})
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    assert json.load(open(G.validate.side_dir(run) + "/lineage.json"))["3"] == 1
    assert "NO_DELTA" in out["gate"], out["gate"]
    note = json.load(open(run + "/agentloop/gate/v3.json"))["note"]
    assert any(l.rstrip("\n").endswith(note) for l in open(run + "/engine.log")
               if " gate " in l), note
    run2 = fresh_run()
    s2 = Stub(run2, decisions={2: "rewind", 3: "raise_bar", 4: "continue",
                               5: "rewind", 6: "raise_bar"})
    s2.rewind_target = "v3"
    out2 = drive(s2, run2, 6)
    assert not out2["halted"], out2["why"]
    lin = json.load(open(G.validate.side_dir(run2) + "/lineage.json"))
    assert lin == {"2": 1, "3": 2, "4": 3, "5": 4, "6": 3}, lin
    assert all("Build on ./agentloop/versions/v%d." % lin[str(c)] in s2.worker_prompts[c]
               for c in range(2, 7)), "the worker was told a different parent"
    assert G._record_parent({"cycle": 3, "run": run2, "decision": "rewind",
                             "rewind_to": 1, "log": []}) == 2
    assert json.load(open(G.validate.side_dir(run2) + "/lineage.json"))["3"] == 2
    shutil.rmtree(run2)
    assert json.load(open(G.observe.odir(run) + "/blind/v3.json"))["king_before"] == "v1"
    shutil.rmtree(run)
    ok += 1
    for d3, target, want in (("rewind", "v2", "v2"),
                             ("rewind", "v9", "v3"), ("rewind", "v3", "v3"),
                             ("continue", "v1", "v3")):
        run = fresh_run()
        s = Stub(run, decisions={3: d3})
        s.rewind_target = target
        out = drive(s, run, 3)
        assert not out["halted"], (target, out["why"])
        assert s.delivered == want, (target, s.delivered)
        sel = json.load(open(run + "/selection.json"))
        assert sel["selected_id"] == want, (target, sel)
        assert G.validate.sha256_of(run + "/answers.csv") == sel["sha256"], sel
        if d3 == "rewind":
            assert "rewind" in sel["basis"], sel
        shutil.rmtree(run)
    ok += 1
    run = fresh_run()
    s = Stub(run, judge_none_at=3)
    out = drive(s, run, 3)
    assert out["halted"] and "no readable JSON" in out["why"], out["why"]
    assert s.delivered == "v2", s.delivered
    sel = json.load(open(run + "/selection.json"))
    assert "stopped at cycle 3" in sel["basis"], sel
    assert G.validate.sha256_of(run + "/answers.csv") == sel["sha256"], sel
    ok += 1
    shutil.rmtree(run)

    run = fresh_run()
    s = Stub(run)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    for c in (1, 2):
        p_ = s.resolver_prompts[c]
        for who in ("judge_correctness", "judge_completeness", "judge_groundedness"):
            assert "%s could not reach its source" % who in p_, (c, who, p_)
        assert "could not check 3 things" in p_, (c, p_)
        assert "not a check that passed" in p_, (c, p_)
        assert "halts nothing" in p_, (c, p_)
    assert "unchecked" in open(run + "/engine.log").read()
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run, unchecked=False)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    p_ = s.resolver_prompts[1]
    assert "nothing it could not check" in p_, p_
    assert "not a check that passed" not in p_, p_
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run)
    out = drive(s, run, 1)
    assert not out["halted"], out["why"]
    os.remove(run + "/agentloop/assess/judge_groundedness_v1.json")
    line = G._unchecked_line(run, 1, BUNDLE)
    assert "INCOMPLETE" in line and "judge_groundedness" in line, line
    assert "could not check 2 things" in line, line
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    os.makedirs(run + "/agentloop/assess", exist_ok=True)
    for cands, want in (([], ""), ([{"items": ["P9"]}, {"items": ["P8"]}], "2 candidates")):
        json.dump({"panel": {"candidates": cands}}, open(run + "/agentloop/assess/v1.json", "w"))
        note = G._leads_note(run, 1)
        assert (want in note) if want else note == "", (cands, note)
    assert G._leads_note(run, 2) == ""
    shutil.rmtree(run)
    for leads in (True, False):
        run = fresh_run()
        s = Stub(run)
        s.leads = leads
        out = drive(s, run, 2)
        assert not out["halted"], out["why"]
        assert ("3 candidates under panel.candidates" in s.worker_prompts[2]) is leads, s.worker_prompts[2]
        assert ("Address panel.candidates" in s.resolver_prompts[1]) is leads, s.resolver_prompts[1]
        shutil.rmtree(run)
    ok += 1

    for basis, want, absent in (
            ("computed", None, "verified no number itself"),
            ("artifact_claims", "supplied its own evidence", "computed nothing"),
            ("inspection", "computed nothing", "supplied its own evidence"),
            (None, "supplied its own evidence", "computed nothing")):
        run = fresh_run()
        s_ = Stub(run, blind="prefer_new", blind_basis=basis)
        out = drive(s_, run, 2)
        assert not out["halted"], (basis, out["why"])
        p_ = s_.resolver_prompts[2]
        assert "says: BETTER" in p_, (basis, p_)
        if want:
            assert want in p_, (basis, p_)
        else:
            for none_of in ("supplied its own evidence", "computed nothing"):
                assert none_of not in p_, (basis, p_)
        assert absent not in p_, (basis, p_)
        rec = json.load(open(G.observe.odir(run) + "/blind/v2.json"))
        assert rec["basis"] == (basis if basis in ("computed", "inspection", "artifact_claims")
                                else "artifact_claims"), (basis, rec["basis"])
        shutil.rmtree(run)
        ok += 1

    run = fresh_run()
    od = G.observe.odir(run)
    os.makedirs(od + "/blind", exist_ok=True)
    json.dump({"verdict": "new", "king_before": "v1"},
              open(od + "/blind/v2.json", "w"))
    legacy = G._outside_line(run, 2)
    assert "says: BETTER" in legacy, legacy
    assert "supplied its own evidence" in legacy, ("a legacy record read as verified", legacy)
    shutil.rmtree(run)
    ok += 1

    import executor_profile as XP
    pb = tempfile.mkdtemp(prefix="agentloop-lg-pbundle-")
    shutil.copytree(BUNDLE, pb, dirs_exist_ok=True)
    ex = "executor:\n  type: omnigent\n  model: m0\n  config:\n    harness: claude-sdk\n"
    for sub in ("", "agents/assessor", "agents/resolver", "observe/anchor_writer",
                "observe/blind_check") + tuple("agents/assessor/agents/" + j for j in JUDGES):
        os.makedirs(os.path.join(pb, sub), exist_ok=True)
        c = os.path.join(pb, sub, "config.yaml")
        open(c, "a").write(ex)
    run = fresh_run()
    side = G.validate.side_dir(run)
    prof = {"harness": "openai-agents", "model": "local-m", "provider": "p1"}
    nb = XP.prepare(side, pb, prof)
    s = Stub(run)
    seen = []
    def spy(agent, prompt, **kw):
        seen.append(agent)
        return s(agent, prompt, **kw)
    out = drive(spy, run, 2, bundle=nb)
    assert not out["halted"], out["why"]
    roles = {os.path.relpath(a, nb) for a in seen}
    assert all(os.path.abspath(a).startswith(nb + os.sep) or os.path.abspath(a) == nb
               for a in seen), seen
    want = {"agents/resolver", "agents/assessor", ".", "observe/anchor_writer",
            "observe/blind_check"} | {"agents/assessor/agents/" + j for j in JUDGES}
    assert want <= roles, sorted(want - roles)
    assert os.path.basename(nb) == os.path.basename(pb), nb
    assert XP.bundle_executors(nb) == [{"harness": "openai-agents", "model": "local-m"}]
    assert XP.bundle_executors(pb) == [{"harness": "claude-sdk", "model": "m0"}]
    assert json.load(open(side + "/executor.json"))["provider"] == "p1"
    shutil.rmtree(run); shutil.rmtree(pb)
    ok += 1

    got = {}
    class FakeGraph:
        def invoke(self, state, cfg):
            got.update(state=dict(state), preface=G.dispatch.PREFACE, timeout=G.dispatch.TIMEOUT)
            return dict(state, halted=False)
    real = (G.host_ready, G.build, G.report_cost, sys.argv)
    G.host_ready, G.build, G.report_cost = (lambda: (True, "")), (lambda: FakeGraph()), (lambda r: {})
    def go(*extra):
        sys.argv = ["graph.py", "--run", run, "--bundle", pb, "--max-cycles", "1"] + list(extra)
        got.clear()
        return G.main()
    pb = tempfile.mkdtemp(prefix="agentloop-lg-mbundle-")
    open(pb + "/config.yaml", "w").write(ex)
    pf = pb + ".json"
    try:
        run = fresh_run()
        assert go() == 0 and got["state"]["bundle"] == os.path.abspath(pb), got
        assert got["preface"] == G.dispatch.TOOLS_LINE and got["timeout"] == G.dispatch.DEFAULT_TIMEOUT
        assert os.path.isfile(run + "/.venv/bin/python"), os.listdir(run)
        assert os.path.isfile(run + "/environment.txt")
        shutil.rmtree(run); run = fresh_run()
        json.dump({"harness": "openai-agents", "model": "m", "tools_note": "N", "timeout_s": 9}, open(pf, "w"))
        assert go("--executor", pf) == 0, got
        assert got["state"]["bundle"] == os.path.join(G.validate.side_dir(run), "bundle",
                                                      os.path.basename(pb)), got
        assert got["preface"] == "N\n\n" and got["timeout"] == 9.0, got
        assert go() == 2 and not got
        shutil.rmtree(run); run = fresh_run()
        json.dump({"harness": "openai-agents", "model": "m"}, open(pf, "w"))
        assert go("--executor", pf) == 2 and not got
        json.dump({"harness": "x", "model": "m", "base_url": "http://h"}, open(pf, "w"))
        assert go("--executor", pf) == 2 and not got
    finally:
        G.host_ready, G.build, G.report_cost, sys.argv = real
        G.dispatch.PREFACE, G.dispatch.TIMEOUT = G.dispatch.TOOLS_LINE, G.dispatch.DEFAULT_TIMEOUT
        G.dispatch.PREFACE_BY_AGENT.clear()
        shutil.rmtree(run); shutil.rmtree(pb); os.remove(pf)
    ok += 1

    class Idle(Stub):
        def __init__(self, run, idle_after=1, **kw):
            super().__init__(run, **kw)
            self.idle_after, self.worker_calls, self.prompts2 = idle_after, {}, []
        def _worker(self):
            k = self.worker_calls[self.cycle] = self.worker_calls.get(self.cycle, 0) + 1
            if self.cycle == 2:
                self.prompts2.append(self.worker_prompts_last)
                if k > self.idle_after and k <= self.idle_after + (1 if self.idle_after else 0):
                    return
                if self.idle_after == 99 and k > 1:
                    return
            super()._worker()
        def __call__(self, agent, prompt, **kw):
            self.worker_prompts_last = prompt
            return super().__call__(agent, prompt, **kw)
    run = fresh_run()
    s = Idle(run, flaky={"replay"})
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    aside = run + "/agentloop/refused/v2-try1"
    assert os.path.isfile(aside + "/decisions.json"), "the refused work was deleted"
    assert "./agentloop/refused/v2-try1" in s.prompts2[1] and "nothing you made is lost" in s.prompts2[1], s.prompts2[1]
    assert "ended without doing the step" in s.prompts2[2], s.prompts2[2]
    assert s.worker_calls[2] == 3, s.worker_calls
    log_ = open(run + "/engine.log").read()
    assert log_.count("NUDGE worker") == 1, log_[-800:]
    assert os.path.isfile(run + "/agentloop/versions/v2/manifest.json")
    shutil.rmtree(run)
    ok += 1
    run = fresh_run()
    s = Idle(run, idle_after=99, flaky={"replay"})
    out = drive(s, run, 2)
    assert out["halted"] and "cycle 2 rejected after the worker" in out["why"], out
    assert s.worker_calls[2] == 3, s.worker_calls
    assert open(run + "/engine.log").read().count("NUDGE") == 1
    shutil.rmtree(run)
    run = fresh_run()
    s = Idle(run, idle_after=0)
    def never(self=s):
        if self.cycle == 2:
            self.worker_calls[2] = self.worker_calls.get(2, 0) + 1
            return
        Stub._worker(self)
    s._worker = never
    out = drive(s, run, 2)
    assert out["halted"], out
    assert s.worker_calls[2] == 3, s.worker_calls
    assert open(run + "/engine.log").read().count("NUDGE") == 1
    shutil.rmtree(run)
    ok += 1

    class Prog(Stub):
        def _worker(self):
            super()._worker()
            v = "%s/agentloop/versions/v%d" % (self.run, self.cycle)
            dec = json.load(open(v + "/decisions.json"))
            for f in ("rule.json", "inputs.json"):
                os.remove(os.path.join(v, f))
            open(v + "/make.py", "w").write(
                "open('answers.csv', 'w').write(%r)\n" % open(v + "/answers.csv").read())
            json.dump({"program": "make.py"}, open(v + "/rule.json", "w"))
            json.dump({"what_i_changed": "I improved the answers"}, open(v + "/decisions.json", "w"))
            open(v + "/answers.csv", "w").write("case_id,verdict\nCASE_001,HAND_EDITED\n")
            self.want = dec
    run = fresh_run()
    s = Prog(run)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    assert "Note: when v1 was sealed" in s.worker_prompts[2], s.worker_prompts[2][-400:]
    assert "answers.csv: replaced (differed)" in s.worker_prompts[2]
    assert "decisions.json: removed" in s.worker_prompts[2]
    assert json.load(open(G.validate.side_dir(run) + "/adopted.json"))["1"].startswith("answers.csv")
    log_ = open(run + "/engine.log").read()
    assert "adopt_outputs" in log_ and "ADOPTED" in log_ and "RETRY worker" not in log_, log_[-900:]
    v1 = run + "/agentloop/versions/v1"
    assert not os.path.exists(v1 + "/decisions.json")
    assert "HAND_EDITED" not in open(v1 + "/answers.csv").read()
    assert G.validate.sealed_hash_matches(run, 1).verdict == G.validate.OK
    shutil.rmtree(run)
    ok += 1

    def tamper(run, k):
        v = "%s/agentloop/versions/v%d" % (run, k)
        open(v + "/answers.csv", "w").write("case_id,verdict\nCASE_001,REWRITTEN\n")
        os.makedirs(v + "/__pycache__", exist_ok=True)
        open(v + "/__pycache__/x.pyc", "wb").write(b"\0")
    class Rewrites(Stub):
        def _worker(self):
            if self.cycle == 2 and self._first("tamper"):
                tamper(self.run, 1)
            super()._worker()
    run = fresh_run()
    s = Rewrites(run)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    v1 = run + "/agentloop/versions/v1"
    assert "REWRITTEN" not in open(v1 + "/answers.csv").read()
    assert not os.path.exists(v1 + "/__pycache__")
    assert G.validate.sealed_hash_matches(run, 1).verdict == G.validate.OK
    rec = json.load(open(G.validate.side_dir(run) + "/integrity.json"))
    assert len(rec) == 1 and rec[0]["version"] == "v1", rec
    assert "changed answers.csv" in rec[0]["changes"] and "added __pycache__" in rec[0]["changes"], rec
    assert "REWRITTEN" in open(rec[0]["changed_copy_kept_at"] + "/answers.csv").read()
    log_ = open(run + "/engine.log").read()
    assert "RETRY worker" in log_ and "sealed v1 was changed" in log_, log_[-900:]
    assert s.delivered == "v2", s.delivered
    shutil.rmtree(run)
    class JudgeRewrites(Stub):
        def __call__(self, agent, prompt, **kw):
            r = super().__call__(agent, prompt, **kw)
            if os.path.basename(agent) == "judge_correctness" and self.cycle == 2:
                tamper(self.run, 1)
            return r
    run = fresh_run()
    s = JudgeRewrites(run)
    out = drive(s, run, 3)
    assert out["halted"] and "cycle 2 is tainted" in out["why"], out["why"]
    assert s.delivered == "v1", s.delivered
    assert "REWRITTEN" not in open(run + "/agentloop/versions/v1/answers.csv").read()
    shutil.rmtree(run)
    def byproduct(run, k):
        os.makedirs("%s/agentloop/versions/v%d/__pycache__" % (run, k), exist_ok=True)
        open("%s/agentloop/versions/v%d/__pycache__/answers.cpython-312.pyc" % (run, k), "wb").write(b"\0")
    class JudgeRuns(Stub):
        def __call__(self, agent, prompt, **kw):
            r = super().__call__(agent, prompt, **kw)
            if os.path.basename(agent) == "judge_correctness" and self.cycle == 1:
                byproduct(self.run, 1)
            return r
    class WorkerRuns(Stub):
        def _worker(self):
            if self.cycle == 2:
                byproduct(self.run, 1)
            super()._worker()
    for kind in (JudgeRuns, WorkerRuns):
        run = fresh_run()
        s = kind(run)
        out = drive(s, run, 2)
        assert not out["halted"] and s.delivered == "v2", (kind.__name__, out["why"], s.delivered)
        assert not os.path.exists(run + "/agentloop/versions/v1/__pycache__"), kind.__name__
        rec = json.load(open(G.validate.side_dir(run) + "/integrity.json"))
        assert len(rec) == 1 and all(c.startswith("added ") for c in rec[0]["changes"]), rec
        log_ = open(run + "/engine.log").read()
        assert "sealed v1 gained files it was not sealed with" in log_ and "RETRY worker" not in log_, log_[-600:]
        shutil.rmtree(run)
    class ResolverRewrites(Stub):
        def _resolver(self):
            super()._resolver()
            if self.cycle == 2:
                tamper(self.run, 2)
    run = fresh_run()
    s = ResolverRewrites(run)
    out = drive(s, run, 3)
    assert out["halted"] and "cycle 2 is tainted" in out["why"], out["why"]
    assert s.delivered == "v1", s.delivered
    shutil.rmtree(run)
    class Both(Stub):
        def _assessor(self):
            super()._assessor()
            if self.cycle == 2:
                tamper(self.run, 1)
                open(G.validate.side_dir(self.run) + "/sealed/v1/answers.csv", "w").write("x\n")
    run = fresh_run()
    out = drive(Both(run), run, 2)
    assert out["halted"] and "cannot be restored" in out["why"], out["why"]
    shutil.rmtree(run)
    run = fresh_run()
    v = run + "/agentloop/versions/v1"
    os.makedirs(v)
    open(v + "/answers.csv", "w").write("a\n")
    json.dump({"deliverable": "answers.csv", "sha256": "0" * 64}, open(v + "/manifest.json", "w"))
    open(run + "/answers.csv", "w").write("ORIGINAL\n")
    json.dump({"selected_id": "v1"}, open(run + "/selection.json", "w"))
    st = {"run": run, "bundle": BUNDLE, "server": None, "cycle": 1, "max_cycles": 1,
          "worker_session": None, "decision": "", "gate": "", "halted": False, "why": "",
          "last_ok": 0, "rewind_to": 0}
    out = G.deliver_node(st)
    assert out["halted"] and "hashes" in out["why"], out
    assert open(run + "/answers.csv").read() == "ORIGINAL\n"
    assert not os.path.exists(run + "/answers.csv.tmp")
    assert not os.path.exists(run + "/selection.json")
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    assert G.run_python(run) == "python3"
    assert G.make_run_env(run) == run + "/.venv"
    py = G.run_python(run)
    assert py == run + "/.venv/bin/python" and os.path.isfile(py), py
    open(run + "/.venv/installed-marker", "w").write("x")
    was = os.stat(run + "/.venv/pyvenv.cfg").st_mtime_ns
    assert G.make_run_env(run) == run + "/.venv"
    assert os.stat(run + "/.venv/pyvenv.cfg").st_mtime_ns == was
    assert os.path.isfile(run + "/.venv/installed-marker")
    s = Stub(run)
    out = drive(s, run, 1)
    assert not out["halted"], out["why"]
    p1 = s.worker_prompts[1]
    assert "./.venv/bin/pip" in p1 and "./.venv/bin/python" in p1, p1[-300:]
    assert "/tmp" in p1, p1[-300:]
    G.record_run_env(run)
    assert os.path.isfile(run + "/environment.txt")
    shutil.rmtree(run)
    run = fresh_run()
    real = G.subprocess.run
    G.subprocess.run = lambda *a, **k: (_ for _ in ()).throw(OSError("no venv here"))
    try:
        assert G.make_run_env(run) is None
    finally:
        G.subprocess.run = real
    assert G.run_python(run) == "python3"
    assert not os.path.exists(run + "/.venv")
    assert "no run environment" in open(run + "/engine.log").read()
    s = Stub(run)
    out = drive(s, run, 1)
    assert not out["halted"], out["why"]
    assert ".venv" not in s.worker_prompts[1]
    G.record_run_env(run)
    assert not os.path.exists(run + "/environment.txt")
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run, blind="same")
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    sel = json.load(open(run + "/selection.json"))
    rows = sel["audit"]
    assert [r["cycle"] for r in rows] == [1, 2], rows
    assert rows[0]["outside_check"] == "no earlier version"
    assert rows[1]["outside_check"] == "same" and rows[1]["best_so_far_moved"] is False, rows[1]
    assert rows[1]["resolver_decided"] == "continue"
    assert rows[0]["self_score"] == 71 and rows[1]["self_score"] == 72, rows
    assert rows[1]["runner_checks"]["changes_were_named"] in ("OK", "REJECT", "CANNOT_TELL")
    md = open(run + "/AUDIT.md").read()
    assert "no improvement over the best so far in cycle(s) 2" in md, md
    assert "| 2 | same | no | continue | 72 |" in md, md
    assert "audit             the outside check saw no improvement in cycle(s) 2" \
        in open(run + "/engine.log").read()
    G.write_audit(run, 1, [dict(rows[0], runner_checks={"a_ok": "OK", "b_no": "REJECT", "c_blind": "CANNOT_TELL"})])
    md = open(run + "/AUDIT.md").read()
    assert "| b_no, c_blind (cannot tell) |" in md and "a_ok" not in md, md
    shutil.rmtree(run)
    run = fresh_run()
    class Adj(Stub):
        def _assessor(self):
            super()._assessor()
            os.makedirs("%s/agentloop/adjudicate" % self.run, exist_ok=True)
            json.dump({"claims": [{"id": "C1", "rule": "supported"},
                                  {"id": "C2", "rule": "contradicted"},
                                  {"id": "C2", "rule": "contradicted"},
                                  {"rule": "Exclude the 308 people because ..."}]},
                      open("%s/agentloop/adjudicate/v%d.json" % (self.run, self.cycle), "w"))
    s = Adj(run)
    out = drive(s, run, 1)
    assert not out["halted"], out["why"]
    assert json.load(open(run + "/selection.json"))["audit"][0]["contradicted_claims"] == ["C2"]
    assert "ruled contradicted: C2" in open(run + "/AUDIT.md").read()
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="prefer_new")
    out = drive(s, run, 2)
    assert not out["halted"] and s.delivered == "v2", (out, s.delivered)
    assert json.load(open(run + "/selection.json"))["audit"][1]["best_so_far_moved"] is True
    assert "no improvement over the best so far" not in open(run + "/AUDIT.md").read()
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run, blind="same")
    out = drive(s, run, 4)
    assert not out["halted"], out["why"]
    assert out["cycle"] == 2, out["cycle"]
    assert "the outside check found no improvement in cycle 2" in open(run + "/engine.log").read()
    assert not os.path.isdir(run + "/agentloop/versions/v3")
    sel = json.load(open(run + "/selection.json"))
    assert sel["cycles_run"] == 2 and sel["cycles_requested"] == 4, sel
    assert sel["stopped_early"] == "the outside check found no improvement (SAME) at cycle 2", sel
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="prefer_new")
    out = drive(s, run, 3)
    assert not out["halted"] and out["cycle"] == 3, out
    assert "found no improvement" not in open(run + "/engine.log").read()
    assert json.load(open(run + "/selection.json"))["stopped_early"] is None
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="same", decisions={2: "raise_bar", 3: "raise_bar"})
    out = drive(s, run, 4)
    assert not out["halted"] and out["cycle"] == 2, out
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="same", open_claims=True)
    out = drive(s, run, 5)
    assert not out["halted"], out["why"]
    assert out["cycle"] == 3, out["cycle"]
    lg = open(run + "/engine.log").read()
    assert "no improvement in cycle 2, but 1 claim(s) are still unsupported (C1): one more cycle" in lg, lg
    assert "no improvement in cycle 3 (the second in a row)" in lg
    assert json.load(open(run + "/selection.json"))["stopped_early"] == \
        "the outside check found no improvement (SAME) at cycle 3"
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="same", adjudicated=False)
    out = drive(s, run, 5)
    assert not out["halted"] and out["cycle"] == 3, out
    assert "the adjudication could not be read" in open(run + "/engine.log").read()
    shutil.rmtree(run)
    run = fresh_run()
    os.makedirs(run + "/agentloop/adjudicate")
    json.dump({"claims": [{"id": "C1", "rule": "insufficient"}, {"id": "C2", "rule": "supported"},
                          {"id": "C1", "rule": "supported"}, {"id": "C2", "rule": "contradicted"},
                          {"rule": "insufficient"}, {"rule": "supported"},
                          {"rule": "Exclude the 308 people because ..."}]},
              open(run + "/agentloop/adjudicate/v1.json", "w"))
    assert G._ruled(run, 1, G.OPEN_RULINGS) == ["C2", "?"], G._ruled(run, 1, G.OPEN_RULINGS)
    assert G._ruled(run, 1) == ["C2"]
    assert G._rulings(run, 2) is None and G._ruled(run, 2, G.OPEN_RULINGS) == []
    open(run + "/agentloop/adjudicate/v3.json", "w").write("{not json")
    assert G._rulings(run, 3) is None
    json.dump({"claims": []}, open(run + "/agentloop/adjudicate/v4.json", "w"))
    assert G._rulings(run, 4) == {}
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="fail")
    out = drive(s, run, 3)
    assert not out["halted"] and out["cycle"] == 3, out
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run, flat=True, reworded=True, blind="prefer_new", decisions={2: "raise_bar"})
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    assert json.load(open(run + "/agentloop/gate/v2.json"))["verdict"] in G.validate.GATE_NO_PROGRESS
    b = json.load(open(G.observe.odir(run) + "/blind/v2.json"))
    assert b["verdict"] == "new" and b["counted"] == "same", b
    assert b["king_after"] == "v1", b
    assert json.load(open(G.observe.odir(run) + "/king.json"))["king"] == "v1"
    assert "says: SAME" in s.resolver_prompts[2] and "rewording is not progress" in s.resolver_prompts[2], \
        s.resolver_prompts[2]
    assert "this is inflation" in s.resolver_prompts[2]
    assert json.load(open(run + "/selection.json"))["audit"][1]["outside_check"] == "same"
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, flat=True, reworded=True, blind="prefer_new", open_claims=True,
             decisions={2: "raise_bar", 3: "raise_bar", 4: "raise_bar"})
    out = drive(s, run, 5)
    assert not out["halted"] and out["cycle"] == 3, out
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, blind="prefer_new")
    out = drive(s, run, 2)
    b = json.load(open(G.observe.odir(run) + "/blind/v2.json"))
    assert b["verdict"] == "new" and b["counted"] == "new" and b["king_after"] == "v2", b
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    for lens in ("judge_correctness", "judge_completeness", "judge_groundedness", "judge_any_new_lens"):
        assert ".venv" not in G.judge_packet(lens, 1, run), lens
    os.makedirs(run + "/" + G.RUN_ENV)
    for lens in ("judge_correctness", "judge_completeness", "judge_groundedness", "judge_any_new_lens"):
        p_ = G.judge_packet(lens, 2, run)
        assert "./%s/bin/python" % G.RUN_ENV in p_, (lens, p_)
        assert "temporary directory" in p_ and "sealed, read-only record" in p_, (lens, p_)
        assert p_.endswith("Return JSON findings with quotes."), p_
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run, blind="prefer_new")
    drive(s, run, 2)
    st = {"run": run, "cycle": 2}
    cpath, gpath = run + "/agentloop/contract.json", run + "/agentloop/gate/v2.json"
    real_gate = G._gate_record
    def under(task_class, verdict):
        c = json.load(open(cpath)); c["task_class"] = task_class
        json.dump(c, open(cpath, "w"))
        G._gate_record = lambda state: (verdict, "")
        try:
            return G._answer_changed(st)
        finally:
            G._gate_record = real_gate
    for tc in ("CHECKABLE", "CRAFT", "MIXED"):
        for v in ("INVALID", "UNAUDITABLE"):
            assert under(tc, v) is False, (tc, v)
        assert under(tc, "NO_DELTA") is False, tc
        assert under(tc, "CONSISTENT_ONLY") is True, tc
    assert under("CHECKABLE", "NO_OUTPUT_DELTA") is False
    assert under("MIXED", "NO_OUTPUT_DELTA") is False
    assert under(None, "NO_OUTPUT_DELTA") is False
    assert under("CRAFT", "NO_OUTPUT_DELTA") is True
    json.dump({**json.load(open(cpath)), "task_class": "CHECKABLE"}, open(cpath, "w"))
    rec = json.load(open(gpath))
    assert rec.get("judged"), rec
    json.dump({**rec, "verdict": "KEPT"}, open(gpath, "w"))
    assert G._gate_record(st)[0] == "KEPT"
    json.dump({**rec, "verdict": "KEPT", "judged": "the bytes before a re-seal"}, open(gpath, "w"))
    assert G._gate_record(st)[0] == rec["verdict"]
    assert json.load(open(gpath))["judged"] == rec["judged"]
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run, unchecked=False)
    out = drive(s, run, 1)
    assert not out["halted"] and out["decision"] == G.NOT_ASKED, out
    assert not any(c.startswith("resolver") for c in s.calls), s.calls
    assert s.calls.count("worker-c1") == 1 and seals(run) == ["v1"], s.calls
    assert not os.path.exists(run + "/agentloop/resolve/v1.json")
    cl = json.load(open(run + "/selection.json"))["closing"]
    assert cl["termination_reason"] == "round_cap" and cl["shipped"] == "v1" and cl["decider"] is None, cl
    assert cl["assessed"] is True and isinstance(cl["concerns"], list) and cl["unchecked"] == 0, cl
    assert "decider not asked" in open(run + "/engine.log").read()
    st = {"run": run, "bundle": BUNDLE, "server": None, "cycle": 1, "max_cycles": 1,
          "decision": G.NOT_ASKED, "halted": False}
    os.rename(run + "/agentloop/assess/v1.json", run + "/agentloop/assess/v1.keep")
    cl = G.closing(st, 1, False)
    assert cl["assessed"] is False and cl["concerns"] is None, cl
    assert cl["integrity"] == {"version": "v1", "read": False, "items": []}, cl
    os.rename(run + "/agentloop/assess/v1.keep", run + "/agentloop/assess/v1.json")
    jf = json.load(open(os.path.join(G.validate.side_dir(run), "judges_v1.json")))[0]
    open(jf, "w").write("not json")
    cl = G.closing(st, 1, False)
    assert cl["unchecked"] is None and cl["unchecked_unread"] == [os.path.basename(jf)], cl
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    out = drive(Stub(run, unchecked=False), run, 1)
    ap = run + "/agentloop/assess/v1.json"
    a = json.load(open(ap))
    os.makedirs(run + "/agentloop/evidence", exist_ok=True)
    open(run + "/agentloop/evidence/src.txt", "w").write("The  sky is\nblue at noon.")
    outside = run.rstrip("/") + ".outside.txt"
    open(outside, "w").write("nothing here")
    a["integrity"] = {"red": True, "items": [
        {"kind": "quote_not_in_source", "item": "q1", "quote": "the sky is green", "source": "agentloop/evidence/src.txt"},
        {"kind": "quote_not_in_source", "item": "q2", "quote": "the sky is blue", "source": "src.txt"},
        {"kind": "path_not_found", "item": "p1", "source": "task.md"},
        {"kind": "path_not_found", "item": "p2", "source": "no/such/file.txt"},
        {"kind": "contradicted_by_source", "item": "c1", "quote": "blue at noon", "source": "src.txt"},
        {"kind": "contradicted_by_source", "item": "c2", "quote": "never said", "source": "src.txt"},
        {"kind": "quote_not_in_source", "item": "q3", "quote": "zzz", "source": "../" + os.path.basename(outside)},
        {"kind": "made_up_kind", "item": "o1"}, "No fabrication demonstrated", None]}
    json.dump(a, open(ap, "w"))
    got = [(i["item"], i["kind"], i["outcome"]) for i in G.integrity_checks(run, 1)["items"]]
    assert got == [("q1", "quote_not_in_source", "held"), ("q2", "quote_not_in_source", "refuted"),
                   ("p1", "path_not_found", "refuted"), ("p2", "path_not_found", "held"),
                   ("c1", "contradicted_by_source", "unresolved"),
                   ("c2", "contradicted_by_source", "refuted"),
                   ("q3", "quote_not_in_source", "unresolved"),
                   ("o1", "other", "unresolved"), ("No fabrication demonstrated", "other", "unresolved"),
                   ("None", "other", "unresolved")], got
    line_ = G._integrity_line(run, 1)
    assert "[REFUTED] path_not_found -- p1" in line_ and "[HELD] quote_not_in_source -- q1" in line_, line_
    assert os.path.exists(os.path.join(G.validate.side_dir(run), "integrity_checks_v1.json"))
    a["integrity"] = {"red": False, "items": []}
    json.dump(a, open(ap, "w"))
    assert G._integrity_line(run, 1) == "The scorer wrote no integrity note."
    os.remove(outside)
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run)
    drive(s, run, 2)
    assert "integrity note" in s.resolver_prompts[1], s.resolver_prompts[1][-400:]
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    out = drive(Stub(run), run, 1)
    cl = json.load(open(run + "/selection.json"))["closing"]
    assert cl["unchecked"] and cl["unchecked"] > 0, cl
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    s = Stub(run)
    out = drive(s, run, 2)
    assert sorted(s.resolver_prompts) == [1, 2], sorted(s.resolver_prompts)
    cl = json.load(open(run + "/selection.json"))["closing"]
    assert cl["termination_reason"] == "round_cap" and cl["decider"] == out["decision"] != G.NOT_ASKED, cl
    shutil.rmtree(run)
    ok += 1

    planted = "import os\nopen(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'RAN'), 'w').close()\n"
    run = fresh_run()
    os.remove(run + "/cyclecheck.py")
    validate.seal_gate(run)
    open(run + "/cyclecheck.py", "w").write(planted)
    validate.seal_gate(run)
    for v in (1, 2):
        os.makedirs("%s/agentloop/versions/v%d" % (run, v))
    assert "was not in the run folder" in validate.gate_trusted(run), validate.gate_trusted(run)
    verdict, note = G._gate({"run": run, "cycle": 2})
    assert verdict == "UNAUDITABLE" and "not run" in note, (verdict, note)
    assert "nothing adopted" in validate.adopt_outputs(run, 2).why
    assert validate.inputs_traceable(run, 2).verdict == validate.CANNOT_TELL
    assert validate.seal_replays(run, 2).verdict != validate.OK
    assert not os.path.exists(run + "/RAN"), "the engine ran a program an agent wrote"
    shutil.rmtree(run)
    ok += 1
    run = fresh_run()
    validate.seal_gate(run)
    assert validate.gate_trusted(run) is None
    open(run + "/cyclecheck.py", "a").write("\n")
    assert "has changed" in validate.gate_trusted(run), validate.gate_trusted(run)
    shutil.rmtree(run)
    ok += 1
    run = fresh_run()
    assert validate.gate_trusted(run) is None
    validate.CONFINED = True
    try:
        assert "no record" in validate.gate_trusted(run), validate.gate_trusted(run)
    finally:
        validate.CONFINED = False
    shutil.rmtree(run)
    ok += 1

    not_run = []
    if G.box.backend():
        run = fresh_run()
        os.makedirs(run + "/.venv/bin")
        fake = run + "/.venv/bin/python"
        open(fake, "w").write("#!/bin/sh\n/bin/ls . >/dev/null 2>&1 || exit 3\necho fake==1.0\n")
        os.chmod(fake, 0o755)
        validate.CONFINED = True
        try:
            G.record_run_env(run)
            assert "fake==1.0" in open(run + "/environment.txt").read(), open(run + "/environment.txt").read()
            open(fake, "w").write("#!/bin/sh\nexit 3\n")
            G.record_run_env(run)
            note = open(run + "/environment.txt").read()
            assert "could not be listed" in note and "installed in" not in note, note
        finally:
            validate.CONFINED = False
        shutil.rmtree(run)
        ok += 1
    else:
        not_run.append("the run's own python listed inside the box (this machine has no sandbox)")

    run = fresh_run()
    s = Stub(run, blind="unknown")
    out = drive(s, run, 3)
    assert not out["halted"] and out["cycle"] == 3, out
    assert "found no improvement" not in open(run + "/engine.log").read()
    assert json.load(open(G.observe.odir(run) + "/blind/v2.json"))["verdict"] == "unknown"
    assert "says: UNKNOWN" in s.resolver_prompts[2] and "this is inflation" not in s.resolver_prompts[2]
    assert "ruler" not in s.resolver_prompts[2] and not os.path.exists(G.observe.odir(run) + "/ruler")
    assert json.load(open(run + "/selection.json"))["stopped_early"] is None
    shutil.rmtree(run)
    ok += 1

    V = G.validate
    run = fresh_run()
    assert V.goal_kept(run, 1).verdict == V.OK
    cp = run + "/agentloop/contract.json"
    con = json.load(open(cp))
    json.dump({**con, "task_asks": ["produce  ANSWERS.csv", "make the answers good"]}, open(cp, "w"))
    r = V.goal_kept(run, 1)
    assert r.verdict == V.REJECT and "1 of 2" in r.why and "make the answers good" in r.why, r
    open(run + "/task.md", "w").write("**Recall:** recall must equal `1.0`. Write\n  `./answers.csv`.\n")
    json.dump({**con, "task_asks": ["recall must equal 1.0", "Write ./answers.csv"]}, open(cp, "w"))
    assert V.goal_kept(run, 1).verdict == V.OK, V.goal_kept(run, 1)
    json.dump({**con, "task_asks": ["recall must equal 0.9"]}, open(cp, "w"))
    assert V.goal_kept(run, 1).verdict == V.REJECT
    for bad in ([], None, "produce answers.csv", [" "]):
        json.dump({**con, "task_asks": bad}, open(cp, "w"))
        assert V.goal_kept(run, 1).verdict == V.REJECT, bad
    open(cp, "w").write("[1, 2")
    assert V.goal_kept(run, 1).verdict == V.REJECT
    shutil.rmtree(run)
    run = fresh_run()
    json.dump({**con, "task_asks": ["a reworded requirement"]}, open(run + "/agentloop/contract.json", "w"))
    s = Stub(run)
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    assert "compared contract.json with task.md" in s.assessor_prompts[1], s.assessor_prompts[1]
    assert "compared contract.json with task.md" in s.resolver_prompts[1]
    assert json.load(open(run + "/agentloop/kernel/v1.json"))["observations"][-2]["check"] == "goal_kept"
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run)
    drive(s, run, 2)
    assert "compared contract.json" not in s.assessor_prompts[1] + s.resolver_prompts[1]
    shutil.rmtree(run)
    ok += 1

    def vs(*rows):
        d = tempfile.mkdtemp()
        os.makedirs(d + "/agentloop/versions/v1")
        json.dump({"vs_simpler": [dict(zip(("measure", "chosen", "simpler", "higher_is_better"), r))
                                  for r in rows]}, open(d + "/agentloop/versions/v1/alternatives.json", "w"))
        return V.beats_simpler(d, 1)
    assert vs(("hit", 0.39, 0.45, True)).verdict == V.REJECT
    assert vs(("err", 1.5, 1.2, False)).verdict == V.REJECT
    r = vs(("err", 1.18, 1.43, False), ("hit", 0.39, 0.45, True))
    assert r.verdict == V.CANNOT_TELL and r.why.startswith(V.TRADEOFF) and "worse on hit" in r.why, r
    assert vs(("err", 1.18, 1.43, False), ("hit", 0.5, 0.45, True)).verdict == V.OK
    assert vs(("err", 1.2, 1.2, False)).verdict == V.OK
    for junk in ((("hit", float("nan"), 0.4, True),), (("hit", True, 0.4, True),),
                 (("hit", "0.3", 0.4, True),), (("hit", 0.3, 0.4, "yes"),), ()):
        r = vs(*junk)
        assert r.verdict == V.CANNOT_TELL and not r.why.startswith(V.TRADEOFF), (junk, r)
    d = tempfile.mkdtemp()
    assert V.beats_simpler(d, 1).verdict == V.CANNOT_TELL

    class Loser(Stub):
        rows = [{"measure": "hit", "chosen": 0.39, "simpler": 0.45, "higher_is_better": True}]

        def _worker(self):
            super()._worker()
            json.dump({"how_measured": "m", "vs_simpler": self.rows,
                       "candidates": [{"name": "simple", "result": "r", "chosen": False},
                                      {"name": "ours", "result": "r", "chosen": True}]},
                      open("%s/agentloop/versions/v%d/alternatives.json" % (self.run, self.cycle), "w"))
    run = fresh_run()
    s = Loser(run, blind="same")
    out = drive(s, run, 4)
    assert not out["halted"] and out["cycle"] == 4, out
    lg = open(run + "/engine.log").read()
    assert "still loses to its simpler alternative: one more cycle" in lg
    for p in (s.assessor_prompts[1], s.resolver_prompts[1], s.resolver_prompts[2]):
        assert "LOSES: this is never minor" in p and "worse than its simpler alternative on hit" in p, p
    shutil.rmtree(run)
    run = fresh_run()
    s = Loser(run, blind="same")
    s.rows = [{"measure": "hit", "chosen": 0.5, "simpler": 0.45, "higher_is_better": True}]
    out = drive(s, run, 4)
    assert not out["halted"] and out["cycle"] == 2, out
    assert "LOSES" not in s.assessor_prompts[1] + s.resolver_prompts[2]
    shutil.rmtree(run)
    run = fresh_run()
    s = Loser(run, blind="same")
    s.rows = Loser.rows + [{"measure": "err", "chosen": 1.1, "simpler": 1.4, "higher_is_better": False}]
    out = drive(s, run, 4)
    assert out["cycle"] == 2 and "TRADE-OFF" in s.assessor_prompts[1] and "LOSES" not in s.assessor_prompts[1]
    shutil.rmtree(run)
    ok += 1

    class _Clock:
        now = 0.0
        def time(self):
            return self.now
        def __getattr__(self, name):
            return getattr(time, name)
    import time
    clock, real_time = _Clock(), G.time

    def timed(s):
        def call(*a, **k):
            clock.now += 600
            return s(*a, **k)
        return call
    G.time = clock
    try:
        for limit_min, want in ((100, ["v1"]), (10000, ["v1", "v2", "v3"])):
            run = fresh_run(); s = Stub(run)
            clock.now = 0.0
            G._CLOCK.update(cycle_start=None, longest=0.0, stopped_at=0)
            G.dispatch.DEADLINE = limit_min * 60
            out = drive(timed(s), run, 3)
            assert not out["halted"], out["why"]
            assert seals(run) == want, (limit_min, seals(run))
            sel = json.load(open(run + "/selection.json"))
            assert sel["selected_id"] == want[-1], sel
            assert ("time limit" in json.dumps(sel)) == (len(want) == 1), sel
    finally:
        G.time, G.dispatch.DEADLINE = real_time, None
        G._CLOCK.update(cycle_start=None, longest=0.0, stopped_at=0)
    ok += 1

    run = fresh_run()
    s = Stub(run, blind="prefer_king", open_claims=True)
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and s.delivered == "v1" and sel["selected_id"] == "v1", sel
    assert sel["cycles_run"] == out["cycle"] and "best version so far" in sel["basis"], sel
    assert sel["closing"]["shipped"] == "v1" and "Shipped: v1." in open(run + "/AUDIT.md").read()
    assert open(run + "/answers.csv", "rb").read() == open(run + "/agentloop/versions/v1/answers.csv", "rb").read()
    json.dump({"king": "v3"}, open(G.observe.odir(run) + "/king.json", "w"))
    real = dispatch.run_agent
    G.dispatch.run_agent = s
    try:
        G.deliver_node({**out, "halted": True, "why": "stopped inside cycle 3", "last_ok": 2})
    finally:
        G.dispatch.run_agent = real
    sel = json.load(open(run + "/selection.json"))
    assert sel["selected_id"] == "v2" and sel["cycles_run"] == 2, sel
    shutil.rmtree(run)
    ok += 1

    run = fresh_run()
    ask = "audit the dimension tables for unit mismatches and duplicate keys"
    s = Stub(run, grade=True, fix={1: ask, 2: ask, 3: "something else entirely"})
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    p1, p2, p3 = (s.resolver_prompts[c] for c in (1, 2, 3))
    assert "cycle 1 of at most 3" in p1 and "ledger.md" not in p1 and "last_fix_verdict" not in p1, p1
    assert "cycle 2 of at most 3" in p2 and "LEDGER, written by the runner" in p2 and "cycle 1: version v1" in p2, p2
    assert "./agentloop/resolve/" in p2 and "last_fix_verdict" in p2, p2
    assert "no judged cycle follows it" in p3 and "no judged cycle follows it" not in p2, p3
    assert "one worker turn, read once by the judges" in p3, p3
    led = open(G.ledger.path_of(run)).read()
    assert not os.path.exists(run + "/agentloop/ledger.md"), "the ledger is beside the run, out of the panel's reach"
    assert "cycle 1: version v1" in led and "cycle 2: version v2" in led and "cycle 3:" not in led, led
    assert ask[:30] in led and "worker report for cycle 1" in led, led
    assert "gate " in led and "outside check" in led and "built on v1:" in led, led
    assert "your verdict on the ask before it: confounded" in led, led
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, grade=False, fix={1: ask})
    out = drive(s, run, 3)
    assert not out["halted"] and seals(run) == ["v1", "v2", "v3"], out
    assert "did not grade its last ask" in open(run + "/engine.log").read()
    assert "not given" in open(G.ledger.path_of(run)).read()
    shutil.rmtree(run)
    ok += 1
    class LateFail(Stub):
        def __call__(self, agent, prompt, **kw):
            out = super().__call__(agent, prompt, **kw)
            if os.path.basename(agent) == self.late and os.path.exists(
                    "%s/agentloop/assess/%s_v%d.json" % (self.run, self.late, self.cycle)):
                raise dispatch.AgentFailed("the turn did not complete; the terminal event was lost")
            return out
    run = fresh_run()
    s = LateFail(run); s.late = "judge_correctness"
    out = drive(s, run, 2)
    assert not out["halted"], out["why"]
    assert open(run + "/engine.log").read().count("answer is on disk: kept") == 2
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, fail_on={"judge_correctness"})
    assert drive(s, run, 2)["halted"]
    shutil.rmtree(run)
    ok += 1
    ask = "add the rows the last panel named, with receipts"
    run = fresh_run()
    s = Stub(run, fix={1: ask, 2: ask, 3: ask})
    out = drive(s, run, 3)
    assert not out["halted"], out["why"]
    sel = json.load(open(run + "/selection.json"))
    ct = sel["closing_turn"]
    assert seals(run) == ["v1", "v2", "v3", "v4"] and sel["selected_id"] == "v4", (seals(run), sel["selected_id"])
    assert ct["attempted"] and ct["shipped"] and ct["judged"] is True and ct["critical_or_major"] == 0 and ct["built_on"] == "v3", ct
    assert ct["gate_verdict"] in G.CLOSING_OK and sel["cycles_run"] == 3, (ct, sel["cycles_run"])
    assert sel["closing"]["shipped"] == "v4" and sel["closing"]["shipped_assessed"] is False, sel["closing"]
    assert "read once by the judges" in sel["basis"], sel["basis"]
    assert "worker-c4" in s.calls and not any(c in s.calls for c in ("assessor-c4", "resolver-c4", "blind-c4")), s.calls
    assert {c[1] for c in s.judge_calls if c[0] == 4} == set(G.judges_of(BUNDLE)), "every judge reads the closing version"
    assert "CLOSING turn" in s.worker_prompts[4] and "CLOSING turn" not in s.worker_prompts[3], s.worker_prompts
    assert len(set(s.worker_sessions)) == 2 and s.worker_sessions[1:] == [s.worker_sessions[1]] * 3, s.worker_sessions
    assert open(run + "/answers.csv").read() == open(run + "/agentloop/versions/v4/answers.csv").read()
    shutil.rmtree(run)
    run = fresh_run()
    real_ok = G.CLOSING_OK
    G.CLOSING_OK = ()
    try:
        out = drive(Stub(run, fix={1: ask, 2: ask, 3: ask}), run, 3)
    finally:
        G.CLOSING_OK = real_ok
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and sel["selected_id"] == "v3" and not sel["closing_turn"]["shipped"], sel
    assert sel["closing_turn"]["fallback_reason"].startswith("the gate said"), sel["closing_turn"]
    assert seals(run) == ["v1", "v2", "v3"], "the refused closing version is set aside, not left as a version"
    shutil.rmtree(run)
    class Written(Stub):
        def _worker(self):
            super()._worker()
            v = "%s/agentloop/versions/v%d" % (self.run, self.cycle)
            json.dump({"kind": "written"}, open(v + "/rule.json", "w"))
            os.remove(v + "/inputs.json")
    run = fresh_run()
    cpath = run + "/agentloop/contract.json"
    json.dump({**json.load(open(cpath)), "task_class": "CRAFT"}, open(cpath, "w"))
    s = Written(run, fix={1: ask, 2: ask, 3: ask})
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    ct = sel["closing_turn"]
    assert not out["halted"] and ct["gate_verdict"] == "JUDGE_ONLY", (out["why"], ct)
    assert ct["judged"] is True and ct["shipped"] and sel["selected_id"] == "v4", ct
    assert {c[1] for c in s.judge_calls if c[0] == 4} == set(G.judges_of(BUNDLE)), "every judge reads the closing version"
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, fix={1: ask, 2: ask, 3: ask}, severity="major", settle="fixed")
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and sel["selected_id"] == "v3" and seals(run) == ["v1", "v2", "v3"], (out["why"], sel["selected_id"])
    assert sel["closing_turn"]["judged"] and sel["closing_turn"]["fallback_reason"].startswith("its judges raised 1 critical"), sel["closing_turn"]
    assert "must_settle_v1.json" in s.worker_prompts[2] and "must_settle" not in s.worker_prompts[1], s.worker_prompts[2]
    assert json.load(open(run + "/agentloop/assess/must_settle_v1.json"))[0]["ref"] == "correctness#1"
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, flat=True, fix={1: ask, 2: ask, 3: ask}, decisions={2: "raise_bar", 3: "raise_bar"})
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    ct = sel["closing_turn"]
    assert not out["halted"] and not ct["attempted"], (out["why"], ct)
    assert "changed nothing the gate counts" in ct["skipped"], ct
    assert "worker-c4" not in s.calls, s.calls
    shutil.rmtree(run)
    class WrittenFlat(Stub):
        def _worker(self):
            super()._worker()
            v = "%s/agentloop/versions/v%d" % (self.run, self.cycle)
            json.dump({"kind": "written"}, open(v + "/rule.json", "w"))
            os.remove(v + "/inputs.json")
    run = fresh_run()
    cpath = run + "/agentloop/contract.json"
    json.dump({**json.load(open(cpath)), "task_class": "CRAFT"}, open(cpath, "w"))
    s = WrittenFlat(run, flat=True, fix={1: ask, 2: ask, 3: ask}, decisions={2: "raise_bar", 3: "raise_bar"})
    out = drive(s, run, 3)
    ct = json.load(open(run + "/selection.json"))["closing_turn"]
    assert not out["halted"] and not ct["attempted"] and "changed nothing the gate counts" in ct["skipped"], (out["why"], ct)
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, fix={1: ask, 2: ask, 3: ask})
    out = drive(s, run, 3, closing_enabled=False)
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and seals(run) == ["v1", "v2", "v3"] and sel["selected_id"] == "v3", (seals(run), sel["selected_id"])
    assert sel["closing_enabled"] is False and "--no-closing" in sel["closing_turn"]["skipped"], sel
    assert "worker-c4" not in s.calls and "may carry out" not in s.resolver_prompts[3] and "nothing acts on your fix_first" in s.resolver_prompts[3], s.resolver_prompts[3]
    shutil.rmtree(run)
    for settle, sev, halts in ((None, "major", True), ("bare", "critical", True), ("disproved", "major", False), (None, "minor", False)):
        run = fresh_run()
        s = Stub(run, severity=sev, settle=settle)
        out = drive(s, run, 2)
        assert bool(out["halted"]) is halts, (settle, sev, out["why"])
        if halts:
            assert "not settled" in out["why"] and s.calls.count("worker-c2") == 2, (out["why"], s.calls)
            assert json.load(open(run + "/selection.json"))["selected_id"] == "v1"
        shutil.rmtree(run)
    run = fresh_run()
    open(run + "/a.txt", "w").write("alpha " * 40); open(run + "/b.txt", "w").write("beta " * 40)
    real_share = G.JUDGE_SHARE
    G.JUDGE_SHARE = 60
    try:
        s = Stub(run)
        out = drive(s, run, 2)
    finally:
        G.JUDGE_SHARE = real_share
    assert not out["halted"], out["why"]
    for c in (1, 2):
        mine = [p for cc, w, p, _ in s.judge_calls if cc == c]
        assert len(mine) == 6 and sum("YOUR SHARE: ./a.txt." in p for p in mine) == 3 \
            and sum("YOUR SHARE: ./b.txt." in p for p in mine) == 3, (c, len(mine))
        assert all("one of 2 judges" in p and "/assess/split/" in p for p in mine), mine[0]
        got = json.load(open("%s/agentloop/assess/judge_correctness_v%d.json" % (run, c)))
        assert [f["ref"] for f in got["findings"]] == ["correctness#1", "correctness#2"], got["findings"]
        assert got["could_not_check"][0].startswith("a.txt: ") and got["lens"] == "correctness", got
    shutil.rmtree(run)
    run = fresh_run()
    open(run + "/a.txt", "w").write("alpha " * 40)
    s = Stub(run)
    out = drive(s, run, 1)
    assert not out["halted"] and len(s.judge_calls) == 3 and not any("YOUR SHARE" in p for _, _, p, _ in s.judge_calls), s.judge_calls
    assert not os.path.isdir(run + "/agentloop/assess/split")
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, decisions={2: "stop"}, fix={1: ask, 2: ask})
    out = drive(s, run, 3)
    assert not out["halted"] and seals(run) == ["v1", "v2"] and "worker-c3" not in s.calls, (seals(run), s.calls)
    assert "stop" in json.load(open(run + "/selection.json"))["closing_turn"]["skipped"]
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, fix={1: ask})
    out = drive(s, run, 3)
    assert not out["halted"] and seals(run) == ["v1", "v2", "v3"], seals(run)
    assert "no fix_first" in json.load(open(run + "/selection.json"))["closing_turn"]["skipped"]
    shutil.rmtree(run)
    run = fresh_run()
    os.makedirs(run + "/agentloop/resolve", exist_ok=True)
    json.dump({"decision": "continue", "fix_first": ask}, open(run + "/agentloop/resolve/v3.json", "w"))
    st = {"halted": False, "cycle": 3, "run": run, "decision": "continue"}
    assert G._closing_why_not(st) is None
    assert "halted" in G._closing_why_not({**st, "halted": True})
    assert "stop" in G._closing_why_not({**st, "decision": "stop"})
    assert "stop" in G._closing_why_not({**st, "decision": G.NOT_ASKED})
    real_dl, real_wl = dispatch.DEADLINE, G._CLOCK["worker_longest"]
    dispatch.DEADLINE, G._CLOCK["worker_longest"] = time.time() + 5, 600.0
    try:
        assert "time limit" in G._closing_why_not(st)
    finally:
        dispatch.DEADLINE, G._CLOCK["worker_longest"] = real_dl, real_wl
    shutil.rmtree(run)
    run = fresh_run()
    s = Stub(run, decisions={3: "rewind"}, fix={3: ask})
    s.rewind_target = "v1"
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and sel["selected_id"] == "v4", (out["why"], sel["selected_id"])
    assert validate.parent_of(run, 4) == 1 and sel["closing_turn"]["built_on"] == "v1", sel["closing_turn"]
    shutil.rmtree(run)
    class ClosingFails(Stub):
        def __call__(self, agent, prompt, **kw):
            if "CLOSING turn" in prompt:
                raise dispatch.AgentFailed("stub was told to fail the closing turn")
            return super().__call__(agent, prompt, **kw)
    run = fresh_run()
    s = ClosingFails(run, fix={3: ask})
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and sel["selected_id"] == "v3" and sel["cycles_run"] == 3, (out["why"], sel)
    assert sel["closing_turn"]["fallback_reason"].startswith("the closing turn halted"), sel["closing_turn"]
    assert seals(run) == ["v1", "v2", "v3"], seals(run)
    shutil.rmtree(run)
    class ClosingFlat(Stub):
        def _worker(self):
            self.flat = self.cycle == 4
            super()._worker()
    run = fresh_run()
    s = ClosingFlat(run, fix={3: ask})
    out = drive(s, run, 3)
    sel = json.load(open(run + "/selection.json"))
    assert not out["halted"] and sel["selected_id"] == "v3", (out["why"], sel["selected_id"])
    assert sel["closing_turn"]["gate_verdict"] not in G.CLOSING_OK, sel["closing_turn"]
    shutil.rmtree(run)
    ok += 1
    print("graph mechanics %d/%d passed — "
          "clean run, resume, stop, cap, worker fail, panel fail, lost finding, "
          "resolver fail, "
          "no session, no seal, gate authority, quality-is-not-a-halt, "
          "the best so far is what ships, observe-only anchor + blind check, "
          "what the panel could not check, what the outside verdict rests on"
          % (ok, ok))
    for what in not_run:
        print("NOT RUN on this machine: %s" % what)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
