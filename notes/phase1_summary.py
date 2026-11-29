"""Phase 1 of the review of bd131ec (PREREGISTRATION.md, "Review of bd131ec"): the numbers for REPORT, from the
outputs of soup.mark, soup.sep, soup.gap, soup.det and soup.scv. Read-only.

    podman run -i --rm -v "$PWD/work:/data:ro" soup:fn python3 - < notes/phase1_summary.py > notes/phase1_summary.out
"""
import json
import statistics as st
from collections import Counter

from soup.data import LAWS
from soup.dedupe import classes_of

J = lambda f: json.load(open(f'/data/check/{f}'))
cands = J('candidates.json')
keys = sorted(c['key'] for c in cands)
full = lambda s: next(k for k in keys if k.startswith(s))

print('Mark')
m = J('mark.json')
for s, v in m['sets'].items():
    hit = [r['key'][:8] for r in v['rows'] if r['hits']]
    print(f"  {s}: {v['with_hit']} of {v['theories']} with a hit (all re-checked: {v['all_rechecked']}) {hit if len(hit) < 6 else ''}")
print()

print('Sep, and level 5')
sep = J('sep.json')
d = J('dedupe2_candidates.json')
eq = [(p['a'], p['b']) for p in d['equivalent']]
unk = [(u['a'], u['b']) for u in d['unknown']]
by_counts = [(full('55cb2c91'), full('1d0a5211')), (full('1f430506'), full('1238c063'))]
by_sep = [(p['a'], p['b']) for p in sep if p['separated']]
norm = lambda p: tuple(sorted(p))
gone = {norm(p) for p in by_counts + by_sep}
left = [p for p in unk if norm(p) not in gone]
for p in sep:
    print(f"  {p['a'][:8]} {p['b'][:8]}: {'separated' if p['separated'] else 'unknown'} "
          f"({', '.join(r['relabelling'] + ': ' + ((r['model']['found_by'] + ' n=' + str(r['model']['n'])) if r['model'] else 'none') for r in p['relabellings'])})")
print(f"  level 5: recorded {d['level5']}; with the count separations {classes_of(keys, eq + [p for p in unk if norm(p) not in {norm(q) for q in by_counts}])[1]};"
      f" with Sep as well {classes_of(keys, eq + left)[1]} to {classes_of(keys, eq)[1]}; unknown pairs left {len(left)}")
print()

print('Gap')
t = J('gap_test.json'); print('  calibration:', json.dumps(t))
c = J('gap_calib.json')
for g in ('catalogue', 'random'):
    rs = [r for r in c if r['group'] == g and r['nondeg_two_element'] > 0]
    print(f"  {g}: non-degenerate 2-element model {len(rs)} of {sum(r['group'] == g for r in c)}; |gap| median "
          f"{st.median(r['gap'] for r in rs)}, range {min(r['gap'] for r in rs)}-{max(r['gap'] for r in rs)}")
print('  catalogue rows:', [(r['name'], r['gap']) for r in c if r['group'] == 'catalogue' and r['nondeg_two_element'] > 0])
cc = J('gap_candidates.json')
for g in ('level6', 'level7', 'level8'):
    rs = [r for r in cc if r['group'] == g]
    nd = [r for r in rs if r['nondeg_two_element'] > 0]
    print(f"  {g}: {len(rs)} theories, {len(nd)} with a non-degenerate 2-element model; their |gap| median "
          f"{st.median(r['gap'] for r in nd) if nd else None}; cover size {dict(Counter(r['cover_size'] for r in nd))}")
for r in cc:
    if r['group'] == 'level8':
        print(f"  {r['name'][:8]} nd2 {r['nondeg_two_element']} gap {r['gap']} cover {[LAWS[x] for x in r['cover']]}; "
              f"E {r.get('proved')}/{r.get('sampled')} sampled; 3-element models {r.get('models3')}")
print()

print('Det')
dt = J('det_test.json'); print('  ', json.dumps(dt))
rows = J('det.json')
for g in ('catalogue', 'random', 'n2_level7'):
    rs = [r for r in rows if r['group'] == g]
    how = Counter((r['circ_by_dot']['by'], r['dot_by_circ']['by']) for r in rs if r['overall'] == 'determined')
    print(f"  {g}: {dict(Counter(r['overall'] for r in rs))}; determined via {dict(how)}")
print('  catalogue:', [(r['name'], r['overall']) for r in rows if r['group'] == 'catalogue'])
print()

print('SCV')
print('  ', json.dumps(J('scv_test.json')))
rows = J('scv.json')
print('  catalogue SC:', [r['name'] for r in rows if r['group'] == 'catalogue' and
                          (r['circ_given_dot']['status'] != 'neither' or r['dot_given_circ']['status'] != 'neither')])
