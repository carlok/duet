"""The path theorem of lean/Duet/Austin.lean against the census of notes/austin.py (20 Dec 2026).

    podman run --rm -i --cpus 2 -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/n:ro" \
        soup:fn python3 - < notes/austin_paths.py > notes/austin_paths.out

Laws s = y of order <= 4 in which every variable occurs once in s. If moreover every argument beside the path to y is a
single variable, Duet.Austin.path_finite_iff applies as it stands. It predicts a model with two or more elements exactly when no
operation occurs on both sides along the path.
"""
import itertools
import json
from collections import Counter

import numpy as np

from soup.data import LAWS, LM, NL, NP, TREES
from soup.rotations import index, occ, relabel, word

S = np.unpackbits(LM, axis=1)[:, :NP].any(1)
R = {r['law']: r for r in map(json.loads, open('/n/austin.jsonl'))}


def vs(t): return [t[1]] if t[0] == 'v' else vs(t[1]) + vs(t[2])
def rep(i):
    L, Q = TREES[i]
    return min(index(relabel(L, *c), relabel(Q, *c)) for c in itertools.product((False, True), repeat=3))


C, wrong, words = Counter(), [], Counter()
for i in range(NL):
    for s, y in (TREES[i], TREES[i][::-1]):
        if y[0] != 'v' or s[0] == 'v' or occ(s, y[1]) != 1: continue
        V = vs(s)
        if len(set(V)) != len(V): continue
        w = word(s, y[1]); flat = all(o[0] == 'v' for _, _, o in w)
        letters = {(op, k) for op, k, _ in w}
        both = any((op, 1) in letters and (op, 2) in letters for op in 'fg')
        r = R.get(rep(i))
        finite_model = bool(S[i]) or (r is not None and r['finite'].startswith('model'))
        kind = 'finite model' if finite_model else 'Austin' if r and r['infinite'] == 'certified' else 'infinite side open' if r else 'x = y'
        C[('path arguments are variables' if flat else 'compound arguments', 'both sides' if both else 'one side', kind)] += 1
        if flat and both == finite_model: wrong.append(LAWS[i])
        if flat and kind == 'Austin': words[LAWS[rep(i)]] += 1
for k in sorted(C): print(*k, C[k], sep=' | ')
print('laws where the theorem and the census disagree:', len(wrong), wrong[:5])
print('Austin laws with variable arguments, by class:')
for k, v in sorted(words.items(), key=lambda x: (len(x[0]), x[0])): print(' ', k, v)
