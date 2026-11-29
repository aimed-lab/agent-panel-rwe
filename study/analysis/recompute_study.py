#!/usr/bin/env python3
"""Recompute the paper's numbers from the released per-run files .

    python3 -B analysis/recompute_study.py      (from the study/ folder; standard library only)

The last line is "PASS: <n> checks ..." when every value recomputed here equals the value quoted in the paper.
Each check carries the quoted value in its own line (the third argument of ok), so the script needs no manuscript file.
It reads only files under study/records/ and the loaders of analysis/make_figures.py (matplotlib is not needed).

What this script is. The authors keep a longer script that also reads the manuscript text and a few files that are not
released. This version was made from it by one mechanical rule: a statement was removed when it reads a file that is
not in this folder, or uses a value that came from such a file. Every other line is unchanged. The count of removed
checks, by the missing file, is printed before the last line and stored in NOT_HERE below.

Hand edits (three), each keeping the numeric part of a check whose other part needed a missing file:
  1. The ten RWE-1 errors of the judges' model alone are computed here as |ln(HR / 0.70)| from the submitted answers
     (released). The full script reads them from the scoring note of 27 November 2026 and checks they equal this formula.
  2. One check added beside it: none of those ten intervals contains 0.70, from the submitted limits.
  3. A block "release additions" at the end repeats six numeric checks without the manuscript sentence they also tested.

What this script cannot recompute, and why:
  - Scores themselves (audit recall and precision, text-to-SQL reliability scores, the pilot's AUC). They are read from
    the scorers' output files. Re-scoring needs the benchmark data and the protected reference labels, which are not here.
  - RWE-1 errors, interval coverage and "artifact avoided" flags as scored. They are read from the returned score sheets
    (scored by the first author with the benchmark author's evaluator); the evaluator, generator and reference analysis are not released. Where the script holds
    the submitted answers, it also recomputes the error as |ln(HR / 0.70)|.
  - Costs and times. They are read from the cost records and logs written during the runs, and summed here.
  - Cell-by-cell comparisons of the printed tables with the records, sentence checks, word counts. These need the
    manuscript text. The recomputed values are printed, so a reader can compare them with the tables of the paper.
  - Checks that read the selection functions of the private framework source, which is not released.
  - The items the script lists itself under "not recomputed from a record".
Labels such as V7 or V12 in the comments name the draft in which a check was added; they have no other meaning.
"""

FULL = 792                 # checks in the authors' full script
NOT_HERE = {
    "the scoring note of 27 November 2026 for the judges' model alone (not released)": 10,
    "manuscript or cover-letter text (not released; a reader checks the numbers against the published paper)": 389,
    "internal review notes (not released)": 1,
    "the private framework source (excluded from the release)": 2,
    "the drawing script of Figure 1 (a wording check; no number)": 1
}

import csv, glob, itertools, json, math, os, random, re, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(os.path.dirname(HERE), "records", "")       # the released records
try:
    import matplotlib                                        # only make_figures.py draws; here its loaders are reused
except ImportError:
    from unittest import mock
    sys.modules.update({m: mock.MagicMock() for m in ("matplotlib", "matplotlib.pyplot", "matplotlib.patches")})
sys.path.insert(0, HERE)
import make_figures as mf

CHECKS = []


def ok(name, got, want, tol=0.0):
    """Record one comparison of a recomputed value with the value quoted in the manuscript."""
    good = abs(got - want) <= tol + 1e-9 if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    CHECKS.append((name, got, want, good))
    if not good:
        print("  MISMATCH", name, "recomputed", got, "manuscript", want)


def perm(x, y):
    """Exact two-sample permutation test on mean(x) - mean(y): (diff, p x>=, p x<=, p two-sided)."""
    pool, n, tot = x + y, len(x), sum(x) + sum(y)
    obs = sum(x) / n - sum(y) / len(y)
    ge = le = two = N = 0
    for c in itertools.combinations(range(len(pool)), n):
        s = sum(pool[i] for i in c); d = s / n - (tot - s) / len(y); N += 1
        ge += d >= obs - 1e-12; le += d <= obs + 1e-12; two += abs(d) >= abs(obs) - 1e-12
    return obs, ge / N, le / N, two / N


def boot(x, y, seed=20261123, n=10000):
    r = random.Random(seed)
    ds = sorted(st.mean(r.choices(x, k=len(x))) - st.mean(r.choices(y, k=len(y))) for _ in range(n))
    return ds[int(.025 * n)], ds[int(.975 * n) - 1]


def holm(ps):
    out, run = {}, 0
    for i, (p, k) in enumerate(sorted((p, k) for k, p in ps.items())):
        run = max(run, min(1, p * (len(ps) - i))); out[k] = run
    return out


def lines(f):
    return {l.split(" ", 1)[0]: json.loads(l[l.index("{"):l.rindex("}") + 1]) for l in open(B + f) if "{" in l}


# RWE-1
mapped = list(csv.DictReader(open(B + "study/results/scores_mapped.csv")))
rw = {a: [float(r["abs_log_hr_error"]) for r in mapped if r["arm"] == a] for a in "ABC"}
ref = {round(float(r["delivered_hr"]) * math.exp(float(r["abs_log_hr_error"])), 4) for r in mapped} | \
      {round(float(r["delivered_hr"]) * math.exp(-float(r["abs_log_hr_error"])), 4) for r in mapped}
D_hr = [json.load(open(f))["hazard_ratio"] for f in sorted(glob.glob(B + "armD/rwe1_answers/d*.json"))]
rw["D"] = [abs(math.log(h / 0.70)) for h in D_hr]
sheet = list(csv.DictReader(open(B + "crossvendor/scores_author_L_v2_rwe1_raw.csv")))
ans = {r["answer_id"]: r for r in csv.DictReader(open(B + "crossvendor/for_author_L_v2_drag_this/to_score_L_v2.csv"))}
L = [float(r["abs_log_hr_error"]) for r in sheet]
hrs = [float(ans[r["answer_id"]]["hazard_ratio"]) for r in sheet]
# the sheet must fit the submitted answers: same ids, error = |ln(HR/0.70)|, interval flag consistent, not arm D's sheet
assert sorted(ans) == sorted(r["answer_id"] for r in sheet) and len(sheet) == 10
assert 0.7 in ref, "0.70 is not a reference consistent with the 30 scored stage-1 runs"
for r in sheet:
    a = ans[r["answer_id"]]
    assert abs(float(r["abs_log_hr_error"]) - abs(math.log(float(a["hazard_ratio"]) / 0.70))) < 1e-9, r
    assert (float(a["ci_low"]) <= 0.70 <= float(a["ci_high"])) == (r["ci_contains_true_value"] == "yes"), r
assert sorted(L) != sorted(rw["D"])
print("RWE-1 means", {a: round(st.mean(v), 4) for a, v in rw.items()}, "L", round(st.mean(L), 4), "range", round(min(L), 3), round(max(L), 3),
      "median", round(st.median(L), 4), "sd", round(st.stdev(L), 4))
print("  L hazard ratios", sorted(hrs), "distinct", len(set(hrs)), "| CI holds 0.70:", sum(r["ci_contains_true_value"] == "yes" for r in sheet),
      "| trap avoided:", sum(r["known_trap_avoided"] == "yes" for r in sheet), "| errors >= 0.30:", sum(e >= 0.30 for e in L))
r = perm(L, rw["A"]); res1, res2 = {"RWE-1": r[2]}, {"RWE-1": r[3]}
print("  L-A", round(r[0], 4), "one-sided", r[2], "two-sided", r[3], "boot", [round(v, 3) for v in boot(L, rw["A"])],
      "| L-C", round(st.mean(L) - st.mean(rw["C"]), 4), "boot", [round(v, 3) for v in boot(L, rw["C"])])
rb = perm(L, rw["B"]); print("  L-B", round(rb[0], 4), "two-sided p", round(rb[3], 4), "| trapped runs (error >= 0.30)", {a: sum(e >= 0.30 for e in v) for a, v in rw.items()})
# sensitivity: one value per distinct delivered answer; and the least favourable single answer repeated ten times
uniq = sorted({round(e, 6) for e in L})
print("  sensitivity: distinct errors", [round(u, 3) for u in uniq], "mean of distinct", round(st.mean(uniq), 4), "worst answer", round(max(L), 4),
      "| A runs below worst L:", sum(a < max(L) for a in rw["A"]), "of", len(rw["A"]))
ru = perm(uniq, rw["A"]); print("  distinct-answers-only vs A: diff", round(ru[0], 4), "one-sided p", round(ru[2], 5), "n", len(uniq))

# HAB
hab = lines("study2_HAB/results/scores_raw.txt"); hab.update(lines("study2_HAB/results/scores_raw_ext.txt"))
hb = {a: [v["recall"] for k, v in hab.items() if k[0] == a.lower()] for a in "ABC"}
Li = lines("crossvendor/scores_L_interim_2026-11-24.txt")
Lh = [v["recall"] for k, v in Li.items() if k.startswith("hab")]
Ls = [v["accuracy0"] for k, v in Li.items() if k.startswith("sql")]
r = perm(Lh, hb["A"]); res1["HAB"], res2["HAB"] = r[1], r[3]
print("HAB L", round(st.mean(Lh), 4), len(Lh), "A", round(st.mean(hb["A"]), 4), "C", round(st.mean(hb["C"]), 4), "diff", round(r[0], 4), "one", r[1], "two", r[3])
# EHRSQL
e1 = {r["run"]: float(r["accuracy0"]) for r in csv.DictReader(open(B + "study3_EHRSQL/results/EHRSQL_runs.csv"))}
ext = lines("study3_EHRSQL/results/scores_raw_ext.txt")
A0 = [v for k, v in e1.items() if k[0] == "a"] + [v["accuracy0"] for k, v in ext.items() if k[0] == "a"]
r = perm(Ls, A0); res1["EHRSQL"], res2["EHRSQL"] = r[1], r[3]
print("EHRSQL L", st.mean(Ls), len(Ls), "A", st.mean(A0), len(A0), "diff", round(r[0], 2), "one", r[1], "two", r[3])
print("Holm one-sided", {k: (float("%.3g" % res1[k]), float("%.3g" % v)) for k, v in holm(res1).items()})
print("Holm two-sided", {k: (float("%.3g" % res2[k]), float("%.3g" % v)) for k, v in holm(res2).items()})

ok("RWE-1 L mean", st.mean(L), 0.1259, 0.00005); ok("RWE-1 L-A", res1["RWE-1"], 0.0014, 0.00005); ok("RWE-1 L-B p", rb[3], 0.38, 0.005)
ok("RWE-1 distinct mean", st.mean(uniq), 0.135, 0.0005); ok("RWE-1 distinct p", ru[2], 0.020, 0.0005); ok("RWE-1 L max", max(L), 0.188, 0.0005)
ok("HAB L mean", st.mean(Lh), 0.906, 0.0005); ok("EHRSQL L mean", st.mean(Ls), 86.8, 0.05)
H1 = holm(res1); ok("Holm HAB", H1["HAB"], 0.0002, 0.00005); ok("Holm EHRSQL", H1["EHRSQL"], 0.00007, 0.000005); ok("Holm RWE-1", H1["RWE-1"], 0.0014, 0.00005)

# ---------------------------------------------------------------- figures: the same loaders as make_figures.py
d = mf.load(); mf.check(d)
taken = [e for a in mf.ARMS for e, t in zip(d["RWE-1"][a], d["TRAP"][a]) if not t]
print("figure numbers: RWE-1 trap avoided", {a: "%d of %d" % (sum(d["TRAP"][a]), len(d["TRAP"][a])) for a in mf.ARMS},
      "| mean error of runs that took the trap", round(st.mean(taken), 3))
F = d["FAERS"]
print("  FAERS visible", F["visible"], "masked", F["masked"], "drop", {a: round(F["visible"][a] - F["masked"][a], 3) for a in "ABC"},
      "PRR", F["PRR"], "arm L runs", F["L_runs"])
ok("FAERS smallest drop", min(F["visible"][a] - F["masked"][a] for a in "ABC"), 0.14, 0.005)
ok("FAERS largest drop", max(F["visible"][a] - F["masked"][a] for a in "ABC"), 0.20, 0.005)

# ---------------------------------------------------------------- stage 1 (two-sided, unadjusted)
p2 = lambda x, y: perm(x, y)[3]
print("stage 1, two-sided exact permutation p:")
for b in ("RWE-1", "HAB", "EHRSQL", "EHRSQL10"):
    v = d[b]
    print("  %-8s" % b, " ".join("%s-%s %.4f" % (x, y, p2(v[x], v[y])) for x, y in ("CA", "BA", "CB", "DC", "DA")),
          "| median A", round(st.median(v["A"]), 3), "| C runs better than the A median:",
          sum((c < st.median(v["A"])) if b == "RWE-1" else (c > st.median(v["A"])) for c in v["C"]), "of", len(v["C"]),
          "| L-C", round(st.mean(v["L"]) - st.mean(v["C"]), 3), [round(x, 3) for x in boot(v["L"], v["C"])])
for name, b, x, y, want, tol in (("RWE-1 C-A", "RWE-1", "C", "A", 0.0008, 5e-5), ("RWE-1 B-A", "RWE-1", "B", "A", 0.030, 5e-4), ("RWE-1 C-B", "RWE-1", "C", "B", 0.30, 5e-3),
                                 ("RWE-1 D-C", "RWE-1", "D", "C", 0.0007, 5e-5), ("RWE-1 D-A", "RWE-1", "D", "A", 0.73, 5e-3),
                                 ("HAB C-A", "HAB", "C", "A", 0.003, 5e-4), ("HAB C-B", "HAB", "C", "B", 0.002, 5e-4), ("HAB B-A", "HAB", "B", "A", 0.89, 5e-3),
                                 ("HAB D-C", "HAB", "D", "C", 0.006, 5e-4), ("HAB D-A", "HAB", "D", "A", 1.00, 5e-3),   # from the unrounded score files
                                
                                 ("EHRSQL C-B", "EHRSQL", "C", "B", 0.78, 5e-3), ("EHRSQL D-C", "EHRSQL", "D", "C", 0.016, 5e-4),
                                 ("EHRSQL10 C-A", "EHRSQL10", "C", "A", 0.99, 5e-3), ("EHRSQL10 L-A", "EHRSQL10", "L", "A", 0.53, 5e-3)):
    ok("stage-1 p " + name, p2(d[b][x], d[b][y]), want, tol)
# Haiku arms (RWE-1 only): M = Haiku worker, H = every role on Haiku; and the runs that halted
hk = list(csv.DictReader(open(B + "study/results/scores_mapped_haiku.csv")))
hm = {a: [float(r["abs_log_hr_error"]) for r in hk if r["arm"] == a] for a in "MH"}
halted = {a: [(r["run_id"], "cycles_run=" + r["cycles_run"], "delivered " + r["delivered"])
              for r in csv.DictReader(open(B + "study/results/arm%s_runs.csv" % a)) if r["halted"] == "True"] for a in "MH"}
print("  Haiku arms: M", round(st.mean(hm["M"]), 3), "H", round(st.mean(hm["H"]), 3), "H against A p", round(p2(hm["H"], d["RWE-1"]["A"]), 3), "| halted runs", halted)
ok("Haiku M mean", st.mean(hm["M"]), 0.252, 5e-4); ok("Haiku H mean", st.mean(hm["H"]), 0.321, 5e-4)
ok("one halted run in each Haiku arm, cycle 1, first version", {a: [h[1:] for h in v] for a, v in halted.items()},
   {a: [("cycles_run=1", "delivered v1")] for a in "MH"})
# HAB details
habA = dict(hab); habA.update(lines("armD/hab_scores.txt"))
prec = {a: [v["precision"] for k, v in habA.items() if k[0] == a.lower()] for a in "ABC"}
LH = [v for k, v in Li.items() if k.startswith("hab")]
fam = {f: st.mean(v["per_family_recall"][f] for v in LH) for f in LH[0]["per_family_recall"]}
first5 = lines("study2_HAB/results/scores_raw.txt")
i5 = p2([v["recall"] for k, v in first5.items() if k[0] == "c"], [v["recall"] for k, v in first5.items() if k[0] == "a"])
print("HAB: L range", round(min(Lh), 3), round(max(Lh), 3), "| L precision mean", round(st.mean(v["precision"] for v in LH), 3), "| flagged rows mean",
      round(st.mean(v["n_flagged_rows"] for v in LH)), "| family recall", {k: round(v, 2) for k, v in fam.items()},
      "| median precision", {a: round(st.median(v), 3) for a, v in prec.items()}, "| interim 5 per arm, C against A p", round(i5, 3))
ok("HAB median A", st.median(d["HAB"]["A"]), 0.775, 5e-4); ok("HAB median precision B", st.median(prec["B"]), 0.703, 5e-4)
ok("HAB L precision", st.mean(v["precision"] for v in LH), 0.654, 5e-4); ok("HAB interim p", i5, 0.056, 5e-4)
ok("HAB L min", min(Lh), 0.826, 5e-4); ok("HAB L max", max(Lh), 0.942, 5e-4)
# EHRSQL details
LS = [v for k, v in Li.items() if k.startswith("sql")]
sqlall = lines("study3_EHRSQL/results/scores_raw.txt"); sqlall.update(ext); sqlall.update(lines("armD/sql_scores.txt"))
nul = {a: st.mean(v["n_null"] for k, v in sqlall.items() if k[0] == a.lower()) for a in "ABCD"}
c1 = [v for k, v in sqlall.items() if k[0] == "c"]
s10 = sorted(v["accuracy10"] for v in LS)
print("EHRSQL: L accuracy0 range", min(Ls), max(Ls), "| L accuracy10 median", st.median(s10), "range", s10[0], s10[-1], "below zero", sum(x < 0 for x in s10),
      "| mean null answers L", st.mean(v["n_null"] for v in LS), {a: round(v, 1) for a, v in nul.items()},
      "| first panel set (gate unaudited, %d runs): accuracy0 %.1f accuracy10 %.1f" % (len(c1), st.mean(v["accuracy0"] for v in c1), st.mean(v["accuracy10"] for v in c1)))
ok("EHRSQL L acc10 below zero", sum(x < 0 for x in s10), 5); ok("EHRSQL L acc10 median", st.median(s10), -28.5)
ok("EHRSQL first set acc0", st.mean(v["accuracy0"] for v in c1), 90.4, 0.05); ok("EHRSQL first set acc10", st.mean(v["accuracy10"] for v in c1), 21.9, 0.05)

# ---------------------------------------------------------------- arm L attempts (Supplementary Figure S1), from the engine.log of every attempt
A = mf.attempts(d)
n_fin = {b: len(v["finished"]) for b, v in A.items()}; n_exc = {b: sum(v["excluded"].values()) for b, v in A.items()}
DRAFT = [mf.REASONS[i] for i in (1, 4, 5, 6, 7)]              # the log reached the judge step, so a worker draft existed
draft = {b: sum(v["excluded"][r] for r in DRAFT) for b, v in A.items()}
uncl = sum(n for v in A.values() for r, n in v["excluded"].items() if "unclassified" in r)
print("attempts: launched", sum(n_fin.values()) + sum(n_exc.values()), "finished", n_fin, "excluded", n_exc, "| excluded after a draft", draft, "| no cause in the log", uncl)
ok("attempts launched", sum(n_fin.values()) + sum(n_exc.values()), 71); ok("attempts finished", sum(n_fin.values()), 31); ok("attempts excluded", sum(n_exc.values()), 40)
ok("excluded by benchmark", n_exc, {"rwe1": 1, "hab1": 32, "ehrsql2": 6, "faers1": 1}); ok("excluded after a draft", draft, {"rwe1": 0, "hab1": 23, "ehrsql2": 3, "faers1": 1})
ok("unclassified", uncl, 25)
root = B + "crossvendor/run_logs_L/"
logs = {r: open(root + r + "/engine.log", errors="replace").read() for r in sorted(os.listdir(root))}
fin = {r: t for r, t in logs.items() if mf.classify(t) == "finished"}
deliv = {b: [re.findall(r"delivered\s+\S+ from (v\d)", t)[-1] for r, t in fin.items() if "-%s-" % b in r] for b in A}
print("  version delivered by the finished runs", {b: {v: x.count(v) for v in sorted(set(x))} for b, x in deliv.items()})
ok("RWE-1 L first draft delivered", deliv["rwe1"].count("v1"), 8); ok("HAB L second version delivered", deliv["hab1"].count("v2"), 8)

# ---------------------------------------------------------------- cost and time (Table 2, Section 4.3)
def col(f, arm, c, key="arm"):
    return [float(r[c]) for r in csv.DictReader(open(B + f)) if r[key] == arm and r.get(c)]


cost = {"RWE-1": {a: col("study/results/arm%s_runs.csv" % a, a, "cost_usd") for a in "ABC"},
        "HAB": {a: col("study2_HAB/results/HAB_runs_10.csv", a, "cost_usd") for a in "ABC"},
        "EHRSQL": {a: col("study3_EHRSQL/results/EHRSQL_runs.csv", a, "cost_usd") for a in "AB"}}
cost["EHRSQL"]["C first set"] = col("study3_EHRSQL/results/EHRSQL_runs.csv", "C", "cost_usd")
cost["EHRSQL"]["C"] = [json.load(open(f))["total_cost_usd"] for f in sorted(glob.glob(B + "study3_EHRSQL/run_logs/TY-ehrsql2-c*/cost.json"))]
for r in csv.reader(open(B + "armD/costs_D.csv")):
    cost[{"rwe1": "RWE-1", "hab1": "HAB", "ehrsql2": "EHRSQL"}[r[0]]].setdefault("D", []).append(float(r[2]))
mins = {"RWE-1": {a: col("study/results/arm%s_runs.csv" % a, a, "minutes") for a in "AC"},
        "HAB": {a: col("study2_HAB/results/HAB_runs.csv", a, "minutes") for a in "AC"},
        "EHRSQL": {a: col("study3_EHRSQL/results/EHRSQL_runs.csv", a, "minutes") for a in "AC"}}
jt = lambda c, k: sum(t[k] for a, t in c["tokens_by_agent"].items() if a.startswith("judge"))
jc = lambda c: sum(x for a, x in c["by_agent"].items() if a.startswith("judge"))
print("cost per run, US dollars (mean, n):")
for b, tag in (("RWE-1", "rwe1"), ("HAB", "hab1"), ("EHRSQL", "ehrsql2"), ("FAERS", "faers1")):
    cj = [json.load(open(root + r + "/cost.json")) for r in fin if "-%s-" % tag in r]
    assert all(c["complete"] for c in cj)
    Lrow = "L total %.2f, roles on Claude %.2f, judges million tokens in/cached/out %s (n %d)" % (
        st.mean(c["total_cost_usd"] for c in cj), st.mean(c["total_cost_usd"] - jc(c) for c in cj),
        " / ".join("%.3g" % (st.mean(jt(c, k) for c in cj) / 1e6) for k in ("input_tokens", "cache_read_input_tokens", "output_tokens")), len(cj))
    if b == "FAERS":
        print("  FAERS  A, B, C: one run each, printed in study4_FAERS/results/PILOT_NOTE.md |", Lrow); continue
    c = cost[b]; ratio = st.mean(c["C"]) / st.mean(c["A"])
    print("  %-6s" % b, "  ".join("%s %.4f (%d)" % (a, st.mean(v), len(v)) for a, v in c.items()), "| C/A %.1f" % ratio, "| D/C %.0f%%" % (100 * st.mean(c["D"]) / st.mean(c["C"])),
          "| minutes, mean (n): A %.1f (%d), C %.1f (%d)" % (st.mean(mins[b]["A"]), len(mins[b]["A"]), st.mean(mins[b]["C"]), len(mins[b]["C"])), "|", Lrow)
    ok("C/A " + b, ratio, {"RWE-1": 20.3, "HAB": 10.6, "EHRSQL": 13.6}[b], 0.05)
ok("panel minutes, smallest arm mean", min(st.mean(m["C"]) for m in mins.values()), 10.2, 0.05); ok("panel minutes, largest arm mean", max(st.mean(m["C"]) for m in mins.values()), 17.2, 0.05)
ok("single-pass minutes, smallest arm mean", min(st.mean(m["A"]) for m in mins.values()), 1.5, 0.05); ok("single-pass minutes, largest arm mean", max(st.mean(m["A"]) for m in mins.values()), 3.4, 0.05)
ok("D share of C, RWE-1 (%)", 100 * st.mean(cost["RWE-1"]["D"]) / st.mean(cost["RWE-1"]["C"]), 35, 0.5); ok("D share of C, HAB (%)", 100 * st.mean(cost["HAB"]["D"]) / st.mean(cost["HAB"]["C"]), 74, 0.5)
exc = [root + r + "/cost.json" for r in logs if r not in fin]
rec = [json.load(open(f)) for f in exc if os.path.exists(f)]
nz = [c["total_cost_usd"] for c in rec if c.get("total_cost_usd")]
print("excluded attempts: %d, with a cost record %d, non-zero %d, complete %d, metered sum $%.2f" % (len(exc), len(rec), len(nz), sum(bool(c.get("complete")) for c in rec), sum(nz)))
ok("excluded attempts, metered sum", sum(nz), 11.10, 0.005); ok("excluded attempts with a non-zero cost record", len(nz), 18)

# ---------------------------------------------------------------- V5: the plain-word statements of the text, checked as ranges
def within(name, got, lo, hi):
    """A statement made in words holds if the recomputed value lies in the stated range."""
    ok(name + " [%.3g in %g..%g]" % (got, lo, hi), lo <= got <= hi, True)


R, Hb, E0, E10 = d["RWE-1"], d["HAB"], d["EHRSQL"], d["EHRSQL10"]
m = st.mean
within("'about half the single pass's error': RWE-1 C/A", m(R["C"]) / m(R["A"]), 0.4, 0.6)
within("'about half the single pass's error': RWE-1 L/A", m(R["L"]) / m(R["A"]), 0.4, 0.6)
ok("'took the trap in more than half of its runs' (A), 'in a few' (B), 'in none' (C, L)",
   [d["TRAP"][a].count(False) for a in "ABCL"], [6, 2, 0, 0])
ok("'the worker alone avoided the trap in most stage-1 runs'", sum(d["TRAP"]["B"]), 8)
for a in "ABD":
    within("'roughly three quarters' of the planted errors: HAB " + a, m(Hb[a]), 0.72, 0.78)
within("'almost nine in ten': HAB C", m(Hb["C"]), 0.85, 0.90)
within("'about nine in ten': HAB L", m(Hb["L"]), 0.88, 0.93)
within("'kept more than half of the original gain': HAB (L-A)/(C-A)", (m(Hb["L"]) - m(Hb["A"])) / (m(Hb["C"]) - m(Hb["A"])), 0.5, 9)
plb = perm(Hb["L"], Hb["B"])[3]
print("HAB L against B: diff", round(m(Hb["L"]) - m(Hb["B"]), 3), "two-sided p", round(plb, 4), "| D against B p", round(p2(Hb["D"], Hb["B"]), 3))
within("'only the audit separated the panel from its worker': HAB L against B, p", plb, 0, 0.01)
for a in "BCL":
    within("'almost nine in ten' questions right: EHRSQL " + a, m(E0[a]), 85, 91)
within("'just over half': EHRSQL A", m(E0["A"]), 50, 56)
within("'about as many as the worker alone': EHRSQL L minus B", m(E0["L"]) - m(E0["B"]), -3, 3)
pse = p2(E0["L"], E0["B"]); print("EHRSQL L against B two-sided p", round(pse, 3))
within("EHRSQL L against B not a clear difference, p", pse, 0.05, 1)
ok("'its average was lower' on the strict score: L below A", m(E10["L"]) < m(E10["A"]), True)
ok("'no arm improved on the single pass' on the strict score (no p below 0.05)", all(p2(E10[a], E10["A"]) > 0.05 for a in "BCDL"), True)
ok("'declined more than half' (A) and 'about a fifth' (B, C)", (nul["A"] > 50, 18 <= nul["B"] <= 24, 18 <= nul["C"] <= 24), (True, True, True))
tot = sum(n_fin.values()) + sum(n_exc.values())
within("'fewer than half finished'", sum(n_fin.values()) / tot, 0.3, 0.4999)
within("'only about one HAB attempt in four finished'", n_fin["hab1"] / (n_fin["hab1"] + n_exc["hab1"]), 0.2, 0.3)
ok("'most of the excluded attempts were on HAB'", n_exc["hab1"] > sum(n_exc.values()) / 2, True)
ok("'most with a draft': at least 27 of 40", sum(draft.values()), 27)
ok("'RWE-1: its one excluded attempt failed before any draft'", (n_exc["rwe1"], draft["rwe1"]), (1, 0))
ratios = [st.mean(cost[b]["C"]) / st.mean(cost[b]["A"]) for b in cost]
within("'roughly ten to twenty times': smallest cost ratio", min(ratios), 10, 11); within("'roughly ten to twenty times': largest cost ratio", max(ratios), 19.5, 20.5)
ok("'about two thirds of the flagged rows were real errors' and 'about a quarter of the demographic conflicts'",
   (0.6 <= st.mean(v["precision"] for v in LH) <= 0.7, 0.2 <= min(fam.values()) <= 0.3), (True, True))
ok("'in most of its runs' arm L delivered the first draft on RWE-1; HAB delivered v2 in 8 and v1 in 2", (deliv["rwe1"].count("v1"), deliv["hab1"].count("v1")), (8, 2))
ok("'a few minutes' for a single pass (largest arm mean under 4)", max(st.mean(x["A"]) for x in mins.values()) < 4, True)

# ---------------------------------------------------------------- V6: arm L under each reading of the counting rule (Table 2, Table S4)
# Draft scores come from crossvendor/excluded_drafts_scores_2026-11-24.csv (metrics only; written by score_excluded_drafts.py).
# HAB recall is clusters found out of 69 and EHRSQL accuracy0 is questions right out of 100, so every value is a whole count and the
# permutation test is exact for any group size: a dynamic programme counts the equally likely splits by the sum of the L group.
def perm_int(x, y):
    """Exact permutation test on mean(x) - mean(y) for whole-number values: (diff, p x>=, p two-sided)."""
    pool, n, m_ = x + y, len(x), len(y); T = sum(pool)
    dp = [dict() for _ in range(n + 1)]; dp[0][0] = 1
    for v in pool:
        for j in range(n - 1, -1, -1):
            for s, c in dp[j].items():
                dp[j + 1][s + v] = dp[j + 1].get(s + v, 0) + c
    N = sum(dp[n].values()); assert N == math.comb(len(pool), n)
    dif = lambda s: s / n - (T - s) / m_
    obs = dif(sum(x))
    return obs, sum(c for s, c in dp[n].items() if dif(s) >= obs - 1e-12) / N, sum(c for s, c in dp[n].items() if abs(dif(s)) >= abs(obs) - 1e-12) / N


dr = {}
for r in csv.DictReader(open(B + "crossvendor/excluded_drafts_scores_2026-11-24.csv")):
    dr.setdefault(r["run"], {})[r["metric"]] = float(r["value"])
num = lambda run: int(re.search(r"-l(\d+)@", run).group(1))
hd = {num(r): round(v["recall"] * 69) for r, v in dr.items() if "-hab1-" in r}            # drafts, clusters found
sd = {num(r): round(v["accuracy0"]) for r, v in dr.items() if "-ehrsql2-" in r}
assert all(abs(v["recall"] * 69 - round(v["recall"] * 69)) < 1e-3 for r, v in dr.items() if "-hab1-" in r)
hf = {int(k[3:]): round(v["recall"] * 69) for k, v in Li.items() if k.startswith("hab")}  # finished runs
sf = {int(k[3:]): round(v["accuracy0"]) for k, v in Li.items() if k.startswith("sql")}
hA = [round(v * 69) for v in hb["A"]]; sA = [round(v) for v in A0]
# the scored drafts must be exactly the excluded attempts whose log reached the judge step (Supplementary Figure S1), and no finished run
judge_step = {b: sorted(num(r) for r, t in logs.items() if "-%s-" % b in r and mf.classify(t) in DRAFT) for b in ("hab1", "ehrsql2", "faers1")}
ok("drafts scored = excluded attempts with a worker draft (HAB 23, EHRSQL 3, FAERS 1)",
   (sorted(hd), sorted(sd), sorted(num(r) for r in dr if "-faers1-" in r)), (judge_step["hab1"], judge_step["ehrsql2"], judge_step["faers1"]))
ok("no draft belongs to a finished run", (set(hd) & set(hf), set(sd) & set(sf)), (set(), set()))
NO_DELIVERY = lambda b, n_: not os.path.exists(root + [r for r in logs if "-%s-" % b in r and num(r) == n_][0] + "/selection.json")
first = lambda dv, fv: sorted({**dv, **fv})[:10]                 # first ten attempts that have a draft or finished, by run number
hall, sall = {**hd, **hf}, {**sd, **sf}
READ = {"HAB": {"frozen rule: first draft-bearing attempt per slot": [hall[n_] for n_ in first(hd, hf)],
                "finished runs only (deviation)": [hf[n_] for n_ in sorted(hf)],
                "every finished run and every draft": [hall[n_] for n_ in sorted(hall)],
                "the same plus six attempts with no sealed draft, scored 0": [hall[n_] for n_ in sorted(hall)] + [0] * 6,
                "bound: frozen-rule slots, attempts with no delivery record scored as missing":
                    [0 if n_ in hd and NO_DELIVERY("hab1", n_) else hall[n_] for n_ in first(hd, hf)]},
        "EHRSQL": {"frozen rule: first draft-bearing attempt per slot": [sall[n_] for n_ in first(sd, sf)],
                   "finished runs only (deviation)": [sf[n_] for n_ in sorted(sf)],
                   "every finished run and every draft": [sall[n_] for n_ in sorted(sall)],
                   "bound: frozen-rule slots, attempts with no delivery record scored as missing":
                       [19 if n_ in sd and NO_DELIVERY("ehrsql2", n_) else sall[n_] for n_ in first(sd, sf)]}}
SC, BAR, CMP = {"HAB": 69, "EHRSQL": 1}, {"HAB": 0.814, "EHRSQL": 71.8}, {"HAB": hA, "EHRSQL": sA}
p_rwe1, p_rwe2 = res1["RWE-1"], res2["RWE-1"]
print("arm L under each reading of the counting rule (exact permutation; Holm over RWE-1, HAB, EHRSQL with the same reading on both):")
print("  first ten slots: HAB", ["l%02d%s" % (n_, "" if n_ in hf else "d") for n_ in first(hd, hf)], "EHRSQL", ["l%02d%s" % (n_, "" if n_ in sf else "d") for n_ in first(sd, sf)], "(d = draft)")
OUT6 = {}
for name in READ["HAB"]:
    ps1, ps2, row = {"RWE-1": p_rwe1}, {"RWE-1": p_rwe2}, {}
    for b in ("HAB", "EHRSQL"):
        xs = READ[b].get(name, READ[b]["every finished run and every draft"])          # EHRSQL has no attempts without a sealed draft
        dlt, p1, p2_ = perm_int(xs, CMP[b]); ps1[b], ps2[b] = p1, p2_
        row[b] = (len(xs), st.mean(xs) / SC[b], min(xs) / SC[b], max(xs) / SC[b], dlt / SC[b], p1, p2_)
    h1, h2 = holm(ps1), holm(ps2)
    for b in ("HAB", "EHRSQL"):
        n_, mean_, lo, hi, dlt, p1, p2_ = row[b]
        met = mean_ >= BAR[b]
        verdict = "Retained" if (h1[b] < 0.05 and met) else "Lost" if (dlt < 0 and h2[b] < 0.05) else "Inconclusive"
        OUT6[(b, name)] = (n_, mean_, dlt, p1, h1[b], h2[b], met, verdict)
        print("  %-6s %-78s n=%2d mean %.4g (%.4g to %.4g) L-A %+.4g p1 %.3g Holm1 %.3g Holm2 %.3g bar %s -> %s" % (
            b, name, n_, mean_, lo, hi, dlt, p1, h1[b], h2[b], "met" if met else "not met", verdict))
    print("         RWE-1 Holm one-sided under this reading: %.4f" % h1["RWE-1"])
K = "frozen rule: first draft-bearing attempt per slot"
KB = "bound: frozen-rule slots, attempts with no delivery record scored as missing"
within("'about four in five of the planted errors': HAB under the preregistered rule", OUT6[("HAB", K)][1], 0.77, 0.83)
within("'just under the bar': bar minus HAB mean under the preregistered rule", 0.814 - OUT6[("HAB", K)][1], 0, 0.02)
ok("bound means, HAB and EHRSQL", (round(OUT6[("HAB", KB)][1], 3), round(OUT6[("EHRSQL", KB)][1], 1)), (0.088, 66.8))
ok("bound: HAB two-sided Holm p", OUT6[("HAB", KB)][5], 0.0003, 5e-5); ok("bound: nine of ten HAB slots scored 0", READ["HAB"][KB].count(0), 9)
ok("bound: EHRSQL p raw and Holm", (round(OUT6[("EHRSQL", KB)][3], 2), round(OUT6[("EHRSQL", KB)][4], 2)), (0.16, 0.32))
ok("HAB finished-only Holm p", OUT6[("HAB", "finished runs only (deviation)")][4], 0.0002, 5e-5)
ok("pooled readings: HAB p", (round(OUT6[("HAB", "every finished run and every draft")][3], 3), round(OUT6[("HAB", "the same plus six attempts with no sealed draft, scored 0")][3], 2),
                              round(OUT6[("HAB", "the same plus six attempts with no sealed draft, scored 0")][5], 2)), (0.123, 0.76, 0.48))
ok("EHRSQL pooled: n, mean", (OUT6[("EHRSQL", "every finished run and every draft")][0], round(OUT6[("EHRSQL", "every finished run and every draft")][1], 1)), (13, 87.4))
ok("RWE-1 Holm p under the preregistered reading of the other two tasks", holm({"RWE-1": p_rwe1, "HAB": OUT6[("HAB", K)][3], "EHRSQL": OUT6[("EHRSQL", K)][3]})["RWE-1"], 0.0029, 5e-5)
ok("RWE-1 Holm p under the bound", holm({"RWE-1": p_rwe1, "HAB": OUT6[("HAB", KB)][3], "EHRSQL": OUT6[("EHRSQL", KB)][3]})["RWE-1"], 0.0043, 5e-5)
s10d = {num(r): v["accuracy10"] for r, v in dr.items() if "-ehrsql2-" in r}; s10f = {int(k[3:]): v["accuracy10"] for k, v in Li.items() if k.startswith("sql")}
s10all = {**s10d, **s10f}
ok("EHRSQL accuracy10 under the preregistered counting", st.mean(s10all[n_] for n_ in first(sd, sf)), -10.1, 0.05)
ok("EHRSQL draft accuracy10", [s10d[n_] for n_ in sorted(s10d)], [6, 64, -22])
ok("'fewer than half' of the single-pass intervals held the truth; every panel interval did", (sum(r_["ci_contains_truth"] == "True" for r_ in mapped if r_["arm"] == "A") < 5, sum(r_["ci_contains_truth"] == "True" for r_ in mapped if r_["arm"] == "C")), (True, 10))
ok("HAB frozen rule: ten slots are l01 to l10, all drafts", first(hd, hf), list(range(1, 11)))
ok("HAB frozen rule mean", OUT6[("HAB", K)][1], 0.806, 5e-4); ok("HAB frozen rule L-A", OUT6[("HAB", K)][2], 0.049, 5e-4)
ok("HAB frozen rule one-sided p", OUT6[("HAB", K)][3], 0.135, 5e-4); ok("HAB frozen rule Holm p", OUT6[("HAB", K)][4], 0.135, 5e-4)
ok("HAB frozen rule: bar not met, Inconclusive", OUT6[("HAB", K)][6:], (False, "Inconclusive"))
ok("EHRSQL frozen rule mean", OUT6[("EHRSQL", K)][1], 87.9, 0.05); ok("EHRSQL frozen rule Retained", OUT6[("EHRSQL", K)][7], "Retained")
ok("readings, in table order: HAB", [OUT6[("HAB", n_)][7] for n_ in READ["HAB"]], ["Inconclusive", "Retained", "Inconclusive", "Inconclusive", "Lost"])
ok("readings, in table order: EHRSQL", [OUT6[("EHRSQL", n_)][7] for n_ in READ["EHRSQL"]], ["Retained", "Retained", "Retained", "Inconclusive"])
ok("HAB all finished + drafts: n, mean", (OUT6[("HAB", "every finished run and every draft")][0], round(OUT6[("HAB", "every finished run and every draft")][1], 3)), (33, 0.807))
ok("HAB with six zeros: n, mean", (OUT6[("HAB", "the same plus six attempts with no sealed draft, scored 0")][0], round(OUT6[("HAB", "the same plus six attempts with no sealed draft, scored 0")][1], 3)), (39, 0.683))
# launch order is not recorded: l01 to l11 ran as one wave, so swap l11 for each of l01 to l10 in turn
swap = []
for out in range(1, 11):
    xs = [hall[n_] for n_ in range(1, 12) if n_ != out]
    dlt, p1, p2_ = perm_int(xs, hA); h = holm({"RWE-1": p_rwe1, "HAB": p1, "EHRSQL": OUT6[("EHRSQL", K)][3]})["HAB"]
    swap.append((out, st.mean(xs) / 69, h, st.mean(xs) / 69 >= 0.814 and h < 0.05))
print("  launch-order check (any ten of the first eleven HAB attempts): mean %.3f to %.3f, Holm p %.3f to %.3f, bar met in %d of 10, Retained in %d of 10" % (
    min(s[1] for s in swap), max(s[1] for s in swap), min(s[2] for s in swap), max(s[2] for s in swap), sum(s[1] >= 0.814 for s in swap), sum(s[3] for s in swap)))
ok("launch-order check: Retained in 1 of the ten exchanges, Inconclusive in 9", sum(s[3] for s in swap), 1)
ok("launch-order check: smallest and largest mean", (round(min(s[1] for s in swap), 3), round(max(s[1] for s in swap), 3)), (0.804, 0.829))
ok("launch-order check: smallest and largest Holm p", (round(min(s[2] for s in swap), 3), round(max(s[2] for s in swap), 3)), (0.047, 0.140))
# drafts against finished runs (different attempts, not paired: exploratory)
hdv = [v / 69 for v in hd.values()]
dvf = perm_int(sorted(hf.values()), sorted(hd.values()))
print("HAB drafts: n %d mean %.3f range %.3f to %.3f, at or above the bar %d | finished minus drafts %+.3f, two-sided p %.2g (not paired, not planned) | draft precision mean %.3f | worker alone (B) %.3f" % (
    len(hdv), st.mean(hdv), min(hdv), max(hdv), sum(v >= 0.814 for v in hdv), dvf[0] / 69, dvf[2],
    st.mean(v["precision"] for r, v in dr.items() if "-hab1-" in r), m(Hb["B"])))
ok("HAB finished minus drafts", dvf[0] / 69, 0.141, 5e-4); ok("HAB finished against drafts, two-sided p", dvf[2], 0.0008, 5e-5)
ok("HAB draft precision mean", st.mean(v["precision"] for r, v in dr.items() if "-hab1-" in r), 0.638, 5e-4)
ok("HAB drafts range", (round(min(hdv), 3), round(max(hdv), 3)), (0.522, 0.913))
ok("HAB drafts mean", st.mean(hdv), 0.764, 5e-4); ok("HAB drafts at or above the bar", sum(v >= 0.814 for v in hdv), 8)
within("'the drafts scored about the same as the worker alone': HAB drafts minus B", st.mean(hdv) - m(Hb["B"]), -0.03, 0.03)
within("'finished runs scored higher than the unreviewed drafts': finished minus drafts", dvf[0] / 69, 0.10, 0.18)
ok("EHRSQL drafts accuracy0", sorted(sd.values()), [86, 88, 94])
fa = [v for r, v in dr.items() if "-faers1-" in r][0]; print("FAERS l02 draft: AUC %.4f AP %.4f" % (fa["auc"], fa["ap"]))
ok("FAERS draft AUC", fa["auc"], 0.9195, 5e-5)
# within-run, stage 1 RWE-1 panel: first draft against delivered (errors against 0.70, as for arm D); interval coverage by arm
pc = [(r["delivered_version"], [float(h) for h in re.findall(r"v\d:hr=([\d.]+)", r["per_cycle"])], float(r["delivered_hr"]))
      for r in csv.DictReader(open(B + "study/results/armC_runs.csv"))]
err = lambda h: abs(math.log(h / 0.70))
e1_, ed_ = [err(p[1][0]) for p in pc], [err(p[2]) for p in pc]
cov = {a: sum(r["ci_contains_truth"] == "True" for r in mapped if r["arm"] == a) for a in "ABC"}
print("RWE-1 panel, within run: first-draft mean error %.3f, delivered %.3f; delivered differs from the first draft in %d of 10; first drafts in the trap %d, delivered %d | intervals holding the truth %s, L %d" % (
    st.mean(e1_), st.mean(ed_), sum(abs(a - b_) > 1e-9 for a, b_ in zip(e1_, ed_)), sum(e >= 0.30 for e in e1_), sum(e >= 0.30 for e in ed_), cov,
    sum(r["ci_contains_true_value"] == "yes" for r in sheet)))
ok("RWE-1 panel first-draft mean error", st.mean(e1_), 0.143, 5e-4); ok("RWE-1 panel: one first draft in the trap, none delivered", (sum(e >= 0.30 for e in e1_), sum(e >= 0.30 for e in ed_)), (1, 0))
ok("RWE-1 panel: delivered differs from first draft in 1 run", sum(abs(a - b_) > 1e-9 for a, b_ in zip(e1_, ed_)), 1)
ok("RWE-1 intervals holding the truth, A B C", cov, {"A": 4, "B": 8, "C": 10})
# what the resolver did in the finished arm-L runs (audit trail)
dec = {b: [re.findall(r"resolver decided\s+(\w+)", t)[-1] for r, t in fin.items() if "-%s-" % b in r] for b in A}
print("arm L finished runs, last resolver decision", {b: {v: x.count(v) for v in sorted(set(x))} for b, x in dec.items()},
      "| every finished run has a selection record:", all(os.path.exists(root + r + "/selection.json") for r in fin))
ok("every finished arm-L run has a selection record and a cost record", all(os.path.exists(root + r + "/selection.json") and os.path.exists(root + r + "/cost.json") for r in fin), True)

# ---------------------------------------------------------------- V7: two post hoc additions (Tables S6 and S7, Figures 3 and 4, notes to Table 1)
# (1) the judges' model alone in a single pass, ten runs per task; (2) first draft against delivered version within the finished arm-L runs.
# Inputs: crossvendor/luna_single_scores_2026-11-25.csv, paired_first_vs_delivered_2026-11-24.csv (metrics only) and the blind RWE-1 sheet.
import hashlib
print("V7, post hoc additions:")
plan = open(B + "crossvendor/PLAN_LUNA_SINGLE_PASS_2026-11-25.md", "rb").read()
ok("plan note: the recorded SHA-256 is that of the plan text before the note appended after launch",
   hashlib.sha256(plan[:plan.index(b"\nNote 2026-11-25")]).hexdigest(), open(B + "crossvendor/PLAN_LUNA_SINGLE_PASS_2026-11-25.sha256").read().split()[0])
sg = list(csv.DictReader(open(B + "crossvendor/luna_single_scores_2026-11-25.csv")))
ok("single pass: 40 rows, runs s101 to s110 of each task, the pilot s100 not counted",
   (len(sg), sorted({r["run"] for r in sg})), (40, sorted("TY-%s-s%d@luna_single" % (t, i) for t in ("hab1", "ehrsql2") for i in range(101, 111))))
S7 = {m: [float(r["value"]) for r in sg if r["metric"] == m] for m in ("recall", "precision", "accuracy0", "accuracy10")}
for m, (mean_, lo, hi, tol) in {"recall": (0.664, 0.580, 0.812, 5e-4), "precision": (0.663, 0.475, 0.894, 5e-4),
                                "accuracy0": (73.3, 70, 80, 0.05), "accuracy10": (-185.7, -219, -120, 0.05)}.items():
    print("  single pass %-10s n=%d mean %.4f range %.4f to %.4f" % (m, len(S7[m]), st.mean(S7[m]), min(S7[m]), max(S7[m])))
    ok("single pass %s: n, mean, range" % m, len(S7[m]), 10); ok("single pass %s mean" % m, st.mean(S7[m]), mean_, tol)
    ok("single pass %s min" % m, min(S7[m]), lo, tol); ok("single pass %s max" % m, max(S7[m]), hi, tol)
sgi = {"HAB": [round(v * 69) for v in S7["recall"]], "EHRSQL": [round(v) for v in S7["accuracy0"]]}
assert all(abs(v * 69 - round(v * 69)) < 1e-3 for v in S7["recall"]) and all(v == round(v) for v in S7["accuracy0"])
# The source note prints p = 0.0008 for HAB under the preregistered counting: its script compares rounded decimals and so drops
# some of the 42 tied splits. Counted exactly, on whole clusters, the p-value is 0.00099; the manuscript quotes 0.0010.
WANT7 = {("HAB", K): (0.806, 0.142, 0.0010), ("HAB", "finished runs only (deviation)"): (0.906, 0.242, 0.00001),
         ("EHRSQL", K): (87.9, 14.6, 0.00002), ("EHRSQL", "finished runs only (deviation)"): (86.8, 13.5, 0.00002)}
for (b, name), (mean_, dif_, p_) in WANT7.items():
    xs = READ[b][name]; dlt, _, p2_ = perm_int(xs, sgi[b]); t3 = 5e-4 if b == "HAB" else 0.05
    print("  arm L (%s) against the single pass, %s: L %.4f, difference %+.4f, exact two-sided p %.6f, times three %.6f" % (name, b, st.mean(xs) / SC[b], dlt / SC[b], p2_, 3 * p2_))
    ok("L mean, %s, %s" % (b, name), st.mean(xs) / SC[b], mean_, t3); ok("L minus single pass, %s, %s" % (b, name), dlt / SC[b], dif_, t3)
    ok("two-sided p, L against single pass, %s, %s" % (b, name), p2_, p_, 5e-5 if p_ >= 0.001 else 5e-6)
    ok("'clearly': three times that p is below 0.01, %s, %s" % (b, name), 3 * p2_ < 0.01, True)
# EHRSQL strict score: reported, not tested
s10 = {K: [(sall10 := {**{num(r): v["accuracy10"] for r, v in dr.items() if "-ehrsql2-" in r}, **{int(k[3:]): v["accuracy10"] for k, v in Li.items() if k.startswith("sql")}})[n_] for n_ in first(sd, sf)],
       "fin": [v["accuracy10"] for k, v in Li.items() if k.startswith("sql")]}
ok("EHRSQL accuracy10, arm L: preregistered counting, finished runs", (round(st.mean(s10[K]), 1), round(st.mean(s10["fin"]), 1)), (-10.1, -26.2))
# RWE-1: the ten single-pass answers. Until 2026-11-27 they were not scored and only the delivered estimates were read (that check stays).
rs = list(csv.DictReader(open(B + "crossvendor/for_author_luna_single_drag_this/to_score_luna_single.csv")))
print("  RWE-1 single pass: %d answers, delivered hazard ratios %s" % (len(rs), sorted({r["hazard_ratio"] for r in rs})))
ok("RWE-1 single pass: ten answers, every hazard ratio is 0.502 to three decimals", (len(rs), {round(float(r["hazard_ratio"]), 3) for r in rs}), (10, {0.502}))
SR = [abs(math.log(float(a_["hazard_ratio"]) / 0.70)) for a_ in rs]; ok("RWE-1 single pass: no interval contains the true value (0 of 10), from the submitted limits", sum(float(a_["ci_low"]) <= 0.70 <= float(a_["ci_high"]) for a_ in rs), 0)      # release: both from the submitted answers (see the notes at the top)
ok("RWE-1 single pass: mean error 0.3322", st.mean(SR), 0.3322, 5e-5)
ok("RWE-1 single pass: error range 0.3321 to 0.3325", (round(min(SR), 4), round(max(SR), 4)), (0.3321, 0.3325))
# The carried-over flags against the earlier returned sheets of the study folder: every earlier answer with one of the two estimates was flagged "no".
prev_ = [(v_, s_["known_trap_avoided"]) for v_ in ("v2", "v3", "v4", "v5") for a__ in [{r["answer_id"]: r["hazard_ratio"] for r in csv.DictReader(open(B + "study/results/to_score_%s.csv" % v_))}]
         for s_ in csv.DictReader(open(B + "study/results/scores_returned_%s.csv" % v_)) if a__.get(s_["answer_id"]) in {r["hazard_ratio"] for r in rs}]
ok("earlier returned sheets: seven answers have one of the two estimates of this batch, and all seven were flagged as not avoiding the trap", (len(prev_), {f_ for _, f_ in prev_}), (7, {"no"}))
ok("the batch holds two distinct estimates", sorted({r["hazard_ratio"] for r in rs}), ["0.502", "0.5022"])
# Arm L against this single pass on RWE-1 (both countings hold the same ten arm-L runs), and the Holm correction the plan named, over the three primary measures.
dRS, _, _, pRS = perm(L, SR)
print("  arm L against the single pass, RWE-1: L %.4f, single pass %.4f, difference %+.4f, exact two-sided p %.7f" % (st.mean(L), st.mean(SR), dRS, pRS))
ok("L minus single pass, RWE-1 error", dRS, -0.206, 5e-4); ok("two-sided p, L against single pass, RWE-1", pRS, 0.00001, 5e-6)
ok("every arm-L error is below every single-pass error (complete separation)", max(L) < min(SR), True)
HOLM7 = {}
for name in (K, "finished runs only (deviation)"):
    HOLM7[name] = holm({"HAB": perm_int(READ["HAB"][name], sgi["HAB"])[2], "EHRSQL": perm_int(READ["EHRSQL"][name], sgi["EHRSQL"])[2], "RWE-1": pRS})
    print("  Holm over HAB recall, EHRSQL accuracy0, RWE-1 error (%s):" % name, {k: "%.7f" % v for k, v in HOLM7[name].items()})
for b, want_, tol_ in (("HAB", 0.0010, 5e-5), ("EHRSQL", 0.00004, 5e-6), ("RWE-1", 0.00003, 5e-6)):
    ok("Holm-adjusted p, preregistered counting, %s" % b, HOLM7[K][b], want_, tol_)
    ok("Holm-adjusted p, finished runs only, %s" % b, HOLM7["finished runs only (deviation)"][b], 0.00003, 5e-6)
# Not in the plan: one value per distinct answer (the paper makes the same check for arm L against arm A).
dL_, dS_ = sorted({round(v, 9) for v in L}), sorted({round(v, 9) for v in SR})
ok("distinct answers: five in arm L, two in the single pass; two-sided p with one value each", (len(dL_), len(dS_), round(perm(dL_, dS_)[3], 3)), (5, 2, 0.048))

pr = list(csv.DictReader(open(B + "crossvendor/paired_first_vs_delivered_2026-11-24.csv")))
ok("paired file: 40 rows, every delivered file's hash is in its selection record", (len(pr), all(r["delivered_hash_in_selection"] == "True" for r in pr)), (40, True))
ok("paired file: runs are the finished arm-L runs", ({num(r["run"]) for r in pr if r["benchmark"] == "HAB"}, {num(r["run"]) for r in pr if r["benchmark"] == "EHRSQL"}), (set(hf), set(sf)))
ok("paired file: delivered scores equal the finished-run scores", all(
    abs(float(r["delivered"]) - Li[("hab%02d" if r["benchmark"] == "HAB" else "sql%02d") % num(r["run"])][r["metric"]]) < 1e-9 for r in pr), True)
WANT_P = {"recall": (0.791, 0.906, 0.1145, (8, 2, 0), 0.008, 5e-4), "precision": (0.658, 0.654, -0.004, (4, 2, 4), 0.78, 5e-4),
          "accuracy0": (85.6, 86.8, 1.2, (6, 4, 0), 0.031, 0.05), "accuracy10": (-22.4, -26.2, -3.8, (3, 4, 3), 0.41, 0.05)}
for m, (f_, d_, ch, usd, p_, tol) in WANT_P.items():
    rr = [r for r in pr if r["metric"] == m]; a_ = [float(r["first_draft"]) for r in rr]; b_ = [float(r["delivered"]) for r in rr]
    df = [y - x for x, y in zip(a_, b_)]; obs = abs(sum(df))
    p_sf = sum(abs(sum(sg_ * v for sg_, v in zip(signs, df))) >= obs - 1e-9 for signs in itertools.product((1, -1), repeat=len(df))) / 2 ** len(df)
    got = (sum(v > 1e-9 for v in df), sum(abs(v) <= 1e-9 for v in df), sum(v < -1e-9 for v in df))
    print("  paired %-10s n=%d first draft %.4f delivered %.4f change %+.4f up/same/down %s exact two-sided sign-flip p %.4f" % (m, len(df), st.mean(a_), st.mean(b_), st.mean(df), got, p_sf))
    ok("paired %s: n" % m, len(df), 10); ok("paired %s first-draft mean" % m, st.mean(a_), f_, tol); ok("paired %s delivered mean" % m, st.mean(b_), d_, tol)
    ok("paired %s change" % m, st.mean(df), ch, tol); ok("paired %s up, same, down" % m, got, usd); ok("paired %s sign-flip p" % m, p_sf, p_, 0.0005 if p_ < 0.1 else 0.005)
    same_v1 = [abs(v) <= 1e-9 for v in df] == [r["selected_id"] == "v1" for r in rr]
    if m in ("recall", "accuracy0"):
        ok("paired %s: the unchanged runs are exactly those that delivered the first draft" % m, same_v1, True)
ok("paired: versions delivered (v2, v1): HAB, EHRSQL", tuple((sum(r["selected_id"] == v_ for r in pr if r["benchmark"] == b and r["metric"] in ("recall", "accuracy0")))
   for b in ("HAB", "EHRSQL") for v_ in ("v2", "v1")), (8, 2, 6, 4))
ok("the two post hoc additions leave the Table 2 readings as they were", (OUT6[("HAB", K)][7], OUT6[("EHRSQL", K)][7]), ("Inconclusive", "Retained"))


# ---------------------------------------------------------------- V8: checks added after three outside reviews of V7
# (1) all 42 HAB attempts; (2) the minimum of eight "completed" runs; (3) replay at every seal; (4) cost under three denominators;
# (5) which records exist; (6) attempts with no recorded cause; (7) the judges' share of tokens; (8) Supplementary Tables S9 to S11.
print("V8 additions:")
task = lambda r_: r_.split("-")[1]
cls = {r_: mf.classify(t) for r_, t in logs.items()}
hab_runs = [r_ for r_ in logs if task(r_) == "hab1"]
nodraft = [r_ for r_ in hab_runs if cls[r_] != "finished" and num(r_) not in hd]
six = [r_ for r_ in nodraft if "sealed_hash missing: manifest.json" in logs[r_]]
three = [r_ for r_ in nodraft if r_ not in six]
ok("HAB: 42 launched = 10 finished + 23 scored drafts + 6 halted on the missing sealed-file record + 3 stopped in the first worker turn",
   (len(hab_runs), len(hf), len(hd), len(six), len(three)), (42, 10, 23, 6, 3))
ok("the three: log stops at the worker step, no finish line, no cost file, no sealed version",
   all(cls[r_] == mf.REASONS[0] and "=== finished" not in logs[r_] and not os.path.exists(root + r_ + "/cost.json") and "sealed_hash" not in logs[r_] for r_ in three), True)
ok("EHRSQL: 16 launched = 10 finished + 3 scored drafts + 3 stopped in the first worker turn",
   (sum(task(r_) == "ehrsql2" for r_ in logs), len(sf), len(sd), sum(task(r_) == "ehrsql2" and cls[r_] == mf.REASONS[0] for r_ in logs)), (16, 10, 3, 3))
x42 = [hall[n_] for n_ in sorted(hall)] + [0] * 9
dlt42, p42, p42two = perm_int(x42, hA)
sq_pool = perm_int(READ["EHRSQL"]["every finished run and every draft"], sA)
h42one = holm({"RWE-1": p_rwe1, "HAB": p42, "EHRSQL": sq_pool[1]})["HAB"]; h42two = holm({"RWE-1": p_rwe2, "HAB": p42two, "EHRSQL": sq_pool[2]})["HAB"]
m42 = st.mean(x42) / 69
v42 = "Retained" if (h42one < 0.05 and m42 >= 0.814) else "Lost" if (dlt42 < 0 and h42two < 0.05) else "Inconclusive"
print("  HAB, all 42 attempts (nine with no sealed draft at 0): n %d mean %.4f L-A %+.4f one-sided p %.3f (Holm %.3f) two-sided Holm %.3f -> %s" % (len(x42), m42, dlt42 / 69, p42, h42one, h42two, v42))
ok("HAB all 42: n, mean, L minus A", (len(x42), round(m42, 3), round(dlt42 / 69, 3)), (42, 0.634, -0.122))
ok("HAB all 42: one-sided p raw and Holm, two-sided Holm", (round(p42, 2), round(h42one, 2), round(h42two, 2)), (0.87, 0.87, 0.29))
ok("HAB all 42: Inconclusive", v42, "Inconclusive")
fin_slots = {"HAB": sum(n_ in hf for n_ in first(hd, hf)), "EHRSQL": sum(n_ in sf for n_ in first(sd, sf))}
print("  finished runs among the ten slots of the primary reading:", fin_slots, "| RWE-1 finished:", n_fin["rwe1"])
ok("slots of the primary reading that hold a finished run: HAB 0, EHRSQL 7", fin_slots, {"HAB": 0, "EHRSQL": 7})
alt = lambda label, n_done: label if n_done >= 8 else "Inconclusive"              # 'completed' read as finished both cycles
ok("if 'completed' means finished both cycles: EHRSQL primary, HAB stricter and HAB primary are Inconclusive; RWE-1 and finished-runs rows keep their labels",
   (alt(OUT6[("EHRSQL", K)][7], fin_slots["EHRSQL"]), alt(OUT6[("HAB", KB)][7], fin_slots["HAB"]), alt(OUT6[("HAB", K)][7], fin_slots["HAB"]),
    alt("Retained", n_fin["rwe1"]), alt(OUT6[("HAB", "finished runs only (deviation)")][7], len(hf)), alt(OUT6[("EHRSQL", "finished runs only (deviation)")][7], len(sf))),
   ("Inconclusive", "Inconclusive", "Inconclusive", "Retained", "Retained", "Retained"))
ok("the labels that would change under that reading are exactly EHRSQL primary (Retained) and HAB stricter (Lost)", (OUT6[("EHRSQL", K)][7], OUT6[("HAB", KB)][7], OUT6[("EHRSQL", KB)][7]), ("Retained", "Lost", "Inconclusive"))
# replay: one worker block per sealed version; the last seal_replays line of the block is the state of that version
seal, refused = {"sealed": 0, "tried": 0, "OK": 0, "REJECT": 0}, []
for r_, t in logs.items():
    for i, bk in enumerate(re.split(r"=== cycle \d+ / \d+ : WORKER ===", t)[1:], 1):
        if not re.search(r"sealed_hash\s+OK", bk):
            continue
        seal["sealed"] += 1
        sr = re.findall(r"seal_replays\s+(\S+)", bk)
        if sr:
            seal["tried"] += 1; seal[sr[-1]] += 1
            if sr[-1] != "OK":
                refused.append((task(r_), num(r_), i))
print("  arm L sealed versions:", seal, "| replay refused:", refused)
ok("replay attempted for every sealed version: 91 sealed, 91 tried, 89 passed, 2 failed", (seal["sealed"], seal["tried"], seal["OK"], seal["REJECT"]), (91, 91, 89, 2))
written = sorted((task(r_), num(r_)) for r_, t in logs.items() if "REPLAY_WRITTEN" in t)
ok("of the 89 that passed, two had nothing to re-run (first drafts of EHRSQL l01 and HAB l18), so 87 were re-made", (written, seal["OK"] - len(written)), ([("ehrsql2", 1), ("hab1", 18)], 87))
ok("the two failed replays: RWE-1 l06 version 1, EHRSQL l15 version 2", sorted(refused), [("ehrsql2", 15, 2), ("rwe1", 6, 1)])
l06 = [r_ for r_ in logs if task(r_) == "rwe1" and num(r_) == 6][0]; l15 = [r_ for r_ in logs if task(r_) == "ehrsql2" and num(r_) == 15][0]
ok("RWE-1 l06 finished and delivered version 1, the version whose replay failed", (cls[l06], re.findall(r"delivered\s+\S+ from (v\d)", logs[l06])[-1]), ("finished", "v1"))
ok("EHRSQL l15: the gate marked version 2 INVALID, the resolver rewound, version 1 was delivered",
   (bool(re.search(r"gate\s+INVALID", logs[l15])), re.findall(r"resolver decided\s+(\w+)", logs[l15])[-1], re.findall(r"delivered\s+\S+ from (v\d)", logs[l15])[-1]), (True, "rewind", "v1"))
# cost under three denominators, and which records exist
ct = {}
for r_, t in logs.items():
    T_ = ct.setdefault(task(r_), dict(launch=0, fin=0, deliv=0, sel=0, file=0, dollar=0, usd=0.0, usd_fin=0.0))
    f_ = root + r_ + "/cost.json"; fin_ = cls[r_] == "finished"
    T_["launch"] += 1; T_["fin"] += fin_; T_["deliv"] += bool(re.search(r"delivered\s+\S+ from v\d", t)); T_["sel"] += os.path.exists(root + r_ + "/selection.json")
    if os.path.exists(f_):
        T_["file"] += 1; u = json.load(open(f_)).get("total_cost_usd")
        if u:
            T_["dollar"] += 1; T_["usd"] += u; T_["usd_fin"] += u * fin_
tot_ = {k: sum(T_[k] for T_ in ct.values()) for k in ct["hab1"]}
print("  arm L records:", {k: round(v, 2) for k, v in tot_.items()})
ok("71 launches: 53 cost files, 49 with a dollar value, 22 without; 33 selection records = 33 recorded deliveries", (tot_["launch"], tot_["file"], tot_["dollar"], tot_["launch"] - tot_["dollar"], tot_["sel"], tot_["deliv"]), (71, 53, 49, 22, 33, 33))
ok("selection records: the 31 finished runs and two others", (sum(os.path.exists(root + r_ + "/selection.json") for r_ in fin), tot_["sel"] - len(fin)), (31, 2))
ok("HAB launches with no dollar value", ct["hab1"]["launch"] - ct["hab1"]["dollar"], 18)
ok("metered totals: all attempts, finished, unfinished", (round(tot_["usd"], 2), round(tot_["usd_fin"], 2), round(tot_["usd"] - tot_["usd_fin"], 2)), (59.74, 48.64, 11.10))
WANT10 = {"rwe1": ((11, 10, 10), 10, 0.74, 0.74, 0.74, 0.67), "hab1": ((42, 10, 11), 24, 2.34, 3.17, 2.88, 0.75),
          "ehrsql2": ((16, 10, 10), 13, 1.56, 1.68, 1.68, 1.05), "faers1": ((2, 1, 2), 2, 2.30, 3.87, 1.93, 1.93)}
for b_, w in WANT10.items():
    T_ = ct[b_]
    ok("Table S10 " + b_, ((T_["launch"], T_["fin"], T_["deliv"]), T_["dollar"], round(T_["usd_fin"] / T_["fin"], 2), round(T_["usd"] / T_["fin"], 2),
                           round(T_["usd"] / T_["deliv"], 2), round(T_["usd"] / T_["launch"], 2)), w)
# attempts with no recorded cause, and the halts by the panel's own check
unc = [r_ for r_ in logs if "unclassified" in cls[r_]]
ok("25 attempts with no cause: 18 logs with no finish line, 7 with a judge session that exited with no message",
   (len(unc), sum("=== finished" not in logs[r_] for r_ in unc), sum(cls[r_] == mf.REASONS[7] for r_ in unc)), (25, 18, 7))
ok("six attempts were halted by the engine's own check (missing sealed-file record)", sum(cls[r_] == mf.REASONS[3] for r_ in logs), 6)
# the judges' share of all tokens in the finished arm-L runs (Table S11)
TK = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
shr = {}
for b_ in ("rwe1", "hab1", "ehrsql2"):
    J_ = A_ = 0
    for r_ in fin:
        if task(r_) == b_:
            tb = json.load(open(root + r_ + "/cost.json"))["tokens_by_agent"]
            J_ += sum(t.get(k, 0) for a, t in tb.items() if a.startswith("judge") for k in TK); A_ += sum(t.get(k, 0) for t in tb.values() for k in TK)
    shr[b_] = round(100 * J_ / A_)
print("  judges' share of all tokens, finished arm-L runs (%):", shr)
ok("Table S11: judges' share of tokens", shr, {"rwe1": 52, "hab1": 86, "ehrsql2": 79})

# ---------------------------------------------------------------- V9: positive results first, spread of completed runs, one line on unfinished attempts
print("V9 additions:")
sdv = st.stdev
def pairs(x, y, lower):
    """(pairs in which the x run is strictly better, ties, all pairs)."""
    return (sum((a < b_) if lower else (a > b_) for a in x for b_ in y), sum(a == b_ for a in x for b_ in y), len(x) * len(y))
print("  SD over runs:", {b_: {a: round(sdv(d[b_][a]), 4) for a in "ABC"} for b_ in ("RWE-1", "HAB", "EHRSQL", "EHRSQL10")})
print("  worst run:", {"RWE-1": {a: round(max(R[a]), 4) for a in "ABC"}, "HAB": {a: round(min(Hb[a]), 4) for a in "ABC"}, "EHRSQL10": {a: min(E10[a]) for a in "ABC"}})
print("  pairs C better than A (strict, ties, all):", {"RWE-1": pairs(R["C"], R["A"], True), "HAB": pairs(Hb["C"], Hb["A"], False), "EHRSQL10": pairs(E10["C"], E10["A"], False)})
ok("all stage-1 runs of arms A, B and C on RWE-1 and HAB are present (10 each), so the spread is that of completed runs", [len(v[a]) for v in (R, Hb) for a in "ABC"], [10] * 6)
ok("SD, single pass against panel: RWE-1 0.100 against 0.020", (round(sdv(R["A"]), 3), round(sdv(R["C"]), 3)), (0.100, 0.020))
ok("SD, single pass against panel: HAB 0.109 against 0.035", (round(sdv(Hb["A"]), 3), round(sdv(Hb["C"]), 3)), (0.109, 0.035))
ok("SD, worker alone: RWE-1 0.094, HAB 0.122 (not the lower spread)", (round(sdv(R["B"]), 3), round(sdv(Hb["B"]), 3)), (0.094, 0.122))
ok("'the worker alone did not show the lower spread': B at least 0.9 of A on both tasks", (sdv(R["B"]) / sdv(R["A"]) > 0.9, sdv(Hb["B"]) / sdv(Hb["A"]) > 0.9), (True, True))
ok("worst run, single pass against panel: RWE-1 error 0.331 against 0.143", (round(max(R["A"]), 3), round(max(R["C"]), 3)), (0.331, 0.143))
ok("worst run, single pass against panel: HAB recall 0.580 against 0.826", (round(min(Hb["A"]), 3), round(min(Hb["C"]), 3)), (0.580, 0.826))
ok("run pairs, panel strictly better: RWE-1 84 of 100, 4 ties", pairs(R["C"], R["A"], True), (84, 4, 100))
ok("run pairs, panel strictly better: HAB 86 of 100, 2 ties", pairs(Hb["C"], Hb["A"], False), (86, 2, 100))
ok("does not hold for the strict EHRSQL score: SD 12.9 against 86.5, worst run -28 against -153",
   (round(sdv(E10["A"]), 1), round(sdv(E10["C"]), 1), min(E10["A"]), min(E10["C"])), (12.9, 86.5, -28, -153))
wrong = {a: (st.mean(E0[a]) - st.mean(E10[a])) / 10 for a in "ABC"}
print("  EHRSQL correct and wrong answers per run:", {a: (round(st.mean(E0[a]), 1), round(w, 2)) for a, w in wrong.items()})
ok("EHRSQL wrong answers per run: 6.4 (single pass), 9.8 (corrected panel)", (round(wrong["A"], 1), round(wrong["C"], 1)), (6.4, 9.8))
within("'about 89 of 100': EHRSQL C", st.mean(E0["C"]), 88.5, 89.5); within("'54': EHRSQL A", st.mean(E0["A"]), 53.5, 54.5)
within("'about ten per run against six': wrong answers C", wrong["C"], 9.5, 10.5); within("'about ten per run against six': wrong answers A", wrong["A"], 5.5, 6.5)
ok("'no clear further advantage over the worker alone' on database questions: B within 3 of C, p above 0.05", (abs(st.mean(E0["B"]) - st.mean(E0["C"])) < 3, p2(E0["C"], E0["B"]) > 0.05), (True, True))
pH = [r for r in pr if r["benchmark"] == "HAB" and r["metric"] == "recall"]
ok("delivered version beat the first draft in 8 of the 10 finished audit runs", (len(pH), sum(float(r["delivered"]) > float(r["first_draft"]) for r in pH)), (10, 8))
ok("no run passed the audit's official criterion", sum(d["HAB_pass"].values()), 0)
tk = open(B + "study3_EHRSQL/inputs/task.md").read()
ok("the EHRSQL task text says a wrong query is penalised and gives no amount",
   ("is penalised" in tk, bool(re.search(r"penalised (by|with)|\b10 (points|correct)|ten (points|correct)|accuracy10|-10\b", tk))), (True, False))
# the unfinished attempts: logs and the scheduler note
real401 = sorted((task(r_), num(r_)) for r_, t in logs.items() if re.search(r"401 Unauthorized|status=401", t))
ok("HTTP 401 refusals appear in two logs (RWE-1 l01, FAERS l02) and HTTP 403 in one (HAB l01)",
   (real401, sorted((task(r_), num(r_)) for r_, t in logs.items() if "403 Forbidden" in t)), ([("faers1", 2), ("rwe1", 1)], [("hab1", 1)]))
halt = [r_ for r_ in logs if cls[r_] != "finished" and "=== finished" in logs[r_]]
ok("40 unfinished = 22 with a halt line (16 at a model call, 6 on the panel's own check) + 18 logs with no finish line",
   (len(logs) - len(fin), len(halt), sum(cls[r_] != mf.REASONS[3] for r_ in halt), sum(cls[r_] == mf.REASONS[3] for r_ in halt), sum(cls[r_] != "finished" and "=== finished" not in logs[r_] for r_ in logs)), (40, 22, 16, 6, 18))

# ---------------------------------------------------------------- V10: arm D score sheet, scheduler dates and job count, recall by error family, wording
print("V10 additions:")
# (1) arm D on RWE-1 has a returned score sheet; the values drawn (recomputed against 0.70) must equal it
d5 = list(csv.DictReader(open(B + "study/results/scores_returned_v5.csv")))
ok("arm D sheet: ten rows, and its ten errors are the ten recomputed from the delivered answers against 0.70",
   (len(d5), all(abs(a - b_) < 1e-9 for a, b_ in zip(sorted(float(r["abs_log_hr_error"]) for r in d5), sorted(rw["D"])))), (10, True))
ok("arm D sheet: mean error 0.2545, trap avoided in 4 of 10", (round(st.mean(float(r["abs_log_hr_error"]) for r in d5), 4), sum(r["known_trap_avoided"] == "yes" for r in d5)), (0.2545, 4))
# (2) the scheduler's job records: dates, start order, and 73 jobs against 71 attempts
sch = list(csv.DictReader(open(B + "crossvendor/scheduler_records_arm_L_2026-11-25.txt"), delimiter="|"))
tk_ = {"rwe": "rwe1", "hab": "hab1", "sql": "ehrsql2", "fa": "faers1"}
job = {}
for r in sch:
    m_ = re.fullmatch(r"armL-([a-z]+)(\d+)", r["JobName"]); job[(tk_[m_.group(1)], int(m_.group(2)))] = r
att = {(task(r_), num(r_)) for r_ in logs}
extra = sorted(set(job) - att)
secs = lambda r: sum(int(x) * k for x, k in zip(r["Elapsed"].split(":"), (3600, 60, 1)))
print("  scheduler: jobs", len(job), "| attempts with a log", len(att), "| jobs with no log", extra, [(job[k]["State"].split()[0], secs(job[k])) for k in extra])
ok("scheduler lists 73 arm-L jobs; every one of the 71 attempts has a job", (len(sch), len(job), len(att), att <= set(job)), (73, 73, 71, True))
ok("the two jobs with no log are EHRSQL l04 and l08, cancelled after 37 and 21 seconds", (extra, [(job[k]["State"].split()[0], secs(job[k])) for k in extra]),
   ([("ehrsql2", 4), ("ehrsql2", 8)], [("CANCELLED", 37), ("CANCELLED", 21)]))
ok("every arm-L job is dated 2026-11-23 or 2026-11-24", sorted({r["Start"][:10] for r in sch}), ["2026-11-23", "2026-11-24"])
ok("arm-L jobs ran between 2026-11-23 20:22 and 2026-11-24 10:03", (min(r["Start"] for r in sch)[:16], max(r["End"] for r in sch)[:16]), ("2026-11-23T20:22", "2026-11-24T10:03"))
order = {t_: [job[k]["Start"] for k in sorted(job) if k[0] == t_] for t_ in tk_.values()}
ok("within each task the start times rise with run number", all(v == sorted(v) for v in order.values()), True)
from datetime import datetime as _dt
hs = [_dt.fromisoformat(job[("hab1", i)]["Start"]) for i in range(1, 12)]
ok("first ten HAB attempts started within 17 minutes; the eleventh ten minutes after the tenth", ((hs[9] - hs[0]).total_seconds() < 17 * 60, round((hs[10] - hs[9]).total_seconds() / 60)), (True, 10))
ok("cancelled jobs: 21 = the 18 logs with no finish line + 1 that had halted + the 2 with no log", sum(r["State"].startswith("CANCELLED") for r in sch), 21)
# (3) HAB recall by error family, stage 1 (A, B, C, D) and the finished arm-L runs
FAM = ("impossible_value", "inconsistency", "demographic_conflict")
famS = {a: {f_: st.mean(v["per_family_recall"][f_] for k, v in habA.items() if k[0] == a.lower()) for f_ in FAM} for a in "ABCD"}
print("  HAB recall by family:", {a: {f_: round(x, 2) for f_, x in v.items()} for a, v in famS.items()}, "| L", {f_: round(fam[f_], 2) for f_ in FAM})
ok("ten HAB runs in each of arms A, B, C, D", [sum(k[0] == a.lower() for k in habA) for a in "ABCD"], [10] * 4)
near = lambda got, want: all(abs(g - w) <= 0.005 + 1e-9 for g, w in zip(got, want))            # two decimals; 0.975 is printed as 0.98
ok("HAB recall by family, A B C D: impossible values", near([famS[a][FAM[0]] for a in "ABCD"], [0.73, 0.71, 0.89, 0.72]), True)
ok("HAB recall by family, A B C D: inconsistencies", near([famS[a][FAM[1]] for a in "ABCD"], [0.90, 0.86, 0.98, 0.90]), True)
ok("HAB recall by family, A B C D: demographic conflicts", near([famS[a][FAM[2]] for a in "ABCD"], [0.20, 0.39, 0.30, 0.27]), True)
ok("HAB recall by family, finished arm-L runs", near([fam[f_] for f_ in FAM], [0.97, 0.99, 0.27]), True)
ok("on demographic conflicts the panel was below its own worker; on the two rule families it was above every control",
   (famS["C"][FAM[2]] < famS["B"][FAM[2]], all(famS["C"][f_] > famS[a][f_] for f_ in FAM[:2] for a in "ABD")), (True, True))
ok("demographic conflicts stayed low (below 0.4) in every arm", all(famS[a][FAM[2]] < 0.4 for a in "ABCD") and fam[FAM[2]] < 0.4, True)

# ---------------------------------------------------------------- V11: jobs run alone, EHRSQL cancelled attempts as missing, first ten HAB slots, Table S13 detail
print("V11 additions:")
# (1) which arm-L jobs ran with no other arm-L job at the same time (scheduler start and end), and which of them finished
T0 = lambda k: _dt.fromisoformat(job[k]["Start"]); T1 = lambda k: _dt.fromisoformat(job[k]["End"])
alone = {k for k in job if not any(o != k and T0(o) < T1(k) and T0(k) < T1(o) for o in job)}
finK = {(task(r_), num(r_)) for r_ in fin}
late_h, late_s = {("hab1", i) for i in range(34, 43)}, {("ehrsql2", i) for i in range(15, 25)}
print("  jobs alone:", len(alone), "| finished among them:", len(alone & finK), "| alone and unfinished:", sorted(alone - finK),
      "| overlapped:", len(job) - len(alone), "finished among them:", sorted(finK - alone))
ok("HAB l34 to l42 (9) and EHRSQL l15 to l24 (10) each ran with no other arm-L job, and all 19 finished", (late_h <= alone, late_s <= alone, (late_h | late_s) <= finK), (True, True, True))
ok("25 jobs ran alone, 22 of them finished; the three that did not are RWE-1 l01, HAB l11 and FAERS l02", (len(alone), len(alone & finK), sorted(alone - finK)),
   (25, 22, [("faers1", 2), ("hab1", 11), ("rwe1", 1)]))
ok("the only finished runs that overlapped another arm-L job are RWE-1 l03 to l11", sorted(finK - alone), [("rwe1", i) for i in range(3, 12)])
ok("HAB l12 ran alone and finished; every other finished HAB run is l34 to l42", {k for k in finK if k[0] == "hab1"}, late_h | {("hab1", 12)})
# (2) Table 2 footnote b: the three EHRSQL attempts cancelled before a draft (l03, l06, l07) fill slots as missing deliverables (all null, 19)
nod = sorted(num(r_) for r_ in logs if "-ehrsql2-" in r_ and num(r_) not in sall)
ok("EHRSQL attempts with a log and neither draft nor finish are l03, l06 and l07, all cancelled", (nod, [job[("ehrsql2", n_)]["State"].split()[0] for n_ in nod]), ([3, 6, 7], ["CANCELLED"] * 3))
slots = sorted(set(sall) | set(nod))[:10]
V11E = {}
for nm, xs in (("primary", [19 if n_ in nod else sall[n_] for n_ in slots]),
               ("stricter", [19 if n_ in nod or (n_ in sd and NO_DELIVERY("ehrsql2", n_)) else sall[n_] for n_ in slots])):
    dlt, p1, p2_ = perm_int(xs, sA)
    hK = holm({"RWE-1": p_rwe1, "HAB": OUT6[("HAB", K if nm == "primary" else KB)][3], "EHRSQL": p1})["EHRSQL"]
    print("  EHRSQL, cancelled attempts fill slots as missing (%s): slots" % nm, slots, "values", xs, "mean %.2f L-A %.2f p1 %.4f Holm %.4f bar met %s" % (st.mean(xs), dlt, p1, hK, st.mean(xs) >= 71.8))
    V11E[nm] = (round(st.mean(xs), 1), round(dlt, 2), round(p1, 2), round(hK, 2), st.mean(xs) >= 71.8)
ok("EHRSQL with l03, l06, l07 as missing: primary reading mean, L minus A, p, Holm, bar met", V11E["primary"], (67.3, 13.05, 0.15, 0.27, False))
ok("EHRSQL with l03, l06, l07 as missing: stricter reading mean, L minus A, p, bar met", V11E["stricter"][:3] + V11E["stricter"][4:], (46.2, -8.05, 0.74, False))
# (3) the first ten HAB slots: jobs overlapped, one delivery record
ok("HAB l01 first draft recall 0.884", hd[1] / 69, 0.884, 5e-4)
ok("no arm-L log holds a usage-limit message, the word overload or a proxy failure", [r_ for r_, t_ in logs.items() if re.search(r"usage limit|overload|proxy (is |was )?(down|fail|error)", t_, re.I)], [])
ok("one arm-L log (HAB l04) holds 'Turn did not complete within 120s'", [(task(r_), num(r_)) for r_, t_ in logs.items() if re.search(r"Turn[+ ]did[+ ]not[+ ]complete[+ ]within[+ ]120s", t_)], [("hab1", 4)])
h10 = [("hab1", i) for i in range(1, 11)]
ok("first ten HAB jobs started 00:10 to 00:27 on 2026-11-24 and none ran alone", (T0(h10[0]).strftime("%d %H:%M"), T0(h10[9]).strftime("%d %H:%M"), any(k in alone for k in h10)), ("24 00:10", "24 00:26", False))
ok("five of them were cancelled at 00:35:15 or 00:35:16", sorted(job[k]["End"][11:] for k in h10 if job[k]["State"].startswith("CANCELLED")), ["00:35:15"] + ["00:35:16"] * 4)
ok("of the first ten HAB slots only l01 has a delivery record, and it delivered version 1",
   ([n_ for n_ in range(1, 11) if not NO_DELIVERY("hab1", n_)], re.findall(r"delivered\s+\S+ from (v\d)", logs["TY-hab1-l01@luna_j"])[-1:]), ([1], ["v1"]))
# (4) Table S13: family sizes, per-run ranges, precision means, flagged rows (post hoc, descriptive)
SIZE = {"impossible_value": 30, "inconsistency": 32, "demographic_conflict": 7}
ok("family sizes 30 + 32 + 7 = 69 fit every stage-1 HAB run (clusters caught = sum of family recall x size)",
   all(abs(sum(v["per_family_recall"][f_] * SIZE[f_] for f_ in FAM) - v["n_clusters_caught"]) < 1e-6 and v["n_clusters"] == 69 for v in habA.values()), True)
rng = {f_: {a: (min(x), max(x)) for a in "ABCD" for x in [[v["per_family_recall"][f_] for k, v in habA.items() if k[0] == a.lower()]]} for f_ in FAM}
rngL = {f_: (min(v["per_family_recall"][f_] for v in LH), max(v["per_family_recall"][f_] for v in LH)) for f_ in FAM}
print("  family recall ranges:", {f_: {a: "%.2f to %.2f" % x for a, x in v.items()} for f_, v in rng.items()}, "| L", {f_: "%.2f to %.2f" % x for f_, x in rngL.items()})
dem = lambda a: [round(v["per_family_recall"][FAM[2]] * 7) for k, v in habA.items() if k[0] == a]
pd_ = perm_int(dem("c"), dem("b")); pp = perm(prec["C"], prec["B"])
flg = {a: st.mean(v["n_flagged_rows"] for k, v in habA.items() if k[0] == a.lower()) for a in "ABC"}
print("  demographic C-B p two-sided %.3f | precision means" % pd_[2], {a: round(st.mean(v), 3) for a, v in prec.items()}, "C-B %.3f p %.3f" % (pp[0], pp[3]), "| flagged rows", {a: round(v) for a, v in flg.items()})
r2 = lambda x: tuple(round(v_, 2) for v_ in x)
ok("Table S13 ranges, impossible values, A B C D L", [r2(rng[FAM[0]][a]) for a in "ABCD"] + [r2(rngL[FAM[0]])], [(0.53, 0.97), (0.53, 0.97), (0.77, 1.0), (0.57, 0.97), (0.87, 1.0)])
ok("Table S13 ranges, inconsistencies, A B C D L", [r2(rng[FAM[1]][a]) for a in "ABCD"] + [r2(rngL[FAM[1]])], [(0.56, 1.0), (0.28, 1.0), (0.88, 1.0), (0.5, 1.0), (0.88, 1.0)])
ok("Table S13 ranges, demographic conflicts, A B C D L", [r2(rng[FAM[2]][a]) for a in "ABCD"] + [r2(rngL[FAM[2]])], [(0.14, 0.29), (0.14, 0.86), (0.14, 0.43), (0.14, 0.57), (0.14, 0.43)])
ok("demographic conflicts, panel against worker: p 0.45; the gap is under one cluster per run", (round(pd_[2], 2), abs(pd_[0]) < 1), (0.45, True))
ok("mean row precision A B C; panel minus worker and its p", ([round(st.mean(prec[a]), 3) for a in "ABC"], round(pp[0], 3), round(pp[3], 2)), ([0.576, 0.633, 0.581], -0.051, 0.53))
ok("mean flagged rows A B C", [round(flg[a]) for a in "ABC"], [176, 204, 208])
# (5) one arm-L RWE-1 interval holds 0.70 only at its rounded limit
edge = [(a_["ci_low"], a_["ci_high"]) for a_ in ans.values() if float(a_["ci_low"]) == 0.70 or float(a_["ci_high"]) == 0.70]
ok("one of the ten arm-L intervals has 0.70 as a limit (0.48 to 0.70); the other nine hold it strictly inside", (edge, sum(float(a_["ci_low"]) < 0.70 < float(a_["ci_high"]) for a_ in ans.values())), ([("0.48", "0.7")], 9))

# ---------------------------------------------------------------- V12: precision means beside the medians, what accuracy0 credits, numbers now stated in the Results text
print("V12 additions:")
ppa = perm(prec["C"], prec["A"])
print("  HAB row precision: medians", {a: round(st.median(v), 3) for a, v in prec.items()}, "| means", {a: round(st.mean(v), 3) for a, v in prec.items()},
      "| C-B %.3f p %.3f | C-A %.3f p %.3f" % (pp[0], pp[3], ppa[0], ppa[3]))
ok("HAB row precision medians A B C", [round(st.median(prec[a]), 3) for a in "ABC"], [0.586, 0.703, 0.569])
ok("HAB row precision, panel minus single pass (means) and its p", (round(ppa[0], 3), round(ppa[3], 2)), (0.006, 0.90))
ok("'p = 0.006 or less for each': HAB recall, panel against single pass, worker alone and self-review loop",
   all(p2(Hb["C"], Hb[a]) <= 0.006 + 5e-4 for a in "ABD"), True)
ok("'p = 0.001 or less for each': EHRSQL accuracy0, panel and worker alone against the single pass", all(p2(E0[a], E0["A"]) <= 0.001 + 5e-5 for a in "BC"), True)

# ---------------------------------------------------------------- V13: planned-rule wording, null counts of the corrected set, Table 2 RWE-1 scope
print("V13 additions:")
ok("HAB p values stated in the text: panel against single pass, worker alone, self-review loop", [round(p2(Hb["C"], Hb[a]), 3) for a in "ABD"], [0.003, 0.002, 0.006])
rule = {}
for b_, sign, need in (("RWE-1", -1, 7), ("HAB", 1, 7), ("EHRSQL10", 1, 4)):
    A_, C_ = d[b_]["A"], d[b_]["C"]
    n_ = sum(sign * (c - st.median(A_)) > 0 for c in C_)
    rule[b_] = (n_, len(C_), sign * (st.median(C_) - st.median(A_)) > 0 and n_ >= need)
rule["HAB"] = rule["HAB"][:2] + (rule["HAB"][2] and st.median(prec["C"]) >= 0.1,)      # the HAB protocol's precision floor
print("  planned rule (runs better than the A median, runs, met):", rule)
ok("planned success rule: met on RWE-1 and HAB (all ten runs), not met on EHRSQL accuracy10 (3 of 5)", rule,
   {"RWE-1": (10, 10, True), "HAB": (10, 10, True), "EHRSQL10": (3, 5, False)})
fp = lines("study3_EHRSQL/results/scores_raw_ehrsql2_panel.txt")
ok("corrected panel set is f01 to f05", sorted(fp), sorted(k for k in fp if k.startswith("f0")))
nf = [v["n_null"] for v in fp.values()]
print("  mean null answers: corrected set %.1f (%d runs)" % (st.mean(nf), len(nf)), "| A B C(first set) D", [round(nul[a], 1) for a in "ABCD"])
ok("corrected panel set: five runs, mean null answers 19.2", (len(nf), round(st.mean(nf), 1)), (5, 19.2))
ok("mean null answers A, B, first panel set, D", [round(nul[a], 1) for a in "ABCD"], [58.0, 21.9, 21.4, 51.6])   # the note prints D as 52

# ---------------------------------------------------------------- V14: delivery funnel (Table 3), how code chose the delivered version (Table S14), declared text edits
print("V14 additions:")
import collections
TASKS = ("rwe1", "hab1", "ehrsql2", "faers1")
DELIV = r"delivered\s+\S+ from v(\d)"
def first_seal(t):
    bk = re.split(r"=== cycle \d+ / \d+ : WORKER ===", t)[1:]
    return bool(bk and re.search(r"sealed_hash\s+OK", bk[0]))
# (1) the funnel, per task: scheduler jobs, attempts with a log, finished, unfinished, sealed first drafts (and those in unfinished attempts),
#     recorded deliveries (and those in unfinished attempts). Jobs from the scheduler's records, everything else from the engine logs.
FUN = {}
for b_ in TASKS:
    rs_ = [r_ for r_ in logs if task(r_) == b_]; unf = [r_ for r_ in rs_ if cls[r_] != "finished"]
    FUN[b_] = (sum(k[0] == b_ for k in job), len(rs_), len(rs_) - len(unf), len(unf), sum(first_seal(logs[r_]) for r_ in rs_), sum(first_seal(logs[r_]) for r_ in unf),
               sum(bool(re.search(DELIV, logs[r_])) for r_ in rs_), sum(bool(re.search(DELIV, logs[r_])) for r_ in unf))
FUN["all"] = tuple(sum(FUN[b_][i] for b_ in TASKS) for i in range(8))
print("  funnel (jobs, attempts, finished, unfinished, first drafts, of them unfinished, deliveries, of them unfinished):", FUN)
WANT_F = {"rwe1": (11, 11, 10, 1, 10, 0, 10, 0), "hab1": (42, 42, 10, 32, 33, 23, 11, 1), "ehrsql2": (18, 16, 10, 6, 13, 3, 10, 0), "faers1": (2, 2, 1, 1, 2, 1, 2, 1),
          "all": (73, 71, 31, 40, 58, 27, 33, 2)}
for b_, w in WANT_F.items():
    ok("Table 3 funnel, " + b_, FUN[b_], w)
ok("funnel: the first drafts of unfinished attempts are the 27 scored drafts (23 HAB, 3 EHRSQL, 1 FAERS)", {b_: FUN[b_][5] for b_ in TASKS}, draft)
ok("funnel: a recorded delivery is a selection record, per task", {b_: FUN[b_][6] for b_ in TASKS}, {b_: ct[b_]["sel"] for b_ in TASKS})
ok("funnel: the two unfinished attempts with a recorded delivery are HAB l01 and FAERS l02, each delivering its first draft",
   sorted((task(r_), num(r_), re.findall(DELIV, logs[r_])[-1]) for r_ in logs if cls[r_] != "finished" and re.search(DELIV, logs[r_])), [("faers1", 2, "1"), ("hab1", 1, "1")])
ok("funnel: every finished run sealed a first draft and has a recorded delivery", all(first_seal(t) and re.search(DELIV, t) for t in fin.values()), True)
ok("funnel: sealed first drafts plus sealed second versions are the 91 sealed versions", FUN["all"][4] + sum(
    bool(len(bk := re.split(r"=== cycle \d+ / \d+ : WORKER ===", t)[1:]) > 1 and re.search(r"sealed_hash\s+OK", bk[1])) for t in logs.values()), seal["sealed"])

# (2) how code chose the delivered version, from the logs of the 31 finished runs.
#     The rule itself is read from the engine code (observe.decide, observe.blind_check, graph.deliver_node) and re-applied here to the logged answers.
def two_orders(changed, obj):
    """The two-order rule as in the engine's decide(): (deliverable changed per order, preferred version per order) -> verdict."""
    if "no" in changed:
        return "same"
    if obj[0] == obj[1]:
        return obj[0]
    if "unknown" in obj or "same" not in obj:
        return "unknown"
    return "same"
BL = re.compile(r"OBSERVE blind\s+v(\d) vs king v(\d) -> (\w+)(?:, counted (\w+))?[^(]*\(changed \[([^\]]*)\], objective \[([^\]]*)\]\); king now v(\d)")
BR, rule_ok, deliv_ok, king_ok, gate_ok, diff_runs = {b_: collections.Counter() for b_ in TASKS}, [], [], [], [], []
for r_, t in fin.items():
    c_ = BR[task(r_)]; bl = BL.findall(t)
    assert len(bl) == 1, (r_, len(bl))                                   # two cycles, so one blind check
    new, king, verd, counted, ch, obj = bl[0][:6]; after = bl[0][6]; counted = counted or verd
    ch, obj = re.findall(r"'(\w+)'", ch), re.findall(r"'(\w+)'", obj)
    dv = re.findall(DELIV, t)[-1]; last = re.findall(r"resolver decided\s+(\w+)", t)[-1]; gate = re.findall(r"^\S+\s+gate\s+(\w+)", t, re.M)[-1]
    rule_ok.append(two_orders(ch, obj) == verd and (new, king) == ("2", "1"))
    stopped_by_gate = gate in ("NO_DELTA", "NO_OUTPUT_DELTA", "INVALID", "UNAUDITABLE")      # the gate did not positively find a change
    gate_ok.append(counted == ("same" if verd == "new" and stopped_by_gate else verd))
    king_ok.append(after == ("2" if counted == "new" else "1"))
    path = "rewind" if last == "rewind" else "best" if counted in ("same", "king") else "last"
    deliv_ok.append(dv == {"rewind": "1", "best": after, "last": "2"}[path])
    c_["n"] += 1; c_["start_v1"] += king == "1"; c_["verdict_" + verd] += 1; c_["counted_" + counted] += 1; c_["last_" + last] += 1
    c_["differ"] += obj[0] != obj[1]; c_["opposite"] += set(obj) == {"new", "king"}; c_["gate_same"] += verd == "new" and counted == "same"
    c_["deliv_" + {"rewind": "v1_rewind", "best": "v1_best", "last": "v2"}[path]] += 1; c_["ver_v" + dv] += 1
    if obj[0] != obj[1]:
        diff_runs.append((task(r_), num(r_), tuple(ch), tuple(obj), verd))
ROWS14 = ("n", "start_v1", "verdict_new", "verdict_same", "verdict_king", "verdict_unknown", "differ", "opposite", "gate_same", "counted_new", "counted_same", "counted_king",
          "last_continue", "last_raise_bar", "last_rewind", "last_stop", "deliv_v2", "deliv_v1_rewind", "deliv_v1_best")
S14 = [[BR[b_][k] for b_ in TASKS] + [sum(BR[b_][k] for b_ in TASKS)] for k in ROWS14]
print("  selection branches (RWE-1, HAB, EHRSQL, FAERS, all):", dict(zip(ROWS14, S14)))
ok("the two-order rule, applied to the two logged answers, gives the logged verdict in all 31 finished runs; each compared version 2 with version 1", (len(rule_ok), all(rule_ok)), (31, True))
ok("a 'better' verdict counts as same exactly when the gate found no change or could not verify the version", all(gate_ok), True)
ok("the best so far moves to version 2 exactly when the counted verdict is better", all(king_ok), True)
ok("the delivery rule (final rewind, else best so far if counted same or worse, else last version) gives the logged delivered version in all 31", (len(deliv_ok), all(deliv_ok)), (31, True))
WANT14 = {"n": [10, 10, 10, 1, 31], "start_v1": [10, 10, 10, 1, 31], "verdict_new": [2, 10, 7, 1, 20], "verdict_same": [3, 0, 1, 0, 4], "verdict_king": [5, 0, 2, 0, 7],
          "verdict_unknown": [0, 0, 0, 0, 0], "differ": [1, 0, 0, 0, 1], "opposite": [0, 0, 0, 0, 0], "gate_same": [0, 2, 1, 0, 3], "counted_new": [2, 8, 6, 1, 17],
          "counted_same": [3, 2, 2, 0, 7], "counted_king": [5, 0, 2, 0, 7], "last_continue": [2, 3, 3, 1, 9], "last_raise_bar": [0, 1, 0, 0, 1], "last_rewind": [5, 0, 3, 0, 8],
          "last_stop": [3, 6, 4, 0, 13], "deliv_v2": [2, 8, 6, 1, 17], "deliv_v1_rewind": [5, 0, 3, 0, 8], "deliv_v1_best": [3, 2, 1, 0, 6]}
for k, row in zip(ROWS14, S14):
    ok("Table S14, " + k, row, WANT14[k])
ok("every finished run is in exactly one verdict, one counted, one last-decision and one delivery row",
   [sum(S14[ROWS14.index(k)][4] for k in ROWS14 if k.startswith(p_)) for p_ in ("verdict_", "counted_", "last_", "deliv_")], [31] * 4)
ok("version delivered agrees with the earlier count (first draft: RWE-1 8, HAB 2, EHRSQL 4; second version 17 in all)",
   ([BR[b_]["ver_v1"] for b_ in TASKS], sum(BR[b_]["ver_v2"] for b_ in TASKS), [deliv[b_].count("v1") for b_ in TASKS]), ([8, 2, 4, 0], 17, [8, 2, 4, 0]))
ok("the one run whose two orders differed is RWE-1 l06 (one order: no change and same; the other: version 2), counted same", diff_runs, [("rwe1", 6, ("no", "yes"), ("same", "new"), "same")])


# ---------------------------------------------------------------- V15: declared text edits, the "answering nothing" line, deliveries, the five canceled EHRSQL jobs, medians
print("V15 additions:")
NOT_COVERED = []                                             # statements of the new text that no record in the study folder recomputes; printed at the end

# (1) U1: answering null to every question scores 19 on both measures; every arm mean of the strict score is below it but the unaudited set
audit_ = open(B + "study3_EHRSQL/results/SETUP_AUDIT.md").read()
ok("setup audit of the scorer: all-null scores 19 (19 unanswerable)", "All-null scores 19 (19 unanswerable)" in audit_, True)
ok("the figure script draws the same line", mf.ALL_NULL, 19)
m10 = {a: st.mean(v) for a, v in E10.items()}
m10["L, primary reading"] = st.mean(s10all[n_] for n_ in first(sd, sf))
print("  EHRSQL accuracy10 means", {a: round(v, 1) for a, v in m10.items()}, "| unaudited first panel set %.1f" % st.mean(v["accuracy10"] for v in c1))
ok("every arm mean of accuracy10 (A, B, corrected C, D, L under both countings, S) is below 19", [a for a, v in m10.items() if v >= 19], [])
ok("the unaudited panel set (21.9) is the one mean above 19", st.mean(v["accuracy10"] for v in c1) > 19, True)
ok("single runs above 19 occur in arms B, C and L only (of A, B, C, D, L)", [a for a in "ABCDL" if max(E10[a]) > 19], ["B", "C", "L"])
ok("accuracy10 medians: B 21, corrected C 32, A -7.5", (st.median(E10["B"]), st.median(E10["C"]), st.median(E10["A"])), (21, 32, -7.5))
ok("every arm mean of accuracy0 is far above 19 (the line is also drawn on panel a)", min(st.mean(v) for v in E0.values()) > 50, True)
ok("the unaudited first panel set: 90.4 on the lenient score and 21.9 on the strict one", (round(st.mean(v["accuracy0"] for v in c1), 1), round(st.mean(v["accuracy10"] for v in c1), 1)), (90.4, 21.9))

# (2) U3, U15: recorded deliveries
ok("33 of 73 stage-2 jobs recorded a delivery", (FUN["all"][6], FUN["all"][0]), (33, 73))
d11 = [hf[n_] for n_ in sorted(hf)] + [hd[1]]
ok("HAB: eleven recorded deliveries are the ten finished runs and the first draft of l01", ([n_ for n_ in sorted(hd) if not NO_DELIVERY("hab1", n_)], FUN["hab1"][6]), ([1], 11))
ok("HAB mean recall over the eleven recorded deliveries", st.mean(d11) / 69, 0.904, 5e-4)
ok("the two FAERS deliveries scored 0.874 and 0.9195", (round(F["visible"]["L"], 3), round(fa["auc"], 4)), (0.874, 0.9195))
last_cycle = lambda t_: max(int(c_) for c_ in re.findall(r"=== cycle (\d+) / \d+ :", t_))
drafts27 = [r_ for r_ in logs if cls[r_] in DRAFT]
got_ = sorted((last_cycle(logs[r_]), os.path.exists(root + r_ + "/selection.json"), (re.findall(DELIV, logs[r_]) or [""])[-1]) for r_ in drafts27)
ok("27 unfinished attempts with a sealed draft: 25 stopped in cycle 1 with no delivery, 2 stopped in cycle 2 and delivered version 1",
   (len(drafts27), got_.count((1, False, "")), got_.count((2, True, "1"))), (27, 25, 2))

# (3) U4: the two EHRSQL jobs that left no log (l04, l08) also fill slots as missing deliverables, with the three of footnote b (l03, l06, l07)
miss5 = sorted(nod + [n_ for t_, n_ in extra if t_ == "ehrsql2"])
slots5 = sorted(set(sall) | set(miss5))[:10]
ok("the five canceled EHRSQL jobs are l03, l04, l06, l07, l08; the ten slots are then l01 to l08, l15 and l16", (miss5, slots5), ([3, 4, 6, 7, 8], [1, 2, 3, 4, 5, 6, 7, 8, 15, 16]))
ok("l04 and l08 were canceled within a minute and left no log", [(job[("ehrsql2", n_)]["State"].split()[0], secs(job[("ehrsql2", n_)]) < 60, ("ehrsql2", n_) in att) for n_ in (4, 8)], [("CANCELLED", True, False)] * 2)
V15E = {}
for nm, xs, hk in (("primary", [19 if n_ in miss5 else sall[n_] for n_ in slots5], K),
                   ("stricter", [19 if n_ in miss5 or (n_ in sd and NO_DELIVERY("ehrsql2", n_)) else sall[n_] for n_ in slots5], KB)):
    dlt, p1, p2_ = perm_int(xs, sA)
    _, hp1, hp2 = perm_int(READ["HAB"][hk], hA)
    h1 = holm({"RWE-1": p_rwe1, "HAB": hp1, "EHRSQL": p1})["EHRSQL"]; h2 = holm({"RWE-1": p_rwe2, "HAB": hp2, "EHRSQL": p2_})["EHRSQL"]
    met = st.mean(xs) >= 71.8
    verdict = "Retained" if (h1 < 0.05 and met) else "Lost" if (dlt < 0 and h2 < 0.05) else "Inconclusive"       # the rule of Table 2, as in the V6 block
    print("  EHRSQL, all five canceled jobs as missing (%s): values" % nm, xs, "mean %.2f L-A %.2f one-sided p %.4f (Holm %.4f) two-sided p %.4f (Holm %.4f) bar met %s -> %s" % (
        st.mean(xs), dlt, p1, h1, p2_, h2, met, verdict))
    V15E[nm] = (round(st.mean(xs), 1), round(dlt, 2), round(p1, 2), round(h1, 2), round(p2_, 3), round(h2, 3), met, verdict, xs.count(19))
ok("EHRSQL with all five as missing, primary reading: mean, L minus A, one-sided p, Holm, bar, label", V15E["primary"][:4] + V15E["primary"][6:8], (53.3, -0.95, 0.53, 0.53, False, "Inconclusive"))
ok("EHRSQL with all five as missing, stricter reading: mean, L minus A, two-sided p, Holm, bar, label, slots at 19", V15E["stricter"][:2] + V15E["stricter"][4:], (32.2, -22.05, 0.043, 0.043, False, "Lost", 8))
ok("the primary mean (53.3) is below the single pass (54.2)", V15E["primary"][0] < round(st.mean(sA), 1), True)
ok("two of the ten slots l01 to l08, l15 and l16 hold a run that finished both cycles (Table 2, column of two-cycle finishes)", sum(n_ in sf for n_ in slots5), 2)

# (4) U8, U14, U21: FAERS values, estimates that avoided the trap, medians
ok("FAERS, names visible, arms A, B, C: 0.91 to 0.94; standard method 0.655", (round(min(F["visible"][a] for a in "ABC"), 2), round(max(F["visible"][a] for a in "ABC"), 2), F["PRR"]), (0.91, 0.94, 0.655))
free_ = [float(r_["delivered_hr"]) for r_ in mapped if r_["trap_avoided"] == "True"] + [h_ for h_, t_ in zip(D_hr, d["TRAP"]["D"]) if t_] + hrs
print("  hazard ratios of the runs that avoided the trap (arms A to D and L): n %d, %.3f to %.3f" % (len(free_), min(free_), max(free_)))
ok("every delivered hazard ratio that avoided the trap (arms A to D and L) is below the true 0.70", (len(free_), max(free_) < 0.70, round(min(free_), 2), round(max(free_), 3)), (36, True, 0.58, 0.636))
ok("stage-1 medians: RWE-1 error panel 0.113 and single pass 0.330; HAB recall panel 0.870 and single pass 0.775",
   [round(st.median(R["C"]), 3), round(st.median(R["A"]), 3), round(st.median(Hb["C"]), 3), round(st.median(Hb["A"]), 3)], [0.113, 0.330, 0.870, 0.775])

ok("D share of C, EHRSQL (%)", 100 * st.mean(cost["EHRSQL"]["D"]) / st.mean(cost["EHRSQL"]["C"]), 27, 0.5)
NOT_COVERED += ["Section 3.5: 'seven planned extension jobs were never submitted' (carried from the earlier text; no record in the study folder counts the planned jobs)",
                "Section 5.3: arm L 'ran hours to a day after arms A to D' (carried from the earlier text; the scheduler records date arm L only)"]
ok("with names masked every arm dropped by about 0.14 to 0.20 (the two FAERS rows of Table 1 give the values)", (round(min(F["visible"][a] - F["masked"][a] for a in "ABC"), 2), round(max(F["visible"][a] - F["masked"][a] for a in "ABC"), 2)), (0.14, 0.20))
ok("Figure 4 no longer draws an unqualified headline", [x in open(os.path.join(HERE, "make_figures.py")).read() for x in ("Bar met under the preregistered rule", "scored as high as the panel", "Bar met under our reading of the rule (lenient score).")], [False, False, True])

ok("the cover letter's funnel counts are those of Table 3", (FUN["all"][0], FUN["all"][1], FUN["all"][2], FUN["all"][6]), (73, 71, 31, 33))

ok("Table S6: arm L's RWE-1 cells (mean 0.1259, 10 of 10 intervals, 10 of 10 avoided) are the arm-L sheet", (round(st.mean(L), 4), sum(r["ci_contains_true_value"] == "yes" for r in sheet), sum(r["known_trap_avoided"] == "yes" for r in sheet)), (0.1259, 10, 10))
txt10 = [(r["method"] + " " + r["assumptions_and_checks"]).lower() for r in rs]
ok("what the study files show of the design: all ten answers report 2,000 people and adjust for the six covariates of the reference adjustment set",
   [all(w in t_ for t_ in txt10) for w in ("2,000", "age", "sex", "severity", "comorbidity count", "prior-year hospitalisations", "egfr")], [True] * 7)


# (9) the self-check test: Table S16 and the body sentences, from study5_selfcheck/results/runs_table.csv
sc = list(csv.DictReader(open(B + "study5_selfcheck/results/runs_table.csv")))
g = {k: [r for r in sc if r["group"] == k] for k in "AB"}
col = lambda k, c: [float(r[c]) for r in g[k]]
def perm2(a, b):                                    # exact two-sided permutation on the difference in means
    v = a + b; tot = sum(v); obs = abs(st.mean(a) - st.mean(b)); n = len(a); hit = cnt = 0
    for i in itertools.combinations(range(len(v)), n):
        x = sum(v[j] for j in i); cnt += 1; hit += abs(x / n - (tot - x) / (len(v) - n)) >= obs - 1e-12
    return hit / cnt
gain = {k: [d - v for d, v in zip(col(k, "recall_delivered"), col(k, "recall_v1"))] for k in "AB"}
ok("self-check test: ten runs per group, all completed, version 2 sealed and delivered, none passed",
   (len(g["A"]), len(g["B"]), {(r["state"], r["v2_sealed"], r["delivered"], r["n_pass"]) for r in sc}), (10, 10, {("COMPLETED", "True", "v2", "0")}))
ok("self-check test: delivered recall means", tuple(round(st.mean(col(k, "recall_delivered")), 3) for k in "AB"), (0.884, 0.742))
ok("self-check test: first-draft recall means", tuple(round(st.mean(col(k, "recall_v1")), 3) for k in "AB"), (0.803, 0.719))
ok("self-check test: mean gains", tuple(round(st.mean(gain[k]), 3) for k in "AB"), (0.081, 0.023))
ok("self-check test: p delivered, version 1, gains", (round(perm2(col("A", "recall_delivered"), col("B", "recall_delivered")), 4), round(perm2(col("A", "recall_v1"), col("B", "recall_v1")), 2), round(perm2(gain["A"], gain["B"]), 3)), (0.0007, 0.11, 0.086))
ok("self-check test: runs whose recall rose", tuple(sum(x > 1e-9 for x in gain[k]) for k in "AB"), (9, 1))
ok("self-check test: cost per run", tuple(round(st.mean(col(k, "cost_usd")), 2) for k in "AB"), (4.42, 0.87))
# Table S16 is printed in three parts: recall, precision and flagged rows (parts A and B), then turns, retries, cost and minutes (part C). The F1 column is no longer printed.
grp = lambda r: "Panel" if r["group"] == "A" else "Self-check"
want = ["| %d | %s | %s | %.3f | %.3f | %.3f | %s |" % (int(r["pair"]), grp(r), r["job"], float(r["recall_v1"]), float(r["recall_delivered"]), float(r["precision"]), r["n_flagged_rows"]) for r in sc]
want += ["| Mean | %s |  | %.3f | %.3f | %.3f | %.1f |" % ((n,) + tuple(st.mean(col(k, c)) for c in ("recall_v1", "recall_delivered", "precision", "n_flagged_rows"))) for k, n in (("A", "Panel"), ("B", "Self-check"))]
want += ["| %d | %s | %s | %s | %.2f | %.1f |" % (int(r["pair"]), grp(r), r["worker_turns"], r["nudges_or_retries_logged"], float(r["cost_usd"]), float(r["minutes"])) for r in sc]
want += ["| Mean | %s | %.1f | %.1f | %.2f | %.1f |" % ((n,) + tuple(st.mean(col(k, c)) for c in ("worker_turns", "nudges_or_retries_logged", "cost_usd", "minutes"))) for k, n in (("A", "Panel"), ("B", "Self-check"))]
ok("'about five times': the panel's mean cost over the self-check's", round(st.mean(col("A", "cost_usd")) / st.mean(col("B", "cost_usd")), 1), 5.1)
ok("self-check test: mean minutes per run", tuple(round(st.mean(col(k, "minutes")), 1) for k in "AB"), (16.5, 7.0))
t3 = [lab + " | " + " | ".join(str(FUN[b_][i]) for b_ in TASKS + ("all",)) + " |" for i, lab in enumerate((
      "| Scheduler jobs", "| Attempts (jobs that left a log)", "| Finished both cycles", "| Did not finish", "| Sealed a first draft",
      "| of these, in attempts that did not finish (all scored afterward)", "| Delivery recorded by the engine", "| of these, in attempts that did not finish (first draft delivered)"))]
# Table S17 (three cases read from existing records): the two counts it adds are read from the engine log of that run, and the other mechanisms it names are checked on the logs
l12, l15, l06 = (logs[[r_ for r_ in logs if t_ in r_][0]] for t_ in ("-hab1-l12@", "-ehrsql2-l15@", "-rwe1-l06@"))
# ---- 2026-11-28, seven approved changes: two rule-chosen cases in Table S17, the provenance note on cycles_run, Table S19, Section 5.2
SEL7 = {r_: json.load(open(root + r_ + "/selection.json")) for r_ in fin}
def named7(t):                      # the gate's cycle-2 line "N changed: n named by a finding"
    m_ = re.findall(r"changes_were_named\s+\S+\s+(\d+) changed: (\d+) named by a finding, (\d+) named by no finding", t)
    return tuple(int(v) for v in m_[-1]) if m_ else None
PR7 = {(r_["run"], r_["metric"]): (float(r_["first_draft"]), float(r_["delivered"])) for r_ in pr}
elig7 = [r_ for r_ in fin if ("-hab1-" in r_ or "-ehrsql2-" in r_) and (re.findall(DELIV, logs[r_]) or [""])[-1] == "2" and named7(logs[r_]) and 2 * named7(logs[r_])[1] > named7(logs[r_])[0]]
eh7 = sorted(r_ for r_ in elig7 if "-hab1-" in r_); es7 = sorted(r_ for r_ in elig7 if "-ehrsql2-" in r_)
gain7 = {r_: PR7[(r_, "recall")][1] - PR7[(r_, "recall")][0] for r_ in eh7}
loss7 = {r_: PR7[(r_, "accuracy10")][1] - PR7[(r_, "accuracy10")][0] for r_ in es7}
best7 = max(gain7, key=gain7.get); worst7 = min(loss7, key=loss7.get)
ok("Table S17 rule: three eligible HAB runs and six eligible EHRSQL runs; largest recall gain is HAB l36; largest strict-score loss is EHRSQL l20",
   (len(eh7), len(es7), num(best7), num(worst7)), (3, 6, 36, 20))
ok("Table S17 rule: recall fell in none of the eligible HAB runs; RS(10) fell in three of the six eligible EHRSQL runs; no eligible run lost recall, so the loss case is on RS(10)",
   (sum(v < 0 for v in gain7.values()), sum(v < 0 for v in loss7.values())), (0, 3))
t36, t20 = logs[best7], logs[worst7]
ok("Table S17, HAB l36: 245 changed decisions, 167 named by a finding, 78 by none; cycle-2 replay succeeded; both orders preferred version 2; version 2 delivered; gate CONSISTENT_ONLY",
   (named7(t36), len(re.findall(r"seal_replays\s+OK", t36)), "(changed ['yes', 'yes'], objective ['new', 'new'])" in t36, (re.findall(DELIV, t36) or [""])[-1], bool(re.search(r"gate\s+CONSISTENT_ONLY", t36))),
   ((245, 167, 78), 2, True, "2", True))
ok("Table S17, HAB l36: recall 0.652 to 0.913, precision 0.639 to 0.653, 28 closing concerns",
   (tuple(round(v, 3) for v in PR7[(best7, "recall")] + PR7[(best7, "precision")]), len(SEL7[best7]["closing"]["concerns"])), ((0.652, 0.913, 0.639, 0.653), 28))
ok("Table S17, EHRSQL l20: five changed decisions, all five named by a finding; cycle-2 replay succeeded; both orders preferred version 2; the log grades the fix as helped; version 2 delivered",
   (named7(t20), len(re.findall(r"seal_replays\s+OK", t20)), "(changed ['yes', 'yes'], objective ['new', 'new'])" in t20, re.findall(r"fix_graded\s+OK\s+(\w+)", t20)[-1], (re.findall(DELIV, t20) or [""])[-1]),
   ((5, 5, 0), 2, True, "helped", "2"))
ok("Table S17, EHRSQL l20: RS(0) 80 to 81, RS(10) -80 to -109, seven closing concerns",
   (PR7[(worst7, "accuracy0")], PR7[(worst7, "accuracy10")], len(SEL7[worst7]["closing"]["concerns"])), ((80.0, 81.0), (-80.0, -109.0), 7))
# provenance note: the stored cycles_run field of EHRSQL l15, and of every finished run, against the log
r15 = [r_ for r_ in fin if "-ehrsql2-l15@" in r_][0]
ok("EHRSQL l15 selection record as stored: cycles_run 1, cycles_requested 2, two audit entries; its log ends with a two-cycle finish line",
   (SEL7[r15]["cycles_run"], SEL7[r15]["cycles_requested"], len(SEL7[r15]["audit"]), bool(re.search(r"=== finished: cycles=2 ", logs[r15]))), (1, 2, 2, True))
rew7 = [r_ for r_ in fin if re.findall(r"resolver decided\s+(\w+)", logs[r_])[-1] == "rewind"]
ok("cycles_run is 1 in all eight finished L runs whose final decision was a rewind and 2 in the other 23; every finished log has the two-cycle finish line",
   (len(rew7), sorted({SEL7[r_]["cycles_run"] for r_ in rew7}), len(fin) - len(rew7), sorted({SEL7[r_]["cycles_run"] for r_ in fin if r_ not in rew7}), all("=== finished: cycles=2 " in logs[r_] for r_ in fin),
    all((re.findall(DELIV, logs[r_]) or [""])[-1] == "1" for r_ in rew7)), (8, [1], 23, [2], True, True))
NOT_COVERED += ["Table S17: the wording of the three cases beyond the log lines checked above (for example 'untraceable input receipts', 'its benchmark score was unavailable')",
                "Notes for Table S17: the canned explanation described for EHRSQL l15 (the cycles_run field is checked above)",
                "Notes for Table S16, paragraph on the later scripts (3600-second limit, two settings, partition): described from the run scripts, not recomputed",
                "Data availability, Code availability, Ethics statement, Public release scope: statements about the planned release, not numbers"]
print("  not recomputed from a record (%d):" % len(NOT_COVERED))
for x_ in NOT_COVERED:
    print("    -", x_)

# ---------------------------------------------------------------- release additions
# Numeric parts of checks whose other part compared a sentence of the manuscript or a file that is not released.
ok("release: arm D on RWE-1, mean error 0.2545, recomputed from the ten delivered answers against 0.70", round(st.mean(rw["D"]), 4), 0.2545)
ok("release: 39 overlapping HAB and EHRSQL jobs, none finished", (sum(k[0] in ("hab1", "ehrsql2") for k in set(job) - alone), len({k for k in finK if k[0] in ("hab1", "ehrsql2")} - alone)), (39, 0))
ok("release: arm D EHRSQL spend 0.49 of the panel's 1.81 is about 27%", round(100 * 0.49 / 1.81), 27)
ok("release: Table S17, HAB l12: 252 changed decisions, 106 named by a finding, version 2 delivered", ("252 changed: 106 named by a finding" in l12, (re.findall(DELIV, l12) or [""])[-1]), (True, "2"))
ok("release: Table S17, EHRSQL l15: six of seven items mismatched on replay, the resolver rewound, version 1 delivered",
   ("REPLAY_MISMATCH: 6 of 7 do not follow the declared rule" in l15, "resolver decided   rewind" in l15, (re.findall(DELIV, l15) or [""])[-1]), (True, True, "1"))
ok("release: Table S17, RWE-1 l06: the two orders reported changed = no/yes and preference = same/new, version 1 delivered",
   ("(changed ['no', 'yes'], objective ['same', 'new'])" in l06, (re.findall(DELIV, l06) or [""])[-1]), (True, "1"))

# ---------------------------------------------------------------- later self-check test (Supplementary Table S16): records of the 20 runs
# Seal, session, job and cost records against the per-run table and the reduced logs. The delivered row files are not released, so a seal hash
# is compared with the hash the log and the selection record print, not with the file it seals.
print("later self-check test, run records:")
MWD = B + "study5_selfcheck/"
mw_t = {r_["run"]: r_ for r_ in csv.DictReader(open(MWD + "results/runs_table.csv"))}
mw_runs = sorted(d_ for d_ in os.listdir(MWD + "run_logs") if os.path.isdir(MWD + "run_logs/" + d_))
mw_j = lambda r_, f_: json.load(open(MWD + "run_logs/%s/%s" % (r_, f_)))
mw_log = {r_: open(MWD + "run_logs/%s/work/engine.log" % r_).read() for r_ in mw_runs}
mw_seal = {r_: (mw_j(r_, "work.observe/sealed/v1.json")["flagged_rows.csv"], mw_j(r_, "work.observe/sealed/v2.json")["flagged_rows.csv"]) for r_ in mw_runs}
ok("self-check records: one folder for each of the 20 runs of the table, ten per group, none missing", (mw_runs == sorted(mw_t), [sum(mw_t[r_]["group"] == g_ for r_ in mw_runs) for g_ in "AB"]), (True, [10, 10]))
ok("self-check records: both seal records of every run hold a SHA-256 hash of the delivered row file; the table says both versions were sealed and matched",
   (all(re.fullmatch(r"[0-9a-f]{64}", h_) for r_ in mw_runs for h_ in mw_seal[r_]), {(mw_t[r_]["v1_matches_seal"], mw_t[r_]["v2_matches_seal"], mw_t[r_]["v2_sealed"]) for r_ in mw_runs}), (True, {("True", "True", "True")}))
mw_sh = {r_: re.findall(r"sealed_hash\s+OK\s+([0-9a-f]+)", mw_log[r_]) for r_ in mw_runs}
ok("self-check records: the first hash a log prints at a seal is that of the version-1 seal record and the last that of the version-2 seal record, in all 20 runs",
   sum(len(mw_sh[r_]) >= 2 and mw_seal[r_][0].startswith(mw_sh[r_][0]) and mw_seal[r_][1].startswith(mw_sh[r_][-1]) for r_ in mw_runs), 20)
mw_sel = {r_: mw_j(r_, "work/selection.json") for r_ in mw_runs if os.path.exists(MWD + "run_logs/%s/work/selection.json" % r_)}
ok("self-check records: a selection record for each panel run and none for a self-check run; each selects version 2 and its hash is that of the version-2 seal record",
   (sorted(mw_sel) == [r_ for r_ in mw_runs if mw_t[r_]["group"] == "A"], sum(s_["selected_id"] == "v2" and s_["sha256"] == mw_seal[r_][1] for r_, s_ in mw_sel.items()),
    {(mw_t[r_]["group"], mw_t[r_]["delivered"], mw_t[r_]["selection"]) for r_ in mw_runs}), (True, 10, {("A", "v2", "yes"), ("B", "v2", "n/a")}))
mw_ses = {r_: [json.loads(l_) for l_ in open(MWD + "run_logs/%s/work.observe/sessions.jsonl" % r_) if l_.strip()] for r_ in mw_runs}
mw_w = {r_: {x_["session"] for x_ in mw_ses[r_] if x_["agent"] == "panel"} for r_ in mw_runs}
ok("self-check records: one worker session per run, and every resumed worker turn in the log names that session; a self-check run has no session of any other role",
   (sorted({len(v_) for v_ in mw_w.values()}), sum(all(any(s_.startswith(x_) for s_ in mw_w[r_]) for x_ in re.findall(r"\(resume ([0-9a-f]+)\)", mw_log[r_])) for r_ in mw_runs),
    sorted({x_["agent"] for r_ in mw_runs if mw_t[r_]["group"] == "B" for x_ in mw_ses[r_]})), ([1], 20, ["panel"]))
mw_san = open(os.path.join(os.path.dirname(HERE), "SANITIZATION.md")).read()
mw_p = re.search(r"^([0-9a-f]{64})  [0-9a-f]{64}  records/study5_selfcheck/EXPECTED_SENT_PROMPT\.txt$", mw_san, re.M)
ok("self-check records: every self-check log prints, for its second turn, the hash listed as the original of EXPECTED_SENT_PROMPT.txt",
   sum(mw_p is not None and mw_p.group(1) in re.findall(r"group B prompt sent \(sha256 ([0-9a-f]{64}),", mw_log[r_]) for r_ in mw_runs if mw_t[r_]["group"] == "B"), 10)
mw_jobs = [l_.split("\t") for l_ in open(MWD + "run_logs/jobs.tsv").read().strip().split("\n")]
ok("self-check records: the job table lists the 20 jobs of the per-run table, all COMPLETED, and each has its job log",
   (sorted((j_[2], j_[3], j_[4]) for j_ in mw_jobs) == sorted((r_, mw_t[r_]["job"], mw_t[r_]["state"]) for r_ in mw_runs), {j_[4] for j_ in mw_jobs},
    all(os.path.exists(MWD + "run_logs/%s/job-%s.log" % (j_[2], j_[3])) for j_ in mw_jobs)), (True, {"COMPLETED"}, True))
ok("self-check records: the cost of every run in the table is the total of its cost record", sum(abs(float(mw_t[r_]["cost_usd"]) - mw_j(r_, "work.observe/cost.json")["total_cost_usd"]) < 5e-5 for r_ in mw_runs), 20)
ok("self-check records: the retries logged are those of the table (two in one panel run, none elsewhere), and every log ends with a finish line",
   ({r_: len(re.findall(r"\bRETRY\b", mw_log[r_])) for r_ in mw_runs} == {r_: int(mw_t[r_]["nudges_or_retries_logged"]) for r_ in mw_runs}, sum(int(mw_t[r_]["nudges_or_retries_logged"]) for r_ in mw_runs),
    sum("=== finished: cycles=" in mw_log[r_] for r_ in mw_runs)), (True, 2, 20))


bad = [c for c in CHECKS if not c[3]]
print("checks of the authors' full script that are not in this version (%d of %d), by the file they need:" % (sum(NOT_HERE.values()), FULL))
for k_, v_ in NOT_HERE.items():
    print("    - %d: %s" % (v_, k_))
print(("PASS: %d checks, every value recomputed from the released files matches the value quoted in the paper" % len(CHECKS)) if not bad else "FAIL: %d of %d checks" % (len(bad), len(CHECKS)))
sys.exit(1 if bad else 0)
