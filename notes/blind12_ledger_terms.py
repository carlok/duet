"""Blind12 -> ledger: the studies' terms (*, #) translated back to the memos' operations (·, ∘) through each study's
relabelling, checked on the SI witness tables of notes/blind12_si_*.out: the translated tables must satisfy T as
written (blind12_set.json 'T'), and be non-degenerate. t6 has no finite witness (Jónsson–Tarski) and is not here.

Relabellings, from the memo to the study (soup.relabel): swap: x*y = x∘y, x#y = x·y; rev·: x*y = y·x, x#y = x∘y;
rev∘: x*y = x·y, x#y = y∘x; rev· swap: x*y = x∘y, x#y = y·x; rev∘ swap: x*y = y∘x, x#y = x·y; rev· rev∘: x*y = y·x,
x#y = y∘x.

    cat notes/blind12_si_*.out | podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" \
        -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes/blind12_ledger_terms.py:/tmp/c.py:ro" soup:fn python3 /tmp/c.py
"""
import ast
import json
import re
import sys

import numpy as np
from soup.blind import law_text
from soup.core import law_vector, is_nondeg

st = json.load(open('/data/check/blind12_set.json'))['studies']
W = {}
lines = sys.stdin.read().splitlines()
for a, b in zip(lines, lines[1:]):
    m = re.match(r'(t\d+), .*: laws hold', a)
    t = re.match(r'\s+\* = (\[.*\])\s+# = (\[.*\])$', b)
    if m and t and m.group(1) not in W:                # the first witness listed for each study
        W[m.group(1)] = (ast.literal_eval(t.group(1)), ast.literal_eval(t.group(2)))

T = lambda M: [list(r) for r in zip(*M)]               # transpose: M(y, x)
BACK = {'swap': lambda S, H: (H, S), 'rev·': lambda S, H: (T(S), H), 'rev∘': lambda S, H: (S, T(H)),
        'rev· swap': lambda S, H: (T(H), S), 'rev∘ swap': lambda S, H: (H, T(S)),
        'rev· rev∘': lambda S, H: (T(S), T(H))}        # (·, ∘) from (*, #)
for s in sorted(W, key=lambda s: int(s[1:])):
    r = st[s]
    S, H = W[s]
    F, G = BACK[r['relabelling']](S, H)
    n = len(F)
    v = np.asarray(law_vector(np.array(F, np.int8), np.array(G, np.int8), n))
    v = np.unpackbits(v).astype(bool) if v.dtype == np.uint8 else v.astype(bool)
    ok = [bool(v[i]) for i in r['T']]
    print(f"{s} {r['key'][:8]} {r['relabelling']:10s} T as written holds {ok}; non-degenerate "
          f"{bool(is_nondeg(np.array(F, np.int8), np.array(G, np.int8), n))}")
    print('    T:', '; '.join(law_text(i).replace('*', '·').replace('#', '∘') for i in r['T']))
