"""One arm of the dynamic-judges test. usage: dyn_arm_mw.py <A|B|D|F|N|S> <run dir> [--dry]
(dyn_arm_mw.py is dyn_arm.py plus arm B. B: the engine's worker makes v1, then the same worker session gets one fixed self-check turn and seals v2; no judges, assessor, outside check or resolver.)
A: the engine's own judging. S: one plain agent, one pass (no engine rulebook). N: the same as A, with --no-closing (exactly MAXC judged cycles at most). D: judging shaped by size, with a coverage list. F: a fresh first draft only, then stop.
The engine is imported unchanged;
only graph.judges_node (and the two start hooks) are replaced, in this process only.
Env: ENGINE (engine folder, default ~/PANEL/engines/Panel_JBI), MAXC (cycle cap, default 4), EXECUTOR (role map file)."""
import gzip, json, os, re, sqlite3, sys
from concurrent.futures import ThreadPoolExecutor
REPO = os.path.expanduser(os.environ.get("ENGINE", "~/PANEL/engines/Panel_JBI"))
sys.path.insert(0, REPO); sys.path.insert(0, REPO + "/engine")
import graph, dispatch, validate, observe  # noqa: E402

arm, run = sys.argv[1], os.path.abspath(sys.argv[2])
DRY = "--dry" in sys.argv
B = 131072 // 2                     # half the judge context window, in tokens; not tuned
GUARD_USD = 6.0
DB = os.path.expanduser("~/.omnigent/chat.db")
_worker, _anchor, _judges = graph.worker_node, graph.anchor_node, graph.judges_node
COVERED = set()


def anchor_node(state):
    if os.path.exists(os.path.join(validate.side_dir(state["run"]), "anchor.json")):
        graph.log(state, "--- OBSERVE : ANCHOR --- (kept from the shared start)"); return state
    return _anchor(state)


def worker_node(state):
    if state["cycle"] == 1 and os.path.isdir("%s/panel/versions/v1" % state["run"]):
        graph.log(state, "=== cycle 1 : WORKER === (shared starting draft v1 reused)"); return state
    return _worker(state)


def files_under(names):
    out = []
    for name in names:
        p = os.path.join(run, name)
        out += (sorted(os.path.relpath(os.path.join(d, f), run) for d, _, fs in os.walk(p) for f in fs) if os.path.isdir(p)
                else [name] if os.path.isfile(p) else [])
    return out


def units():
    """What a judge must read besides the answer: the task's input files, else what the worker gathered."""
    return files_under(observe.task_inputs(run)) or files_under(["panel/evidence"])


def tokens(f):
    p = os.path.join(run, f)
    try: n = len(gzip.open(p).read()) if p.endswith(".gz") else os.path.getsize(p)
    except OSError: n = os.path.getsize(p)
    return n // 4


def pack(us):
    groups, cur, size = [], [], 0
    for u in us:                                    # first fit, in name order: deterministic
        t = tokens(u)
        if t > B: groups.append([u]); continue
        if cur and size + t > B: groups.append(cur); cur, size = [], 0
        cur.append(u); size += t
    return groups + ([cur] if cur else [])


def tool_text(sess):
    try:
        db = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
        rows = db.execute("select data from conversation_items where conversation_id=? and type=2", (bytes.fromhex(sess),)).fetchall()
        return " ".join(str(json.loads(d).get("arguments")) for (d,) in rows)
    except Exception:
        return ""


def spent():
    try:
        import zstandard
        db = sqlite3.connect("file:%s?mode=ro" % DB, uri=True); tot = 0.0
        for (u,) in db.execute("select session_usage from omnigent_conversation_metadata where workspace=?", (run,)):
            if not u: continue
            b = bytes(u)
            tot += json.loads(zstandard.ZstdDecompressor().decompress(b[b.find(bytes.fromhex("28b52ffd")):], max_output_size=1 << 24)).get("total_cost_usd") or 0
        return tot
    except Exception:
        return 0.0


def dynamic_judges_node(state):
    n = state["cycle"]
    groups = pack([u for u in units() if u not in COVERED])
    cost = spent()
    if len(groups) < 2 or cost >= GUARD_USD:
        graph.log(state, "--- cycle %d : DYNAMIC -> the engine's own judging (%d group(s) of unread units; arm cost so far $%.2f) ---" % (n, len(groups), cost))
        return _judges(state)
    names = graph.judges_of(state["bundle"])
    graph.log(state, "--- cycle %d : JUDGES (dynamic: %d groups x %d lenses; group size limit %d tokens) ---" % (n, len(groups), len(names), B))
    for i, g in enumerate(groups): graph.log(state, "    group %d: %s" % (i, ", ".join("%s (%d tok)" % (u, tokens(u)) for u in g)))
    os.makedirs("%s/panel/assess/split" % run, exist_ok=True)
    jobs = []
    for name in names:
        pk = graph.judge_packet(name, n, run)
        m = re.search(r" Task inputs \(the files the task gave; you may open and quote them\): [^.]*(?:\./[^ ]*)*\.", pk)
        std = "./panel/assess/%s_v%d.json" % (name, n)
        for i, g in enumerate(groups):
            o = "./panel/assess/split/%s_%d_v%d.json" % (name, i, n)
            line = (" Task inputs (you may open and quote them): %s. You are one of %d judges on this lens; each has its own share of "
                    "the material and the others cover the rest. THESE files are your focus: check the artifact against them fully. "
                    "You may open the other task inputs only to check a fact that spans files." % (", ".join("./" + u for u in g), len(groups)))
            jobs.append((name, g, (pk.replace(m.group(0), line) if m else pk + line).replace(std, o), o))
    if DRY:
        print(jobs[0][2][-900:]); print(len(jobs), "jobs; inputs line replaced:", bool(m)); raise SystemExit(0)

    def go(j):
        name, g, p, o = j; sess = None
        for _ in (1, 2):
            try: _, sess = dispatch.run_agent(os.path.join(state["bundle"], "agents", "assessor", "agents", name), p, cwd=run, server=state["server"])
            except dispatch.AgentFailed: pass
            try:
                if isinstance(json.load(open(os.path.join(run, o))), dict): return (None, sess)
            except (OSError, ValueError): pass
        return ("%s on group %s" % (name, g), sess)
    with ThreadPoolExecutor(max_workers=int(os.environ.get("JUDGES_AT_ONCE", "8"))) as pool: res = list(pool.map(go, jobs))
    missing = [r[0] for r in res if r[0]]
    graph.log(state, "    dynamic judges returned %d of %d%s" % (len(jobs) - len(missing), len(jobs), "; MISSING: " + "; ".join(missing) if missing else ""))
    if missing:                                    # fail closed, as the engine's own judging does: a round with judges missing is not a round
        return graph._halt(state, "%d of %d split judges returned nothing: %s" % (len(missing), len(jobs), "; ".join(missing[:3])))
    seen = " ".join(tool_text(s) for _, s in res if s)
    newly = [u for u in units() if u not in COVERED and os.path.basename(u).split(".")[0] in seen]
    if not seen.strip():                           # this harness saved no tool log: fall back to "the group a judge returned for"
        done = {u for (nm, g, p, o), r in zip(jobs, res) if not r[0] for u in g}
        newly = [u for u in units() if u not in COVERED and u in done]
        graph.log(state, "    coverage: no tool log found for these judges; ticking the groups that returned")
    COVERED.update(newly)
    left = [u for u in units() if u not in COVERED]
    graph.log(state, "    coverage: %d unit(s) ticked from the judges' tool calls; %d still unread%s" % (len(newly), len(left), ": " + ", ".join(left) if left else ""))
    for name in names:                              # plain-code merge: one file per lens, nothing dropped
        merged = {"lens": validate._lens(name), "findings": [], "candidates": [], "could_not_check": [], "overflow": 0, "verdict": ""}
        verdicts = []
        for (nm, g, p, o) in jobs:
            if nm != name: continue
            try: d = json.load(open(os.path.join(run, o)))
            except (OSError, ValueError): continue
            tagf = "+".join(os.path.basename(u) for u in g)
            merged["findings"] += [x for x in d.get("findings") or [] if isinstance(x, dict)]
            merged["candidates"] += d.get("candidates") or []
            merged["could_not_check"] += [("%s: %s" % (tagf, x)) for x in d.get("could_not_check") or []]
            merged["overflow"] += int(d.get("overflow") or 0)
            if d.get("verdict"): verdicts.append("[%s] %s" % (tagf, d["verdict"]))
        merged["verdict"] = " ".join(verdicts)
        json.dump(merged, open("%s/panel/assess/%s_v%d.json" % (run, name, n), "w"), indent=1)
        graph.log(state, "    judge %-18s merged: %d findings, %d leads" % (name, len(merged["findings"]), len(merged["candidates"])))
    validate.stamp_refs(run, n, names)
    return state


graph.anchor_node, graph.worker_node = anchor_node, worker_node
if arm == "D":
    graph.judges_node = dynamic_judges_node
if arm == "F":                                     # first draft only: the run ends where the judges would start
    graph.judges_node = lambda state: graph._halt(state, "first draft only (arm F)")
if arm == "P":                                     # one full round, then stop once v2 is sealed (its judges are not needed to score it)
    graph.judges_node = lambda state: _judges(state) if state["cycle"] < 2 else graph._halt(state, "v2 is sealed (arm P)")
if arm == "B":                                     # matched worker: v1, then ONE self-check turn in the same worker session. Nothing but the worker is ever dispatched
    import hashlib
    # The fixed prompt of the locked plan, section 3. It is the whole cycle 2 instruction: sent as written, also where the engine repeats the instruction inside a nudge.
    HEAD = "Run CYCLE 2 only, then stop and report.\n"
    SELF_CHECK = (HEAD + "No reviewer has looked at your work and there are no review files. Re-read ./task.md. Check your deliverable "
                  "against every requirement, test it where you can, and fix anything wrong. Build on ./panel/versions/v1. Seal as v2. "
                  "If nothing needs fixing, say so and seal the same outputs as v2.")
    ENV_NOTE = "\nIf you write a program, this run has its own Python environment at "      # the engine's own note, kept as in group A
    _send = dispatch.run_agent

    def run_agent(agent, prompt, **kw):
        if os.path.basename(os.path.dirname(os.path.realpath(agent))) in ("agents", "observe"):
            raise dispatch.AgentFailed("group B dispatches the worker only; %s was not called" % os.path.basename(agent))
        a = prompt.find(HEAD)
        if a >= 0:                                 # the engine's cycle 2 instruction: everything from its first line up to the environment note is replaced
            z = prompt.find(ENV_NOTE, a)
            prompt = prompt[:a] + SELF_CHECK + (prompt[z:] if z >= 0 else "")
            if re.search(r"resolver|panel/assess|adjudicate|judges|panel|must_settle", prompt[a:]):
                raise dispatch.AgentFailed("group B: review words are left in the cycle 2 prompt; not sent")
        sent = dispatch._preface(agent) + prompt   # what the agent receives: the engine's tool note, then the prompt
        graph.log(run, "  group B prompt sent (sha256 %s, %d chars):\n%s\n  group B prompt end" % (hashlib.sha256(sent.encode()).hexdigest(), len(sent), sent))
        return _send(agent, prompt, **kw)
    dispatch.run_agent = run_agent

    def after_v1(state):                           # where the judges would start: the engine's own worker step as cycle 2, then the engine's own halt
        out = _worker({**state, "cycle": 2})
        return out if out["halted"] else graph._halt(out, "v2 is sealed (group B: one self-check turn, no review)")
    graph.judges_node = after_v1
if DRY:
    us = units(); print("units:", [(u, tokens(u)) for u in us]); print("groups:", pack(us)); print("spent so far: $%.2f" % spent())
    dynamic_judges_node({"run": run, "bundle": REPO, "server": None, "cycle": 1})
if arm in ("S", "R"):                              # S = the single-pass baseline: one plain agent, no engine rulebook, no review. R = the same agent plus a self-review loop (arm D in the paper)
    import executor_profile, meter  # noqa: E402
    PLAIN = os.path.join(os.path.dirname(os.path.abspath(REPO)), "plain_single")
    NOTE = ("\nIf you write a program, this run has its own Python environment at ./.venv. Install what the task needs "
            "with ./.venv/bin/pip and run your program with ./.venv/bin/python.")
    os.makedirs(validate.side_dir(run), exist_ok=True)
    dispatch.LEDGER = os.path.join(validate.side_dir(run), "sessions.jsonl")
    dispatch.PREFACE_BY_AGENT = dispatch.prefaces_for(executor_profile.agent_harnesses(PLAIN))
    graph.make_run_env(run)
    graph.log(run, "=== plain single pass: bundle %s ===" % PLAIN)
    first_ok = False
    try:
        reply, sess = dispatch.run_agent(PLAIN, "Begin now. Do the task in ./task.md in one pass, then stop and report." + NOTE,
                                         cwd=run, log=lambda m: graph.log(run, "  " + m))
        graph.log(run, "=== finished: single pass, reply %d chars ===" % len(reply or ""))
        first_ok = True
    except dispatch.AgentFailed as exc:
        graph.log(run, "=== finished: FAILED %s ===" % str(exc)[:200])
    if arm == "R" and first_ok:
        # Cost-matched self-review loop. Same plain agent, same working folder, one fixed prompt for every task. Stops when the run's cost reaches
        # D_TARGET dollars (the panel's mean cost on the same benchmark), or after two review rounds in a row that change nothing, or after D_ROUNDS rounds.
        import hashlib
        TARGET, MAXR = float(os.environ.get("D_TARGET") or 0), int(os.environ.get("D_ROUNDS") or 8)
        REVIEW = ("Re-read ./task.md. Check your deliverable against every requirement, test it where you can, and fix anything wrong in place. "
                  "If nothing needs fixing, say so and stop." + NOTE)
        SKIP = {".venv", ".git", "__pycache__", "panel", "runtmp", "node_modules"}

        def fingerprint():
            h = hashlib.sha256()
            for root, dirs, files in os.walk(run):
                dirs[:] = sorted(d for d in dirs if d not in SKIP)
                for f in sorted(files):
                    pth = os.path.join(root, f); rel = os.path.relpath(pth, run)
                    if rel == "engine.log": continue
                    try: size = os.path.getsize(pth)
                    except OSError: continue
                    h.update(("%s|%d|" % (rel, size)).encode())
                    if size <= 50 * 1024 * 1024:           # big inputs are never edited; do not re-read them every round
                        with open(pth, "rb") as fh: h.update(hashlib.sha256(fh.read()).digest())
            return h.hexdigest()

        prev, same, rnd = fingerprint(), 0, 1
        graph.log(run, "=== self-review loop: target $%.2f, at most %d rounds; after round 1 spent $%.2f ===" % (TARGET, MAXR, spent()))
        while rnd < MAXR:
            if TARGET and spent() >= TARGET:
                graph.log(run, "=== self-review stop: cost $%.2f reached target $%.2f ===" % (spent(), TARGET)); break
            rnd += 1
            try:
                dispatch.run_agent(PLAIN, REVIEW, cwd=run, log=lambda m: graph.log(run, "  " + m))
            except dispatch.AgentFailed as exc:
                graph.log(run, "=== self-review round %d FAILED %s ===" % (rnd, str(exc)[:200])); break
            cur = fingerprint(); same = same + 1 if cur == prev else 0; prev = cur
            graph.log(run, "=== self-review round %d done: %s; spent $%.2f ===" % (rnd, "no change" if same else "changed", spent()))
            if same >= 2:
                graph.log(run, "=== self-review stop: two rounds in a row changed nothing ==="); break
        else:
            graph.log(run, "=== self-review stop: reached %d rounds ===" % MAXR)
    graph.report_cost(run)
    raise SystemExit(0)
sys.argv = ["graph.py", "--run", run, "--bundle", REPO, "--max-cycles", os.environ.get("MAXC", "4"), "--max-minutes", "180"]
if arm == "N":                                     # the engine's own judging, no closing turn: at most MAXC judged cycles
    sys.argv += ["--no-closing"]
if os.environ.get("EXECUTOR"): sys.argv += ["--executor", os.environ["EXECUTOR"]]
raise SystemExit(graph.main())
