"""Held (review of bd131ec; PREREGISTRATION.md, "Held" and "Held's list", and Held's details): the corrected gate on
structures it was not tuned on. Post hoc; nothing here enters the search.

    python -m soup.held generate --jobs 3     -> check/held/<structure>.json, then check/held_fragments.json
    python -m soup.held setup --dir held      -> the fragments pushed to <dir>/queue (then a verifier run, then the
                                                 post-run pipeline with <dir> as the data root: notes/held_run.sh)
    SOUP_DATA=/data/held python -m soup.held gate     -> check/held_gate.json: levels, rates, bootstrap, Mark's models

The structures are fixed in the preregistration (Held's list, written before Mark added any probe), each a term pair:
Jordan rings (x + y, x∘y), left-symmetric (pre-Lie) rings (x + y, x∘y), Novikov rings, alternative rings (x + y, xy),
MV-algebras (x ⊕ y, x ⊙ y) with ¬ and 0 in the axioms only, groups with conjugation (xy, x⁻¹yx). A reserve (Leibniz
rings, then assosymmetric rings) replaces a structure with no true bridge of order ≤ 4.

Per structure:
- 10 fragments of 2-4 laws, exactly as C3 (soup.fn.generate), with 2 h per structure as C3;
- 5 dense fragments: a seeded random true bridge, then 5 more true laws chosen greedily, each the one (among a seeded
  sample of the laws true on the structure's models) whose addition makes the union corpus imply the most laws true on
  those models. Every law is proved from the structure's axioms (E 60 s, then Vampire 60 s, as C3). Relabelled at random
  (one of the 8), duplicates dropped, and, as C3's fragments, kept only if they pass the search's cheap test,
  with 45 min per structure and a sample of 20 laws per step.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time

import numpy as np

from . import fn
from .paths import data, ensure

_RING = ['a(a(x,y),z) = a(x,a(y,z))', 'a(x,y) = a(y,x)', 'a(k,x) = x', 'a(n(x),x) = k']     # abelian group (a, n, k)
_BIL = lambda p: [f'{p}(a(x,y),z) = a({p}(x,z),{p}(y,z))', f'{p}(x,a(y,z)) = a({p}(x,y),{p}(x,z))']
_GROUP = ['m(m(x,y),z) = m(x,m(y,z))', 'm(e,x) = x', 'm(x,e) = x', 'm(i(x),x) = e', 'm(x,i(x)) = e']
_RSIG = {'a': 2, 'n': 1, 'k': 0, 'b': 2}
_PRELIE = 'a(b(b(x,y),z),n(b(x,b(y,z)))) = a(b(b(y,x),z),n(b(y,b(x,z))))'      # (x,y,z) = (y,x,z), associator in b

HELD = {
    'jordan': {'sig': _RSIG, 'terms': (('a', 'x', 'y'), ('b', 'x', 'y')),
               'source': 'Jordan rings (Jacobson 1968; McCrimmon 2004): commutative, bilinear, Jordan identity',
               'ax': _RING + _BIL('b') + ['b(x,y) = b(y,x)', 'b(b(x,y),b(x,x)) = b(x,b(y,b(x,x)))']},
    'prelie': {'sig': _RSIG, 'terms': (('a', 'x', 'y'), ('b', 'x', 'y')),
               'source': 'left-symmetric (pre-Lie) rings (Vinberg 1963; Gerstenhaber 1963; Burde 2006)',
               'ax': _RING + _BIL('b') + [_PRELIE]},
    'novikov': {'sig': _RSIG, 'terms': (('a', 'x', 'y'), ('b', 'x', 'y')),
                'source': 'Novikov rings: left-symmetric with (xy)z = (xz)y (Gelfand and Dorfman 1979; Osborn 1992)',
                'ax': _RING + _BIL('b') + [_PRELIE, 'b(b(x,y),z) = b(b(x,z),y)']},
    'alternative': {'sig': _RSIG, 'terms': (('a', 'x', 'y'), ('b', 'x', 'y')),
                    'source': 'alternative rings (Zhevlakov, Slinko, Shestakov and Shirshov 1982)',
                    'ax': _RING + _BIL('b') + ['b(b(x,x),y) = b(x,b(x,y))', 'b(b(y,x),x) = b(y,b(x,x))']},
    'mv': {'sig': {'o': 2, 'n': 1, 'k': 0}, 'terms': (('o', 'x', 'y'), ('n', ('o', ('n', 'x'), ('n', 'y')))),
           'source': 'MV-algebras (Chang 1958; Cignoli, D\'Ottaviano and Mundici 2000), x ⊙ y = ¬(¬x ⊕ ¬y)',
           'ax': ['o(o(x,y),z) = o(x,o(y,z))', 'o(x,y) = o(y,x)', 'o(x,k) = x', 'n(n(x)) = x', 'o(x,n(k)) = n(k)',
                  'o(n(o(n(x),y)),y) = o(n(o(n(y),x)),x)']},
    'conjugation': {'sig': {'m': 2, 'i': 1, 'e': 0}, 'terms': (('m', 'x', 'y'), ('m', ('m', ('i', 'x'), 'y'), 'x')),
                    'source': 'groups (TPTP GRP004-0) with conjugation x⁻¹yx', 'ax': _GROUP},
}
RESERVES = {
    'leibniz': {'sig': _RSIG, 'terms': (('a', 'x', 'y'), ('b', 'x', 'y')),
                'source': 'right Leibniz rings (Loday 1993): [x,[y,z]] = [[x,y],z] - [[x,z],y]',
                'ax': _RING + _BIL('b') + ['b(x,b(y,z)) = a(b(b(x,y),z),n(b(b(x,z),y)))']},
    'assosymmetric': {'sig': _RSIG, 'terms': (('a', 'x', 'y'), ('b', 'x', 'y')),
                      'source': 'assosymmetric rings (Kleinfeld 1957): the associator is symmetric',
                      'ax': _RING + _BIL('b') + [_PRELIE,
                                                  'a(b(b(x,y),z),n(b(x,b(y,z)))) = a(b(b(x,z),y),n(b(x,b(z,y))))']},
}
for _k, _v in {**HELD, **RESERVES}.items(): fn.STRUCTURES.setdefault(_k, _v)       # fn._prove and true_on_models read it

WALL_RANDOM, WALL_DENSE = 7200, 2700          # C3: 2 h per structure; dense 45 min (smoke, 29 Nov)
SEED = 3101                                    # structure i uses SEED + i (random) and SEED + 100 + i (dense: 3201 + i)


def generate_dense(name, C, seed, keep=5, size=6, pool=20, max_attempts=200, wall=WALL_DENSE, truth=None):
    from .data import TREES
    from .duality import theory_key
    from .interp import translate
    from .offdiag import offdiag_gain
    from .relabel import relabellings, relabel_law
    from .verify import BRIDGE
    t0 = time.time()
    acc, n_models, sizes = truth or fn.true_on_models(name)
    if acc is None: return {'structure': name, 'models': 0, 'fragments': [], 'stopped': 'no models'}
    true = [int(t) for t in np.flatnonzero(acc)]
    bridges = [t for t in true if BRIDGE[t]]
    rng = random.Random(seed); rels = list(relabellings())
    S_ = fn.STRUCTURES[name]; proved = {}

    def is_true(t):
        if t not in proved: proved[t] = fn._prove(name, translate(TREES[t], *S_['terms']), 60)
        return proved[t]
    score = lambda T: (lambda imp: -1 if imp is None else int((imp & acc).sum()))(C.implied(sorted(T)))
    kept, keys, attempts, cheap_pass = [], set(), 0, 0
    stopped = 'no bridges' if not bridges else None
    while bridges:
        if len(kept) >= keep: stopped = 'kept'; break
        if attempts >= max_attempts: stopped = 'attempts'; break
        if time.time() - t0 >= wall: stopped = 'wall'; break
        attempts += 1
        first = rng.choice(bridges)
        if not is_true(first): continue
        T = [first]
        while len(T) < size and time.time() - t0 < wall:
            left = [t for t in true if t not in T and proved.get(t) is not False]
            cand = rng.sample(left, min(pool, len(left)))
            ranked = sorted(cand, key=lambda t: -score(T + [t]))
            nxt = next((t for t in ranked[:10] if is_true(t)), None)     # the best of the sample that E proves
            if nxt is None: break
            T.append(nxt)
        if len(T) < size: continue
        rname, r = rng.choice(rels)
        RT = [relabel_law(t, r) for t in T]
        if None in RT: continue
        RT = sorted(set(RT)); key = theory_key(RT)
        if key in keys: continue
        g = offdiag_gain(C, RT)
        if g is None or not len(g): continue
        cheap_pass += 1
        keys.add(key)
        kept.append({'key': key, 'T': RT, 'structure': name, 'relabel': rname, 'unrelabelled': sorted(T),
                     'kind': 'dense'})
    return {'structure': name, 'models': n_models, 'sizes': sizes, 'true_on_models': len(true), 'bridges': len(bridges),
            'attempts': attempts, 'cheap_pass': cheap_pass, 'fragments': kept, 'stopped': stopped,
            'secs': round(time.time() - t0)}


def one(name, i):
    """Both kinds for one structure, in this process; writes check/held/<name>.json."""
    from .dedupe import union_corpus
    C = union_corpus()
    t0 = time.time()
    truth = fn.true_on_models(name)                        # Mace4 once; fn.generate gets the same result
    mace_secs = round(time.time() - t0)
    orig, fn.true_on_models = fn.true_on_models, lambda n: truth
    try:
        r = fn.generate(name, C, seed=SEED + i, keep=10, wall=WALL_RANDOM)
    finally:
        fn.true_on_models = orig
    for f in r['fragments']: f['kind'] = 'fragment'
    r['secs'] = round(time.time() - t0); r['mace4_secs'] = mace_secs
    d = generate_dense(name, C, seed=SEED + 100 + i, truth=truth)
    out = {'structure': name, 'random': r, 'dense': d}
    json.dump(out, open(ensure('check', 'held') / f'{name}.json', 'w'), indent=1)
    print(f"{name}: {r['models']} models, {r.get('true_on_models')} true ({r.get('bridges')} bridges); random "
          f"{len(r['fragments'])} kept ({r.get('stopped')}, {r['secs']} s); dense {len(d['fragments'])} kept "
          f"({d.get('stopped')}, {d.get('secs')} s)", flush=True)
    return out


def generate(jobs=3):
    """One child process per structure (a crash or OOM loses only that structure), at most `jobs` at once. A structure
    with no true bridge is replaced by the next reserve."""
    from concurrent.futures import ThreadPoolExecutor
    names = list(HELD)

    def run(item):
        i, name = item
        p = subprocess.run([sys.executable, '-m', 'soup.held', 'one', name, str(i)], text=True, capture_output=True)
        sys.stdout.write(p.stdout[-2000:]); sys.stdout.flush()
        if p.returncode: sys.stdout.write(f'{name}: exit {p.returncode}\n{p.stderr[-2000:]}\n')
        f = data('check', 'held', f'{name}.json')
        return json.load(open(f)) if f.exists() else {'structure': name, 'random': {'fragments': [], 'stopped':
                                                                                      f'crashed ({p.returncode})'},
                                                         'dense': {'fragments': [], 'stopped': 'crashed'}}
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(run, enumerate(names)))
    reserves = iter(RESERVES)
    for k, r in enumerate(res):
        if r['random'].get('stopped') == 'no bridges':
            sub = next(reserves, None)
            if sub is None: continue
            print(f"{r['structure']}: no true bridge, replaced by the reserve {sub}", flush=True)
            res[k] = run((len(names) + k, sub)); res[k]['replaces'] = r['structure']
    records = [{'structure': r['structure'], 'fragments': r['random']['fragments'] + r['dense']['fragments'],
                'random': {k: v for k, v in r['random'].items() if k != 'fragments'},
                'dense': {k: v for k, v in r['dense'].items() if k != 'fragments'}, 'replaces': r.get('replaces')}
               for r in res]
    json.dump(records, open(data('check', 'held_fragments.json'), 'w'), indent=1)
    n = sum(len(r['fragments']) for r in records)
    print(f'{n} fragments in all -> check/held_fragments.json', flush=True)


def setup(dirname):
    from .data import LAWS
    from .duality import canonical
    from .stream.fqueue import FileQueue
    import shutil
    frs = [f for r in json.load(open(data('check', 'held_fragments.json'))) for f in r['fragments']]
    Q = FileQueue(data(dirname, 'queue'))
    for f in frs:
        Q.mark_seen(f['key'])
        Q.push(f['key'], {'T': list(canonical(f['T'])), 'cheap': 1.0, 'desc': [], 'novelty': 0.0, 'arm': 'held',
                          'run': 'held', 'searcher': 'held', 't_pushed': time.time(), 'structure': f['structure'],
                          'kind': f['kind'], 'laws': [LAWS[t] for t in f['T']]}, 1.0)
    shutil.copy(data('check', 'held_fragments.json'), ensure(dirname, 'check') / 'held_fragments.json')
    print(f'{len(frs)} fragments pushed to {dirname}/queue')


def bootstrap(groups, B=10_000, seed=0):
    """groups: {structure: (k level-7, n)}; resample structures with replacement; 95% interval of the pooled rate."""
    names = sorted(groups)
    if not names: return None
    rng = random.Random(seed); rates = []
    for _ in range(B):
        pick = [rng.choice(names) for _ in names]
        k = sum(groups[s][0] for s in pick); n = sum(groups[s][1] for s in pick)
        rates.append(k / n if n else 0.0)
    rates.sort()
    return [rates[int(0.025 * B)], rates[int(0.975 * B) - 1]]


def summarize(out, mark_hit):
    """out: per-fragment rows with structure, kind, level; mark_hit: keys of level-7 rows that a Mark model satisfies."""
    summ = {}
    for kind in ('fragment', 'dense', 'all'):
        rows = [o for o in out if kind == 'all' or o['kind'] == kind]
        for label, l7 in (('N2', lambda o: o['level'] == 7),
                          ('N2 + Mark', lambda o: o['level'] == 7 and o['key'] not in mark_hit)):
            per = {}
            for o in rows: per.setdefault(o['structure'], [0, 0]); per[o['structure']][1] += 1; per[o['structure']][0] += l7(o)
            k = sum(v[0] for v in per.values()); n = sum(v[1] for v in per.values())
            summ[f'{kind} / {label}'] = {'level7': k, 'n': n, 'rate': k / n if n else None,
                                         'clopper_pearson': list(fn.clopper_pearson(k, n)) if n else None,
                                         'bootstrap_structures': bootstrap({s: tuple(v) for s, v in per.items()}),
                                         'per_structure': {s: f'{v[0]}/{v[1]}' for s, v in sorted(per.items())}}
    return summ


def gate():
    from .data import LAWS
    from .mark import hits, models
    from .novelty2 import build
    from .relabel import relabellings
    frs = [f for r in json.load(open(data('check', 'held_fragments.json'))) for f in r['fragments']]
    rows, _ = build('full')
    byk = {r['key']: r for r in rows}
    fj = data('fragments.json')
    fof = {r['key']: r['fragment_of'] for r in json.load(open(fj))} if fj.exists() else {}
    out = []
    for f in frs:
        p = data('results', f"{f['key']}.json")
        res = json.load(open(p)) if p.exists() else None
        lv, why = fn.level_of(res, fof.get(f['key'], []), byk.get(f['key']))
        out.append({'key': f['key'], 'structure': f['structure'], 'kind': f['kind'], 'laws': [LAWS[t] for t in f['T']],
                    'level': lv, 'stopped': why})
    mods, rels = models(), list(relabellings())
    mark_hit = {o['key'] for o, f in zip(out, frs) if o['level'] == 7 and hits(f['T'], mods, rels)}
    summ = summarize(out, mark_hit)
    json.dump({'summary': summ, 'mark_hits': sorted(mark_hit), 'fragments': out},
              open(data('check', 'held_gate.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, indent=1))
    for o in out: print(f"  {o['key'][:8]} {o['structure']:12s} {o['kind']:8s} level {o['level']}: {o['stopped']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['generate', 'one', 'setup', 'gate'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--dir', default='held')
    a = ap.parse_args()
    if a.cmd == 'generate': generate(a.jobs)
    elif a.cmd == 'one': one(a.args[0], int(a.args[1]))
    elif a.cmd == 'setup': setup(a.dir)
    else: gate()


if __name__ == '__main__':
    main()
