"""Pairs round 2 (PREREGISTRATION.md "Pairs, round 2"): the transition tables made on the pod (soup.pairs_gpu.compare)
and predictions Q1-Q3. Run: podman run --rm -i -v "$PWD/work:/data:ro" soup:fn python3 - < notes/pairs_r2_compare.py"""
import json

import numpy as np

N = 2546731396
CL = ['no model', 'degenerate only', 'E empty', 'guessed synergy']
shares = {}
for arm in ('gpu', 'r2a/gpu', 'r2b/gpu'):
    m = json.load(open(f'/data/pairs/{arm}/manifest.json'))
    n3 = sum(t['nsyn'] for t in m['tiles'])
    shares[arm] = n3 / N
    print(f'{arm:8s} class 3: {n3:,} ({n3 / N:.4%})')
print(f'Q1: R2a < R1: {shares["r2a/gpu"] < shares["gpu"]}; R2b < R2a: {shares["r2b/gpu"] < shares["r2a/gpu"]}')
print(f'Q2: R2b < 5.04%: {shares["r2b/gpu"] < 0.0504} (R2b {shares["r2b/gpu"]:.4%}, '
      f'{shares["r2b/gpu"] / shares["gpu"] - 1:+.1%} relative to R1)')
for name, path in (('R1 -> R2a', 'r2a/gpu/vs_r1.json'), ('R1 -> R2b', 'r2b/gpu/vs_r1.json'),
                   ('R2a -> R2b', 'r2b/gpu/vs_r2a.json')):
    z = json.load(open(f'/data/pairs/{path}'))
    T = np.array(z['total'])
    print(f'\n{name}: rows = class before, columns = class after')
    for i in range(4):
        print(f'  {CL[i]:16s}', ' '.join(f'{v:>14,}' for v in T[i]), f'  (row total {T[i].sum():,})')
    f, s, r = z['class3_both_total']
    print(f'  class 3 in both: {f + s + r:,}; |E| fell {f:,} ({f / (f + s + r):.1%}), same {s:,}, rose {r:,} ({r / (f + s + r):.1%})')
    print(f'  class 3 before that leave class 3: {T[3, :3].sum():,} of {T[3].sum():,} ({T[3, :3].sum() / T[3].sum():.2%})')
    print(f'  class 3 after that were not before: {T[:3, 3].sum():,} (from degenerate only {T[1, 3]:,}, no model {T[0, 3]:,}, '
          f'E empty {T[2, 3]:,})')
    tr = np.array(z['transitions'])
    print('  by pair type: class-3 share before -> after; stayed in class 3 (of before); new class 3 from class 1')
    for k, pt in enumerate(z['pair_types']):
        t = tr[k]; n = t.sum()
        if n == 0 or t[3].sum() + t[:, 3].sum() == 0: continue
        print(f'    {pt:4s} {t[3].sum() / n:.4f} -> {t[:, 3].sum() / n:.4f}; stayed {t[3, 3] / max(1, t[3].sum()):.3f}; '
              f'from class 1 {t[1, 3]:,}')
z = json.load(open('/data/pairs/r2b/gpu/vs_r1.json'))
f, s, r = z['class3_both_total']
print(f'\nQ3 (R1 -> R2b, class 3 in both): fell {f:,} > rose {r:,}: {f > r}')
