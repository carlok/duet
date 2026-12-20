"""Austin laws with two operations (20 Dec 2026, exploratory): single laws of order <= 4 that have an infinite model but
no finite model with two or more elements.

    podman run --rm -i --cpus 9 -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/n" \
        soup:fn python3 - < notes/austin.py > notes/austin.out

1. Laws with no non-trivial model among the 12,509 probes; E drops those that imply x = y (10 s each).
2. The rest, one law per class under the 8 relabellings. "Finite" side: for s = y and a subterm h of s reached by a path
   C whose other arguments do not contain y, C(h(y)) = y, so on a finite set h is a bijection and C its inverse:
   FIN  h[y := C[H]] = H. If E proves x = y from the law and its FIN axioms, every finite model has one element.
   Otherwise Mace4 and Vampire's model builder look for a model with two or more elements.
3. "Infinite" side: E saturates without proving x = y and soup.confluence certifies the rewriting system, whose normal forms
   are a model with two or more elements. A second route,
   soup.trees, finds and certifies a tree model without a prover. The law 32835 is done by hand (lean/Duet/Austin.lean).
Control: every FIN axiom is evaluated on finite models of other laws (it must hold in all of them).
"""
import itertools
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context

import numpy as np

from soup import confluence, trees
from soup.data import LAWS, LM, NL, NP, TREES, fof, tptp
from soup.probes import build
from soup.provers import mace4, prove_e, prove_vampire
from soup.rotations import index, occ, relabel

H = ('v', 9)
XY = LAWS.index('x = y')
LEAN = (32835,)                                      # Duet.Austin.hard_infinite


def order(t): return 0 if t[0] == 'v' else 1 + order(t[1]) + order(t[2])
def ops(t): return set() if t[0] == 'v' else {t[0]} | ops(t[1]) | ops(t[2])
def sub(t, v, s): return (s if t[1] == v else t) if t[0] == 'v' else (t[0], sub(t[1], v, s), sub(t[2], v, s))
def vs(t): return {t[1]} if t[0] == 'v' else vs(t[1]) | vs(t[2])


def fin(i):
    """FIN axioms of law i as (lhs, H) trees."""
    out = []
    for s, y in (TREES[i], TREES[i][::-1]):
        if y[0] != 'v' or s[0] == 'v' or not occ(s, y[1]): continue
        v, t, wrap = y[1], s, (lambda h: h)
        while t[0] != 'v':
            a, b = occ(t[1], v), occ(t[2], v)
            if a and b: break
            k = 1 if a else 2
            wrap = (lambda h, t=t, k=k, w=wrap: w((t[0], h, t[2]) if k == 1 else (t[0], t[1], h)))
            t = t[k]
            if t[0] != 'v': out.append((sub(t, v, wrap(H)), H))
    return out


def tp(t): return 'H' if t == H else (tptp(t) if t[0] == 'v' else f'{t[0] if t[0] == "f" else "g"}({tp(t[1])},{tp(t[2])})')


def ax(name, l, r, role='axiom'):
    names = sorted({('H' if v == 9 else 'XYZWUV'[v]) for v in vs(l) | vs(r)})
    return f"fof({name},{role},(! [{','.join(names)}] : ({tp(l)} = {tp(r)})))."


def src(i, extra=()):
    return '\n'.join([fof(i, 'a0', 'axiom')] + [ax(f'fin{k}', *e) for k, e in enumerate(extra)]
                     + ['fof(goal,conjecture,(! [X,Y] : (X = Y))).']) + '\n'


def holds(l, r, F, G):
    V = sorted(vs(l) | vs(r)); n = len(F)
    g = dict(zip(V, np.meshgrid(*[np.arange(n)] * len(V), indexing='ij')))
    ev = lambda t: g[t[1]] if t[0] == 'v' else (F if t[0] == 'f' else G)[ev(t[1]), ev(t[2])]
    return bool((ev(l) == ev(r)).all())


def classify(i):
    t0 = time.time(); F = fin(i)
    r = {'law': i, 'text': LAWS[i], 'order': sum(map(order, TREES[i])), 'ops': len(ops(TREES[i][0]) | ops(TREES[i][1])), 'fin_axioms': len(F)}
    c = confluence.check([i], XY, cpu=30)
    r['infinite'] = 'certified' if c['ok'] else c.get('why', 'goal joins')
    r['rules'] = c.get('rules')
    p = prove_e(None, src(i, F), processed_limit=10 ** 6, cpu_limit=60) if F else {'status': 'no FIN axiom'}
    r['finite'] = 'trivial' if p['status'] == 'proved' else p['status']; r['steps'] = p.get('proof_steps')
    if r['finite'] != 'trivial':
        m = mace4([i], XY, 2, 9, 60)
        if m['size']: r['finite'] = f"model {m['size']}"; r['tables'] = m['tables']
        else:
            v = prove_vampire([i], XY, 60, ('-sa', 'fmb'))
            if v.get('model'): r['finite'] = f"model {v['model']['n']}"; r['tables'] = [v['model']['f'], v['model']['g']]
            else: r['searched_to'] = m['searched_to']
    r['secs'] = round(time.time() - t0, 1)
    return r


def tree(i):
    m = trees.model([TREES[i]])
    return m and [f'{trees.show(l)} -> {trees.show(r)}' for l, r in m['rules']]


def control(rng, k=400):
    P = build(); S = np.unpackbits(LM, axis=1)[:, :NP].astype(bool); n = bad = 0
    L = [i for i in range(NL) if S[i].any() and fin(i)]
    for i in rng.choice(L, k, replace=False):
        for p in rng.choice(np.flatnonzero(S[i]), min(5, S[i].sum()), replace=False):
            F, G = P[p][2], P[p][3]
            for e in fin(i): n += 1; bad += not holds(*e, F, G)
    return n, bad


if __name__ == '__main__':
    S = np.unpackbits(LM, axis=1)[:, :NP].any(1); Z = [i for i in range(NL) if not S[i]]
    print(f'laws {NL}; without a non-trivial probe model: {len(Z)}')
    first = lambda i: (i, prove_e([i], XY, processed_limit=10 ** 6, cpu_limit=10)['status'])
    with ThreadPoolExecutor(8) as ex: A = dict(ex.map(first, Z))
    rest = [i for i in Z if A[i] != 'proved']
    cl = {}
    for i in rest:
        L, R = TREES[i]
        cl.setdefault(min(index(relabel(L, *c), relabel(R, *c)) for c in itertools.product((False, True), repeat=3)), []).append(i)
    print(f'not proved to force one element: {len(rest)} laws in {len(cl)} classes', flush=True)
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(classify, sorted(cl)))
    I = [r['law'] for r in R if r['finite'] == 'trivial']
    with ProcessPoolExecutor(8, mp_context=get_context('fork')) as ex: M = dict(zip(I, ex.map(tree, I)))
    for r in R:
        r['laws'], r['tree'] = len(cl[r['law']]), M.get(r['law'])
        if r['infinite'] != 'certified' and r['tree']: r['infinite'] = 'certified'
        if r['law'] in LEAN: r['infinite'] = 'certified'
    print('tree models (second route) for', sum(map(bool, M.values())), 'of', len(I), 'classes; Lean only:', LEAN)
    with open('/n/austin.jsonl', 'w') as fh: fh.writelines(json.dumps(r) + '\n' for r in R)
    key = lambda r: (r['ops'], r['order'], 'finite model' if r['finite'].startswith('model') else r['finite'], 'infinite certified' if r['infinite'] == 'certified' else 'infinite open')
    C, W = Counter(map(key, R)), Counter()
    for r in R: W[key(r)] += r['laws']
    for k in sorted(C): print(k, 'classes', C[k], 'laws', W[k])
    print('control: FIN axioms on finite models (checks, failures):', control(np.random.default_rng(2012)))
    for r in R: print(r['law'], '|', r['text'], '|', r['finite'], '|', r['infinite'], '|', 'tree' if r['tree'] else '', '|', r['laws'])
