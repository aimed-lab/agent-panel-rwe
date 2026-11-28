"""Which model runs the loop: one executor profile per run, for every role.

A profile is a small JSON object, so a front end can build, validate and send
one without knowing anything about the engine:
    {"harness": "openai-agents", "model": "glm-air-asax", "provider": "asa-glm",
     "timeout_s": 7200, "context_window": 131072,
     "sampling": {"temperature": 0, "seed": 1}, "label": "GLM-Air on ASA"}

Where the model lives (address, key) is NOT here: it belongs to the user's
omnigent config as a named provider, and the profile only names it. So no
host, port or secret is ever in the engine, a profile, or a run's records.

With no profile the bundle runs exactly as written (today: claude-sdk +
Sonnet) and nothing is copied. With one, the bundle is copied once into
<run>.observe/bundle/<bundle name> with every agent's executor block replaced, so every
role provably uses the same model, and the run records the choice once in
<run>.observe/executor.json. A run never changes model halfway: a second
start with a different choice is refused.

    executor_profile.py schema         print the JSON Schema (for a front end)
    executor_profile.py check FILE     validate FILE, print it normalised; exit 2 if bad
    executor_profile.py selfcheck
"""
import copy, hashlib, json, math, os, shutil, sys

import yaml

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "agentloop-lg executor profile",
    "type": "object",
    "additionalProperties": False,
    "required": ["harness", "model"],
    "properties": {
        "harness": {"type": "string", "minLength": 1,
                    "description": "omnigent harness every role runs on, e.g. claude-sdk, openai-agents, pi"},
        "model": {"type": "string", "minLength": 1,
                  "description": "model id as the provider serves it"},
        "provider": {"type": "string", "minLength": 1,
                     "description": "name of a provider in the user's omnigent config; omit to use that config's default"},
        "reasoning_effort": {"type": "string", "minLength": 1,
                             "description": "how hard the model thinks, as its harness names it (e.g. medium); omit for the harness default"},
        "timeout_s": {"type": "number", "exclusiveMinimum": 0,
                      "description": "seconds one agent step may take before it counts as failed"},
        "context_window": {"type": "integer", "exclusiveMinimum": 0,
                           "description": "the model's real context size in tokens"},
        "tools_note": {"type": "string",
                       "description": "text put before every prompt telling agents how to reach their file and shell tools; required for a harness the engine does not know"},
        "sampling": {"type": "object", "additionalProperties": {"type": ["number", "integer", "string", "boolean"]},
                     "description": "recorded only; must match what the model server applies"},
        "label": {"type": "string", "description": "free text shown to people"},
        "sandbox": {"type": "string", "minLength": 1,
                    "description": "\"on\": every agent may read and write only its run folder, and the engine "
                                   "boxes what it runs from that folder; the run refuses to start if this "
                                   "machine cannot do it. Omit or \"off\": the bundle's own setting"},
        "sandbox_type": {"type": "string", "minLength": 1,
                         "description": "the agent runtime's sandbox for a role run on this profile, when the harness's "
                                        "default (HARNESS_SANDBOX) does not hold on the server it runs on: "
                                        "auto, darwin_seatbelt or none. Omit for the harness default"},
        "lookups": {"type": "integer",
                    "description": "most calls the correctness judge may make to the data sources in one "
                                   "cycle, discovery included; omit or 0 = the judge looks nothing up"},
        "prices": {"type": "object",
                   "description": "USD per 1M tokens for each model id a run may record, e.g. "
                                  "{\"<model>\": {\"input\": 1, \"cached_input\": 0.1, \"output\": 5}}; "
                                  "used to price sessions the harness reports in tokens only"},
    },
}

PRICE_KEYS = ("input", "cached_input", "output")

HARNESS_SANDBOX = {"claude-sdk": None, "codex": {"type": "auto", "write_paths": ["."]}}
SANDBOX_TYPES = ("auto", "darwin_seatbelt", "none")

_NOT_HERE = ("api_key", "api_key_ref", "auth_command", "base_url", "host", "port", "url", "token")

_SKIP = (".git", "__pycache__")

_TYPES = {"string": str, "number": (int, float), "integer": int, "object": dict}


def validate(p) -> list[str]:
    if not isinstance(p, dict):
        return ["a profile must be a JSON object"]
    errs = []
    for k in p:
        if k in _NOT_HERE:
            errs.append("%r does not belong in a profile: put the model's address and key in the "
                        "omnigent config as a provider, and name it with \"provider\"" % k)
        elif k not in SCHEMA["properties"]:
            errs.append("unknown key %r (allowed: %s)" % (k, ", ".join(SCHEMA["properties"])))
    for k in SCHEMA["required"]:
        if k not in p:
            errs.append("missing %r" % k)
    for k, spec in SCHEMA["properties"].items():
        if k not in p:
            continue
        v, t = p[k], _TYPES[spec["type"]]
        if isinstance(v, bool) or not isinstance(v, t):
            errs.append("%r must be a %s" % (k, spec["type"]))
            continue
        if spec.get("minLength") and not v.strip():
            errs.append("%r must not be empty" % k)
        if "exclusiveMinimum" in spec and not v > spec["exclusiveMinimum"]:
            errs.append("%r must be greater than %s" % (k, spec["exclusiveMinimum"]))
        if k == "sandbox" and v not in ("on", "off"):
            errs.append("'sandbox' must be \"on\" or \"off\"")
        if k == "sandbox_type" and v not in SANDBOX_TYPES:
            errs.append("'sandbox_type' must be one of %s" % ", ".join(SANDBOX_TYPES))
        if k == "lookups" and v < 0:
            errs.append("'lookups' must be 0 or more")
        if k == "sampling" and not all(isinstance(x, (int, float, str, bool)) for x in v.values()):
            errs.append("'sampling' values must be numbers, strings or booleans")
        if k == "prices":
            for model, pr in v.items():
                ok = isinstance(pr, dict) and {"input", "output"} <= set(pr) <= set(PRICE_KEYS) and all(
                    isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 for x in pr.values())
                if not ok:
                    errs.append("'prices' for %r must give 'input' and 'output' (and optionally "
                                "'cached_input') as numbers >= 0, USD per 1M tokens" % model)
    return errs


def is_map(p) -> bool:
    return isinstance(p, dict) and "roles" in p


def validate_map(m) -> list[str]:
    if set(m) != {"roles"}:
        return ["a role map has only the key 'roles'"]
    roles = m["roles"]
    if not isinstance(roles, dict) or not roles:
        return ["'roles' must name at least one role"]
    errs = []
    for role, p in roles.items():
        errs += ["role %r: %s" % (role, e) for e in validate(p)]
    return errs


def load(path: str | None) -> dict | None:
    if not path:
        return None
    try:
        p = json.load(open(path))
    except Exception as exc:
        raise ValueError("profile %s is not readable JSON: %s" % (path, exc))
    errs = validate_map(p) if is_map(p) else validate(p)
    if errs:
        raise ValueError("profile %s is invalid: %s" % (path, "; ".join(errs)))
    return p


def _configs(bundle: str):
    for d, dirs, files in os.walk(bundle):
        dirs[:] = sorted(x for x in dirs if x not in _SKIP)
        if "config.yaml" in files:
            yield os.path.join(d, "config.yaml")


def agent_harnesses(bundle: str) -> dict:
    out = {}
    for c in _configs(bundle):
        ex = (yaml.safe_load(open(c)) or {}).get("executor")
        if isinstance(ex, dict):
            out[os.path.dirname(c)] = (ex.get("config") or {}).get("harness")
    return out


def bundle_executors(bundle: str) -> list[dict]:
    seen = []
    for c in _configs(bundle):
        ex = (yaml.safe_load(open(c)) or {}).get("executor")
        if isinstance(ex, dict):
            e = {"harness": (ex.get("config") or {}).get("harness"), "model": ex.get("model")}
            if e not in seen:
                seen.append(e)
    return seen


def executor_block(p: dict, tag: str | None = None) -> dict:
    ex = {"type": "omnigent", "model": p["model"] + ("@" + tag if tag else ""),
          "config": {"harness": p["harness"]}}
    if p.get("provider"):
        ex["auth"] = {"type": "provider", "name": p["provider"]}
    if p.get("reasoning_effort"):
        ex["reasoning_effort"] = p["reasoning_effort"]
    if p.get("timeout_s"):
        ex["timeout"] = math.ceil(p["timeout_s"])
    if p.get("context_window"):
        ex["context_window"] = p["context_window"]
    return ex


def materialise(bundle: str, p: dict, dest: str, tag: str | None = None) -> str:
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(bundle, dest, ignore=shutil.ignore_patterns(*_SKIP))
    n = 0
    for c in _configs(dest):
        doc = yaml.safe_load(open(c)) or {}
        if isinstance(doc.get("executor"), dict):
            who = "".join(ch if ch.isalnum() or ch in "_-" else "_"
                          for ch in os.path.basename(os.path.dirname(os.path.abspath(c))))
            doc["executor"] = executor_block(p, "%s.%s" % (tag, who) if tag else None)
            if p.get("sandbox") == "on":
                env = doc.get("os_env") if isinstance(doc.get("os_env"), dict) else {}
                doc["os_env"] = {"type": env.get("type", "caller_process"), "cwd": env.get("cwd", "."),
                                 "sandbox": {"type": "auto", "write_paths": ["."]}}
            with open(c, "w") as f:
                yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True, width=1 << 30)
            n += 1
    if not n:
        raise ValueError("bundle %s declares no executor, so a profile cannot apply" % bundle)
    return dest


def role_of(bundle: str, config: str) -> str:
    rel = os.path.relpath(os.path.dirname(os.path.abspath(config)), os.path.abspath(bundle))
    name = "worker" if rel == "." else os.path.basename(rel)
    return "judges" if name.startswith("judge_") else name


def profile_for(m: dict, role: str) -> dict | None:
    return m["roles"].get(role) or m["roles"].get("default")


def materialise_roles(bundle: str, m: dict, dest: str, tag: str | None = None) -> str:
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(bundle, dest, ignore=shutil.ignore_patterns(*_SKIP))
    n = 0
    for c in _configs(dest):
        doc = yaml.safe_load(open(c)) or {}
        if not isinstance(doc.get("executor"), dict):
            continue
        p = profile_for(m, role_of(dest, c))
        if p is None:
            continue
        who = "".join(ch if ch.isalnum() or ch in "_-" else "_"
                      for ch in os.path.basename(os.path.dirname(os.path.abspath(c))))
        doc["executor"] = executor_block(p, "%s.%s" % (tag, who) if tag else None)
        box = HARNESS_SANDBOX.get(p["harness"])
        if p.get("sandbox_type"):
            box = {"type": "none"} if p["sandbox_type"] == "none" else {"type": p["sandbox_type"], "write_paths": ["."]}
        if box is not None:
            env = doc.get("os_env") if isinstance(doc.get("os_env"), dict) else {}
            doc["os_env"] = {"type": env.get("type", "caller_process"), "cwd": env.get("cwd", "."),
                             "sandbox": dict(box)}
        with open(c, "w") as f:
            yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True, width=1 << 30)
        n += 1
    if not n:
        raise ValueError("bundle %s: the role map names no role the bundle has" % bundle)
    return dest


def dropped_keys(bundle: str, p: dict) -> list[str]:
    keep, out = executor_block(p), set()
    for c in _configs(bundle):
        ex = (yaml.safe_load(open(c)) or {}).get("executor")
        if isinstance(ex, dict):
            out |= {k for k in ex if k not in keep and k != "config"}
            out |= {"config." + k for k in (ex.get("config") or {}) if k not in keep["config"]}
    return sorted(out)


def record_of(p: dict | None, bundle: str) -> dict:
    if p is None:
        return {"source": "bundle", "executors": bundle_executors(bundle)}
    if is_map(p):
        seen = []
        for k, v in sorted(p["roles"].items()):
            e = {"harness": v["harness"], "model": v["model"]}
            if e not in seen:
                seen.append(e)
        return {"source": "roles", "executors": seen,
                "roles": {k: {a: b for a, b in v.items() if a != "tools_note"}
                          for k, v in sorted(p["roles"].items())}}
    r = {"source": "profile", "executors": [{"harness": p["harness"], "model": p["model"]}],
         "dropped_executor_keys": dropped_keys(bundle, p)}
    for k in ("provider", "reasoning_effort", "sandbox_type", "timeout_s", "context_window", "sampling", "label", "prices", "lookups", "sandbox"):
        if k in p:
            r[k] = p[k]
    if "tools_note" in p:
        r["tools_note_sha256"] = hashlib.sha256(p["tools_note"].encode()).hexdigest()
    return r


def prepare(side: str, bundle: str, p: dict | None, tag: str | None = None) -> str:
    os.makedirs(side, exist_ok=True)
    rec, path = record_of(p, bundle), os.path.join(side, "executor.json")
    if os.path.exists(path):
        try:
            old = json.load(open(path))
        except Exception as exc:
            raise ValueError("this run's model record %s is unreadable (%s); start a new run "
                             "directory" % (path, type(exc).__name__))
        if old != rec:
            raise ValueError("this run was started with %s and is now asked to run with %s; a run "
                             "never changes model halfway -- start a new run directory"
                             % (json.dumps(old, sort_keys=True), json.dumps(rec, sort_keys=True)))
    else:
        with open(path, "w") as f:
            json.dump(rec, f, indent=1)
    if not p:
        return bundle
    copy_dir = os.path.join(side, "bundle", os.path.basename(os.path.normpath(bundle)))
    if os.path.isdir(copy_dir):
        return copy_dir
    return (materialise_roles if is_map(p) else materialise)(bundle, p, copy_dir, tag)


def selfcheck() -> int:
    import tempfile
    ok, d = 0, tempfile.mkdtemp()
    try:
        b = os.path.join(d, "b")
        for sub in ("", "agents/judge_x", "agents/.hidden", ".git"):
            os.makedirs(os.path.join(b, sub), exist_ok=True)
        yaml.safe_dump({"executor": {"type": "omnigent", "model": "m0", "config": {"harness": "claude-sdk"}},
                        "prompt": "line one\nline two\n"}, open(os.path.join(b, "config.yaml"), "w"))
        yaml.safe_dump({"executor": {"type": "omnigent", "model": "m0", "config": {"harness": "claude-sdk"}},
                        "prompt": "judge"}, open(os.path.join(b, "agents/judge_x/config.yaml"), "w"))
        P = {"harness": "openai-agents", "model": "local-m", "provider": "asa",
             "timeout_s": 7200, "context_window": 131072, "sampling": {"temperature": 0, "seed": 1}}
        assert validate(P) == [], validate(P); ok += 1
        e = validate(dict(P, base_url="http://x", api_key="k", colour="red"))
        assert any("'base_url' does not belong" in x for x in e) and any("'api_key'" in x for x in e) \
            and any("unknown key 'colour'" in x for x in e), e; ok += 1
        assert validate({"harness": "h", "model": "m", "prices": {"m": {"input": 1, "output": 5, "cached_input": 0.1}}}) == []
        for bad in ({"m": {"input": 1}}, {"m": {"input": -1, "output": 1}}, {"m": {"input": 1, "output": 1, "x": 1}}, {"m": 3}):
            assert any("'prices'" in x for x in validate({"harness": "h", "model": "m", "prices": bad})), bad
        e = validate({"harness": " ", "timeout_s": 0, "context_window": 1.5, "sampling": {"t": [1]}})
        assert "missing 'model'" in e and "'harness' must not be empty" in e \
            and "'timeout_s' must be greater than 0" in e and "'context_window' must be a integer" in e \
            and any("'sampling' values" in x for x in e), e; ok += 1
        assert validate(dict(P, timeout_s=True)) == ["'timeout_s' must be a number"]; ok += 1
        s0 = os.path.join(d, "r0.observe")
        assert prepare(s0, b, None) == b and not os.path.exists(os.path.join(s0, "bundle")); ok += 1
        assert json.load(open(os.path.join(s0, "executor.json"))) == {
            "source": "bundle", "executors": [{"harness": "claude-sdk", "model": "m0"}]}; ok += 1
        s1 = os.path.join(d, "r1.observe")
        nb = prepare(s1, b, P)
        assert nb == os.path.join(s1, "bundle", "b") and bundle_executors(nb) == [{"harness": "openai-agents", "model": "local-m"}]; ok += 1
        root = yaml.safe_load(open(os.path.join(nb, "config.yaml")))
        assert root["executor"] == {"type": "omnigent", "model": "local-m", "config": {"harness": "openai-agents"},
                                    "auth": {"type": "provider", "name": "asa"}, "timeout": 7200,
                                    "context_window": 131072}, root
        assert root["prompt"] == "line one\nline two\n"; ok += 1
        assert bundle_executors(b) == [{"harness": "claude-sdk", "model": "m0"}]
        assert not os.path.exists(os.path.join(nb, ".git"))
        assert os.path.isdir(os.path.join(nb, "agents", ".hidden")); ok += 1
        rec = json.load(open(os.path.join(s1, "executor.json")))
        assert rec["provider"] == "asa" and rec["sampling"] == {"temperature": 0, "seed": 1}
        assert not any(k in json.dumps(rec) for k in ("base_url", "api_key", "http")); ok += 1
        assert prepare(s1, b, P) == nb
        for other in (dict(P, model="other"), None):
            try:
                prepare(s1, b, other); raise AssertionError("changed model accepted")
            except ValueError as exc:
                assert "never changes model halfway" in str(exc)
        try:
            prepare(s0, b, P); raise AssertionError("profile accepted on a bundle-default run")
        except ValueError:
            pass
        ok += 1
        marker = os.path.join(nb, "kept.txt"); open(marker, "w").write("x")
        assert prepare(s1, b, P) == nb and os.path.exists(marker); ok += 1
        sx = os.path.join(d, "rx.observe"); os.makedirs(sx)
        open(os.path.join(sx, "executor.json"), "w").write("{")
        try:
            prepare(sx, b, P); raise AssertionError("damaged record accepted")
        except ValueError as exc:
            assert "unreadable" in str(exc), exc
        ok += 1
        open(os.path.join(b, ".needed"), "w").write("x")
        doc = yaml.safe_load(open(os.path.join(b, "config.yaml")))
        doc["executor"]["reasoning_effort"] = "high"; doc["executor"]["config"]["extra"] = 1
        yaml.safe_dump(doc, open(os.path.join(b, "config.yaml"), "w"))
        s2 = os.path.join(d, "r2.observe")
        nb2 = prepare(s2, b, dict(P, timeout_s=7200.5))
        assert os.path.exists(os.path.join(nb2, ".needed"))
        assert yaml.safe_load(open(os.path.join(nb2, "config.yaml")))["executor"]["timeout"] == 7201
        assert json.load(open(os.path.join(s2, "executor.json")))["dropped_executor_keys"] == [
            "config.extra", "reasoning_effort"]; ok += 1
        e2 = os.path.join(d, "empty"); os.makedirs(e2)
        try:
            materialise(e2, P, os.path.join(d, "e2b")); raise AssertionError("no executor accepted")
        except ValueError:
            ok += 1
        bad = os.path.join(d, "bad.json"); open(bad, "w").write("{")
        for f, word in ((bad, "not readable JSON"),):
            try:
                load(f); raise AssertionError("bad profile loaded")
            except ValueError as exc:
                assert word in str(exc), exc
        json.dump({"model": "x"}, open(bad, "w"))
        try:
            load(bad); raise AssertionError("invalid profile loaded")
        except ValueError as exc:
            assert "missing 'harness'" in str(exc), exc
        assert load(None) is None; ok += 1
    finally:
        shutil.rmtree(d)
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "b"); os.makedirs(os.path.join(src, "agents", "judge_x"))
        for c in (src, os.path.join(src, "agents", "judge_x")):
            yaml.safe_dump({"executor": {"type": "omnigent", "model": "old"}}, open(os.path.join(c, "config.yaml"), "w"))
        out = materialise(src, {"harness": "h", "model": "m"}, os.path.join(d, "copy"), tag="abc123")
        got = sorted(yaml.safe_load(open(c))["executor"]["model"] for c in _configs(out))
        assert got == ["m@abc123.copy", "m@abc123.judge_x"], got
        assert executor_block({"harness": "h", "model": "m"})["model"] == "m"
        yaml.safe_dump({"executor": {"type": "omnigent", "model": "old"},
                        "os_env": {"type": "caller_process", "cwd": ".", "sandbox": {"type": "none"}}},
                       open(os.path.join(src, "config.yaml"), "w"))
        for setting, want in (("on", [{"type": "auto", "write_paths": ["."]}] * 2),
                              (None, [None, {"type": "none"}])):
            prof = {"harness": "h", "model": "m"}
            if setting:
                prof["sandbox"] = setting
            out = materialise(src, prof, os.path.join(d, "copy_%s" % setting))
            got = [(yaml.safe_load(open(c)).get("os_env") or {}).get("sandbox") for c in _configs(out)]
            assert sorted(got, key=str) == sorted(want, key=str), (setting, got)
        assert validate({"harness": "h", "model": "m", "sandbox": "maybe"}) and not validate({"harness": "h", "model": "m", "sandbox": "on"})
    ok += 1
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "b")
        for sub in ("", "agents/resolver", "agents/assessor/agents/judge_a", "agents/assessor/agents/judge_b"):
            os.makedirs(os.path.join(src, sub))
            yaml.safe_dump({"executor": {"type": "omnigent", "model": "old", "reasoning_effort": "medium",
                                         "config": {"harness": "claude-sdk"}},
                            "os_env": {"type": "caller_process", "cwd": ".", "sandbox": {"type": "darwin_seatbelt"}}},
                           open(os.path.join(src, sub, "config.yaml"), "w"))
        J = {"harness": "codex", "model": "judge-m", "provider": "gw", "reasoning_effort": "medium"}
        M = {"roles": {"judges": J}}
        assert is_map(M) and validate_map(M) == [] and not is_map(J), "map recognised"
        assert validate_map({"roles": {"judges": {"model": "x"}}}) and validate_map({"roles": {}}) \
            and validate_map({"roles": {"j": J}, "x": 1}), "bad maps are named"
        out = materialise_roles(src, M, os.path.join(d, "o"))
        cfg = lambda rel: yaml.safe_load(open(os.path.join(out, rel, "config.yaml")))
        for j in ("judge_a", "judge_b"):
            c = cfg("agents/assessor/agents/" + j)
            assert c["executor"]["model"] == "judge-m" and c["executor"]["config"] == {"harness": "codex"}, c
            assert c["executor"]["reasoning_effort"] == "medium" and c["executor"]["auth"]["name"] == "gw", c
            assert c["os_env"]["sandbox"] == {"type": "auto", "write_paths": ["."]}, c
        for rel in ("", "agents/resolver"):
            assert open(os.path.join(out, rel, "config.yaml")).read() == open(os.path.join(src, rel, "config.yaml")).read(), rel
        W = {"harness": "claude-sdk", "model": "worker-m", "provider": "gw", "reasoning_effort": "medium"}
        out = materialise_roles(src, {"roles": {"default": W, "judges": J}}, os.path.join(d, "o2"))
        for rel in ("", "agents/resolver"):
            c = cfg(rel); assert c["executor"]["model"] == "worker-m" and c["os_env"]["sandbox"] == {"type": "darwin_seatbelt"}, c
        assert cfg("agents/assessor/agents/judge_a")["executor"]["model"] == "judge-m"
        assert role_of(src, os.path.join(src, "config.yaml")) == "worker"
        assert role_of(src, os.path.join(src, "agents/assessor/agents/judge_a/config.yaml")) == "judges"
        out = materialise_roles(src, {"roles": {"judges": dict(J, sandbox_type="none")}}, os.path.join(d, "o4"))
        assert cfg("agents/assessor/agents/judge_a")["os_env"]["sandbox"] == {"type": "none"}, "sandbox_type overrides the harness default"
        assert validate(dict(J, sandbox_type="maybe")) and not validate(dict(J, sandbox_type="none"))
        try:
            materialise_roles(src, {"roles": {"nobody": J}}, os.path.join(d, "o3")); raise AssertionError("no role matched")
        except ValueError:
            pass
        s = os.path.join(d, "r.observe")
        assert prepare(s, src, M).endswith("/b") and json.load(open(os.path.join(s, "executor.json")))["source"] == "roles"
        assert json.load(open(os.path.join(s, "executor.json")))["executors"] == [{"harness": "codex", "model": "judge-m"}]
        try:
            prepare(s, src, {"roles": {"judges": dict(J, model="other")}}); raise AssertionError("changed map accepted")
        except ValueError as exc:
            assert "never changes model halfway" in str(exc), exc
    ok += 1
    print("executor_profile selfcheck %d/%d passed" % (ok, ok))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["schema"]:
        print(json.dumps(SCHEMA, indent=1))
    elif cmd == ["check"] and len(sys.argv) == 3:
        try:
            print(json.dumps(load(sys.argv[2]), indent=1))
        except ValueError as exc:
            print(exc, file=sys.stderr)
            raise SystemExit(2)
    elif cmd == ["selfcheck"]:
        raise SystemExit(selfcheck())
    else:
        print(__doc__)
        raise SystemExit(2)
