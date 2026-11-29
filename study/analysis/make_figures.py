#!/usr/bin/env python3
"""Data figures of the manuscript, drawn with matplotlib from the files under supplemental/.

    python make_figures.py            (needs matplotlib; no other package)
    python make_figures.py Figure_3_HAB Figure_4_EHRSQL      (only the figures named)

Writes, into ../../figures/, each as .pdf (vector), .svg (vector) and .png (300 dpi), at final size:
  Figure_2_RWE1            treatment-effect task: every run, the trap strip, arms A, B, C, D, L
  Figure_3_HAB             EHR data-quality audit: every run, arms A, B, C, D, L and the judges' model alone (S, post hoc);
                           first draft against delivered version within the finished arm-L runs (post hoc)
  Figure_4_EHRSQL          text-to-SQL: every run on the lenient and on the strict score, with the same two post hoc additions
  Figure_5_FAERS_pilot     drug-safety pilot: one run per arm, names visible and names hidden
  Supplementary_Figure_S1_attempt_flow    what happened to every arm L attempt, counted from the run logs
  Graphical_abstract       the loop and the benchmarks (three confirmatory, one pilot)
Rules this script keeps:
  * every plotted value, every count and every number in a headline is read from a file, never typed in;
  * a value is plotted exactly: points are spread sideways only, never up or down;
  * no value axis is cut: each starts at zero or covers the whole scale of the measure;
  * check() compares each recomputed mean with the locked value and stops on a mismatch;
  * no file whose name contains "labels", "key" or "PRIVATE" is opened or listed;
  * Figure_1_* is never written.
The FAERS values are the areas under the curve printed by the scorer into the two pilot notes and the arm L result
note; they cannot be recomputed here because that needs the reference labels, which this script never opens.
"""
import csv, glob, json, math, os, re, statistics as st, sys, textwrap
from collections import Counter, OrderedDict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(os.path.dirname(HERE), "records")          # the released records
OUT = os.path.join(os.path.dirname(S), "figures")
QA = os.path.join(OUT, "qa")
MANUSCRIPT = os.path.join(HERE, "Manuscript_V15.md")       # its first line is the title drawn on the graphical abstract
FORBIDDEN = re.compile(r"labels|key|PRIVATE", re.I)


def safe(path):
    """Refuse any path with a forbidden word in a file or folder name below supplemental/."""
    assert not FORBIDDEN.search(os.path.relpath(path, S)), "refused: " + path
    return path


def score_lines(rel):
    """Lines '<run> {json}' -> {run: dict}, in file order."""
    out = OrderedDict()
    for line in open(safe(os.path.join(S, rel))):
        if "{" in line:
            out[line.split()[0]] = json.loads(line[line.index("{"):line.rindex("}") + 1])
    return out


def rows(rel):
    return list(csv.DictReader(open(safe(os.path.join(S, rel)))))


def text(rel):
    return open(safe(os.path.join(S, rel))).read()


# ---------------------------------------------------------------- data
ARMS = ["A", "B", "C", "D", "L"]
PLAIN = {"A": "Single pass", "B": "Worker alone\n(first draft)", "C": "Panel, judges\nfrom the same\nvendor",
         "D": "Self-review\nloop", "L": "Panel, judges\nfrom another\nvendor",
         "L1": "L, primary:\npreregistered\nrule, first drafts", "L2": "L, deviation:\nfinished\nruns only",
         "S": "Judges' model\nalone, single\npass (post hoc)"}
TRAP_ERROR = 0.30            # a run that took the RWE-1 trap has an error above this; checked against the scorer's flags


def load():
    d = {"RWE-1": {}, "HAB": {}, "EHRSQL": {}, "EHRSQL10": {}, "TRAP": {}}
    # RWE-1: absolute log hazard-ratio error per run, and the scorer's flag "trap avoided"
    mapped = rows("study/results/scores_mapped.csv")
    for a in "ABC":
        d["RWE-1"][a] = [float(r["abs_log_hr_error"]) for r in mapped if r["arm"] == a]
        d["TRAP"][a] = [r["trap_avoided"] == "True" for r in mapped if r["arm"] == a]
    # Arm D has answers but no score file. The score is |ln(HR / reference)|; the reference is recovered from the
    # scored runs (delivered_hr * exp(error) or * exp(-error)), and must be one number for all 30 of them.
    ref = Counter()
    for r in mapped:
        hr, e = float(r["delivered_hr"]), float(r["abs_log_hr_error"])
        ref[round(hr * math.exp(e), 6)] += 1
    (reference, n_ref), = ref.items()
    assert n_ref == len(mapped) == 30
    d["RWE-1"]["D"] = [abs(math.log(json.load(open(safe(f)))["hazard_ratio"] / reference))
                       for f in sorted(glob.glob(os.path.join(S, "armD/rwe1_answers/d*.json")))]
    # Arm L on RWE-1: the ten values of the returned score sheet (shuffled ids R01-R10; the order does not matter).
    sheet = rows("crossvendor/scores_author_L_v2_rwe1_raw.csv")
    d["RWE-1"]["L"] = [float(r["abs_log_hr_error"]) for r in sheet]
    d["TRAP"]["L"] = [r["known_trap_avoided"] == "yes" for r in sheet]
    # In every scored arm the flag and the size of the error say the same thing, so arm D, which has no flag,
    # is read from the size of its errors.
    for a in "ABCL":
        assert d["TRAP"][a] == [e < TRAP_ERROR for e in d["RWE-1"][a]], a
    d["TRAP"]["D"] = [e < TRAP_ERROR for e in d["RWE-1"]["D"]]
    # HAB: recall
    hab = score_lines("study2_HAB/results/scores_raw.txt")
    hab.update(score_lines("study2_HAB/results/scores_raw_ext.txt"))
    hab.update(score_lines("armD/hab_scores.txt"))
    for a in "ABCD":
        d["HAB"][a] = [v["recall"] for k, v in hab.items() if k[0] == a.lower()]
    d["HAB_pass"] = {a: sum(v["n_pass"] for k, v in hab.items() if k[0] == a.lower()) for a in "ABCD"}
    # EHRSQL: accuracy0 (lenient) and accuracy10 (strict)
    sql = score_lines("study3_EHRSQL/results/scores_raw.txt")
    for r in rows("study3_EHRSQL/results/EHRSQL_runs.csv"):          # the csv and the raw file must agree
        assert sql[r["run"]]["accuracy0"] == float(r["accuracy0"]), r["run"]
    sql.update(score_lines("study3_EHRSQL/results/scores_raw_ext.txt"))
    sql.update(score_lines("armD/sql_scores.txt"))
    for a in "ABCD":
        d["EHRSQL"][a] = [v["accuracy0"] for k, v in sql.items() if k[0] == a.lower()]
        d["EHRSQL10"][a] = [v["accuracy10"] for k, v in sql.items() if k[0] == a.lower()]
    d["EHRSQL_null_A"] = st.mean(v["n_null"] for k, v in sql.items() if k[0] == "a")
    # Arm C on EHRSQL has two sets (BENCHMARK_TRACKER.md, section 3): c01-c07 ran without the gate helper file;
    # the fixed rerun "ehrsql2" (5 runs) is the one arm L repeats, so it is the one drawn.
    d["EHRSQL_C_first_set"] = d["EHRSQL"]["C"]
    c2 = score_lines("study3_EHRSQL/results/scores_raw_ehrsql2_panel.txt").values()
    d["EHRSQL"]["C"] = [v["accuracy0"] for v in c2]
    d["EHRSQL10"]["C"] = [v["accuracy10"] for v in c2]
    # Arm L, HAB and EHRSQL
    L = score_lines("crossvendor/scores_L_interim_2026-11-24.txt")
    d["HAB"]["L"] = [v["recall"] for k, v in L.items() if k.startswith("hab")]
    # Arm L on HAB under the preregistered counting rule: each of the ten slots is filled by the first attempt that has a worker draft
    # (run-number order). Draft scores: metrics only, written by crossvendor/score_excluded_drafts.py.
    dr = {int(re.search(r"-l(\d+)@", r["run"]).group(1)): float(r["value"])
          for r in rows("crossvendor/excluded_drafts_scores_2026-11-24.csv") if r["benchmark"] == "HAB" and r["metric"] == "recall"}
    fin = {int(k[3:]): v["recall"] for k, v in L.items() if k.startswith("hab")}
    both = {**dr, **fin}
    d["HAB"]["L1"] = [both[n] for n in sorted(both)[:10]]
    d["HAB_L1_drafts"] = sum(n in dr for n in sorted(both)[:10])
    d["HAB_drafts"] = len(dr)
    d["HAB_pass"]["L"] = sum(v["n_pass"] for k, v in L.items() if k.startswith("hab"))
    d["EHRSQL"]["L"] = [v["accuracy0"] for k, v in L.items() if k.startswith("sql")]
    d["EHRSQL10"]["L"] = [v["accuracy10"] for k, v in L.items() if k.startswith("sql")]
    d["L_scored"] = {"hab1": sorted(int(k[3:]) for k in L if k.startswith("hab")),
                     "ehrsql2": sorted(int(k[3:]) for k in L if k.startswith("sql"))}
    # FAERS pilot: one value per arm, as printed by the scorer into the notes (see the module docstring)
    row = r"^\| ([ABC]) [^|]*\| (0\.\d+) \|"
    vis, mask = text("study4_FAERS/results/PILOT_NOTE.md"), text("study4_FAERS/results/MASKED_PILOT_NOTE.md")
    d["FAERS"] = {"visible": {a: float(v) for a, v in re.findall(row, vis, re.M)},
                  "masked": {a: float(v) for a, v in re.findall(row, mask, re.M)}}
    (prr,) = set(re.findall(r"PRR (0\.\d+)", vis + mask))
    d["FAERS"]["PRR"] = float(prr)
    (auc, done, planned), = re.findall(r"FAERS visible l01: AUC (0\.\d+).*?(\d) of (\d) runs",
                                       text("crossvendor/RESULTS_L_confirmatory_2026-11-24.md"))
    d["FAERS"]["visible"]["L"] = float(auc)
    d["FAERS"]["L_runs"] = (int(done), int(planned))
    assert all(sorted(d["FAERS"][c]) == s for c, s in (("visible", list("ABCL")), ("masked", list("ABC"))))
    # Post hoc: the judges' model alone in a single pass (S), ten runs per task; metrics only, written by crossvendor/score_luna_single.py
    single = rows("crossvendor/luna_single_scores_2026-11-25.csv")
    for b, m in (("HAB", "recall"), ("EHRSQL", "accuracy0"), ("EHRSQL10", "accuracy10")):
        d[b]["S"] = [float(r["value"]) for r in single if r["benchmark"] == b[:6] and r["metric"] == m]
        assert len(d[b]["S"]) == 10, (b, len(d[b]["S"]))
    # Post hoc: sealed first draft and delivered version of each finished arm-L run; metrics only, written by crossvendor/score_paired.py
    pairs = rows("crossvendor/paired_first_vs_delivered_2026-11-24.csv")
    d["PAIRED"] = {m: [(float(r["first_draft"]), float(r["delivered"])) for r in pairs if r["metric"] == m]
                   for m in ("recall", "precision", "accuracy0", "accuracy10")}
    for m, b in (("recall", "HAB"), ("accuracy0", "EHRSQL"), ("accuracy10", "EHRSQL10")):   # the delivered values are the finished arm-L runs
        assert len(d["PAIRED"][m]) == 10 and all(abs(x - y) < 1e-9 for x, y in zip(sorted(v for _, v in d["PAIRED"][m]), sorted(d[b]["L"]))), m
    assert len(d["PAIRED"]["precision"]) == 10 and all(r["delivered_hash_in_selection"] == "True" for r in pairs)
    return d


LOCKED = {("RWE-1", "A"): (0.2534, 10, 4), ("RWE-1", "B"): (0.1605, 10, 4), ("RWE-1", "C"): (0.1196, 10, 4),
          ("RWE-1", "D"): (0.2545, 10, 4), ("RWE-1", "L"): (0.1259, 10, 4),
          ("HAB", "A"): (0.757, 10, 3), ("HAB", "B"): (0.748, 10, 3), ("HAB", "C"): (0.871, 10, 3),
          ("HAB", "D"): (0.757, 10, 3), ("HAB", "L"): (0.906, 10, 3), ("HAB", "L1"): (0.806, 10, 3),
          ("EHRSQL", "A"): (54.2, 8, 1), ("EHRSQL", "B"): (88.1, 7, 1), ("EHRSQL", "C"): (89.4, 5, 1),
          ("EHRSQL", "D"): (58.0, 5, 1), ("EHRSQL", "L"): (86.8, 10, 1),
          ("EHRSQL10", "A"): (-9.5, 8, 1), ("EHRSQL10", "B"): (-1.9, 7, 1), ("EHRSQL10", "C"): (-8.6, 5, 1),
          ("EHRSQL10", "D"): (-28.0, 5, 1), ("EHRSQL10", "L"): (-26.2, 10, 1)}
LOCKED_FAERS = {("visible", "A"): 0.910, ("visible", "B"): 0.922, ("visible", "C"): 0.940, ("visible", "L"): 0.874,
                ("masked", "A"): 0.769, ("masked", "B"): 0.748, ("masked", "C"): 0.736}
LOCKED_TRAP_TAKEN = {"A": 6, "B": 2, "C": 0, "D": 6, "L": 0}
BAR = {"RWE-1": 0.1865, "HAB": 0.814, "EHRSQL": 71.8}            # pre-registered retention bars for arm L
BAR_WORD = {"RWE-1": "at most", "HAB": "at least", "EHRSQL": "at least"}


def check(d):
    print("recomputed means (n):")
    for b in ("RWE-1", "HAB", "EHRSQL", "EHRSQL10"):
        print("  %-8s" % b, "  ".join("%s %.4f (%d)" % (a, st.mean(d[b][a]), len(d[b][a])) for a in ARMS))
    for (b, a), (want, n, nd) in LOCKED.items():
        got = st.mean(d[b][a])
        # 54.25 is locked as 54.2, so compare within half a unit of the last locked digit, plus a hair
        assert len(d[b][a]) == n and abs(got - want) <= 0.5 * 10 ** -nd + 1e-9, (b, a, len(d[b][a]), got, want)
    for (c, a), want in LOCKED_FAERS.items():
        assert abs(d["FAERS"][c][a] - want) <= 0.0005 + 1e-9, (c, a, d["FAERS"][c][a], want)
    taken = {a: d["TRAP"][a].count(False) for a in ARMS}
    assert taken == LOCKED_TRAP_TAKEN and all(len(d["TRAP"][a]) == 10 for a in ARMS), taken
    assert set(d["HAB_pass"].values()) == {0}, d["HAB_pass"]
    for b in BAR:                                                # the finished arm-L runs meet each bar
        m = st.mean(d[b]["L"])
        assert (m <= BAR[b]) if b == "RWE-1" else (m >= BAR[b]), (b, m)
    assert st.mean(d["HAB"]["L1"]) < BAR["HAB"] and d["HAB_L1_drafts"] == 10   # under the preregistered rule HAB is below its bar: ten first drafts
    print("  RWE-1 runs that took the trap:", taken, "| HAB official passes:", d["HAB_pass"])
    print("  FAERS:", d["FAERS"])
    c1 = d["EHRSQL_C_first_set"]
    print("  EHRSQL arm C, first set c01-c07 (not drawn): %.2f (%d); first five: %.2f" % (st.mean(c1), len(c1), st.mean(c1[:5])))
    print("check passed: all %d locked values match." % (len(LOCKED) + len(LOCKED_FAERS) + len(LOCKED_TRAP_TAKEN)))


# ---------------------------------------------------------------- style
INK = "#222222"
GREY = "#5F5F5F"
FILL = {"A": "#8A8A8A", "B": "#C4C4C4", "C": "#8DB7E0", "D": "#E6E6E6", "L": "#1B3F6B", "L1": "#FFFFFF", "L2": "#1B3F6B",
        "S": "#A8A8A8"}                                          # greys: one agent; blues: the panel
MARK = {"S": "D"}                                                # every other arm is drawn with dots
# Figures 3 and 4 only (redrawn for the two post hoc additions). Style conventions of the figures4papers reference scripts kept in the
# nature-figure skill (assets/figures4papers): one saturated blue, RGB (0.2157, 0.4588, 0.7294), for the proposed method, the same blue
# tinted for its variant, neutral greys for baselines, black marker edges, values written at the marks, no legend frame, top and right
# spines off, Helvetica or Arial, a heavier axis line. Conventions only: no code or image of that project is copied.
F4P_BLUE = "#3775BA"
F4P = dict(FILL, C="#AFC8E3", L=F4P_BLUE, L2=F4P_BLUE)
F4P_RC = {"axes.linewidth": 1.0, "xtick.major.width": 1.0, "ytick.major.width": 1.0}
BAND = {"A": "#F1F1F1", "L": "#E9EFF7", "L1": "#E9EFF7", "L2": "#E9EFF7"}                          # faint band behind the two arms of the planned comparison
FS, FS_SMALL = 8, 7
MM = 1 / 25.4
W_IN = 5.8                                                       # one text column of the page
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
                     "font.size": FS, "axes.labelsize": FS, "axes.titlesize": FS, "xtick.labelsize": FS,
                     "ytick.labelsize": FS, "legend.fontsize": FS_SMALL, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.8, "xtick.major.width": 0.8,
                     "ytick.major.width": 0.8, "legend.frameon": False, "axes.edgecolor": INK, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none"})


def save(fig, name, align=False):
    assert name.startswith(("Figure_2_", "Figure_3_", "Figure_4_", "Figure_5_", "Supplementary_Figure_S1_", "Graphical_abstract")), name
    os.makedirs(QA, exist_ok=True)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()                               # no text may leave the page
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_text().strip() and t.get_visible():
            bb = t.get_window_extent(r)
            assert bb.x0 >= -0.5 and bb.x1 <= fig.bbox.width + 0.5 and bb.y0 >= -0.5 and bb.y1 <= fig.bbox.height + 0.5, (name, t.get_text(), bb.bounds, fig.bbox.bounds)
    if align:                                                    # the nature-figure skill's panel-alignment gate
        sys.path.insert(0, os.environ.get("NATURE_FIGURE_SCRIPTS", os.path.expanduser("figure_audit_scripts")))
        try:
            from audit_panel_alignment import require_matplotlib_panel_alignment
        except ImportError:
            print("  panel-alignment gate NOT RUN (audit_panel_alignment.py not found)")
        else:
            rep = require_matplotlib_panel_alignment(fig, json_out=os.path.join(QA, name + ".alignment.json"),
                                                     tolerance_pt=1.5, gutter_tolerance_pt=1.5, strict=True)
            print("  panel alignment:", rep.get("verdict", rep.get("status")))
    for ext in ("pdf", "svg", "png"):
        fig.savefig(os.path.join(OUT, name + "." + ext), dpi=300)
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- Figures 2 to 5: one benchmark each
def spread(values, span, step=0.085, half=0.34):
    """Sideways offsets only: runs whose values sit within 1.6% of the axis span share a row and are set side by side."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    groups, off = [], [0.0] * len(values)
    for i in order:
        if groups and values[i] - values[groups[-1][0]] <= 0.016 * span:
            groups[-1].append(i)
        else:
            groups.append([i])
    for g in groups:
        s = min(step, 2 * half / max(len(g) - 1, 1))
        for j, i in enumerate(g):
            off[i] = (j - (len(g) - 1) / 2) * s
    return off


def num(fmt, v):
    """A number as text, with a true minus sign."""
    return (fmt % v).replace("-", "\u2212")


def under(ax, x, pts, s, **kw):
    """Text below the axis at data position x, pts points under the axis line."""
    return ax.annotate(s, xy=(x, 0), xycoords=("data", "axes fraction"), xytext=(0, -pts), textcoords="offset points",
                       ha="center", va="top", annotation_clip=False, **kw)


def heading(fig, question, answer, note=None, color=None):
    """Question, answer (one or two lines) and a plain note, in a fixed stack measured in points from the top edge."""
    h = fig.get_figheight() * 72
    fig.text(0.012, 1 - 8 / h, question, ha="left", va="top", fontsize=10, fontweight="bold")
    fig.text(0.012, 1 - 24 / h, answer, ha="left", va="top", fontsize=9, fontweight="bold", color=color or FILL["L"], linespacing=1.2)
    if note:
        fig.text(0.012, 1 - (39 + 11.5 * answer.count("\n")) / h, note, ha="left", va="top", fontsize=FS_SMALL, color=INK,
                 linespacing=1.25)


def strip(ax, vals, ylim, fmt, cross=None, names=True, emph=("A", "L"), arms=None, fill=None, right=0.55):
    """Every run as a dot, the mean as a thick line, the arm named under the axis. Returns nothing."""
    arms, fill = arms or ARMS, fill or FILL
    allv = [v for a in arms for v in vals[a]]
    assert ylim[0] <= min(allv) and max(allv) <= ylim[1], (min(allv), max(allv))
    for x, a in enumerate(arms):
        v = vals[a]
        if a in emph:
            ax.axvspan(x - 0.46, x + 0.46, color=BAND[a], lw=0, zorder=0)
        off = spread(v, ylim[1] - ylim[0])
        flag = cross[a] if cross else [False] * len(v)           # a flagged run is drawn as a cross, not a dot
        dots = [(x + o, y) for o, y, f in zip(off, v, flag) if not f]
        xs_ = [(x + o, y) for o, y, f in zip(off, v, flag) if f]
        if dots:
            ax.scatter(*zip(*dots), s=17 if a in MARK else 20, marker=MARK.get(a, "o"), zorder=3, facecolor=fill[a], edgecolor=INK,
                       linewidth=0.6, clip_on=False)
        if xs_:
            ax.scatter(*zip(*xs_), s=20, marker="x", zorder=3, color=INK, linewidth=1.1, clip_on=False)
        ax.plot([x - 0.38, x + 0.38], [st.mean(v)] * 2, color=INK, lw=1.8, zorder=4, solid_capstyle="butt")
        bold = "bold" if a in emph else "normal"
        under(ax, x, 4, a[0], fontsize=9, fontweight="bold")
        if names:
            under(ax, x, 16, PLAIN[a], fontsize=FS_SMALL, fontweight=bold, linespacing=1.15)
        under(ax, x, 44 if names else 16, "mean " + num(fmt, st.mean(v)), fontsize=7.5, fontweight="bold")
        under(ax, x, 55 if names else 27, "%d runs" % len(v), fontsize=FS_SMALL)
    ax.set_xlim(-0.6, len(arms) + right)                         # the room at the right holds the label of the bar
    ax.set_ylim(*ylim)
    ax.set_xticks([])
    ax.spines["bottom"].set_bounds(-0.6, len(arms) - 0.4)


def bar_line(ax, b, n=5):
    """The pre-registered bar for arm L: a dashed line with its label at the right, beside arm L."""
    ax.plot([-0.6, n - 0.4], [BAR[b]] * 2, color=INK, lw=0.9, ls=(0, (4, 2.5)), zorder=1)
    ax.text(n - 0.34, BAR[b], "bar the panel (L)\nhad to meet,\nset in advance:\n%s %s" % (BAR_WORD[b], BAR[b]), ha="left", va="center",
            fontsize=FS_SMALL, linespacing=1.15)


def better(ax, up, y0, y1, n=5):
    """An arrow in the right margin that says which direction is better; y0, y1 in axes fraction, tail to head."""
    ax.add_patch(FancyArrowPatch((n + 0.1, y0), (n + 0.1, y1), transform=ax.get_xaxis_transform(), arrowstyle="-|>",
                                 mutation_scale=9, lw=1.1, color=INK, shrinkA=0, shrinkB=0, clip_on=False, zorder=2))
    ax.annotate("higher\nis better" if up else "lower\nis better", xy=(n + 0.1, y0), xycoords=("data", "axes fraction"),
                xytext=(0, -3 if up else 3), textcoords="offset points", ha="center", va="top" if up else "bottom",
                fontsize=FS_SMALL, linespacing=1.15, annotation_clip=False)


def figure_rwe1(d):
    v, trap = d["RWE-1"], d["TRAP"]
    mA, mL = st.mean(v["A"]), st.mean(v["L"])
    taken = [e for a in ARMS for e, ok in zip(v[a], trap[a]) if not ok]
    fig = plt.figure(figsize=(W_IN, 5.0))
    ax = fig.add_axes([0.105, 0.31, 0.875, 0.485])
    heading(fig, "Was the panel's treatment-effect estimate closer to the truth?",
            "Yes: panel (L) error %.3f vs single pass (A) %.3f; lower is better; bar met" % (mL, mA),
            "But the error mostly counts one decision: a run that took a known trap in the data lands near %.2f (crosses).\n"
            "The worker alone (B) avoided the trap in %d of %d runs, and the panel (L) was not clearly better than B.\n"
            "Dots and crosses are single runs; thick lines are arm averages."
            % (st.mean(taken), sum(trap["B"]), len(trap["B"])))
    strip(ax, v, (0, 0.4), "%.3f", cross={a: [not ok for ok in trap[a]] for a in ARMS})
    bar_line(ax, "RWE-1")
    better(ax, False, 0.90, 0.68)
    ax.set_ylabel("Error of the estimated treatment effect\n(absolute log hazard-ratio error; 0 = exact)")
    ax.text(2, st.mean(taken), "cross = a run that\ntook the trap", ha="center", va="center", fontsize=FS_SMALL, linespacing=1.15)
    for x, a in enumerate(ARMS):                                 # the strip: one square per run, filled if the trap was avoided
        ok = sorted(trap[a], reverse=True)
        for i, good in enumerate(ok):
            ax.scatter([x + (i - 4.5) * 0.078], [0], s=17, clip_on=False, zorder=3,
                       **(dict(marker="s", facecolor=FILL[a], edgecolor=INK, linewidth=0.6) if good else
                          dict(marker="x", color=INK, linewidth=1.1)),
                       transform=ax.get_xaxis_transform() + matplotlib.transforms.ScaledTranslation(0, -78 / 72, fig.dpi_scale_trans))
        under(ax, x, 86, "trap avoided in\n%d of %d runs" % (sum(ok), len(ok)), fontsize=FS_SMALL, linespacing=1.15,
              fontweight="bold" if a in "AL" else "normal")
    save(fig, "Figure_2_RWE1")


def grid(fig, top_in, heights, bottom_in, widths=(1,), left_in=0.609, right_in=0.116):
    """A gridspec whose rows and columns are given in inches (gaps are rows and columns of their own)."""
    w, h = fig.get_figwidth(), fig.get_figheight()
    assert abs(top_in + sum(heights) + bottom_in - h) < 1e-6, (top_in + sum(heights) + bottom_in, h)
    return fig.add_gridspec(len(heights), len(widths), height_ratios=heights, width_ratios=widths, left=left_in / w,
                            right=1 - right_in / w, top=1 - top_in / h, bottom=bottom_in / h, hspace=0, wspace=0)


def posthoc_rule(ax, n):
    """A dotted line that sets the post hoc column S, the last of n columns, apart from the arms."""
    ax.plot([n - 1.5] * 2, [0, 1], transform=ax.get_xaxis_transform(), color=GREY, lw=0.8, ls=(0, (1, 2)), zorder=1)


def paired(ax, pairs, ylim, fmt, title, ylabel, zero=False):
    """Post hoc: each finished arm-L run, its sealed first draft (open dot) joined to its delivered version (filled dot).
    A run that delivered its first draft is one square and counts as no change. Runs are ordered by first-draft score."""
    pairs = sorted(pairs)
    assert len(pairs) == 10 and ylim[0] <= min(min(p) for p in pairs) and max(max(p) for p in pairs) <= ylim[1]
    up = sum(b > a + 1e-9 for a, b in pairs); down = sum(b < a - 1e-9 for a, b in pairs); same = len(pairs) - up - down
    if zero:
        ax.plot([-0.7, 9.7], [0, 0], color=INK, lw=0.6, zorder=1)
    for x, (a, b) in enumerate(pairs):
        if abs(a - b) <= 1e-9:
            ax.scatter([x], [b], s=20, marker="s", zorder=3, facecolor=F4P_BLUE, edgecolor=INK, linewidth=0.6, clip_on=False)
            continue
        ax.plot([x - 0.14, x + 0.14], [a, b], color=INK, lw=0.9, zorder=2)     # set side by side, never moved up or down
        ax.scatter([x - 0.14], [a], s=20, marker="o", zorder=3, facecolor="white", edgecolor=INK, linewidth=0.6, clip_on=False)
        ax.scatter([x + 0.14], [b], s=20, marker="o", zorder=3, facecolor=F4P_BLUE, edgecolor=INK, linewidth=0.6, clip_on=False)
    ax.text(0.03, 0.05, "average: first draft %s, delivered %s\nup in %d runs, same in %d, down in %d"
            % (num(fmt, st.mean(a for a, _ in pairs)), num(fmt, st.mean(b for _, b in pairs)), up, same, down),
            transform=ax.transAxes, ha="left", va="bottom", fontsize=FS_SMALL, linespacing=1.2)
    ax.set_xlim(-0.7, 9.7)
    ax.set_ylim(*ylim)
    ax.set_xticks([])
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=FS, fontweight="bold", pad=4)
    return up, same, down


def paired_row(fig, axes, y_in):
    """The line above the two paired panels and the key under them; y_in is the top of the line, in inches from the top."""
    h = fig.get_figheight()
    fig.text(0.012, 1 - y_in / h, "Post hoc: the sealed first draft and the delivered version of each of the ten finished L runs "
             "(a review cycle:\nthe judges plus one more worker turn). Runs are ordered by first-draft score.",
             ha="left", va="top", fontsize=FS_SMALL, linespacing=1.25)
    dot = lambda m, c: matplotlib.lines.Line2D([], [], ls="", marker=m, markersize=4.5, markerfacecolor=c, markeredgecolor=INK,
                                               markeredgewidth=0.6)
    fig.legend([dot("o", "white"), dot("o", F4P_BLUE), dot("s", F4P_BLUE)],
               ["first draft (left)", "delivered version (right)", "run that delivered its first draft (no change)"],
               loc="lower left", bbox_to_anchor=(0.609 / fig.get_figwidth(), 0.06 / h), ncol=3, fontsize=FS_SMALL, handletextpad=0.3,
               columnspacing=1.4, borderaxespad=0, borderpad=0)
    for a_ in axes:
        a_.set_xlabel("each position is one finished L run", fontsize=FS_SMALL, labelpad=4)


def figure_hab(d):
    v = dict(d["HAB"]); v["L2"] = v["L"]
    arms = ["A", "B", "C", "D", "L1", "L2", "S"]
    m = {a: st.mean(v[a]) for a in arms}
    assert set(d["HAB_pass"].values()) == {0}
    assert m["C"] > max(m["A"], m["B"], m["D"]) + 0.1 and m["L1"] < BAR["HAB"] <= m["L2"]
    assert m["S"] < m["L1"] < m["L2"]                           # "S scored below arm L under both countings"
    plt.rcParams.update(F4P_RC)
    fig = plt.figure(figsize=(6.5, 7.67))                       # the full text width: seven columns need it
    gs = grid(fig, 2.17, [2.1, 1.35, 1.5], 0.55, widths=[2.5125, 0.75, 2.5125])
    ax, axb, axc = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[2, 0]), fig.add_subplot(gs[2, 2])
    heading(fig, "Did the panel find more of the planted data errors?",
            "Stage 1: yes. Panel (C) found %.3f of the planted error groups;\nsingle pass (A) %.3f, worker alone (B) %.3f.\n"
            "Judges from another vendor (L): gain not confirmed under the preregistered counting rule." % (m["C"], m["A"], m["B"]),
            "Preregistered rule, our reading: each of the ten L slots is filled by the first attempt that has a draft.\n"
            "All ten are first drafts of attempts that did not finish (open dots): below the bar, Inconclusive. A stricter\n"
            "reading scores nine of them as missing: Lost. The ten finished L runs (filled dots) met the bar; counting\n"
            "only these is a deviation. No run in any arm found every planted error. Dots are single runs; thick lines\n"
            "are arm averages.\n"
            "S (diamonds), post hoc: the judges' model alone in a single pass, planned in a dated note after the arm-L\n"
            "results had been seen; not preregistered and not run alongside arm L. The panel's writer is a different\n"
            "model, so L against S does not isolate review.", color=F4P_BLUE)
    strip(ax, v, (0, 1), "%.3f", emph=("A", "L1", "L2"), arms=arms, fill=F4P)
    posthoc_rule(ax, 7)
    bar_line(ax, "HAB", n=7)
    better(ax, True, 0.30, 0.52, n=7)
    ax.set_ylabel("Share of the planted error groups found\n(recall; 1 = all found)")
    ax.set_title("a   Every run, by arm", loc="left", fontsize=FS, fontweight="bold", pad=4)
    up, same, down = paired(axb, d["PAIRED"]["recall"], (0, 1), "%.3f", "b   Recall, first draft to delivered", "Recall")
    assert (up, same, down) == (8, 2, 0)                        # "recall rose in eight of ten runs"; two delivered the first draft
    paired(axc, d["PAIRED"]["precision"], (0, 1), "%.3f", "c   Precision, first draft to delivered", "Precision (share of flagged\nrows that were real errors)")
    paired_row(fig, (axb, axc), 2.17 + 2.1 + 0.93)
    for a_ in (ax, axb):
        a_.yaxis.set_label_coords(-0.36 / (a_.get_position().width * 6.5), 0.5)
    save(fig, "Figure_3_HAB", align=True)
    plt.rcParams.update({k: 0.8 for k in F4P_RC})


ALL_NULL = 19                                                   # EHRSQL: 19 of the 100 questions are unanswerable, so all-null scores 19 on both measures


def figure_ehrsql(d):
    v0, v10 = d["EHRSQL"], d["EHRSQL10"]
    arms = ARMS + ["S"]
    assert d["EHRSQL_null_A"] > 50                              # "declined more than half of the questions"
    assert st.mean(v0["S"]) < st.mean(v0["L"])                  # "S scored below arm L on the lenient score"
    plt.rcParams.update(F4P_RC)
    fig = plt.figure(figsize=(W_IN, 8.37))
    gs = grid(fig, 1.72, [1.72, 0.645, 1.146, 1.35, 1.3], 0.489, widths=[2.1625, 0.75, 2.1625])
    ax, ax2 = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[2, :])
    axc, axd = fig.add_subplot(gs[4, 0]), fig.add_subplot(gs[4, 2])
    heading(fig, "Did the panel score higher on the database questions?",
            ("More answered, not more reliable. Lenient score: panel (L) %.1f vs single pass (A) %.1f.\n"
             "Bar met under our reading of the rule (lenient score). Strict score: no gain, %.1f vs %.1f."
             % (st.mean(v0["L"]), st.mean(v0["A"]), st.mean(v10["L"]), st.mean(v10["A"]))).replace("-", "−"),
            "The single pass declined more than half of the questions. No clear difference between the worker alone (B) and the panel.\n"
            "Arm L shows its ten finished runs; under the preregistered rule three slots are first drafts (same reading).\n"
            "Dots are single runs; thick lines are arm averages.\n"
            "S (diamonds), post hoc: the judges' model alone in a single pass, planned in a dated note after the arm-L\n"
            "results had been seen; not preregistered and not run alongside arm L. The panel's writer is a different\n"
            "model, so L against S does not isolate review.", color=F4P_BLUE)
    strip(ax, v0, (0, 100), "%.1f", names=False, arms=arms, fill=F4P, right=0.8)
    posthoc_rule(ax, 6)
    bar_line(ax, "EHRSQL", n=6)
    better(ax, True, 0.22, 0.50, n=6)
    for a_ in (ax, ax2):                                        # the score for answering null to every question (19 unanswerable of 100)
        a_.plot([-0.6, 5.6], [ALL_NULL] * 2, color=INK, lw=0.7, ls=(0, (1, 2)), zorder=1)
    ax.text(-0.55, ALL_NULL + 2, "answering nothing: %d" % ALL_NULL, ha="left", va="bottom", fontsize=FS_SMALL)
    ax2.text(-0.55, ALL_NULL + 7, "answering nothing: %d" % ALL_NULL, ha="left", va="bottom", fontsize=FS_SMALL)
    assert all(st.mean(v10[a_]) < ALL_NULL for a_ in arms)       # every drawn arm mean of the strict score is below it
    ax.set_ylabel("Lenient score, of 100")
    ax.set_title("a   Lenient score (accuracy0): right queries and correct nulls; wrong costs nothing", loc="left", fontsize=FS, fontweight="bold", pad=4)
    strip(ax2, v10, (-250, 100), "%.1f", arms=arms, fill=F4P, right=0.8)
    posthoc_rule(ax2, 6)
    ax2.plot([-0.6, 5.6], [0, 0], color=INK, lw=0.6, zorder=1)
    ax2.set_yticks([-200, -100, 0, 100])
    ax2.text(5.66, 0, "zero", ha="left", va="center", fontsize=FS_SMALL)
    ax2.set_ylabel("Strict score")
    ax2.set_title("b   Strict score (accuracy10): every wrong answer takes 10 points off; no bar was set", loc="left", fontsize=FS,
                  fontweight="bold", pad=4)
    up, same, down = paired(axc, d["PAIRED"]["accuracy0"], (0, 100), "%.1f", "c   Lenient score, first draft to delivered", "Lenient score, of 100")
    assert (up, same, down) == (6, 4, 0)
    up, same, down = paired(axd, d["PAIRED"]["accuracy10"], (-200, 100), "%.1f", "d   Strict score, first draft to delivered", "Strict score", zero=True)
    assert up == down and st.mean(b for _, b in d["PAIRED"]["accuracy10"]) < st.mean(a for a, _ in d["PAIRED"]["accuracy10"])   # "the strict score did not improve"
    axd.set_yticks([-200, -100, 0, 100])
    paired_row(fig, (axc, axd), 1.72 + 1.72 + 0.645 + 1.146 + 0.93)
    for a_ in (ax, ax2, axc):
        a_.yaxis.set_label_coords(-0.38 / (a_.get_position().width * W_IN), 0.5)
    save(fig, "Figure_4_EHRSQL", align=True)
    plt.rcParams.update({k: 0.8 for k in F4P_RC})


def figure_faers(d):
    F = d["FAERS"]
    done, planned = F["L_runs"]
    drop = [F["visible"][a] - F["masked"][a] for a in "ABC"]
    fig = plt.figure(figsize=(W_IN, 3.9))
    ax = fig.add_axes([0.30, 0.145, 0.685, 0.53])
    heading(fig, "Pilot: how well did each arm rank drug and side-effect pairs?",
            "Exploratory pilot, single runs (arm L: %d of %d planned): no conclusion about the panel" % (done, planned),
            "Each dot is one run: one run per arm and name condition. The panel with other-vendor judges (L) finished\n"
            "%d of %d planned runs with names visible and none with names hidden. Hiding the drug names lowered arms\n"
            "A, B and C by %.2f to %.2f. With one run per condition, this may reflect recall of well-known pairs with\n"
            "names visible, or harder name matching with names hidden."
            % (done, planned, min(drop), max(drop)))
    for i, a in enumerate("ABCL"):
        y = 3 - i
        ax.axhspan(y - 0.42, y + 0.42, color=BAND.get(a, "white"), lw=0, zorder=0)
        ax.annotate(a, xy=(0, y), xycoords=("axes fraction", "data"), xytext=(-121, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=9, fontweight="bold", annotation_clip=False)
        ax.annotate(PLAIN[a].replace("\n", " ").replace("judges from", "judges\nfrom"), xy=(0, y), xycoords=("axes fraction", "data"),
                    xytext=(-107, 0), textcoords="offset points", ha="left", va="center", fontsize=FS_SMALL,
                    fontweight="bold" if a in "AL" else "normal", linespacing=1.15, annotation_clip=False)
        v = F["visible"][a]
        if a in F["masked"]:
            m = F["masked"][a]
            ax.plot([m, v], [y, y], color=GREY, lw=1.0, zorder=2)
            ax.scatter([m], [y], s=30, marker="o", zorder=3, facecolor="white", edgecolor=INK, linewidth=0.9)
            ax.text(m, y + 0.17, "%.3f" % m, ha="center", va="bottom", fontsize=8)
        else:
            ax.text(0.488, y, "names hidden: not run", ha="right", va="center", fontsize=FS_SMALL, color=GREY)
            ax.text(v, y - 0.17, "%d of %d planned runs" % (done, planned), ha="center", va="top", fontsize=FS_SMALL)
        ax.scatter([v], [y], s=30, marker="o", zorder=3, facecolor=FILL[a], edgecolor=INK, linewidth=0.6)
        ax.text(v + 0.022, y, "%.3f" % v, ha="left", va="center", fontsize=8, fontweight="bold", clip_on=False)
    top = ax.get_xaxis_transform()
    ax.text(F["masked"]["A"] + 0.03, 1.02, "names hidden\n(open dot)", transform=top, ha="right", va="bottom", fontsize=FS_SMALL, linespacing=1.15)
    ax.text(F["visible"]["A"] - 0.04, 1.02, "names visible\n(filled dot)", transform=top, ha="left", va="bottom", fontsize=FS_SMALL,
            fontweight="bold", linespacing=1.15)
    for x, word, ha, dx in ((0.5, "chance: 0.5", "right", -0.012),
                            (F["PRR"], "standard counting method\non the same tables: %.3f" % F["PRR"], "left", 0.012)):
        ax.plot([x, x], [-1.25, 3.5], color=INK, lw=0.8, ls=(0, (1.5, 2)), zorder=1)
        ax.text(x + dx, -0.62, word, ha=ha, va="top", fontsize=FS_SMALL, linespacing=1.15)
    ax.annotate("", xy=(0.36, 2.8), xytext=(0.14, 2.8), xycoords="data",
                arrowprops=dict(arrowstyle="-|>", lw=1.1, color=INK, shrinkA=0, shrinkB=0, mutation_scale=9))
    ax.text(0.25, 3.0, "higher is better", ha="center", va="bottom", fontsize=FS_SMALL)
    ax.set_xlim(0, 1.09)
    ax.set_ylim(-1.25, 3.5)
    ax.set_yticks([])
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_bounds(0, 1)
    ax.set_xlabel("Ranking quality (area under the curve; 1 = perfect)")
    save(fig, "Figure_5_FAERS_pilot")


# ---------------------------------------------------------------- Supplementary Figure S1: attempt flow, counted from the logs
BENCH = OrderedDict([("rwe1", "RWE-1"), ("hab1", "HAB"), ("ehrsql2", "EHRSQL"), ("faers1", "FAERS")])
REASONS = ["log stops at the worker step, no finish line (unclassified)",
           "log stops at the judge step, no finish line (unclassified)",
           "halted: worker failed, authentication failed (status 401)",
           "halted: cycle 1 rejected, sealed_hash missing (manifest.json)",
           "halted: a judge wrote no readable JSON object",
           "halted: a judge session exited 1, HTTP 401 Unauthorized",
           "halted: a judge session exited 1, HTTP 403 Forbidden",
           "halted: a judge session exited 1 (unclassified)",
           "halted (unclassified)"]


def classify(text):
    """'finished' or one of REASONS, from the words of one engine.log."""
    fin = re.findall(r"=== finished:.*", text)
    if any("halted=False" in f for f in fin):
        return "finished"
    if not fin:
        return REASONS[1] if "JUDGES ---" in text else REASONS[0]
    why = fin[-1].split("halted=True", 1)[1]
    if "worker failed" in why and "authentication failed (authentication_failed, status=401)" in text:
        return REASONS[2]
    if "sealed_hash missing" in why:
        return REASONS[3]
    if "wrote no readable JSON object" in why:
        return REASONS[4]
    if re.search(r"judge \S+ failed: .* exited 1", why):
        if "HTTP error: 401 Unauthorized" in why:
            return REASONS[5]
        if "HTTP error: 403 Forbidden" in why:
            return REASONS[6]
        return REASONS[7]
    return REASONS[8]


def attempts(d):
    root = os.path.join(S, "crossvendor/run_logs_L")
    out = {b: {"finished": [], "excluded": Counter()} for b in BENCH}
    for run in sorted(os.listdir(root)):
        m = re.fullmatch(r"TY-(\w+)-l(\d+)@luna_j", run)
        assert m and m.group(1) in BENCH, run
        kind = classify(open(safe(os.path.join(root, run, "engine.log")), errors="replace").read())
        if kind == "finished":
            out[m.group(1)]["finished"].append(int(m.group(2)))
        else:
            out[m.group(1)]["excluded"][kind] += 1
    for b in ("rwe1", "hab1", "ehrsql2"):                       # ten finished runs; where scores exist, exactly those ten
        assert out[b]["finished"] == d["L_scored"].get(b, out[b]["finished"]) and len(out[b]["finished"]) == 10, (b, out[b]["finished"])
    print("arm L attempts:", {BENCH[b]: (len(v["finished"]), dict(v["excluded"])) for b, v in out.items()})
    return out


def box(ax, x, y, w, h, fill="white", lw=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.9", fc=fill, ec=INK, lw=lw, zorder=2))


def arrow(ax, p, q, lw=0.9):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=lw, color=INK, shrinkA=0, shrinkB=0, zorder=1))


def canvas(w_mm, h_mm):
    fig = plt.figure(figsize=(w_mm * MM, h_mm * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_mm)
    ax.set_ylim(h_mm, 0)                                        # millimetres, origin at the top left
    ax.axis("off")
    return fig, ax


def fits(fig, ax, checks):
    """Every text must lie inside its box: stop if one does not."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    for t, (x, y, w, h) in checks:
        bb = t.get_window_extent(r).transformed(ax.transData.inverted())
        x0, x1, y0, y1 = min(bb.x0, bb.x1), max(bb.x0, bb.x1), min(bb.y0, bb.y1), max(bb.y0, bb.y1)
        assert x0 >= x + 0.8 and x1 <= x + w - 0.8 and y0 >= y + 0.5 and y1 <= y + h - 0.5, (t.get_text(), x0, x1, x, w)


def figure6(d):
    A = attempts(d)
    LH, PAD = 3.5, 2.2                                          # line height and box padding, mm
    X_ROOT, W_ROOT, X_B, W_B, X_E, W_E, X_F, W_F = 2, 27, 36, 29, 70, 86, 161, 27
    total = sum(len(v["finished"]) + sum(v["excluded"].values()) for v in A.values())
    bands, y = [], 4
    for b, v in A.items():
        eh = (1 + len(v["excluded"])) * LH + 2 * PAD
        bands.append((b, y + 7, y + 17, eh))                    # arrow row centre, top of the excluded box
        y += 17 + eh + 5
    fig, ax = canvas(190, y + 5)
    checks = []
    ax.text(X_ROOT, y + 0.5, "Primary analysis: our interpretation of the locally frozen counting rule, with the scored drafts. Finished-only counting is a deviation.",
            ha="left", va="center", fontsize=FS, fontweight="bold")

    def label(x, yy, w, h, lines, bold_first=True):
        for i, s in enumerate(lines):
            t = ax.text(x + w / 2, yy + h / 2 + (i - (len(lines) - 1) / 2) * LH, s, ha="center", va="center",
                        fontsize=FS_SMALL, fontweight="bold" if (bold_first and i == 0) else "normal", zorder=3)
            checks.append((t, (x, yy, w, h)))

    yc_first, yc_last = bands[0][1], bands[-1][1]
    y_root = (yc_first + yc_last) / 2
    box(ax, X_ROOT, y_root - 11, W_ROOT, 22, fill="#EDEDEF")
    label(X_ROOT, y_root - 11, W_ROOT, 22, ["Arm L attempts", "launched", "(one engine.log", "each): %d" % total])
    x_trunk = (X_ROOT + W_ROOT + X_B) / 2
    ax.plot([X_ROOT + W_ROOT, x_trunk], [y_root, y_root], color=INK, lw=0.9, zorder=1)
    ax.plot([x_trunk, x_trunk], [yc_first, yc_last], color=INK, lw=0.9, zorder=1, solid_capstyle="projecting")
    for b, yc, ye, eh in bands:
        v = A[b]
        n_ex = sum(v["excluded"].values())
        arrow(ax, (x_trunk, yc), (X_B, yc))
        box(ax, X_B, yc - 6, W_B, 12)
        label(X_B, yc - 6, W_B, 12, [BENCH[b], "launched: %d" % (len(v["finished"]) + n_ex)]
              if b != "faers1" else [BENCH[b], "(not confirmatory)", "launched: %d" % (len(v["finished"]) + n_ex)])
        arrow(ax, (X_B + W_B, yc), (X_F, yc), lw=1.3)
        box(ax, X_F, yc - 6, W_F, 12, fill="#D6E2F0")
        label(X_F, yc - 6, W_F, 12, ["Finished: %d" % len(v["finished"]),
                                     "all %d scored" % len(v["finished"]) if b != "faers1" else "(halted=False)"])
        xm = X_E + W_E / 2
        ax.add_patch(Circle((xm, yc), 0.6, fc=INK, ec=INK, zorder=3))
        arrow(ax, (xm, yc), (xm, ye))
        box(ax, X_E, ye, W_E, eh)
        n_dr = sum(v["excluded"][REASONS[i]] for i in (1, 4, 5, 6, 7))      # the log reached the judge step: a worker draft existed
        t = ax.text(X_E + PAD + 0.6, ye + PAD + LH / 2, "Not finished: %d (first draft sealed and scored: %d)" % (n_ex, n_dr), ha="left", va="center",
                    fontsize=FS_SMALL, fontweight="bold", zorder=3)
        checks.append((t, (X_E, ye, W_E, eh)))
        for i, reason in enumerate(r for r in REASONS if r in v["excluded"]):
            yy = ye + PAD + LH / 2 + (i + 1) * LH
            t1 = ax.text(X_E + PAD + 4.6, yy, str(v["excluded"][reason]), ha="right", va="center", fontsize=FS_SMALL, zorder=3)
            t2 = ax.text(X_E + PAD + 6.4, yy, reason, ha="left", va="center", fontsize=FS_SMALL, zorder=3)
            checks += [(t1, (X_E, ye, W_E, eh)), (t2, (X_E, ye, W_E, eh))]
    fits(fig, ax, checks)
    save(fig, "Supplementary_Figure_S1_attempt_flow")


# ---------------------------------------------------------------- Graphical abstract
def graphical_abstract(d):
    title = open(MANUSCRIPT).readline().lstrip("# ").strip()
    R, H, E = d["RWE-1"], d["HAB"], d["EHRSQL"]
    mean = st.mean
    # every phrase drawn below follows from the data
    assert 0.4 <= mean(R["C"]) / mean(R["A"]) <= 0.6 and mean(R["L"]) <= BAR["RWE-1"]            # "about half the error"; Retained
    assert mean(H["C"]) > mean(H["A"]) + 0.1 and mean(H["C"]) > mean(H["B"]) + 0.1              # more errors found, also than the writer
    assert mean(H["L1"]) < BAR["HAB"] <= mean(H["L"])                                           # preregistered rule below the bar; finished runs above
    assert mean(E["C"]) > mean(E["A"]) + 20 and mean(E["L"]) >= BAR["EHRSQL"] and mean(d["EHRSQL10"]["C"]) < mean(d["EHRSQL10"]["A"]) + 5
    assert abs(mean(E["B"]) - mean(E["C"])) < 3
    done, planned = d["FAERS"]["L_runs"]
    fig, ax = canvas(170, 84)
    checks, F = [], 8

    def label(x, y, w, h, lines):
        for i, s in enumerate(lines):
            t = ax.text(x + w / 2, y + h / 2 + (i - (len(lines) - 1) / 2) * 3.9, s, ha="center", va="center",
                        fontsize=F, fontweight="bold" if i == 0 else "normal", zorder=5)
            checks.append((t, (x, y, w, h)))

    lines_t = textwrap.wrap(title, 100)
    assert len(lines_t) <= 3, title
    for i, line in enumerate(lines_t):
        ax.text(4, 5.0 + i * 4.2, line, ha="left", va="center", fontsize=F + 0.5, fontweight="bold")
    ax.plot([4, 166], [17.5, 17.5], color=INK, lw=0.6)
    box(ax, 4, 32, 27, 22, fill="#EDEDEF")
    label(4, 32, 27, 22, ["One writer", "writes and", "revises"])
    for k in (2, 1, 0):                                         # a stack of three: the three judges
        ax.add_patch(FancyBboxPatch((50 + 1.6 * k, 32 - 1.6 * k), 31, 22, boxstyle="round,pad=0,rounding_size=0.9",
                                    fc="#D6E2F0", ec=INK, lw=0.8, zorder=2 + (2 - k) * 0.1))
    label(50, 32, 31, 22, ["3 blinded", "judges", "criticize"])
    arrow(ax, (31, 38), (50, 38), lw=1.3)
    arrow(ax, (50, 48), (31, 48), lw=1.3)
    ax.text(40.5, 35.6, "answer", ha="center", va="center", fontsize=F)
    ax.text(40.5, 50.6, "findings", ha="center", va="center", fontsize=F)
    ax.text(43.5, 23.5, "Clinical agent panel", ha="center", va="center", fontsize=F, fontweight="bold")
    for i, t in enumerate(("Program code seals each version,", "tries to replay it, selects the one", "delivered; every attempt logged")):
        ax.text(43.5, 62 + 4 * i, t, ha="center", va="center", fontsize=F)
    XH, XC, XT = 89.5, 92.7, 98.0                               # header, mark centre and text, mm
    ax.plot([86.5, 86.5], [20.5, 81], color=INK, lw=0.6)
    ax.text(XH, 22.5, "Stage 1: panel against a single pass", ha="left", va="center", fontsize=F, fontweight="bold")
    ax.text(XH, 26.3, "Stage 2: judges from another vendor", ha="left", va="center", fontsize=F, fontweight="bold")
    rows_ = [("Treatment effect: about half the error", "RWE-1. Stage 2: gain retained"),
             ("Data-quality audit: more errors found", "HAB. Stage 2: gain not confirmed"),
             ("Text-to-SQL: more answered (lenient score)", "EHRSQL. Stage 2: retained; strict score: no gain")]
    for i, (top, low) in enumerate(rows_):
        y = 32.5 + i * 9.6
        ax.add_patch(Circle((XC, y + 1.6), 2.9, fc=FILL["L"], ec=INK, lw=0.9, zorder=3))
        ax.plot([XC - 1.4, XC - 0.3, XC + 1.7], [y + 1.7, y + 2.9, y + 0.3], color="white", lw=1.5, zorder=4,   # a tick, drawn as a line
                solid_capstyle="round", solid_joinstyle="round")
        ax.text(XT, y, top, ha="left", va="center", fontsize=F, fontweight="bold")
        ax.text(XT, y + 3.9, low, ha="left", va="center", fontsize=F)
    ax.plot([XH, 166], [60.7, 60.7], color=INK, lw=0.6, ls=(0, (1.5, 2)))
    y = 65.5
    ax.add_patch(Circle((XC, y + 1.6), 2.9, fc="white", ec=INK, lw=0.9, zorder=3))                 # an open ring: no reading
    ax.text(XC, y + 1.6, "?", ha="center", va="center", fontsize=F, fontweight="bold", zorder=4)
    ax.text(XT, y, "Drug-safety ranking (FAERS): pilot", ha="left", va="center", fontsize=F, fontweight="bold")
    ax.text(XT, y + 3.9, "one run per arm: no claim", ha="left", va="center", fontsize=F)
    ax.text(XH, 76.0, "Tick: stage-1 gain over a single pass.", ha="left", va="center", fontsize=F)
    ax.text(XH, 79.7, "The panel beat its own writer in the audit only.", ha="left", va="center", fontsize=F)
    fits(fig, ax, checks)
    save(fig, "Graphical_abstract")


def demo():
    """Self-check of the log classifier on made-up log text."""
    assert classify("x\n=== finished: cycles=2 decision=stop gate=X halted=False  ===") == "finished"
    assert classify("=== cycle 1 / 2 : WORKER ===\n dispatch") == REASONS[0]
    assert classify("--- cycle 1 : JUDGES ---\n dispatch") == REASONS[1]
    assert classify("=== finished: cycles=1 halted=True judge j/0 wrote no readable JSON object at a.json ===") == REASONS[4]
    assert classify("=== finished: cycles=1 halted=True judge j/0 failed: /p exited 1: something ===") == REASONS[7]
    assert spread([1, 1, 1], 10) == [-0.085, 0.0, 0.085]


if __name__ == "__main__":
    demo()
    data = load()
    check(data)
    only = set(sys.argv[1:])                                    # figure names; none given = all
    todo = [("Figure_2_RWE1", figure_rwe1), ("Figure_3_HAB", figure_hab), ("Figure_4_EHRSQL", figure_ehrsql),
            ("Figure_5_FAERS_pilot", figure_faers), ("Supplementary_Figure_S1_attempt_flow", figure6), ("Graphical_abstract", graphical_abstract)]
    assert only <= {n for n, _ in todo}, only
    for name, draw in todo:
        if only and name not in only:
            continue
        if name == "Graphical_abstract" and not os.path.exists(MANUSCRIPT):
            print("graphical abstract NOT written: no", MANUSCRIPT)
            continue
        draw(data)
