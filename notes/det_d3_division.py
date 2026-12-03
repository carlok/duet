"""Det scan, post hoc (after D2 failed): are the determined operations terms in the other operation and its divisions?

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/det_d3_division.py > notes/det_d3_division.out

24 of the 25 D3 theories have a law that says a composite of translations is the identity (a variable occurs once on
one side and is the whole other side). Such a law pins the determined operation down as the inverse of a translation,
which a quasigroup's divisions express but a term in the multiplication alone does not (the inverse of a permutation is
a power of it whose exponent depends on the model). For each determined direction (fixed P, determined Q):
1. Mace4 models of T on 2-5 elements (cap 3,000, 60 s per size); the share where P is a Latin square.
2. On the models where P is Latin: the smallest term in P, its left division a\b and its right division b/a, in x and
   y with at most 3 operation symbols, equal to Q on all of them.
3. E (30 s, 500k processed clauses) on T plus the four quasigroup axioms for P with new symbols ld and rd:
   Q(x, y) = that term. A proof shows the equation in every model of T where P is a quasigroup.
Exploratory: no prediction was registered for it. No literature check here.
"""
import itertools
import json
import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soup.blind import law_text
from soup.data import fof
from soup.profile import all_models
from soup.provers import prove_e

D = '/data/check/'
SIZES = (2, 3, 4, 5)
MAXOPS = 3

hits = json.load(open(D + 'det_scan_hits.json'))


def cancel_law(t):
    """A law l = r where one side is a variable that occurs exactly once on the other side."""
    s = law_text(t)
    l, r = [p.strip() for p in s.split(' = ')]
    for a, b in ((l, r), (r, l)):
        if re.fullmatch(r'[a-z]', a) and len(re.findall(r'\b' + a + r'\b', b)) == 1:
            return True
    return False


def latin(F):
    n = len(F)
    return all(len(set(row)) == n for row in F) and all(len({F[i][j] for i in range(n)}) == n for j in range(n))


def divisions(F):
    n = len(F)
    ld = [[0] * n for _ in range(n)]; rd = [[0] * n for _ in range(n)]
    for a in range(n):
        for c in range(n):
            ld[a][F[a][c]] = c          # a \ b = the c with a·c = b
            rd[F[c][a]][a] = c          # b / a = the c with c·a = b
    return ld, rd


def search(models, P, Q):
    """Smallest term over {P, ld, rd} in x, y with at most MAXOPS symbols that equals Q on every model."""
    xs, ys, off, sz, tabs = [], [], [], [], {'P': [], 'L': [], 'R': []}
    o = 0
    for n, F, G in models:
        Pt, Qt = (F, G) if P == 'f' else (G, F)
        ld, rd = divisions(Pt)
        for x in range(n):
            for y in range(n):
                xs.append(x); ys.append(y); off.append(o); sz.append(n)
        for k, t in (('P', Pt), ('L', ld), ('R', rd)):
            tabs[k].extend(v for row in t for v in row)
        o += n * n
    xs, ys, off, sz = map(np.array, (xs, ys, off, sz))
    tabs = {k: np.array(v) for k, v in tabs.items()}
    target = []
    for n, F, G in models:
        Qt = G if P == 'f' else F
        target.extend(Qt[x][y] for x in range(n) for y in range(n))
    target = np.array(target)
    by_ops = [[(('v', 0), xs), (('v', 1), ys)]]
    seen = {xs.tobytes(), ys.tobytes()}
    for k in range(1, MAXOPS + 1):
        new = []
        for i in range(k):
            for (ta, va) in by_ops[i]:
                for (tb, vb) in by_ops[k - 1 - i]:
                    for op in 'PLR':
                        v = tabs[op][off + va * sz + vb]
                        key = v.tobytes()
                        if key in seen: continue
                        seen.add(key); t = (op, ta, tb); new.append((t, v))
                        if (v == target).all(): return t
        by_ops.append(new)
    return None


def tstr(t, P):
    if t[0] == 'v': return 'xy'[t[1]]
    a, b = tstr(t[1], P), tstr(t[2], P)
    sym = {'P': '·' if P == 'f' else '∘', 'L': '\\', 'R': '/'}[t[0]]
    return f'({a} {sym} {b})'


def ttptp(t, P):
    if t[0] == 'v': return 'XY'[t[1]]
    name = {'P': P, 'L': 'ld', 'R': 'rd'}[t[0]]
    return f'{name}({ttptp(t[1], P)},{ttptp(t[2], P)})'


def one(h):
    T = h['T']
    models = []
    for n in SIZES:
        ms, complete, err = all_models(T, n, 3000, 60)
        models.extend(ms)
    out = {'key': h['key'], 'run': h['run'], 'family': h['family'], 'cancel': sum(map(cancel_law, T)),
           'models': len(models), 'dirs': []}
    for d, P, Q in (('circ_by_dot', 'f', 'g'), ('dot_by_circ', 'g', 'f')):
        if (h['det120'][d] or {}).get('status') != 'determined': continue
        lat = [m for m in models if latin(m[1] if P == 'f' else m[2])]
        r = {'dir': ('∘|·' if P == 'f' else '·|∘'), 'latin': f'{len(lat)}/{len(models)}', 'term': None, 'e': None}
        t = search(lat, P, Q) if lat else None
        if t is not None:
            r['term'] = tstr(t, P)
            ax = '\n'.join(fof(a, f'a{k}', 'axiom') for k, a in enumerate(T))
            ax += (f"\nfof(q1,axiom,![X,Y]: ld(X,{P}(X,Y)) = Y).\nfof(q2,axiom,![X,Y]: {P}(X,ld(X,Y)) = Y)."
                   f"\nfof(q3,axiom,![X,Y]: rd({P}(Y,X),X) = Y).\nfof(q4,axiom,![X,Y]: {P}(rd(Y,X),X) = Y).")
            src = ax + f"\nfof(goal,conjecture,![X,Y]: {Q}(X,Y) = {ttptp(t, P)}).\n"
            e = prove_e(T, src, processed_limit=500_000, cpu_limit=30)
            r['e'] = e['status']
        out['dirs'].append(r)
    return out


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(one, hits))

print('Determined theories:', len(res), '(D3 plus 7e9c798d, the parameter disguise)')
print('With a cancellation law (a variable alone on one side, once on the other):',
      sum(r['cancel'] > 0 for r in res))
dirs = [d for r in res for d in r['dirs']]
print('Determined directions:', len(dirs))
print('  fixed operation Latin on every model 2-5:', sum(d['latin'].split('/')[0] == d['latin'].split('/')[1]
                                                      for d in dirs))
print('  a term with divisions found:', sum(d['term'] is not None for d in dirs),
      '; E proves it (with the quasigroup axioms):', sum(d['e'] == 'proved' for d in dirs))
print()
for r in res:
    for d in r['dirs']:
        print(f"{r['key'][:8]} {r['run']:7s} {d['dir']} cancel {r['cancel']} Latin {d['latin']:>7s}  "
              f"term {d['term']}  E {d['e']}")
for r in res:
    if not any(d['e'] == 'proved' for d in r['dirs']):
        h = next(h for h in hits if h['key'] == r['key'])
        print('\nno proved division term:', r['key'], r['family'])
        for t in h['T']: print('   ', law_text(t))
