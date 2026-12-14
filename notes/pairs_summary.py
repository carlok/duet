"""Pairs (PREREGISTRATION.md "Pairs"): the census's numbers from the GPU aggregates in work/pairs/gpu/.
Run: podman run --rm -i -v "$PWD/work:/data:ro" -e PYTHONPATH=/app soup:fn python3 - < notes/pairs_summary.py
(output: notes/pairs_summary.out; with -e PAIRS_OUT=pairs/r2a/gpu or r2b, notes/pairs_r2a_summary.out ...)."""
import json
import os

import numpy as np

from soup.data import LAWS
from soup.paths import data
from soup.pairs_gpu.check import unpair

D = data(os.environ.get('PAIRS_OUT', 'pairs/gpu'))      # round 2: pairs/r2a/gpu, pairs/r2b/gpu
h = np.load(D / 'hist.npz')
L = np.load(D / 'lists.npz')
dz = np.load(D / 'distinct.npz')
cnt = np.load(D / 'cnt.npy')                       # pair type x law: pairs with the law in E
b = np.load(data('pairs/bundle.npz'))
NL = len(LAWS)
order, bridge, ltype = b['order'].astype(int), b['bridge'].astype(bool), b['ltype'].astype(int)
man = json.load(open(D / 'manifest.json'))

NAMES = ['0-0', '0-·', '0-∘', '0-b', '·-·', '·-∘', '·-b', '∘-∘', '∘-b', 'b-b']   # 0: no operation, b: bridge
C = h['h_nm'].sum(axis=2)                          # pair type x class
tot = C.sum()
print('pairs', tot, '= C(NL, 2)', tot == NL * (NL - 1) // 2)
print('classes (0 no model, 1 degenerate only, 2 E empty, 3 guessed synergy):', C.sum(0).tolist())
s3 = C[:, 3].sum()
print(f'P1: class-3 share {s3 / tot:.5%} ({s3}); live (class 2+3) share {C[:, 2:].sum() / tot:.4%}; '
      f'class 3 among live {s3 / C[:, 2:].sum():.4%}')

print('\nby pair type: pairs, class shares (0,1,2,3), class 3 among live')
for t in range(10):
    n = C[t].sum()
    live = C[t, 2:].sum()
    print(f'  {NAMES[t]:4s} {n:13d}  ' + ' '.join(f'{C[t, c] / max(1, n):.4f}' for c in range(4)) +
          f'  {C[t, 3] / max(1, live):.4f}')
one = [4, 5, 7]                                     # both laws one-operation (·-·, ·-∘, ∘-∘)
bb = C[9]; oo = C[one].sum(0)
print(f'P2: b-b class 3 {bb[3] / bb.sum():.4%} of all, {bb[3] / bb[2:].sum():.4%} of live;'
      f' one-op pairs {oo[3] / oo.sum():.4%} of all, {oo[3] / oo[2:].sum():.4%} of live'
      f' -> holds on all: {bb[3] / bb.sum() > oo[3] / oo.sum()}, on live: {bb[3] / bb[2:].sum() > oo[3] / oo[2:].sum()}')
for t in one:
    print(f'   {NAMES[t]}: {C[t, 3] / C[t].sum():.4%} of all, {C[t, 3] / max(1, C[t, 2:].sum()):.4%} of live')

hE = h['h_nE'].sum(0)
v = np.arange(len(hE))
mean = (hE * v).sum() / hE.sum()
cs = np.cumsum(hE)
q = lambda p: int(np.searchsorted(cs, p * cs[-1]))
print(f'\n|E| over class 3: mean {mean:.1f}, median {q(.5)}, p90 {q(.9)}, p99 {q(.99)}, max {int(v[hE > 0].max())}')
nm = h['h_nm'][:, 3, :].sum(0)
csm = np.cumsum(nm)
print(f'|M| over class 3: median {int(np.searchsorted(csm, .5 * csm[-1]))}, |M| = 1: {nm[1] / nm.sum():.4f}, '
      f'|M| <= 4: {nm[:5].sum() / nm.sum():.4f}')
for name in ('maxord', 'defn', 'nsizes'):
    x = h['h_' + name].sum(0)
    print(f'{name} (class 3):', x.tolist())
el = h['h_elig'].sum(0)
print(f'surrogate gates (|M| >= 5 and two sizes): {el[1] / el.sum():.4f} of class 3 ({el[1]})')

print(f"\ndistinct I(A,B) hashes among class 3: {int(dz['n_distinct'])} of {int(dz['n_syn'])}")
mh = dz['mult_hist']
print('multiplicity: once', int(mh[1]), ', 2-9', int(mh[2:10].sum()), ', 10-99', int(mh[10:100].sum()),
      ', 100+', int(mh[100:].sum()), '; largest', int(dz['top_count'][0]))
for k in range(5):
    A, B = unpair(dz['top_first_pidx'][k], NL)
    print(f"  x{int(dz['top_count'][k])}: first pair {LAWS[A]}  |  {LAWS[B]}")

tl = cnt.sum(0)
em = tl > 0
print(f'\nlaws emergent in some pair: {em.sum()} of {NL}; (pair, law) incidences {tl.sum()} (= sum |E|)')
for o in range(int(order.max()) + 1):
    for br in (False, True):
        m = (order == o) & (bridge == br)
        if m.any():
            print(f'  order {o} {"bridge" if br else "one-op"}: {m.sum()} laws, {(em & m).sum()} emergent somewhere, '
                  f'{tl[m].sum()} incidences')
r = np.where(em)[0]
r = r[np.lexsort((r, tl[r]))]
print('rarest emergent laws (count, law, first pair):')
first = np.load(D / 'first.npy')
for i in r[:10]:
    A, B = unpair(first[i], NL)
    print(f'  {tl[i]}  {LAWS[i]}   [{LAWS[A]}  |  {LAWS[B]}]')
print('commonest emergent laws:')
for i in np.argsort(-tl, kind='stable')[:10]:
    print(f'  {tl[i]}  {LAWS[i]}')

for key in ('top_E', 'top_4'):
    o = np.lexsort((L[key], -L[key + '_n']))
    print(f'\n{key}: top 5 (value, pair)')
    for j in o[:5]:
        A, B = unpair(L[key][j], NL)
        print(f'  {int(L[key + "_n"][j])}  {LAWS[A]}  |  {LAWS[B]}')
print('\nreservoir:', len(L['res_pidx']), 'pairs; streams', {k: v[:16] for k, v in man['streams'].items()})
