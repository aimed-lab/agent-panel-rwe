# Read-only check of one finished pair, run on the cluster: python3 - <runA> <jobA> <runB> <jobB>
# Prints COST/INFO lines and FLAG lines (a FLAG pauses the driver). Never prints deliverable rows.
import json, os, re, sys, glob
T = '[run root]'
EXP = '4237e2f4a30041bc2738150636c7e730eaf66ddea464c27dc1509fd123148314'   # EXPECTED_SENT_PROMPT.txt
PAT = re.compile(r'rate.?limit|overloaded|\b529\b|\b429\b|billing|credit balance|authenticat|unauthori|api.?key|not logged in|quota|SERVER DID NOT START|HOST NOT ONLINE', re.I)
WORKER = 'panel'
def read(p):
    try: return open(p, errors='replace').read()
    except OSError: return None
a = sys.argv[1:]
for r, job in zip(a[0::2], a[1::2]):
    d = f'{T}/runs/{r}'; grp = 'B' if '-mwb' in r else 'A'; flags = []
    out = read(d + '.out'); elog = read(d + '/work/engine.log'); jlog = read(f'{T}/logs/run-{job}.log')
    if out is None: flags.append('no run output file')
    if jlog is None or 'JOB-DONE' not in jlog: flags.append('job log has no JOB-DONE')
    for name, txt in (('out', out), ('joblog', jlog)):
        for l in (txt or '').splitlines():
            if PAT.search(l): flags.append(f'error words in {name}: {l.strip()[:150]}')
    n = len(PAT.findall(elog or ''))
    if n: print(f'INFO {r} engine.log lines with error-like words: {n}')
    cost = None
    try:
        c = json.load(open(d + '/work.observe/cost.json')); cost = c.get('total_cost_usd')
        if not c.get('measured'): flags.append('cost not measured')
        if cost is not None and cost > 10: flags.append(f'cost {cost} over $10')
        agents = sorted(c.get('by_agent', {}))
        if grp == 'B' and agents != [WORKER]: flags.append(f'group B cost lists other agents: {agents}')
        print(f'COST {r} {cost} agents={",".join(agents)}')
    except (OSError, ValueError) as e:
        flags.append(f'cost.json unreadable: {e}')
    sealed = sorted(os.path.basename(p)[:-5] for p in glob.glob(d + '/work.observe/sealed/v*.json'))
    last = (out or '').strip().splitlines()[-1][:160] if out and out.strip() else ''
    print(f'INFO {r} sealed={",".join(sealed) or "none"} last="{last}"')
    if grp == 'A':
        if not os.path.exists(d + '/work/selection.json'): flags.append('no selection.json')
    else:
        sent = re.findall(r'group B prompt sent \(sha256 ([0-9a-f]{64})', out or '')
        res = re.findall(r'\(resume ([0-9a-f]+)\)', out or '')
        ses = [json.loads(l)['session'] for l in (read(d + '/work.observe/sessions.jsonl') or '').splitlines() if l.strip()]
        print(f'INFO {r} prompts_sent={len(sent)} expected_cycle2_prompt={sent.count(EXP)} resumes={len(res)} sessions={len(set(ses))}')
        if EXP not in sent: flags.append('cycle 2 prompt with the expected sha256 was not sent')
        if not res or not ses or not ses[0].startswith(res[0]): flags.append('cycle 2 did not resume the cycle 1 worker session')
        if len(set(ses)) > 1: flags.append('more than one worker session')
        if 'v2' not in sealed: flags.append('v2 not sealed (read why)')
    for f in flags: print(f'FLAG {r} {f}')
tot = 0.0
for p in glob.glob(f'{T}/runs/TY-hab1-mw*/work.observe/cost.json') + [f'{T}/runs/TY-rwe1-mwbtest/work.observe/cost.json']:
    try: tot += json.load(open(p)).get('total_cost_usd') or 0
    except (OSError, ValueError): pass
print(f'TOTAL {tot:.3f}')
if tot > 75: print('FLAG ALL total spend over $75')
