"""Settling: base rates of S, W10 and W01 (PREREGISTRATION.md, "Settling", 12 Dec 2026).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_scan.py > notes/settle_scan.out

Corpus-implied: true in every model the theory has in the union of all corpora (base probes included).
"""
import json
from collections import Counter

import numpy as np

from soup.cores import structured
from soup.data import NL, PROBES
from soup.dedupe import union_corpus
from soup.duality import theory_key
from soup.gap import r1_entries, t3_random
from soup.mark import theory_sets
from soup.probes import build
from soup.relabel import relabel_law, relabellings

C = union_corpus()
base = build()
tabs = [(b[1], np.asarray(b[2]), np.asarray(b[3])) for b in base] + [(n, F, G) for _, n, F, G in C.tables]
assert len(base) == len(PROBES)
ORI = ['·', '· reversed', '∘', '∘ reversed']


def three(g, n):
    """S, W10, W01 for the table g (g[x, y] = new state of y after meeting x)."""
    i = np.arange(n); x, y = np.meshgrid(i, i, indexing='ij')
    a, b = g[x, y], g[y, x]
    if not (g[a, b] == b).all(): return 0
    za, zb = g[:, a], g[:, b]                          # z first: z∘a, z∘b
    return 1 | 2 * bool((g[za, b[None]] == b[None]).all()) | 4 * bool((g[a[None], zb] == zb).all())


BIT = np.zeros((len(tabs), 4), np.uint8)
for k, (n, F, G) in enumerate(tabs):
    for o, g in enumerate((F, F.T, G, G.T)): BIT[k, o] = three(g, n)
print(f'{len(tabs)} structures; S holds in {[int((BIT[:, o] & 1).sum()) for o in range(4)]} by orientation', flush=True)


def scan(T):
    b, e = C.sat(T)
    rows = BIT[np.concatenate([b, e])]
    return None if not len(rows) else np.bitwise_and.reduce(rows, axis=0)


KIND = {1: 'S only', 3: 'S+W10', 5: 'S+W01', 7: 'both'}
ts = theory_sets()
L7 = [(k, sorted(T)) for k, T in ts['n2_level7']]
n2 = json.load(open('/data/check/novelty2_ranking.json'))
from soup.named import law_index
T2 = sorted(law_index(s) for s in ('x·y = y·x', 'x∘(x·y) = y∘x', '(x∘y)·z = y·(z·x)'))
if not any(k.startswith('71fd2cc6') for k, _ in L7): L7.append(('71fd2cc6', T2))
seen, ST = set(), []
for t in structured():
    k = theory_key(t['T'])
    if k not in seen: seen.add(k); ST.append((t['key'], t['T'], t.get('family')))
sets = {'level 7': [(k, T, None) for k, T in L7], 'structured': ST,
        'random (T3)': [(n, T, None) for n, T in t3_random()], 'catalogue (R1)': [(n, T, None) for n, T in r1_entries().items()]}
out = {}
for name, rows in sets.items():
    c, fam, no = Counter(), Counter(), 0
    for k, T, f in rows:
        v = scan(sorted(T))
        if v is None: no += 1; continue
        ks = sorted({KIND[int(q)] for q in v if q})
        c[' / '.join(ks) or 'none'] += 1
        if ks:
            out.setdefault(name, []).append((k, [f'{ORI[o]}: {KIND[int(q)]}' for o, q in enumerate(v) if q], f))
            if f: fam[str(f)] += 1
    h = sum(n for q, n in c.items() if q != 'none')
    print(f'\n{name}: {len(rows)} theories, {no} with no corpus model; S in some orientation: {h} ({100 * h / len(rows):.1f}%)')
    for q, n in c.most_common(): print(f'   {n:5d}  {q}')
    if fam: print(f'   in {len(fam)} families; largest: {fam.most_common(6)}')
for name in ('level 7', 'random (T3)', 'catalogue (R1)'):
    print(f'\n{name}, hits:')
    for k, v, _ in out.get(name, []): print(f'   {k[:26]:26s} {"; ".join(v)}')
json.dump(out, open('/tmp/settle_scan.json', 'w'))

# G2: similarity of consequences
rels = [r for _, r in relabellings()]
P = np.array([[(-1 if (q := relabel_law(i, r)) is None else q) for i in range(NL)] for r in rels])
print(f'\nrelabelled laws outside the table: {int((P < 0).sum())}', flush=True)
orb = np.sort(P, axis=0)[0]
reps = np.unique(orb)
V = []
for k, T in L7:
    v = C.implied(T); o = np.zeros(NL, bool)
    for p in P: o |= v[p]
    V.append(o[reps])
V = np.array(V); n = len(V); df = V.sum(0)
w = np.where(df > 0, np.log(n / np.maximum(df, 1)), 0.0)
X = V * w; X /= np.linalg.norm(X, axis=1, keepdims=True)
Sim = X @ X.T
names = [k[:8] for k, _ in L7]
a, b = names.index('1d0a5211'), names.index('71fd2cc6')
iu = np.triu_indices(n, 1); vals = Sim[iu]
print(f'G2: cosine(1d0a5211, 71fd2cc6) = {Sim[a, b]:.4f}; {int((vals >= Sim[a, b]).sum())} of {len(vals)} pairs are at least as '
      f'similar (top {100 * (vals >= Sim[a, b]).mean():.1f}%); median {np.median(vals):.4f}, 95th {np.quantile(vals, .95):.4f}')
for i in (a, b):
    j = [q for q in np.argsort(-Sim[i]) if q != i][:6]
    print(f'   nearest to {names[i]}: ' + ', '.join(f'{names[q]} {Sim[i, q]:.3f}' for q in j))
sh = np.flatnonzero(V[a] & V[b]); sh = sh[np.argsort(df[sh])][:12]
from soup.data import LAWS
print('   rarest shared laws (theories that have them): ' + '; '.join(f'{LAWS[reps[q]]} ({df[q]})' for q in sh))
