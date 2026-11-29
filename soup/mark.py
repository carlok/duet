"""Mark (review of bd131ec; PREREGISTRATION.md, "Review of bd131ec"): commutator and Lie-ring models as classical
models. Post hoc; nothing here enters the search.

    python -m soup.mark run        -> check/mark.json, summary on stdout

Models, fixed in the preregistration:
- the non-abelian groups S3, D4, Q8, D5, A4, D6, Dic3 as (xy, x^-1 y^-1 x y);
- Lie rings (x + y, [x, y]): the non-abelian 2-dimensional algebra over F2, F3, F5, the Heisenberg algebra over F2 and
  F3, sl2 over F3.

A theory gets a hit when its laws, under one of the 8 relabellings, hold in a model; every model is non-degenerate
(both operations essentially binary, and they differ), which is checked. Every hit is re-checked law by law with the
plain evaluator of soup.check_offline (and with law_vector where n <= 9).
"""
import itertools
import json
import sys

import numpy as np


# ---------------------------------------------------------------- the models

def _closure(gens, mul):
    elems = [gens[0]]
    frontier = list(gens)
    seen = set()
    while frontier:
        g = frontier.pop()
        if g in seen: continue
        seen.add(g)
        for h in list(seen):
            for p in (mul(g, h), mul(h, g)):
                if p not in seen: frontier.append(p)
    return sorted(seen)


def _perm_group(gens):
    mul = lambda p, q: tuple(p[q[i]] for i in range(len(q)))          # (p q)(i) = p(q(i))
    return _closure([tuple(g) for g in gens], mul), mul


def _group_tables(elems, mul):
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    F = np.array([[idx[mul(a, b)] for b in elems] for a in elems], np.int64)
    e = next(i for i in range(n) if all(F[i, j] == j for j in range(n)))
    inv = [next(j for j in range(n) if F[i, j] == e) for i in range(n)]
    G = np.array([[F[F[inv[x], inv[y]], F[x, y]] for y in range(n)] for x in range(n)], np.int64)
    return F, G


def _quaternion_group():
    units = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]
    def mul(p, q):
        a1, b1, c1, d1 = p; a2, b2, c2, d2 = q
        return (a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2, a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2,
                a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2, a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2)
    return _closure(units[1:], mul), mul


def _dic3():
    mul = lambda p, q: ((p[0] + (q[0] if p[1] % 2 == 0 else -q[0])) % 3, (p[1] + q[1]) % 4)   # Z3 x| Z4
    return _closure([(1, 0), (0, 1)], mul), mul


def groups():
    out = {}
    for name, gens in (('S3', [(1, 0, 2), (1, 2, 0)]), ('D4', [(1, 2, 3, 0), (0, 3, 2, 1)]),
                       ('D5', [(1, 2, 3, 4, 0), (0, 4, 3, 2, 1)]), ('A4', [(1, 2, 0, 3), (1, 0, 3, 2)]),
                       ('D6', [(1, 2, 3, 4, 5, 0), (0, 5, 4, 3, 2, 1)])):
        out[name] = _group_tables(*_perm_group(gens))
    out['Q8'] = _group_tables(*_quaternion_group())
    out['Dic3'] = _group_tables(*_dic3())
    return out


def _lie(p, dim, brackets):
    """Lie algebra over F_p from the brackets [e_i, e_j] (i < j) of a basis; elements are coordinate tuples."""
    elems = list(itertools.product(range(p), repeat=dim))
    idx = {e: i for i, e in enumerate(elems)}
    B = np.zeros((dim, dim, dim), np.int64)
    for (i, j), v in brackets.items():
        B[i, j] = v; B[j, i] = [(-c) % p for c in v]
    add = lambda u, v: tuple((a + b) % p for a, b in zip(u, v))
    br = lambda u, v: tuple(int(c) % p for c in np.einsum('i,j,ijk->k', u, v, B))
    F = np.array([[idx[add(u, v)] for v in elems] for u in elems], np.int64)
    G = np.array([[idx[br(u, v)] for v in elems] for u in elems], np.int64)
    return F, G


def lie_rings():
    out = {}
    for p in (2, 3, 5):
        out[f'aff2(F{p})'] = _lie(p, 2, {(0, 1): (0, 1)})                       # [e1, e2] = e2
    for p in (2, 3):
        out[f'heis(F{p})'] = _lie(p, 3, {(0, 1): (0, 0, 1)})                    # [e1, e2] = e3
    out['sl2(F3)'] = _lie(3, 3, {(0, 1): (0, 2, 0), (0, 2): (0, 0, 1), (1, 2): (1, 0, 0)})   # h, e, f
    return out


def models():
    return {**{f'{k} (commutator)': v for k, v in groups().items()}, **{f'{k} (Lie)': v for k, v in lie_rings().items()}}


# ---------------------------------------------------------------- evaluation

def _nvars(t):
    return t[1] + 1 if t[0] == 'v' else max(_nvars(t[1]), _nvars(t[2]))


def holds(i, F, G):
    """Does law i hold in (F, G)? Vectorized over all assignments."""
    from .data import TREES
    L, R = TREES[i]
    n = len(F); v = max(_nvars(L), _nvars(R))
    grid = np.indices((n,) * v, dtype=np.int64).reshape(v, -1)
    def ev(t):
        if t[0] == 'v': return grid[t[1]]
        return (F if t[0] == 'f' else G)[ev(t[1]), ev(t[2])]
    return bool(np.array_equal(ev(L), ev(R)))


def hits(T, mods, rels):
    """(model, relabelling) pairs where the relabelled T holds."""
    from .relabel import relabel_law
    out = []
    for rn, r in rels:
        RT = [relabel_law(t, r) for t in T]
        if None in RT: continue
        for name, (F, G) in mods.items():
            if all(holds(t, F, G) for t in sorted(RT, key=lambda t: -len(str(t)))):
                out.append((name, rn, RT))
    return out


def recheck(RT, F, G):
    from .check_offline import holds_finite
    ok = all(holds_finite(t, F.tolist(), G.tolist()) for t in RT)
    if len(F) <= 9:
        from .core import law_vector
        ok = ok and bool(law_vector(F, G, len(F))[RT].all())
    return ok


# ---------------------------------------------------------------- the sets and the run

def theory_sets():
    from .paths import data
    n2 = json.load(open(data('check', 'novelty2_ranking.json')))
    l7 = [r for r in n2['ranked'] if r['offdiag_laws'] and not r['classical_models'] and r['related'] is None]
    assert len(l7) == n2['levels']['7']['all'], (len(l7), n2['levels']['7'])
    cands = {c['key']: c for c in json.load(open(data('check', 'candidates.json')))}
    eleven = ['1f430506', '1238c063', 'bc43fd42', 'd0e963d9', 'd14ced44', 'de0c0cf3', '3818b88f', '55cb2c91',
              '1d0a5211', '742cc445', '97a7dfcf']
    full = lambda s: next(k for k in cands if k.startswith(s))
    gate = json.load(open(data('fn-test', 'check', 'fn_gate.json')))['fragments']
    fc = {c['key']: c for c in json.load(open(data('fn-test', 'check', 'candidates.json')))}
    return {'n2_level7': [(r['key'], r['T']) for r in l7],
            'level8': [(full(s), cands[full(s)]['T']) for s in eleven],
            'c3_level7': [(o['key'], fc[o['key']]['T']) for o in gate if o['level'] == 7]}


def run():
    from .core import is_nondeg
    from .paths import data
    from .relabel import relabellings
    mods = models()
    nd = {k: bool(is_nondeg(F, G, len(F))) for k, (F, G) in mods.items()}
    assert all(nd.values()), nd
    rels = list(relabellings())
    out = {'models': {k: len(F) for k, (F, G) in mods.items()}, 'sets': {}}
    for setname, items in theory_sets().items():
        rows = []
        for key, T in items:
            hs = hits(T, mods, rels)
            checked = [(m, rn, recheck(RT, *mods[m])) for m, rn, RT in hs]
            rows.append({'key': key, 'T': T, 'hits': [{'model': m, 'relabelling': rn, 'rechecked': ok}
                                                      for m, rn, ok in checked]})
            print(f"  {setname} {key[:8]}: {len(hs)} hits {sorted({m for m, _, _ in checked})}", flush=True)
        out['sets'][setname] = {'theories': len(rows), 'with_hit': sum(bool(r['hits']) for r in rows),
                                'all_rechecked': all(h['rechecked'] for r in rows for h in r['hits']), 'rows': rows}
    json.dump(out, open(data('check', 'mark.json'), 'w'), indent=1)
    print({k: {kk: v[kk] for kk in ('theories', 'with_hit', 'all_rechecked')} for k, v in out['sets'].items()})
    return out


if __name__ == '__main__':
    if sys.argv[1:2] == ['run']: run()
    else: print(__doc__)
