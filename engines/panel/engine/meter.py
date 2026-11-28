#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sqlite3

CHAT_DB = os.path.expanduser("~/.omnigent/chat.db")
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"

FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens",
          "cache_creation_input_tokens", "total_tokens", "total_cost_usd")


def _decompress(blob) -> dict | None:
    if blob is None:
        return None
    b = bytes(blob)
    off = b.find(ZSTD_MAGIC)
    if off < 0:
        try:
            return json.loads(b)
        except ValueError:
            return None
    try:
        import zstandard
    except ImportError:
        return None
    try:
        return json.loads(zstandard.ZstdDecompressor().decompress(b[off:]))
    except Exception:
        return None


def priced(u: dict, prices: dict | None) -> float | None:
    if "total_cost_usd" in u:
        return u.get("total_cost_usd") or 0
    by_model = u.get("by_model")
    if not isinstance(by_model, dict) or not by_model or not prices:
        return None
    usd = 0.0
    for model, t in by_model.items():
        p = prices.get(model) or prices.get(str(model).split("@")[0])
        if not isinstance(p, dict) or not isinstance(t, dict):
            return None
        cached = p.get("cached_input", p["input"])
        usd += ((t.get("input_tokens") or 0) * p["input"]
                + ((t.get("cache_read_input_tokens") or 0) + (t.get("cache_creation_input_tokens") or 0)) * cached
                + (t.get("output_tokens") or 0) * p["output"]) / 1e6
    return usd


def run_tag(side: str) -> str:
    path = os.path.join(side, "meter_tag")
    try:
        return open(path).read().strip()
    except OSError:
        tag = os.urandom(6).hex()
        os.makedirs(side, exist_ok=True)
        with open(path, "w") as f:
            f.write(tag)
        return tag


def ledger_cost(path: str, tag: str, prices: dict | None) -> dict:
    seen, calls, failed, unreadable, unpriced, cache_unknown = set(), 0, 0, 0, 0, 0
    totals = {"input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 0}
    by_agent, tokens_by_agent, usd_total = {}, {}, 0.0
    try:
        lines = open(path).read().splitlines()
    except OSError as exc:
        return {"measured": False, "complete": False, "source": "gateway",
                "why": "no readable gateway ledger: %s" % type(exc).__name__}
    for raw in lines:
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        t = str(d.get("tag") or "")
        if t != tag and not t.startswith(tag + "."):
            continue
        if d.get("id") in seen:
            continue
        seen.add(d.get("id"))
        if not d.get("ok"):
            failed += 1
            continue
        calls += 1
        agent = t[len(tag) + 1:] or "?"
        inp, out, cached = d.get("input"), d.get("output"), d.get("cached_input")
        if not isinstance(inp, (int, float)) or not isinstance(out, (int, float)):
            unreadable += 1
            continue
        if not isinstance(cached, (int, float)):
            cached, cache_unknown = 0, cache_unknown + 1
        fresh = max(inp - cached, 0)
        tok = tokens_by_agent.setdefault(agent, dict.fromkeys(totals, 0))
        for k, v in (("input_tokens", fresh), ("cache_read_input_tokens", cached), ("output_tokens", out)):
            totals[k] += v
            tok[k] += v
        p = (prices or {}).get(d.get("model"))
        if not isinstance(p, dict):
            unpriced += 1
            continue
        usd = (fresh * p["input"] + cached * p.get("cached_input", p["input"]) + out * p["output"]) / 1e6
        usd_total += usd
        by_agent[agent] = by_agent.get(agent, 0) + usd
    measured = calls > 0
    return {"measured": measured, "complete": measured and not (unreadable or unpriced),
            "source": "gateway", "total_cost_usd": round(usd_total, 4) if measured else None,
            "totals": totals if measured else None,
            "by_agent": {k: round(v, 4) for k, v in sorted(by_agent.items())},
            "tokens_by_agent": dict(sorted(tokens_by_agent.items())),
            "calls": calls, "failed_calls": failed, "unreadable": unreadable, "unpriced": unpriced,
            "cache_unknown": cache_unknown,
            "why": "" if measured else "the gateway ledger holds no call for this run: UNKNOWN, not free"}


def _hex(blob) -> str:
    if blob is None:
        return ""
    if isinstance(blob, str):
        return blob
    return bytes(blob).hex()


def _index(db: str):
    con = sqlite3.connect("file:%s?mode=ro" % db, uri=True)
    rows = con.execute("""
        select c.id, c.parent_conversation_id, c.title, m.sub_agent_name, m.session_usage
        from conversations c
        left join omnigent_conversation_metadata m on m.id = c.id""").fetchall()
    con.close()
    kids: dict[str, list] = {}
    info: dict[str, tuple] = {}
    for cid, par, title, sub, usage in rows:
        h, p = _hex(cid), _hex(par)
        info[h] = (title or "", sub or "", usage)
        kids.setdefault(p, []).append(h)
    return info, kids


def run_cost(ledger: str, db: str = CHAT_DB, prices: dict | None = None) -> dict:
    roots = []
    try:
        for line in open(ledger):
            e = json.loads(line)
            if e.get("session") and e["session"] not in [r[1] for r in roots]:
                roots.append((e.get("agent") or "?", e["session"]))
    except (OSError, ValueError) as exc:
        return {"measured": False, "complete": False, "why": "no readable ledger: %s" % exc}
    if not roots:
        return {"measured": False, "complete": False, "why": "the ledger names no session"}
    if not os.path.exists(db):
        return {"measured": False, "complete": False, "why": "no chat.db at " + db}
    info, kids = _index(db)
    seen, by_agent, totals = set(), {}, dict.fromkeys(FIELDS, 0)
    unreadable, missing, readable, unpriced = 0, 0, 0, 0
    tokens_by_agent: dict[str, dict] = {}
    for agent, root in roots:
        h0 = _hex(root)
        if h0 not in info:
            missing += 1
            continue
        stack = [h0]
        while stack:
            h = stack.pop()
            if h in seen:
                continue
            seen.add(h)
            stack.extend(kids.get(h, []))
            u = _decompress(info[h][2])
            if u is None:
                unreadable += 1
                continue
            readable += 1
            usd = priced(u, prices)
            if usd is None:
                unpriced += 1
            tok = tokens_by_agent.setdefault(agent, dict.fromkeys(FIELDS[:-1], 0))
            for f in FIELDS[:-1]:
                totals[f] += u.get(f) or 0
                tok[f] += u.get(f) or 0
            totals["total_cost_usd"] += usd or 0
            by_agent[agent] = by_agent.get(agent, 0) + (usd or 0)
    measured = readable > 0
    return {"measured": measured, "complete": measured and not (unreadable or missing or unpriced),
            "total_cost_usd": round(totals["total_cost_usd"], 4) if measured else None,
            "totals": totals if measured else None,
            "by_agent": {k: round(v, 4) for k, v in sorted(by_agent.items())},
            "tokens_by_agent": dict(sorted(tokens_by_agent.items())),
            "sessions": len(seen), "readable": readable, "unreadable": unreadable,
            "missing": missing, "unpriced": unpriced,
            "why": "" if measured else "no session carried usage: UNKNOWN, not free"}


def read_tree(session: str, db: str = CHAT_DB) -> dict:
    if not os.path.exists(db):
        return {"measured": False, "why": "no chat.db at " + db, "sessions": []}
    info, kids = _index(db)
    want = _hex(session)
    if want not in info:
        return {"measured": False, "why": "session %s is not in chat.db" % want[:12],
                "sessions": []}

    order, stack = [], [want]
    while stack:
        h = stack.pop()
        order.append(h)
        stack.extend(k for k in kids.get(h, []) if k not in order)

    out, totals, unreadable = [], dict.fromkeys(FIELDS, 0), 0
    for h in order:
        title, sub, blob = info[h]
        u = _decompress(blob)
        if u is None:
            unreadable += 1
            out.append({"session": h[:12], "name": sub or title, "readable": False})
            continue
        for f in FIELDS:
            totals[f] += u.get(f) or 0
        out.append({"session": h[:12], "name": sub or title, "readable": True,
                    "cost_usd": u.get("total_cost_usd") or 0,
                    "total_tokens": u.get("total_tokens") or 0,
                    "input_tokens": u.get("input_tokens") or 0,
                    "cache_read": u.get("cache_read_input_tokens") or 0})

    measured = unreadable < len(order)
    why = "" if measured else (
        "%d sessions, none carrying usage -- omnigent did not make these model "
        "calls, so its records cannot price them. Treat as UNKNOWN, not free."
        % len(order))
    return {"measured": measured, "why": why, "sessions": out,
            "totals": totals if measured else None,
            "unreadable": unreadable, "count": len(order)}


def worker_context_growth(sessions: list) -> list:
    have = [s for s in sessions if s.get("readable")]
    return sorted(have, key=lambda s: -(s.get("cache_read", 0) + s.get("input_tokens", 0)))


def selfcheck() -> int:
    ok = 0
    assert _decompress(json.dumps({"total_cost_usd": 1.5}).encode())["total_cost_usd"] == 1.5
    ok += 1
    try:
        import zstandard
        raw = json.dumps({"total_cost_usd": 0.052, "total_tokens": 274}).encode()
        blob = b"\x00\x01" + zstandard.ZstdCompressor().compress(raw)
        got = _decompress(blob)
        assert got and abs(got["total_cost_usd"] - 0.052) < 1e-9, got
        ok += 1
        assert _decompress(b"\x00\x01\x02\x03" + blob[2:])["total_tokens"] == 274
        ok += 1
    except ImportError:
        print("  (zstandard not importable here; cases 2-3 skipped)")
    assert _decompress(b"\x00\x01not-zstd-at-all") is None
    assert _decompress(None) is None
    ok += 1
    assert _hex(bytes.fromhex("ab" * 16)) == "ab" * 16
    assert _hex(None) == ""
    ok += 1
    r = {"measured": False, "totals": None}
    assert r["totals"] is None and not r["measured"]
    ok += 1
    readable = {"session": "a", "name": "assessor", "readable": True, "cost_usd": 0.05,
                "total_tokens": 1, "input_tokens": 1, "cache_read": 0}
    unreadable = {"session": "b", "name": "shell", "readable": False}
    assert readable.get("readable") is True and unreadable.get("readable") is False
    assert worker_context_growth([readable, unreadable]) == [readable]
    ok += 1
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp()
    db = os.path.join(tmp, "chat.db")
    con = sqlite3.connect(db)
    con.execute("create table conversations (id blob, parent_conversation_id blob, title text)")
    con.execute("create table omnigent_conversation_metadata (id blob, sub_agent_name text,"
                " session_usage blob)")

    def add(i, par, cost):
        con.execute("insert into conversations values (?,?,?)",
                    (bytes.fromhex(i), bytes.fromhex(par) if par else None, i[:4]))
        blob = None if cost is None else json.dumps({"total_cost_usd": cost}).encode()
        con.execute("insert into omnigent_conversation_metadata values (?,?,?)",
                    (bytes.fromhex(i), "", blob))
    W, A, J, X = "a" * 32, "b" * 32, "c" * 32, "d" * 32
    add(W, None, 1.0); add(A, None, 0.5); add(J, A, 0.25); add(X, None, None)
    con.commit(); con.close()
    led = os.path.join(tmp, "sessions.jsonl")
    open(led, "w").write("".join(json.dumps(e) + "\n" for e in (
        {"agent": "agentloop-lg", "session": W}, {"agent": "assessor", "session": A},
        {"agent": "agentloop-lg", "session": W})))
    r = run_cost(led, db)
    assert r["measured"] and r["complete"] and r["total_cost_usd"] == 1.75, r
    assert r["by_agent"] == {"assessor": 0.75, "agentloop-lg": 1.0}, r
    ok += 1
    open(led, "a").write(json.dumps({"agent": "resolver", "session": "e" * 32}) + "\n")
    r = run_cost(led, db)
    assert r["measured"] and not r["complete"] and r["missing"] == 1, r
    ok += 1
    open(led, "w").write(json.dumps({"agent": "blind", "session": X}) + "\n")
    r = run_cost(led, db)
    assert not r["measured"] and r["total_cost_usd"] is None, r
    ok += 1
    assert not run_cost(os.path.join(tmp, "nope.jsonl"), db)["measured"]
    tok = {"input_tokens": 1_000_000, "output_tokens": 100_000, "cache_read_input_tokens": 2_000_000,
           "by_model": {"m": {"input_tokens": 1_000_000, "output_tokens": 100_000, "cache_read_input_tokens": 2_000_000}}}
    pr = {"m": {"input": 1.0, "cached_input": 0.1, "output": 5.0}}
    assert abs(priced(tok, pr) - 1.7) < 1e-9, priced(tok, pr)
    assert abs(priced(tok, {"m": {"input": 1.0, "output": 5.0}}) - 3.5) < 1e-9
    assert priced(tok, None) is None and priced(tok, {"other": pr["m"]}) is None
    assert priced({"total_cost_usd": 0.25, "by_model": tok["by_model"]}, pr) == 0.25
    assert abs(priced({"by_model": {"m@run1.writer": tok["by_model"]["m"]}}, pr) - 1.7) < 1e-9
    ok += 1
    shutil.rmtree(tmp)
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "ledger.jsonl")
        rows = [{"id": "a", "ok": True, "tag": "T.writer", "model": "m", "input": 1000, "cached_input": 400, "output": 100},
                {"id": "a", "ok": True, "tag": "T.writer", "model": "m", "input": 1000, "cached_input": 400, "output": 100},
                {"id": "b", "ok": True, "tag": "T.judge", "model": "m", "input": 500, "cached_input": None, "output": 10},
                {"id": "c", "ok": False, "tag": "T.judge", "model": "m", "input": None, "cached_input": None, "output": None},
                {"id": "d", "ok": True, "tag": "T2.writer", "model": "m", "input": 9e9, "cached_input": 0, "output": 9e9},
                {"id": "e", "ok": True, "tag": "", "model": "m", "input": 9e9, "cached_input": 0, "output": 9e9}]
        open(led, "w").write("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
        pr = {"m": {"input": 1.0, "cached_input": 0.1, "output": 5.0}}
        r = ledger_cost(led, "T", pr)
        want = (600 * 1.0 + 400 * 0.1 + 100 * 5.0 + 500 * 1.0 + 10 * 5.0) / 1e6
        assert r["measured"] and r["complete"] and r["calls"] == 2 and r["failed_calls"] == 1, r
        assert abs(r["total_cost_usd"] - round(want, 4)) < 1e-9 and r["cache_unknown"] == 1, r
        assert set(r["by_agent"]) == {"writer", "judge"} and r["totals"]["cache_read_input_tokens"] == 400, r
        assert not ledger_cost(led, "T", {})["complete"]
        assert ledger_cost(led, "NOPE", pr)["measured"] is False
        assert ledger_cost(os.path.join(d, "absent"), "T", pr)["measured"] is False
        open(led, "a").write(json.dumps({"id": "f", "ok": True, "tag": "T.x", "model": "m", "input": None, "output": 1}) + "\n")
        assert ledger_cost(led, "T", pr)["complete"] is False
        side = os.path.join(d, "side")
        assert run_tag(side) == run_tag(side) and len(run_tag(side)) == 12
    ok += 1
    print("meter selfcheck %d/%d passed" % (ok, ok))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session")
    ap.add_argument("--run", help="price a whole run from <run>.observe/sessions.jsonl")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    if a.run:
        r = run_cost(os.path.abspath(a.run.rstrip(os.sep)) + ".observe/sessions.jsonl")
        print(json.dumps(r, indent=1))
        return 0 if r["measured"] else 2
    if a.selfcheck or not a.session:
        return selfcheck()
    r = read_tree(a.session)
    if not r["measured"]:
        print("UNKNOWN: " + (r["why"] or "no usage"))
        return 2
    print("%-14s %-30s %10s" % ("session", "agent", "cost USD"))
    for s in r["sessions"]:
        if not s.get("readable"):
            print("%-14s %-30s %10s" % (s["session"], s["name"][:30], "-"))
        else:
            print("%-14s %-30s %10.4f" % (s["session"], s["name"][:30], s["cost_usd"]))
    print("%-14s %-30s %10.4f" % ("TOTAL", "%d sessions" % r["count"],
                                  r["totals"]["total_cost_usd"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
