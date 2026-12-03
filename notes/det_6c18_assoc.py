"""Det scan, post hoc: with ∘ associative, 6c18738a collapses to · = ∘ (E, 60 s each).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/det_6c18_assoc.py > notes/det_6c18_assoc.out
"""
import json

from soup.named import law_index
from soup.provers import prove_e

h = {x['key'][:8]: x for x in json.load(open('/data/check/det_scan_hits.json'))}
T = h['6c18738a']['T']
A = law_index('(x ∘ y) ∘ z = x ∘ (y ∘ z)')
for g in ['x · y = x ∘ y', 'x ∘ x = x · x']:
    r = prove_e(T + [A], law_index(g), processed_limit=500_000, cpu_limit=60)
    print('6c18738a + ∘ associative ⊢', g, ':', r['status'])
