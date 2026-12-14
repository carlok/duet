"""Pairs, follow-up (PREREGISTRATION.md "Deep"): the 152 items the second prover check left open (R2b's sample S2',
notes/pairs_open_items.txt), again with long budgets. Each item (A, B, L) asks: do A and B imply L?

The run goes one stage at a time: a stage runs over every item still undecided before the next stage starts, and an
item drops out at its first decision. Stages, in order:

  linear      linear and affine models over finite rings (soup.linear.claim: q <= 64, affine q <= 16; 60 s) -> refuted
  e           E --auto 300 s (10^8 processed clauses)                                                     -> proved
              if E saturates: soup.confluence.check 300 s (a convergent system: an infinite model)        -> refuted
  twee        Twee 120 s                                                                                  -> proved
  vampire     Vampire --mode casc 300 s                                                                   -> proved
  fmb         Vampire's finite model builder from size 2, 300 s                                           -> refuted
  mace4       Mace4 on sizes 2-10, 300 s                                                                  -> refuted
An item no stage decides is open. Finite models are re-checked by check_finite (law_vector included) and stored in
PAIRS_STORE. Linear models are re-checked by soup.linear on their tables (exhaustively or sampled; recorded), and by
check_finite too when q <= 13.

Output is saved step by step: one JSON line per (item, stage) in <out>/steps.jsonl, written and flushed when the step
ends. Stopping the run at any time loses only the steps in flight; running the same command again resumes, skipping
every step already written. Within a stage, items run in the seeded order 4111, --jobs at a time (threads; every
prover is a memory-capped subprocess). No new step starts after --wall seconds (time.monotonic()). --scale multiplies
every budget (smoke tests only).

  python3 -m soup.pairs_gpu.deep run [--jobs 4] [--wall 43200] [--limit N] [--scale 1] [--out pairs/r2b/deep]
  python3 -m soup.pairs_gpu.deep summary [--out pairs/r2b/deep]
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

from ..paths import data
from .check import _store, _utc

SRC = 'pairs/r2b/check/check.jsonl'
SEED_ORDER = 4111
STAGES = ('linear', 'e', 'twee', 'vampire', 'fmb', 'mace4')
BUDGET = {'linear': 60, 'e': 300, 'confluence': 300, 'twee': 120, 'vampire': 300, 'fmb': 300, 'mace4': 300}
MACE_MAX, LINEAR_QMAX, LINEAR_AFFINE_QMAX, LINEAR_CHECK_FINITE_Q = 10, 64, 16, 13


def items():
    rows = [json.loads(l) for l in open(data(SRC)) if l.strip()]
    xs = sorted((r for r in rows if r['sample'] == 'S2' and r['outcome'] == 'open'), key=lambda r: (r['pidx'], r['L']))
    xs = [{k: r[k] for k in ('id', 'pidx', 'A', 'B', 'L')} for r in xs]
    order = np.random.default_rng(SEED_ORDER).permutation(len(xs))
    return [xs[i] for i in order]


def _finite(T, L, n, F, G, how, r):
    from ..check_offline import check_finite
    F = [[int(v) for v in row] for row in F]; G = [[int(v) for v in row] for row in G]
    chk = check_finite(T, [L], F, G)
    r['check'] = {'ok': chk['ok'], 'law_vector_agrees': chk.get('law_vector_agrees'), 'n': n, 'nondeg': chk.get('nondeg')}
    if chk['ok'] and chk['law_vector_agrees']:
        r['outcome'] = 'refuted'
        r['model'] = {'n': n, 'F': F, 'G': G, 'by': how, 'key': _store(n, F, G, f'deep-{how}-{n}')}
        return True
    r['note'] = f'{how} model rejected by check_finite'
    return False


def step(stage, it, scale=1.0):
    """One stage on one item. Returns the record to write: outcome proved, refuted or open (this stage only)."""
    from ..confluence import check as confluence
    from ..linear import claim as linear
    from ..provers import mace4, prove_e, prove_twee, prove_vampire
    from ..sweep_fmb import fmb
    b = {k: max(2, int(v * scale)) for k, v in BUDGET.items()}
    T, L = [it['A'], it['B']], it['L']
    r = {'id': it['id'], 'stage': stage, 'start': _utc(), 'outcome': 'open'}
    t0 = time.monotonic()
    if stage == 'linear':
        lin = linear(T, L, LINEAR_QMAX, LINEAR_AFFINE_QMAX, budget=b['linear'])
        r['linear'] = {k: lin.get(k) for k in ('status', 'ring', 'q', 'family', 'check', 'secs')}
        if lin['status'] == 'refuted':
            if lin['q'] <= LINEAR_CHECK_FINITE_Q:
                _finite(T, L, lin['q'], lin['F'], lin['G'], 'linear', r)
            else:
                r['outcome'] = 'refuted'
                r['model'] = {'n': lin['q'], 'ring': lin['ring'], 'family': lin['family'], 'params': lin['params'],
                              'by': 'linear', 'check': lin['check']}
    elif stage == 'e':
        e = prove_e(T, L, processed_limit=10 ** 8, cpu_limit=b['e'])
        r['e'] = {k: e.get(k) for k in ('status', 'szs', 'proof_steps', 'processed', 'secs', 'rc')}
        if e['status'] == 'proved':
            r['outcome'] = 'proved'
        elif e['status'] == 'countersatisfiable':
            c = confluence(T, L, cpu=b['confluence'])
            r['confluence'] = {k: c.get(k) for k in ('ok', 'why', 'rules')}
            if c.get('ok'):
                r['outcome'] = 'refuted'
    elif stage == 'twee':
        tw = prove_twee(T, L, seconds=b['twee'])
        r['twee'] = {k: tw.get(k) for k in ('status', 'szs', 'proof_steps', 'secs')}
        if tw['status'] == 'proved':
            r['outcome'] = 'proved'
    elif stage == 'vampire':
        v = prove_vampire(T, L, cpu_limit=b['vampire'], extra=('--mode', 'casc'))
        r['vampire'] = {k: v.get(k) for k in ('status', 'szs', 'secs')}
        if v['status'] == 'proved':
            r['outcome'] = 'proved'
        elif v.get('model') and v['model'].get('g') is not None:
            m = v['model']
            _finite(T, L, m['n'], m['f'], m['g'], 'vampire', r)
    elif stage == 'fmb':
        st, fm, _ = fmb(T, L, b['fmb'], 2)
        r['fmb'] = {'status': st, 'n': fm['n'] if fm else None}
        if st == 'proved':
            r['outcome'] = 'proved'
        elif fm and fm.get('g') is not None:
            _finite(T, L, fm['n'], fm['f'], fm['g'], 'fmb', r)
    elif stage == 'mace4':
        m = mace4(T, L, start=2, end=MACE_MAX, seconds=b['mace4'])
        r['mace4'] = {k: m.get(k) for k in ('size', 'searched_to', 'reason', 'secs')}
        if m['size']:
            _finite(T, L, m['size'], m['tables'][0], m['tables'][1], 'mace4', r)
    r['secs'] = round(time.monotonic() - t0, 1); r['end'] = _utc()
    return r


def _load(path):
    return [json.loads(l) for l in open(path) if l.strip()] if path.exists() else []


def run(jobs=4, wall=43200, limit=None, scale=1.0, out='pairs/r2b/deep'):
    d = data(out)
    d.mkdir(parents=True, exist_ok=True)
    path = d / 'steps.jsonl'
    its = items()[:limit] if limit else items()
    print(json.dumps({'start': _utc(), 'items': len(its), 'steps_done': len(_load(path)), 'jobs': jobs, 'wall': wall,
                      'scale': scale, 'budgets': BUDGET}), flush=True)
    t0 = time.monotonic()
    stopped = False
    with ThreadPoolExecutor(jobs) as ex, open(path, 'a') as fh:
        for stage in STAGES:
            rows = _load(path)
            decided = {r['id'] for r in rows if r['outcome'] in ('proved', 'refuted')}
            ran = {r['id'] for r in rows if r['stage'] == stage}
            todo = [it for it in its if it['id'] not in decided and it['id'] not in ran]
            print(json.dumps({'stage': stage, 'todo': len(todo), 'decided_so_far': len(decided), 'utc': _utc()}),
                  flush=True)
            nxt, fut, n = iter(todo), {}, 0

            def submit():
                nonlocal stopped
                if time.monotonic() - t0 > wall:
                    stopped = True
                    return
                it = next(nxt, None)
                if it is not None:
                    fut[ex.submit(step, stage, it, scale)] = it

            for _ in range(jobs):
                submit()
            while fut:
                f = next(as_completed(list(fut)))
                it = fut.pop(f)
                try:
                    r = f.result()
                except Exception as exc:                      # recorded, not retried
                    r = {'id': it['id'], 'stage': stage, 'outcome': 'error', 'error': repr(exc)[:500], 'end': _utc()}
                fh.write(json.dumps(r) + '\n'); fh.flush()
                n += 1
                print(json.dumps({'stage': stage, 'n': n, 'id': r['id'], 'outcome': r['outcome'], 'secs': r.get('secs'),
                                  'elapsed': round(time.monotonic() - t0), 'utc': _utc()}), flush=True)
                submit()
            if stopped:
                break
    print(json.dumps({'end': _utc(), 'stopped_by_wall': stopped, 'elapsed': round(time.monotonic() - t0)}), flush=True)


def outcomes(out='pairs/r2b/deep', its=None):
    """Per item: the first decision over the stages, else open (every stage ran) or incomplete."""
    rows = _load(data(out) / 'steps.jsonl')
    by = {}
    for r in rows:
        by.setdefault(r['id'], {})[r['stage']] = r
    res = {}
    for it in its or items():
        st = by.get(it['id'], {})
        dec = [st[s] for s in STAGES if s in st and st[s]['outcome'] in ('proved', 'refuted')]
        if dec:
            res[it['id']] = {**it, 'outcome': dec[0]['outcome'], 'stage': dec[0]['stage'], 'record': dec[0]}
        else:
            full = all(s in st and st[s]['outcome'] == 'open' for s in STAGES)
            res[it['id']] = {**it, 'outcome': 'open' if full else 'incomplete', 'stage': None, 'record': None}
    return res


def summary(out='pairs/r2b/deep'):
    from .check import clopper_pearson
    its = items()
    res = outcomes(out, its)
    rs = list(res.values())
    c = {k: sum(r['outcome'] == k for r in rs) for k in ('proved', 'refuted', 'open', 'incomplete')}
    dec = c['proved'] + c['refuted']
    ran = c['proved'] + c['refuted'] + c['open']
    by = {}
    for r in rs:
        if r['stage']:
            k = f"{r['outcome']}:{r['stage']}"
            by[k] = by.get(k, 0) + 1
    pairs = {}
    for r in rs:
        pairs.setdefault(r['pidx'], []).append(r['outcome'])
    lo, hi = clopper_pearson(dec, ran) if ran else (None, None)
    out_ = {'items': len(rs), **c, 'decided_share_of_finished': round(dec / max(1, ran), 4),
            'decided_ci': [round(lo, 4), round(hi, 4)] if ran else None, 'by_stage': dict(sorted(by.items())),
            'model_sizes': sorted(r['record']['model']['n'] for r in rs
                                  if r['outcome'] == 'refuted' and 'model' in r['record']),
            'e_proof_steps': sorted(r['record']['e']['proof_steps'] or 0 for r in rs if r['stage'] == 'e'
                                    and r['outcome'] == 'proved'),
            'pairs': {'with_open_items': len(pairs), 'with_a_proved_item': sum('proved' in o for o in pairs.values()),
                      'all_refuted': sum(all(x == 'refuted' for x in o) for o in pairs.values()),
                      'all_open': sum(all(x == 'open' for x in o) for o in pairs.values())}}
    json.dump(out_, open(data(out) / 'summary.json', 'w'), indent=1)
    print(json.dumps(out_, indent=1))


def _arg(argv, name, cast, default):
    return cast(argv[argv.index(name) + 1]) if name in argv else default


def main(argv):
    cmd = argv[0] if argv else ''
    out = _arg(argv, '--out', str, 'pairs/r2b/deep')
    if cmd == 'run':
        run(_arg(argv, '--jobs', int, 4), _arg(argv, '--wall', float, 43200), _arg(argv, '--limit', int, None),
            _arg(argv, '--scale', float, 1.0), out)
    elif cmd == 'summary':
        summary(out)
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
