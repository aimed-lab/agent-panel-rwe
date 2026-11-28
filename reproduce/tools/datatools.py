#!/usr/bin/env python3
"""Small, task-neutral tools to build a task folder from public sources and to score
a ranked answer. Standard library only. Every name, column, seed and size comes from
the arguments or from a JSON file the caller gives; nothing about any dataset is
written in this file.

    datatools.py plan FILE [--var name=value ...] [--accept-terms]
        run the steps a JSON plan lists (git, download, copy, tool, run, verify)
    datatools.py sample   pick N records of a JSON list by a seeded shuffle of their ids
    datatools.py extract  copy chosen columns out of delimited files inside zip archives
    datatools.py items    turn a labelled table into an item list without labels, and a key
    datatools.py mask     replace the values of one column by codes
    datatools.py subset   keep the listed ids of a JSON object, with a default for missing ones
    datatools.py auc      area under the ROC curve of a score file against a key
    datatools.py selfcheck

`<tool> --help` lists the arguments of each tool.
"""
from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import io
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import zipfile


def wopen(path: str, *args, **kw):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    return open(path, *args, **kw)


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sample(a) -> int:
    doc = json.load(open(a.json))
    recs = doc[a.list_key] if a.list_key else doc
    if a.ids_in:
        pick = open(a.ids_in).read().split()
    else:
        ids = sorted(r[a.id_field] for r in recs)
        random.Random(a.seed).shuffle(ids)
        pick = sorted(ids[:a.n])
    keep = set(pick)
    out = [r for r in recs if r[a.id_field] in keep]
    if len(out) != len(pick):
        print("asked for %d ids, found %d" % (len(pick), len(out)))
        return 2
    json.dump({a.out_key: out} if a.out_key else out, wopen(a.out, "w"), indent=1)
    if a.ids_out:
        wopen(a.ids_out, "w").write("\n".join(pick) + "\n")
    print(len(out), "records")
    return 0


def extract(a) -> int:
    spec = json.load(open(a.spec))
    os.makedirs(a.out, exist_ok=True)
    clean = lambda v: re.sub(r"[\t\r\n]+", " ", v).strip()
    outs = {}
    for t in spec["tables"]:
        outs[t["out"]] = open(os.path.join(a.out, t["out"] + ".tsv"), "w", encoding="utf-8")
        outs[t["out"]].write("\t".join([spec["tag_column"]] + t["columns"]) + "\n")
    report = []
    archives = sorted(glob.glob(a.zip_glob))
    for zp in archives:
        tag = re.search(spec["tag_regex"], os.path.basename(zp)).group(1)
        z = zipfile.ZipFile(zp)
        for t in spec["tables"]:
            member = [i for i in z.infolist()
                      if i.filename.upper().split("/")[-1].startswith(t["member_prefix"].upper())
                      and i.filename.lower().endswith(t.get("member_suffix", "").lower())][0]
            rows = csv.reader(io.TextIOWrapper(z.open(member), encoding=spec.get("encoding", "utf-8"), newline=""),
                              delimiter=spec["delimiter"], quoting=csv.QUOTE_NONE)
            head = [x.strip().lower() for x in next(rows)]
            ix = {c: head.index(c) if c in head else None for c in t["columns"]}
            raw = bad = wrote = 0
            for row in rows:
                if not row:
                    continue
                raw += 1
                if len(row) < len(head) - spec.get("max_missing_trailing", 0) or \
                        any(ix[c] is not None and ix[c] >= len(row) for c in t["columns"]):
                    bad += 1
                    continue
                outs[t["out"]].write(tag + "\t" + "\t".join(
                    clean(row[ix[c]]) if ix[c] is not None else "" for c in t["columns"]) + "\n")
                wrote += 1
            report.append((tag, t["out"], raw, wrote, bad))
    for f in outs.values():
        f.close()
    with open(os.path.join(a.out, "build_report.tsv"), "w") as f:
        f.write("tag\ttable\traw_rows\twritten\tskipped_short_rows\n")
        for r in report:
            f.write("\t".join(map(str, r)) + "\n")
            print(*r)
    return 0 if archives else int(bool(print("no archive matches", a.zip_glob))) + 2


def items(a) -> int:
    spec = json.load(open(a.spec))
    rows = []
    for r in csv.DictReader(open(a.csv, newline="", encoding="utf-8")):
        vals = []
        for f in spec["fields"]:
            v = r[f["from"]].strip()
            v = f["map"][v] if "map" in f else v
            vals.append(v)
        rows.append((tuple(vals), r[spec["label"]].strip()))
    if "expect_rows" in spec and (len(rows) != spec["expect_rows"] or len({v for v, _ in rows}) != len(rows)):
        print("expected %d distinct rows, read %d" % (spec["expect_rows"], len(rows)))
        return 2
    random.Random(spec["seed"]).shuffle(rows)
    with wopen(a.out, "w", newline="") as f, wopen(a.key_out, "w", newline="") as k:
        w, kw = csv.writer(f), csv.writer(k)
        w.writerow([spec["id_column"]] + [x["to"] for x in spec["fields"]])
        kw.writerow([spec["id_column"], spec["label"]])
        for i, (vals, y) in enumerate(rows, 1):
            w.writerow([spec["id_format"] % i] + [v.lower() if x.get("lower") else v
                                                  for v, x in zip(vals, spec["fields"])])
            kw.writerow([spec["id_format"] % i, y])
    print(len(rows), "items; the key is in", a.key_out)
    return 0


def mask(a) -> int:
    rows = list(csv.DictReader(open(a.items, newline="")))
    names = sorted({r[a.column] for r in rows})
    codes = [a.code_format % i for i in range(1, len(names) + 1)]
    random.Random(a.seed).shuffle(codes)
    code = dict(zip(names, codes))
    with wopen(a.map_out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code", a.column])
        for n, c in sorted(code.items(), key=lambda x: x[1]):
            w.writerow([c, n])
    with wopen(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow(dict(r, **{a.column: code[r[a.column]]}))
    n = 0
    if a.occurrences:
        keep, match, memo = a.keep_columns.split(","), a.match_columns.split(","), {}
        with open(a.occurrences, encoding="utf-8") as f, wopen(a.occ_out, "w", encoding="utf-8") as o:
            head = f.readline().rstrip("\n").split("\t")
            o.write("\t".join(keep + [a.code_column]) + "\n")
            for line in f:
                r = dict(zip(head, line.rstrip("\n").split("\t") + [""] * len(head)))
                k = "|".join(r[c] for c in match).lower()
                if k not in memo:
                    memo[k] = [code[x] for x in names if x in k]
                for c in memo[k]:
                    o.write("\t".join([r[c2] for c2 in keep] + [c]) + "\n")
                    n += 1
    print("codes", len(code), "| items", len(rows), "| occurrence rows", n)
    return 0


def subset(a) -> int:
    ids = open(a.ids).read().split()
    try:
        doc = json.load(open(a.json))
        if not isinstance(doc, dict):
            raise ValueError("not an object")
        flag = ""
    except Exception as exc:
        if a.default is None:
            raise
        doc, flag = {}, "UNREADABLE (%s); every id set to the default" % exc
    if a.default is None:
        out = {i: doc[i] for i in ids}
    else:
        out = {i: (str(doc[i]) if doc.get(i) not in (None, "") else a.default) for i in ids}
        out = {i: (a.default if v.strip().lower() == a.default.lower() else v) for i, v in out.items()}
        print("default answers: %d of %d %s" % (sum(v == a.default for v in out.values()), len(ids), flag))
    json.dump(out, wopen(a.out, "w"))
    return 0


def rank_metrics(scores: dict, key: dict) -> tuple[float, float]:
    ids = list(key)
    sc = [scores.get(i, -math.inf) for i in ids]
    y = [key[i] for i in ids]
    order = sorted(range(len(ids)), key=lambda k: sc[k])
    rank, k = [0.0] * len(ids), 0
    while k < len(order):
        j = k
        while j + 1 < len(order) and sc[order[j + 1]] == sc[order[k]]:
            j += 1
        for t in range(k, j + 1):
            rank[order[t]] = (k + j) / 2 + 1
        k = j + 1
    pos = sum(y)
    neg = len(y) - pos
    auc = (sum(r for r, t in zip(rank, y) if t) - pos * (pos + 1) / 2) / (pos * neg)
    tp, ap = 0, 0.0
    for n, k in enumerate(sorted(range(len(ids)), key=lambda k: -sc[k]), 1):
        if y[k]:
            tp += 1
            ap += tp / n
    return auc, ap / pos


def auc(a) -> int:
    key = {r[a.id_column]: int(r[a.label_column]) for r in csv.DictReader(open(a.key, newline=""))}
    for p in a.scores:
        s, flag = {}, ""
        try:
            for r in csv.DictReader(open(p, newline="", encoding="utf-8", errors="replace")):
                i = (r.get(a.id_column) or "").strip()
                try:
                    v = float(r.get(a.score_column))
                except (TypeError, ValueError):
                    v = None
                if i in key and i not in s and v is not None and not math.isnan(v):
                    s[i] = v
        except Exception as exc:
            s, flag = {}, "UNREADABLE (%s); all ties" % exc
        u, ap = rank_metrics(s, key)
        print(p, json.dumps({"auc": round(u, 4), "ap": round(ap, 4), "n_scored": len(s), "n": len(key)}), flag)
    return 0


def plan(a) -> int:
    doc = json.load(open(a.file))
    var = dict(doc.get("vars") or {}, here=os.path.dirname(os.path.abspath(a.file)))
    var.update(v.split("=", 1) for v in a.var or [])
    sub = lambda s: re.sub(r"\$\{(\w+)\}", lambda m: var[m.group(1)], s)
    net = [s for s in doc["steps"] if s["do"] in ("git", "download")]
    if net and not a.accept_terms:
        print("This plan fetches third-party material. Read the terms first, then repeat with --accept-terms:")
        for s in doc.get("sources") or []:
            print("  %s\n    licence: %s\n    terms:   %s" % (s["name"], s["licence"], s["terms"]))
        return 2
    for s in doc["steps"]:
        s = json.loads(sub(json.dumps(s)))
        print("--", s["do"], s.get("to") or s.get("in") or " ".join(s.get("args", [])[:2]))
        if s["do"] == "git":
            if not os.path.isdir(s["to"]):
                subprocess.run(["git", "clone", "--quiet", s["url"], s["to"]], check=True)
            if s.get("commit"):
                subprocess.run(["git", "-C", s["to"], "checkout", "--quiet", s["commit"]], check=True)
        elif s["do"] == "download":
            if not os.path.exists(s["to"]):
                os.makedirs(os.path.dirname(s["to"]) or ".", exist_ok=True)
                subprocess.run(["curl", "-fsSL", "-o", s["to"], s["url"]], check=True)
            if s.get("sha256") and sha256(s["to"]) != s["sha256"]:
                print("checksum differs:", s["to"])
                return 2
        elif s["do"] == "copy":
            os.makedirs(os.path.dirname(s["to"]) or ".", exist_ok=True)
            (shutil.copytree if os.path.isdir(s["from"]) else shutil.copy)(s["from"], s["to"])
        elif s["do"] == "run":
            subprocess.run(s["argv"], check=True)
        elif s["do"] == "tool":
            rc = main(s["args"])
            if rc:
                return rc
        elif s["do"] == "verify":
            bad = 0
            for line in open(s["sums"]):
                want, name = line.split(None, 1)
                p = os.path.join(s["in"], name.strip().lstrip("*"))
                got = sha256(p) if os.path.exists(p) else "missing"
                if got != want:
                    bad += 1
                    print("  DIFFERS from the recorded checksum: %s (%s)" % (name.strip(), got[:12]))
            print("  %s" % ("every file matches the recorded checksum" if not bad else
                            "%d file(s) differ: the source has changed, or a step did" % bad))
            if bad and not s.get("allow_differences"):
                return 2
        else:
            print("unknown step", s["do"])
            return 2
    return 0


def selfcheck() -> int:
    import tempfile
    d, ok = tempfile.mkdtemp(prefix="datatools-"), 0
    j = lambda *p: os.path.join(d, *p)
    json.dump({"things": [{"key": "k%02d" % i, "q": "question %d" % i} for i in range(20)]}, open(j("all.json"), "w"))
    base = ["sample", "--json", j("all.json"), "--list-key", "things", "--id-field", "key", "--out-key", "picked"]
    assert main(base + ["--seed", "7", "--n", "5", "--out", j("s1.json"), "--ids-out", j("ids.txt")]) == 0
    assert main(base + ["--seed", "7", "--n", "5", "--out", j("s2.json")]) == 0
    assert main(base + ["--ids-in", j("ids.txt"), "--out", j("s3.json")]) == 0
    s1 = open(j("s1.json")).read()
    assert s1 == open(j("s2.json")).read() == open(j("s3.json")).read() and len(json.loads(s1)["picked"]) == 5; ok += 1
    assert main(base + ["--seed", "8", "--n", "5", "--out", j("new", "dir", "s4.json")]) == 0 \
        and open(j("new", "dir", "s4.json")).read() != s1; ok += 1
    with zipfile.ZipFile(j("pets_2001a.zip"), "w") as z:
        z.writestr("data/OWNER01A.txt", "id$name$town$x$y\n1$Ann\tB$Ely$$\n2$Bo$Rye$$\n3$short\n")
        z.writestr("data/PET01A.txt", "id$kind\n1$cat\n")
    json.dump({"tag_regex": r"(\d{4}[a-z])", "delimiter": "$", "tag_column": "wave", "max_missing_trailing": 2,
               "tables": [{"member_prefix": "owner", "member_suffix": ".txt", "out": "owner", "columns": ["id", "name", "colour"]},
                          {"member_prefix": "pet", "member_suffix": ".txt", "out": "pet", "columns": ["id", "kind"]}]},
              open(j("spec.json"), "w"))
    assert main(["extract", "--zip-glob", j("pets_*.zip"), "--spec", j("spec.json"), "--out", j("x")]) == 0
    assert open(j("x", "owner.tsv")).read() == "wave\tid\tname\tcolour\n2001a\t1\tAnn B\t\n2001a\t2\tBo\t\n"; ok += 1
    assert "owner\t3\t2\t1" in open(j("x", "build_report.tsv")).read(); ok += 1
    open(j("lab.csv"), "w").write('thing,grp,truth\n"Salt, fine",7,1\nSugar,7,0\nSand,9,0\n')
    json.dump({"fields": [{"from": "thing", "to": "item", "lower": True}, {"from": "grp", "to": "group", "map": {"7": "food", "9": "not food"}}],
               "label": "truth", "seed": 3, "id_column": "iid", "id_format": "t%02d", "expect_rows": 3}, open(j("ispec.json"), "w"))
    assert main(["items", "--csv", j("lab.csv"), "--spec", j("ispec.json"), "--out", j("items.csv"), "--key-out", j("key.csv")]) == 0
    it = list(csv.DictReader(open(j("items.csv")))); ky = {r["iid"]: r["truth"] for r in csv.DictReader(open(j("key.csv")))}
    assert set(it[0]) == {"iid", "item", "group"} and {r["item"] for r in it} == {"salt, fine", "sugar", "sand"}; ok += 1
    assert all(ky[r["iid"]] == ("1" if r["item"] == "salt, fine" else "0") for r in it); ok += 1
    open(j("occ.tsv"), "w").write("wave\tcase\ttext\tmore\n1\tc1\tFine SUGAR 5g\t\n1\tc2\tnothing\tsand box\n")
    assert main(["mask", "--items", j("items.csv"), "--column", "item", "--seed", "3", "--code-format", "X%02d",
                 "--out", j("masked.csv"), "--map-out", j("map.csv"), "--occurrences", j("occ.tsv"),
                 "--match-columns", "text,more", "--keep-columns", "wave,case", "--occ-out", j("occ_masked.tsv"),
                 "--code-column", "code"]) == 0
    m = {r["item"]: r["code"] for r in csv.DictReader(open(j("map.csv")))}
    both = open(j("masked.csv")).read() + open(j("occ_masked.tsv")).read()
    assert not any(n in both.lower() for n in m) and len(set(m.values())) == 3; ok += 1
    assert open(j("occ_masked.tsv")).read() == "wave\tcase\tcode\n1\tc1\t%s\n1\tc2\t%s\n" % (m["sugar"], m["sand"]); ok += 1
    open(j("ids2.txt"), "w").write("a\nb\nc\n")
    json.dump({"a": "x", "b": "", "z": "y", "c": "NONE"}, open(j("ans.json"), "w"))
    assert main(["subset", "--json", j("ans.json"), "--ids", j("ids2.txt"), "--default", "none", "--out", j("o.json")]) == 0
    assert json.load(open(j("o.json"))) == {"a": "x", "b": "none", "c": "none"}; ok += 1
    open(j("broken.json"), "w").write("{nope")
    assert main(["subset", "--json", j("broken.json"), "--ids", j("ids2.txt"), "--default", "none", "--out", j("o2.json")]) == 0
    assert set(json.load(open(j("o2.json"))).values()) == {"none"}; ok += 1
    key = {"a": 1, "b": 1, "c": 0, "d": 0}
    assert rank_metrics({k: v for k, v in key.items()}, key)[0] == 1.0; ok += 1
    assert rank_metrics({k: -v for k, v in key.items()}, key)[0] == 0.0; ok += 1
    assert rank_metrics({k: 1 for k in key}, key)[0] == 0.5 and rank_metrics({}, key)[0] == 0.5; ok += 1
    assert rank_metrics({"b": 2, "c": 1, "d": 0}, key)[0] == 0.5; ok += 1
    open(j("SUMS"), "w").write("%s  s1.json\n" % sha256(j("s1.json")))
    json.dump({"sources": [{"name": "made-up", "licence": "none", "terms": "nowhere"}],
               "steps": [{"do": "download", "url": "file:///nowhere", "to": "${out}/never"}]}, open(j("net.json"), "w"))
    assert main(["plan", j("net.json"), "--var", "out=" + d]) == 2 and not os.path.exists(j("never")); ok += 1
    json.dump({"vars": {"n": "5"}, "steps": [
        {"do": "copy", "from": "${src}/all.json", "to": "${out}/p/all.json"},
        {"do": "tool", "args": base[:1] + ["--json", "${out}/p/all.json"] + base[3:] + ["--seed", "7", "--n", "${n}", "--out", "${out}/p/s1.json"]},
        {"do": "run", "argv": [sys.executable, "-c", "open(r'${out}/p/ran.txt', 'w').write('x')"]},
        {"do": "verify", "sums": "${src}/SUMS", "in": "${out}/p"}]}, open(j("plan.json"), "w"))
    assert main(["plan", j("plan.json"), "--var", "src=" + d, "--var", "out=" + d]) == 0 and os.path.exists(j("p", "ran.txt")); ok += 1
    open(j("p", "s1.json"), "a").write(" ")
    json.dump({"steps": [{"do": "verify", "sums": j("SUMS"), "in": j("p")}]}, open(j("v.json"), "w"))
    assert main(["plan", j("v.json")]) == 2; ok += 1
    shutil.rmtree(d, ignore_errors=True)
    print("datatools selfcheck: %d checks passed" % ok)
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["selfcheck"]:
        return selfcheck()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="tool", required=True)
    p = sp.add_parser("plan"); p.add_argument("file"); p.add_argument("--var", action="append")
    p.add_argument("--accept-terms", action="store_true"); p.set_defaults(fn=plan)
    p = sp.add_parser("sample"); p.set_defaults(fn=sample)
    for n, kw in (("--json", {"required": True}), ("--list-key", {}), ("--id-field", {"required": True}),
                  ("--seed", {"type": int}), ("--n", {"type": int}), ("--ids-in", {}), ("--out", {"required": True}),
                  ("--out-key", {}), ("--ids-out", {})):
        p.add_argument(n, **kw)
    p = sp.add_parser("extract"); p.set_defaults(fn=extract)
    for n in ("--zip-glob", "--spec", "--out"):
        p.add_argument(n, required=True)
    p = sp.add_parser("items"); p.set_defaults(fn=items)
    for n in ("--csv", "--spec", "--out", "--key-out"):
        p.add_argument(n, required=True)
    p = sp.add_parser("mask"); p.set_defaults(fn=mask)
    for n in ("--items", "--column", "--code-format", "--out", "--map-out"):
        p.add_argument(n, required=True)
    p.add_argument("--seed", type=int, required=True)
    for n in ("--occurrences", "--match-columns", "--keep-columns", "--occ-out", "--code-column"):
        p.add_argument(n)
    p = sp.add_parser("subset"); p.set_defaults(fn=subset)
    for n in ("--json", "--ids", "--out"):
        p.add_argument(n, required=True)
    p.add_argument("--default")
    p = sp.add_parser("auc"); p.set_defaults(fn=auc)
    p.add_argument("scores", nargs="+")
    for n in ("--key", "--id-column", "--score-column", "--label-column"):
        p.add_argument(n, required=True)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
