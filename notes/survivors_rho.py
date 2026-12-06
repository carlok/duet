"""Survivors, post hoc (6 Dec 2026): which level-7 theories are not cell-by-cell choices? For notes/survivors.md.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_rho.py > notes/survivors_rho.out

Reads check/free_n2.json (Free, B3, 28 Nov; N2's 77 level-7 theories). rho is the rectangularity of one operation
given the other: 1 when the set of tables of the dependent operation over each fixed base is a product of per-cell
sets. Per theory: rho in each direction at the largest size with data (4, else 3), and the larger of the two.
"""
import json

from soup.blind import law_text

rows = []
for t in json.load(open('/data/check/free_n2.json')):
    best = []
    for d in ('circ_given_dot', 'dot_given_circ'):
        for n in ('n4', 'n3'):
            r = (t.get(d) or {}).get(n)
            if r and r.get('rho') is not None:
                best.append((r['rho'], d, n, r.get('models'), r.get('incomplete'), r.get('capped'))); break
    if best: rows.append((max(best), t['name'].split(':')[1][:8], t['T']))
print(f'{len(rows)} theories with data')
for lo, hi, lab in ((1 - 1e-9, 2, 'rho = 1'), (0.85, 1 - 1e-9, '0.85 <= rho < 1'), (0.5, 0.85, '0.5 <= rho < 0.85'),
                    (-1, 0.5, 'rho < 0.5')):
    print(f'{lab}: {sum(lo <= b[0] < hi for b, _, _ in rows)}')
print('\nrho < 0.5, lowest first (rho, direction, size, models at that size, incomplete, capped):')
for b, key, T in sorted(rows):
    if b[0] < 0.5:
        print(f'{key}  {b[0]:.3f}  {b[1]} {b[2]}  models {b[3]}  incomplete {b[4]}  capped {b[5]}')
        for i in T: print('    ' + law_text(i))
