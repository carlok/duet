"""C4: 3818b88f as written against the equivalent presentation of notes/x6_top4.md (TS-quasigroup ·, idempotent ∘,
x∘(x·y) = x∘y, (x·x)∘x = x), under soup.sc's classifier.

    podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/sc_3818.py > notes/sc_3818.out
"""
from soup.named import law_index
from soup.sc import classify
from soup.data import TREES

written = ['x · (x · y) = y', '(x · y) · y = x', 'x ∘ (x · y) = x ∘ y', '(x · x) ∘ (x ∘ x) = x', '(x · (x · x)) ∘ x = x']
memo = ['x · (x · y) = y', '(x · y) · y = x', 'x ∘ x = x', 'x ∘ (x · y) = x ∘ y', '(x · x) ∘ x = x']
for name, laws in (('as written', written), ('memo presentation', memo)):
    T = [law_index(s) for s in laws]
    print(f'{name}: laws {T}; ∘ given · {classify(T, "g", False)}, · given ∘ {classify(T, "f", False)}')
