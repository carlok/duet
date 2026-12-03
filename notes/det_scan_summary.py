"""Det scan (PREREGISTRATION.md, "Det scan"): D1-D3, the routes, coverage per family and run, and the certificate
re-check on 20 sampled certificates. Written before the run.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/det_scan_summary.py > notes/det_scan_summary.out

Inputs: check/det_scan.jsonl (soup.det scan), check/det_scan_hits.json (soup.det confirm), check/families.json.
No prover runs here.
"""
import json
import math
import os
import random
from collections import Counter

from soup import det
from soup.blind import law_text
from soup.split import holds

D = '/data/check/'
RANDOM_RATE = (8, 120)          # Phase 1's random sample (REPORT, "Phase 1 of the review of bd131ec")


def cp(k, n, a=0.05):
    """Clopper-Pearson interval, by bisection on the binomial tail, in log space."""
    if n == 0: return (0.0, 1.0)
    def term(p, i):
        if p <= 0: return 1.0 if i == 0 else 0.0
        if p >= 1: return 1.0 if i == n else 0.0
        return math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                        + i * math.log(p) + (n - i) * math.log1p(-p))
    def tail_ge(p, k):
        return sum(term(p, i) for i in range(k, n + 1))
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    return (0.0 if k == 0 else solve(lambda p: tail_ge(p, k) < a / 2),
            1.0 if k == n else solve(lambda p: 1 - tail_ge(p, k + 1) > a / 2))


def pct(k, n): return f'{k}/{n} ({100 * k / n:.1f}%)' if n else f'{k}/0'


def ops(T): return sum(law_text(t).count('·') + law_text(t).count('∘') for t in T)


rows = [json.loads(line) for line in open(D + 'det_scan.jsonl')]
items = det.scan_items()
fam_size = Counter(t['family'] for t in items)
print(f'Det scan: {len(rows)} of {len(items)} distinct structured theories scanned, '
      f'{len(items) - len(rows)} not reached.')
st = Counter(r['overall'] for r in rows)
print('Overall:', dict(st))
secs = sorted(r['secs'] for r in rows)
if secs:
    print(f'Seconds per theory: median {secs[len(secs) // 2]:.1f}, mean {sum(secs) / len(secs):.1f}, '
          f'max {secs[-1]:.0f}, total {sum(secs) / 3600:.1f} job-hours')
print('Families covered:', len({r['family'] for r in rows}), 'of', len(fam_size))
print('Scanned per run:', dict(Counter(r['run'] for r in rows)))

print('\nRoutes per direction:')
for d in ('circ_by_dot', 'dot_by_circ'):
    print(' ', d, dict(Counter((r[d] or {}).get('status', 'error') + ' / ' + str((r[d] or {}).get('by'))
                               for r in rows)))

k = st['determined']; n = len(rows)
lo, hi = cp(k, n)
rr = RANDOM_RATE[0] / RANDOM_RATE[1]
print(f'\nD1: determined {pct(k, n)}, 95% CI {100 * lo:.1f}-{100 * hi:.1f}%, against random '
      f'{RANDOM_RATE[0]}/{RANDOM_RATE[1]} ({100 * rr:.1f}%): {"holds" if n and k / n < rr else "fails"} '
      f'(unknown {st["unknown"]}, counted as not determined; errors {st["error"]})')
print('  determined per run:', dict(Counter(r['run'] for r in rows if r['overall'] == 'determined')))

hits = json.load(open(D + 'det_scan_hits.json')) if os.path.exists(D + 'det_scan_hits.json') else []
print(f'\nConfirm: {len(hits)} of {k} determined theories re-run.')
if hits:
    print('  at 120 s:', dict(Counter((h.get('det120') or {}).get('overall', 'error') for h in hits)))
    defin = lambda h: bool((h.get('hidden') or {}).get('definitional')) or bool((h.get('hidden_param') or {}).get('definitional'))
    nd = sum(defin(h) for h in hits)
    print(f'D2: a term definition (hidden or hidden_param) in {pct(nd, len(hits))}: '
          f'{"holds" if nd >= 0.8 * len(hits) else "fails"} (threshold 80%)')
    print('  hidden', dict(Counter(str((h.get('hidden') or {}).get('definitional')) for h in hits)),
          'hidden_param', dict(Counter(str((h.get('hidden_param') or {}).get('definitional')) for h in hits)))
    d3 = [h for h in hits if not defin(h) and (h.get('det120') or {}).get('overall') == 'determined']
    d3b = [h for h in hits if not defin(h) and (h.get('det120') or {}).get('overall') != 'determined']
    d3.sort(key=lambda h: (fam_size[h['family']], len(h['T']), ops(h['T']), h['key']))
    print(f'\nD3: determined (scan and 120 s) with no term definition found: {len(d3)} '
          f'({len(d3b)} more determined at scan only)')
    for h in d3:
        g, f = h['det120']['circ_by_dot'], h['det120']['dot_by_circ']
        print(f"  {h['key']} ({h['run']} {h['result_key']}), family size {fam_size[h['family']]}: "
              f"∘|· {g['status']} ({g['by']}), ·|∘ {f['status']} ({f['by']})")
        print(f"     family {h['family']}")
        for t in h['T']: print(f'     {law_text(t)}')
    if d3b:
        print('  determined at scan only:', ', '.join(h['key'] for h in d3b))

print('\nCertificate re-check (20 sampled, seed 3202): both models satisfy T, the fixed operation is shared, and the '
      'other differs.')
certs = [(r, d) for r in rows for d in ('circ_by_dot', 'dot_by_circ')
         if r[d] and r[d].get('by') == 'finite certificate']
ok = 0
for r, d in random.Random(3202).sample(certs, min(20, len(certs))):
    c = r[d]['cert']
    if d == 'circ_by_dot': m1, m2 = (c['fixed'], c['a']), (c['fixed'], c['b'])
    else: m1, m2 = (c['a'], c['fixed']), (c['b'], c['fixed'])
    good = holds(r['T'], *m1) and holds(r['T'], *m2) and c['a'] != c['b']
    ok += good
    if not good: print('  FAILED', r['key'], d)
print(f'  {ok}/{min(20, len(certs))} pass')
