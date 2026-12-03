"""Det (review of bd131ec; PREREGISTRATION.md, "Review of bd131ec"): B2's Padoa test on a fresh random sample.
Post hoc; nothing here enters the search.

    python -m soup.det run [--jobs 3]   -> check/det.json and the test, on stdout and in check/det_test.json

∘ is determined by · in T when T(·, ∘) ∪ T(·, ∘') proves x∘y = x∘'y (and likewise · by ∘). Per direction:
1. a finite certificate on the exhaustive Mace4 models with n <= 3: two models with the same · and different ∘
   (then: not determined);
2. otherwise E 120 s, then Vampire 120 s, on the doubled theory: a proof means determined, a saturation
   (CounterSatisfiable) means not determined;
3. otherwise unknown.
Samples: R1's 13 entries, 120 new random theories (soup.calib.jobs(30, 2911), random part; T3 used seed 11), and
N2's 77 level-7 theories (descriptive). Test: Fisher, two-sided, on "∘ or · determined", unknown counted as not
determined, p < 0.01; a sensitivity check without the unknowns beside it.

Det scan (3 Dec 2026, post-close; PREREGISTRATION.md "Det scan"): the same test on every structured theory of
check/families.json, one per theory_key.

    python -m soup.det scan --jobs 4 --secs S --wall W   -> check/det_scan.jsonl (one line per theory, resumable)
    python -m soup.det scan --limit 20 --from-end --timing-only   -> check/det_scan_dry.jsonl, times only on stdout
    python -m soup.det confirm [--jobs 2]   -> check/det_scan_hits.json: each determined theory again at 120 s, plus
                                               soup.hidden and soup.hidden_param, one child process per theory

Order: one seeded theory per family first (families in seeded order), then the rest in seeded order, so a partial
run still covers every family. The budget is VM running time (time.monotonic()): a clock step by chrony after a Mac
sleep does not cut it, and a pause does not count. No theory starts after it.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, as_completed, wait

import numpy as np


def doubled(T, op):
    """TPTP for T(f, g) ∪ T with op renamed to h, and the conjecture op = h."""
    from .data import TREES, tptp
    lines = []
    for k, t in enumerate(sorted(T)):
        L, R = TREES[t]
        vs = sorted({c for c in tptp(L) + tptp(R) if c in 'XYZWUV'})
        q = ('! [' + ','.join(vs) + '] : ') if vs else ''
        body = tptp(L) + ' = ' + tptp(R)
        lines.append(f'fof(a{k},axiom,{q}({body})).')
        lines.append(f'fof(b{k},axiom,{q}({body.replace(op + "(", "h(")})).')
    lines.append(f'fof(g,conjecture,! [X,Y] : ({op}(X,Y) = h(X,Y))).')
    return '\n'.join(lines) + '\n'


def raw_models(T, n, cap=5000, secs=60):
    from .profile import _parse_models
    from .provers import PROVER_MB, ladr_input
    try:
        r = subprocess.run(['mace4', '-n', str(n), '-N', str(n), '-m', str(cap), '-t', str(secs), '-b', str(PROVER_MB)],
                           input=ladr_input(sorted(T), None), capture_output=True, text=True, timeout=secs + 60)
    except subprocess.TimeoutExpired:
        return []
    return _parse_models(r.stdout)


def certificate(T, op, sizes=(2, 3)):
    """Two models with the same other operation and different `op` (op 'g': ∘; op 'f': ·), or None."""
    for n in sizes:
        seen = {}
        for _, F, G in raw_models(T, n):
            fixed, var = (F, G) if op == 'g' else (G, F)
            k = fixed.tobytes()
            if k in seen and not np.array_equal(seen[k], var):
                return {'n': n, 'fixed': fixed.tolist(), 'a': seen[k].tolist(), 'b': var.tolist()}
            seen.setdefault(k, var)
    return None


def direction(T, op, secs=120):
    from .provers import prove_e, prove_vampire
    c = certificate(T, op)
    if c: return {'status': 'not determined', 'by': 'finite certificate', 'cert': c}
    src = doubled(T, op)
    e = prove_e([], src, processed_limit=1_000_000, cpu_limit=secs)
    if e['status'] == 'proved': return {'status': 'determined', 'by': 'E'}
    if e['status'] == 'countersatisfiable': return {'status': 'not determined', 'by': 'E saturation'}
    v = prove_vampire([], src, cpu_limit=secs)
    if v['status'] == 'proved': return {'status': 'determined', 'by': 'Vampire'}
    if v['status'] == 'countersatisfiable': return {'status': 'not determined', 'by': 'Vampire saturation'}
    return {'status': 'unknown', 'by': None}


def theory(T, secs=120):
    g, f = direction(T, 'g', secs), direction(T, 'f', secs)
    st = [g['status'], f['status']]
    overall = 'determined' if 'determined' in st else 'unknown' if 'unknown' in st else 'not determined'
    return {'circ_by_dot': g, 'dot_by_circ': f, 'overall': overall}


def samples():
    from .calib import jobs
    from .gap import r1_entries
    from .paths import data
    rnd = [(f'{name}#{i}', T) for i, (name, kind, T) in enumerate(jobs(30, 2911)) if kind == 'null']
    n2 = json.load(open(data('check', 'novelty2_ranking.json')))
    l7 = [(r['key'], r['T']) for r in n2['ranked'] if r['offdiag_laws'] and not r['classical_models']
          and r['related'] is None]
    return ([(n, T, 'catalogue') for n, T in r1_entries().items()] + [(n, T, 'random') for n, T in rnd]
            + [(k, T, 'n2_level7') for k, T in l7])


def test(rows):
    from .stats import fisher_two_sided
    cat = [r for r in rows if r['group'] == 'catalogue']; rnd = [r for r in rows if r['group'] == 'random']
    d = lambda rs: sum(r['overall'] == 'determined' for r in rs)
    u = lambda rs: sum(r['overall'] == 'unknown' for r in rs)
    p = fisher_two_sided(d(cat), len(cat) - d(cat), d(rnd), len(rnd) - d(rnd))
    ps = fisher_two_sided(d(cat), len(cat) - d(cat) - u(cat), d(rnd), len(rnd) - d(rnd) - u(rnd))
    l7 = [r for r in rows if r['group'] == 'n2_level7']
    return {'catalogue': f'{d(cat)}/{len(cat)} determined ({u(cat)} unknown)',
            'random': f'{d(rnd)}/{len(rnd)} determined ({u(rnd)} unknown)',
            'fisher_p': p, 'fisher_p_without_unknown': ps, 'replicated': p < 0.01,
            'n2_level7': f'{d(l7)}/{len(l7)} determined ({u(l7)} unknown)'}


def run(jobs=3, secs=120):
    from .paths import data
    items = samples()
    print(f"{len(items)} theories: {sum(g == 'catalogue' for *_, g in items)} catalogue, "
          f"{sum(g == 'random' for *_, g in items)} random, {sum(g == 'n2_level7' for *_, g in items)} N2 level 7", flush=True)
    rows = []
    with ThreadPoolExecutor(jobs) as ex:
        futs = {ex.submit(theory, T, secs): (name, T, group) for name, T, group in items}
        for k, f in enumerate(as_completed(futs), 1):
            name, T, group = futs[f]
            r = dict(f.result(), name=name, T=sorted(T), group=group)
            rows.append(r)
            print(f"  {k:3d} {group:9s} {name[:24]:24s} {r['overall']:14s} ∘|·: {r['circ_by_dot']['status']} "
                  f"({r['circ_by_dot']['by']}); ·|∘: {r['dot_by_circ']['status']} ({r['dot_by_circ']['by']})", flush=True)
            json.dump(rows, open(data('check', 'det.json'), 'w'), indent=1)
    res = test(rows)
    json.dump(res, open(data('check', 'det_test.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
    return rows


SEED = 3201


def order(items, seed=SEED):
    """items: dicts with 'key' and 'family'. One seeded item per family first (families in seeded order), then the
    rest in seeded order. The input order does not matter: items are sorted by key first."""
    rng = random.Random(seed)
    items = sorted(items, key=lambda t: t['key'])
    by_fam = {}
    for t in items: by_fam.setdefault(t['family'], []).append(t)
    fams = sorted(by_fam)
    rng.shuffle(fams)
    head = [rng.choice(by_fam[f]) for f in fams]
    hk = {t['key'] for t in head}
    rest = [t for t in items if t['key'] not in hk]
    rng.shuffle(rest)
    return head + rest


def scan_items(seed=SEED):
    """The structured theories of check/families.json, one per theory_key (the first in file order), in scan order."""
    from .duality import theory_key
    from .paths import data
    F = json.load(open(data('check', 'families.json')))['theories']
    first = {}
    for t in F:
        if t['primary'] != 'structured': continue
        k = theory_key(t['T'])
        if k not in first:
            first[k] = {'key': k, 'result_key': t['key'], 'run': t['run'], 'family': t['family'], 'T': sorted(t['T'])}
    return order(list(first.values()), seed)


def done_keys(path):
    """Keys already in a scan file (JSON lines); unreadable lines are skipped."""
    if not os.path.exists(path): return set()
    out = set()
    for line in open(path):
        try: out.add(json.loads(line)['key'])
        except (ValueError, KeyError, TypeError): pass
    return out


def _utc():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def _one(item, secs):
    t0, start = time.monotonic(), _utc()
    try:
        r = theory(item['T'], secs)
    except Exception as e:                                   # one failed theory must not stop the scan
        r = {'circ_by_dot': None, 'dot_by_circ': None, 'overall': 'error', 'error': repr(e)[:300]}
    return dict(item, **r, secs=round(time.monotonic() - t0, 1), start=start, end=_utc())


def scan(jobs=4, secs=30, wall=28800, limit=None, from_end=False, timing_only=False, path=None):
    from .paths import data, ensure
    ensure('check')
    items = scan_items()
    if from_end: items = items[::-1]
    path = path or str(data('check', 'det_scan_dry.jsonl' if timing_only else 'det_scan.jsonl'))
    done = done_keys(path)
    todo = [t for t in items if t['key'] not in done]
    if limit: todo = todo[:limit]
    t0 = time.monotonic()
    print(f"{_utc()} scan: {len(items)} theories, {len(done)} done, {len(todo)} to do; jobs {jobs}, secs {secs}, "
          f"wall {wall} s -> {path}", flush=True)
    it, live, n = iter(todo), set(), 0
    with ThreadPoolExecutor(jobs) as ex, open(path, 'a') as fh:
        def fill():
            while len(live) < jobs and time.monotonic() < t0 + wall:
                t = next(it, None)
                if t is None: return
                live.add(ex.submit(_one, t, secs))
        fill()
        while live:
            fin, _ = wait(live, return_when=FIRST_COMPLETED)
            for f in fin:
                live.discard(f)
                r = f.result()
                n += 1
                fh.write(json.dumps(r) + '\n')
                fh.flush()
                if timing_only:
                    print(f"  {n:4d} {r['secs']:7.1f} s", flush=True)
                else:
                    g, h = r['circ_by_dot'] or {}, r['dot_by_circ'] or {}
                    print(f"  {n:4d} {r['key']} {r['overall']:14s} ∘|·: {g.get('status')} ({g.get('by')}); "
                          f"·|∘: {h.get('status')} ({h.get('by')}) {r['secs']:.0f} s", flush=True)
            fill()
    left = len(todo) - n
    print(f"{_utc()} scan ended: {n} done this call, {left} not started (wall budget), "
          f"{time.monotonic() - t0:.0f} s", flush=True)
    return n, left


def confirm_one(T):
    from .hidden import hidden, hidden_param
    return {'det120': theory(T, secs=120), 'hidden': hidden(T), 'hidden_param': hidden_param(T)}


def confirm(jobs=2, timeout=5400):
    """Each determined scan theory in its own child process (python -m soup.det confirm-one), resumable."""
    from .paths import data
    rows = [json.loads(line) for line in open(data('check', 'det_scan.jsonl'))]
    hits = [r for r in rows if r['overall'] == 'determined']
    out = data('check', 'det_scan_hits.json')
    res = json.load(open(out)) if os.path.exists(out) else []
    done = {r['key'] for r in res}
    todo = [r for r in hits if r['key'] not in done]
    print(f"{_utc()} confirm: {len(hits)} determined, {len(done)} done, {len(todo)} to do", flush=True)

    def child(r):
        try:
            p = subprocess.run([sys.executable, '-m', 'soup.det', 'confirm-one', '--laws', json.dumps(r['T'])],
                               capture_output=True, text=True, timeout=timeout)
            c = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else \
                {'error': f'exit {p.returncode}: {p.stderr[-300:]}'}
        except subprocess.TimeoutExpired:
            c = {'error': f'timeout {timeout} s'}
        except (ValueError, IndexError) as e:
            c = {'error': repr(e)[:300]}
        return {k: r[k] for k in ('key', 'result_key', 'run', 'family', 'T')} | c

    with ThreadPoolExecutor(jobs) as ex:
        for k, f in enumerate(as_completed([ex.submit(child, r) for r in todo]), 1):
            c = f.result()
            res.append(c)
            json.dump(res, open(out, 'w'), indent=1)
            d = c.get('det120', {}).get('overall')
            print(f"  {k:3d} {c['key']} det120 {d}; hidden {c.get('hidden', {}).get('definitional')}; "
                  f"param {c.get('hidden_param', {}).get('definitional')} {c.get('error', '')}", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'scan', 'confirm', 'confirm-one'])
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--secs', type=int, default=120)
    ap.add_argument('--wall', type=int, default=28800)
    ap.add_argument('--limit', type=int)
    ap.add_argument('--from-end', action='store_true')
    ap.add_argument('--timing-only', action='store_true')
    ap.add_argument('--laws', help='confirm-one: the theory as a JSON list of law indices')
    a = ap.parse_args()
    if a.cmd == 'run': run(a.jobs, a.secs)
    elif a.cmd == 'scan': scan(a.jobs, a.secs, a.wall, a.limit, a.from_end, a.timing_only)
    elif a.cmd == 'confirm': confirm(a.jobs)
    else: print(json.dumps(confirm_one(json.loads(a.laws))))


if __name__ == '__main__':
    main()
