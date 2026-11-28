"""Score every collected run with the benchmark's own scorer and run the plan's two tests.
usage: ~/miniconda3/bin/python -B run_scripts/score_all.py      (from the matched_worker folder, after collect.sh)
Reads runs/jobs.tsv and runs/<run>/...; writes results/scores_raw.txt, results/runs_table.csv, results/perm_tests.txt.
The scorer (in the paper folder, read only) prints metrics to stdout and writes only to a temp folder; this script never opens labels.
A version counts as sealed only if work.observe/sealed/v<n>.json exists (plan section 4)."""
import csv, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from perm_test import perm

D = Path(__file__).resolve().parent.parent; R = D / "runs"; OUT = D / "results"; STAGE = OUT / "scoring_input"
SCORER = Path.home() / "[study folder]/study2_HAB/scripts/score_hab.py"
OUT.mkdir(exist_ok=True); shutil.rmtree(STAGE, ignore_errors=True); STAGE.mkdir()
rows = []
for k, g, r, job, state, start, end, elapsed, node, cost in csv.reader(open(R / "jobs.tsv"), delimiter="\t"):
    d = R / r; x = dict(pair=k, group=g, run=r, job=job, state=state, start=start, end=end, elapsed=elapsed, node=node)
    sealed = {v: json.load(open(d / f"work.observe/sealed/{v}.json")) for v in ("v1", "v2") if (d / f"work.observe/sealed/{v}.json").exists()}
    files = {}
    for v, rec in sealed.items():
        f = d / f"work/panel/versions/{v}/flagged_rows.csv"
        if f.exists():
            files[v] = f
            x[f"{v}_matches_seal"] = hashlib.sha256(f.read_bytes()).hexdigest() == rec.get("flagged_rows.csv")
    sel = json.load(open(d / "work/selection.json")) if (d / "work/selection.json").exists() else None
    if g == "A" and sel: deliv = sel["selected_id"]
    else: deliv = "v2" if "v2" in sealed else ("v1" if "v1" in sealed else None)      # B rule; also a halted A run's last sealed version
    if deliv not in files: deliv = None
    x.update(v2_sealed="v2" in sealed, delivered=deliv or "none", secondary_version="v2" if "v2" in files else ("v1" if "v1" in files else "none"),
             selection=("yes" if sel else "no") if g == "A" else "n/a")
    out = (d / "run.out").read_text(errors="replace")
    x["worker_turns"] = len(re.findall(r"dispatch \S+/panel(?: \(resume \w+\))?\s*$", out, re.M))
    x["nudges_or_retries_logged"] = len(re.findall(r"nudge|retry|refused by the runner", out, re.I))
    x["halt"] = "; ".join(l.split("HALT:", 1)[1].strip()[:100] for l in out.splitlines() if "HALT:" in l)
    c = json.load(open(d / "work.observe/cost.json")); t = c.get("totals", {})
    x.update(cost_usd=c.get("total_cost_usd"), cost_by_role=json.dumps(c.get("by_agent")), input_tokens=t.get("input_tokens"), output_tokens=t.get("output_tokens"),
             cache_read_tokens=t.get("cache_read_input_tokens"), cache_write_tokens=t.get("cache_creation_input_tokens"))
    h, m, s = map(int, elapsed.split(":")); x["minutes"] = round(h * 60 + m + s / 60, 1)
    for v, f in files.items():
        (STAGE / f"{r}.{v}").mkdir(); shutil.copy(f, STAGE / f"{r}.{v}" / "flagged_rows.csv")
    rows.append(x)

dirs = sorted(str(p) for p in STAGE.iterdir())
res = subprocess.run([sys.executable, "-B", str(SCORER)] + dirs, capture_output=True, text=True, cwd=str(D), env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
(OUT / "scores_raw.txt").write_text(res.stdout + ("\nSTDERR:\n" + res.stderr if res.stderr.strip() else ""))
if res.returncode: sys.exit("scorer failed: " + res.stderr[-800:])
sc = {}
for line in res.stdout.splitlines():
    name, rest = line.split(" ", 1); j, _, tail = rest.partition("} "); m = json.loads(rest[: rest.rindex("}") + 1]); m["verifier_error"] = rest[rest.rindex("}") + 1:].strip(); sc[name] = m
for x in rows:
    for v in ("v1", "v2"):
        x[f"recall_{v}"] = sc.get(f"{x['run']}.{v}", {}).get("recall")
    dm = sc.get(f"{x['run']}.{x['delivered']}")
    x["recall_delivered"] = dm["recall"] if dm else 0.0            # no sealed flagged_rows.csv: recall 0 (section 7)
    sm = sc.get(f"{x['run']}.{x['secondary_version']}")
    x["recall_secondary"] = sm["recall"] if sm else 0.0
    for kx in ("precision", "f1", "n_flagged_rows", "n_pass", "n_clusters", "n_clusters_caught", "per_family_recall", "verifier_error"):
        x[kx] = (json.dumps(dm[kx]) if isinstance(dm[kx], dict) else dm[kx]) if dm else None
with open(OUT / "runs_table.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

lines = []
for label, key in (("PRIMARY: delivered sealed version", "recall_delivered"), ("SECONDARY (no correction for two tests): sealed v2 (v1 if no sealed v2)", "recall_secondary")):
    a = [x[key] for x in rows if x["group"] == "A"]; b = [x[key] for x in rows if x["group"] == "B"]
    ma, mb, cnt, p = perm(a, b)
    verdict = "no clear difference was shown (not evidence that the two are equal)" if p >= 0.05 else ("the panel found more than one self-check turn" if ma > mb else "the self-check turn found more than the panel")
    lines += [label, f"  A: {a}", f"  B: {b}", f"  n_A={len(a)} n_B={len(b)} mean_A={ma:.4f} mean_B={mb:.4f} diff={ma-mb:+.4f} splits={cnt} p={p:.6f}", f"  reading under section 5: {verdict}", ""]
for g in "AB":
    gr = [x for x in rows if x["group"] == g]; mean = lambda k: sum(x[k] or 0 for x in gr) / len(gr)
    lines.append(f"group {g}: n={len(gr)} recall_delivered={mean('recall_delivered'):.4f} recall_v1={mean('recall_v1'):.4f} recall_secondary={mean('recall_secondary'):.4f} precision={mean('precision'):.4f} f1={mean('f1'):.4f} "
                 f"rows_flagged={mean('n_flagged_rows'):.1f} official_pass={sum(x['n_pass'] or 0 for x in gr)} cost_total=${sum(x['cost_usd'] for x in gr):.2f} cost_mean=${mean('cost_usd'):.2f} minutes_mean={mean('minutes'):.1f} "
                 f"worker_turns_mean={mean('worker_turns'):.1f} no_sealed_v2={sum(not x['v2_sealed'] for x in gr)} delivered_v1={sum(x['delivered']=='v1' for x in gr)}")
(OUT / "perm_tests.txt").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
