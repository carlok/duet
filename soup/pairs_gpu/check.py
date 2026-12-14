"""Pairs: the prover check of a sample of guessed-synergy pairs (PREREGISTRATION.md "Pairs").

S1 = the top 200 class-3 pairs by |E| (ties by pair index); S2 = the first 500 of the reservoir by key. Per pair, up to
3 emergent laws drawn without replacement (default_rng([4103, pidx]) on sorted E). Per law, in order:
  E 20 s (proved) -> Mace4 2-8 elements, 30 s -> Vampire FMB 30 s (refuted; every model is re-checked by check_finite,
  law_vector included, and stored in pairs/corpus/) -> open.
Items run in a seeded random order (4107) over the union of S1 and S2, 4 jobs (threads; the provers are memory-capped
subprocesses), a budget on time.monotonic(). Resumable: one JSON line per item in pairs/check/check.jsonl.

  python3 -m soup.pairs_gpu.check items [--src pairs/gpu]
  python3 -m soup.pairs_gpu.check run [--jobs 4] [--wall 21600]
  python3 -m soup.pairs_gpu.check summary
"""
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import numpy as np

from ..paths import data
from .root import P

# round 2 (PREREGISTRATION.md "Pairs, round 2"): PAIRS_ROOT picks the bundle, PAIRS_CHECK and PAIRS_STORE the outputs
CHECK = os.environ.get('PAIRS_CHECK', 'pairs/check')
STORE = os.environ.get('PAIRS_STORE', 'pairs/corpus')

N_S1, N_S2, K_LAWS = 200, 500, 3
SEED_LAWS, SEED_ORDER = 4103, 4107
E_SECS, MACE_SECS, MACE_MAX, FMB_SECS = 20, 30, 8, 30


def _utc():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def unpair(pidx, NL):
    from .agg import offsets
    off = offsets(NL)
    pidx = np.asarray(pidx, np.int64)
    A = np.searchsorted(off, pidx, 'right') - 1
    return A, pidx - off[A] + A + 1


def samples(src):
    z = np.load(data(src) / 'lists.npz')
    o = np.lexsort((z['top_E'], -z['top_E_n']))
    s1 = z['top_E'][o][:N_S1]
    o = np.lexsort((z['res_pidx'], z['res_key']))
    s2 = z['res_pidx'][o][:N_S2]
    return s1, s2


def items(src='pairs/gpu'):
    from .ref import Ref, load
    b = load(P('bundle.npz'))
    R = Ref(b, np.load(P('I.npy')))
    s1, s2 = samples(src)
    out, pairs = [], {}
    for name, S in (('S1', s1), ('S2', s2)):
        A, B = unpair(S, R.NL)
        for p, a, bb in zip(S.tolist(), A.tolist(), B.tolist()):
            rec, E = R.E(a, bb)
            assert rec[2] == 3 and len(E) > 0, (p, a, bb)
            E = np.sort(E)
            pairs.setdefault(p, {'pidx': p, 'A': a, 'B': bb, 'nE': int(len(E)), 'nm': int(rec[0]), 'E': E.tolist(),
                                 'samples': []})['samples'].append(name)
            rng = np.random.default_rng([SEED_LAWS, p])
            for L in rng.choice(E, min(K_LAWS, len(E)), replace=False).tolist():
                out.append({'id': f'{p}:{L}', 'sample': name, 'pidx': p, 'A': a, 'B': bb, 'L': int(L)})
    seen, uniq = set(), []
    for it in out:                                # a pair in both samples is checked once per law
        if it['id'] in seen:
            continue
        seen.add(it['id'])
        uniq.append(it)
    order = np.random.default_rng(SEED_ORDER).permutation(len(uniq))
    uniq = [uniq[i] for i in order]
    d = data(CHECK)
    d.mkdir(parents=True, exist_ok=True)
    json.dump({'items': uniq, 'pairs': list(pairs.values()), 'src': src,
               'params': {'N_S1': N_S1, 'N_S2': N_S2, 'K_LAWS': K_LAWS, 'SEED_LAWS': SEED_LAWS,
                          'SEED_ORDER': SEED_ORDER, 'E_SECS': E_SECS, 'MACE_SECS': MACE_SECS, 'MACE_MAX': MACE_MAX,
                          'FMB_SECS': FMB_SECS}},
              open(d / 'items.json', 'w'))
    both = sum(1 for p in pairs.values() if len(p['samples']) > 1)
    print(json.dumps({'items': len(uniq), 'pairs': len(pairs), 'in_both': both,
                      'S1_items': sum(it['sample'] == 'S1' for it in uniq),
                      'S2_items': sum(it['sample'] == 'S2' for it in uniq)}))


def _store(n, F, G, name):
    from ..core import law_vector, is_nondeg, structure_key
    F = np.asarray(F, np.int64); G = np.asarray(G, np.int64)
    k = structure_key(n, F, G)
    d = data(STORE)
    d.mkdir(parents=True, exist_ok=True)
    path = d / f'{k}.npz'
    if not path.exists():
        tmp = d / f'.tmp-{k}-{threading.get_ident()}.npz'
        with open(tmp, 'wb') as fh:
            np.savez(fh, n=np.int64(n), F=F.astype(np.int8), G=G.astype(np.int8),
                     lawvec=np.packbits(law_vector(F, G, n)), nondeg=np.bool_(is_nondeg(F, G, n)), name=np.str_(name))
        os.replace(tmp, path)
    return k


def one(it):
    from ..check_offline import check_finite
    from ..provers import prove_e, mace4
    from ..sweep_fmb import fmb
    T, L = [it['A'], it['B']], it['L']
    r = dict(it, start=_utc())
    t0 = time.monotonic()
    e = prove_e(T, L, processed_limit=10 ** 8, cpu_limit=E_SECS)
    r['e'] = {k: e.get(k) for k in ('status', 'szs', 'proof_steps', 'processed', 'secs', 'rc')}
    if e['status'] == 'proved':
        r['outcome'] = 'proved'
    else:
        m = mace4(T, L, start=2, end=MACE_MAX, seconds=MACE_SECS)
        r['mace4'] = {k: m.get(k) for k in ('size', 'searched_to', 'reason', 'secs')}
        model, how = None, None
        if m['size']:
            model, how = (m['size'], m['tables'][0], m['tables'][1]), 'mace4'
        else:
            st, fm, _ = fmb(T, L, FMB_SECS, 2)
            r['fmb'] = {'status': st, 'n': fm['n'] if fm else None}
            if fm and fm.get('g') is not None:
                model, how = (fm['n'], fm['f'], fm['g']), 'fmb'
        if model:
            n, F, G = model
            F = [[int(v) for v in row] for row in F]; G = [[int(v) for v in row] for row in G]
            chk = check_finite(T, [L], F, G)
            r['check'] = {'ok': chk['ok'], 'law_vector_agrees': chk.get('law_vector_agrees'), 'n': n,
                          'nondeg': chk.get('nondeg')}
            if chk['ok'] and chk['law_vector_agrees']:
                r['outcome'] = 'refuted'
                r['model'] = {'n': n, 'F': F, 'G': G, 'by': how, 'key': _store(n, F, G, f'pairs-{how}-{n}')}
            else:
                r['outcome'] = 'open'
                r['note'] = 'model rejected by check_finite'
        else:
            r['outcome'] = 'open'
            if e['status'] == 'countersatisfiable':
                r['note'] = 'E saturated (uncertified)'
    r['secs'] = round(time.monotonic() - t0, 1)
    r['end'] = _utc()
    return r


def run(jobs=4, wall=21600):
    d = data(CHECK)
    z = json.load(open(d / 'items.json'))
    path = d / 'check.jsonl'
    done = set()
    if path.exists():
        done = {json.loads(l)['id'] for l in open(path) if l.strip()}
    todo = [it for it in z['items'] if it['id'] not in done]
    print(json.dumps({'start': _utc(), 'todo': len(todo), 'done': len(done), 'jobs': jobs, 'wall': wall}), flush=True)
    t0 = time.monotonic()
    lock = threading.Lock()
    nxt = iter(todo)
    with ThreadPoolExecutor(jobs) as ex, open(path, 'a') as fh:
        fut = {}
        def submit():
            if time.monotonic() - t0 > wall:
                return False
            it = next(nxt, None)
            if it is None:
                return False
            fut[ex.submit(one, it)] = it
            return True
        for _ in range(jobs):
            submit()
        n = 0
        while fut:
            f = next(as_completed(list(fut)))
            it = fut.pop(f)
            try:
                r = f.result()
            except Exception as exc:                          # recorded, not retried
                r = dict(it, outcome='error', error=repr(exc)[:500], end=_utc())
            with lock:
                fh.write(json.dumps(r) + '\n'); fh.flush()
            n += 1
            if n % 50 == 0:
                print(json.dumps({'n': n, 'elapsed': round(time.monotonic() - t0), 'utc': _utc()}), flush=True)
            submit()
    left = sum(1 for _ in nxt)
    print(json.dumps({'end': _utc(), 'ran': n, 'not_reached': left, 'elapsed': round(time.monotonic() - t0)}), flush=True)


def clopper_pearson(k, n, alpha=0.05):
    """soup.fn.clopper_pearson with the binomial terms in log space: the same bisection, but no float overflow for
    n in the thousands (fn's comb(n, i) * p ** i overflows near n = 1,500)."""
    from math import exp, lgamma, log
    lc = [lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) for i in range(n + 1)]

    def cdf(p, j):
        if p <= 0.0: return 1.0
        if p >= 1.0: return 1.0 if j >= n else 0.0
        lp, lq = log(p), log(1 - p)
        return min(1.0, sum(exp(lc[i] + i * lp + (n - i) * lq) for i in range(j + 1)))

    def root(f):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) < alpha / 2 else (lo, mid)
        return (lo + hi) / 2
    lower = 0.0 if k == 0 else root(lambda p: 1 - cdf(p, k - 1))
    upper = 1.0 if k == n else root(lambda p: 1 - cdf(p, k) - (1 - alpha))
    return lower, upper


def _cp(k, n):
    return tuple(round(float(v), 4) for v in clopper_pearson(k, n))


def summary():
    from ..core import law_vector
    d = data(CHECK)
    z = json.load(open(d / 'items.json'))
    rows = [json.loads(l) for l in open(d / 'check.jsonl') if l.strip()]
    by_id = {r['id']: r for r in rows}
    out = {'items_planned': len(z['items']), 'items_run': len(rows)}
    pairs = {p['pidx']: p for p in z['pairs']}
    for S in ('S1', 'S2'):
        its = [it for it in z['items'] if it['sample'] == S or S in pairs[it['pidx']]['samples']]
        rs = [by_id[it['id']] for it in its if it['id'] in by_id]
        c = {k: sum(r['outcome'] == k for r in rs) for k in ('proved', 'refuted', 'open', 'error')}
        dec = c['proved'] + c['refuted']
        ps = {}
        for r in rs:
            ps.setdefault(r['pidx'], []).append(r['outcome'])
        planned_pairs = {it['pidx'] for it in its}
        full = {p: o for p, o in ps.items() if len(o) == sum(it['pidx'] == p for it in its)}
        conf = sum('proved' in o for o in full.values())
        false = sum(all(x == 'refuted' for x in o) for o in full.values())
        out[S] = {'laws': {'planned': len(its), 'checked': len(rs), **c,
                           'refuted_over_checked': round(c['refuted'] / max(1, len(rs)), 4),
                           'ci_checked': _cp(c['refuted'], len(rs)) if rs else None,
                           'refuted_over_decided': round(c['refuted'] / max(1, dec), 4),
                           'ci_decided': _cp(c['refuted'], dec) if dec else None,
                           'saturated_open': sum(r.get('note', '').startswith('E saturated') for r in rs),
                           'model_sizes': np.bincount([r['model']['n'] for r in rs if r['outcome'] == 'refuted'],
                                                      minlength=9).tolist(),
                           'by': {k: sum(r.get('model', {}).get('by') == k for r in rs) for k in ('mace4', 'fmb')}},
                  'pairs': {'planned': len(planned_pairs), 'fully_checked': len(full), 'confirmed': conf,
                            'false': false, 'false_ci': _cp(false, len(full)) if full else None}}
    # descriptive: every stored model re-scores the whole E of every sampled pair whose two laws it satisfies
    models = {}
    for r in rows:
        if r.get('outcome') == 'refuted':
            m = r['model']
            models[m['key']] = law_vector(np.array(m['F']), np.array(m['G']), m['n'])
    if models:
        V = np.array(list(models.values()))
        left = {}
        for p in z['pairs']:
            ok = V[:, p['A']] & V[:, p['B']]
            fails = (~V[ok]).any(axis=0) if ok.any() else np.zeros(V.shape[1], bool)
            left[p['pidx']] = int(len(p['E']) - fails[p['E']].sum())
        for S in ('S1', 'S2'):
            ps = [p for p in z['pairs'] if S in p['samples']]
            before = np.array([p['nE'] for p in ps]); after = np.array([left[p['pidx']] for p in ps])
            out[S]['rescore'] = {'models': len(models), 'median_nE_before': float(np.median(before)),
                                 'median_nE_after': float(np.median(after)), 'pairs_E_emptied': int((after == 0).sum()),
                                 'laws_removed_share': round(1 - after.sum() / before.sum(), 4)}
    json.dump(out, open(d / 'summary.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))


def main(argv):
    cmd = argv[0]
    if cmd == 'items':
        items(argv[argv.index('--src') + 1] if '--src' in argv else 'pairs/gpu')
    elif cmd == 'run':
        run(int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 4,
            float(argv[argv.index('--wall') + 1]) if '--wall' in argv else 21600)
    elif cmd == 'summary':
        summary()
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
