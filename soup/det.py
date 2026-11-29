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
"""
import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run'])
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--secs', type=int, default=120)
    a = ap.parse_args()
    run(a.jobs, a.secs)


if __name__ == '__main__':
    main()
