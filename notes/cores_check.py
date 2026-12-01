"""Cores, second checks (PREREGISTRATION.md "Cores", "After the run"):
  1. E at 60 s (no processed-clause limit) on a random 5% of the distinct reported cores of the structured run;
  2. Vampire at 60 s (discount saturation) on a different random 5%;
  3. a sample of the corpus refutations (subsets S that the union-corpus filter rejected) re-checked from the model's
     own tables with law_vector: S true and L false in that model.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/cores_check.py > notes/cores_check.out

Seed 3101. At most 4 prover processes at once (threads, each one prover child under SOUP_PROVER_MEMORY_MB).
"""
import itertools
import json
import random
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

from soup.provers import prove_e, prove_vampire

D = '/data/check/'
rng = random.Random(3101)
o = json.load(open(D + 'cores.json'))
pairs = [(t, p) for t in o['theories'].values() for p in t['pairs']]
keys = sorted({c for _, p in pairs for c in p['canon']})
k5 = max(1, round(0.05 * len(keys)))
pick = rng.sample(keys, 2 * k5)
e_set, v_set = pick[:k5], pick[k5:]
print(f'distinct cores {len(keys)}; E sample {len(e_set)}, Vampire sample {len(v_set)} (disjoint)')


def parse(c):
    S, L = c.split('|'); return [int(s) for s in S.split(',')], int(L)


def job(tool, c):
    S, L = parse(c); t0 = time.time()
    r = prove_e(S, L, processed_limit=10**9, cpu_limit=60) if tool == 'E' else prove_vampire(S, L, cpu_limit=60)
    return tool, c, r['status'], round(time.time() - t0, 1)


res = {'E': Counter(), 'Vampire': Counter()}; bad = []
with ThreadPoolExecutor(4) as ex:
    futs = [ex.submit(job, 'E', c) for c in e_set] + [ex.submit(job, 'Vampire', c) for c in v_set]
    for f in as_completed(futs):
        tool, c, st, s = f.result(); res[tool][st] += 1
        if st != 'proved': bad.append((tool, c, st, s))
for tool in res: print(f'{tool} at 60 s: ' + ', '.join(f'{k} {v}' for k, v in sorted(res[tool].items())))
for b in sorted(bad): print('  not proved:', b)

print('\nlaw_vector re-check of corpus refutations')
from soup.taxonomy import union_corpus
from soup.core import law_vector
from soup.data import PM, PROBES, unpack_laws
from soup.probes import build
t0 = time.time(); C = union_corpus('/data'); print(f'union corpus: {len(C)} found structures, loaded in {time.time() - t0:.0f} s')
probes = build()
sample = rng.sample(pairs, 200)
checked, ok, none = 0, 0, 0
for t, p in sample:
    T, L = sorted(int(x) for x in t['T']), int(p['L'])
    cores = [set(c) for c in p['cores']]
    refuted = []
    for k in range(2, len(T) + 1):
        for S in itertools.combinations(T, k):
            if any(c <= set(S) for c in cores): continue
            imp = C.implied(list(S))
            if imp is not None and not imp[L]: refuted.append(S)
    if not refuted: none += 1; continue
    S = rng.choice(refuted)
    base, ext = C.sat(list(S))
    wb = [i for i in np.flatnonzero(base) if not unpack_laws(PM[i])[L]]
    if wb:
        name, n, F, G = probes[wb[0]]
        assert name == PROBES[wb[0]][0] and n == PROBES[wb[0]][1], 'probe order differs from the matrix'
    else:
        we = [j for j in np.flatnonzero(ext) if not unpack_laws(C.XP[j])[L]]
        _, n, F, G = C.tables[we[0]]
    v = law_vector(np.array(F), np.array(G), n)
    checked += 1; ok += bool(all(v[s] for s in S) and not v[L])
print(f'sampled pairs 200; with a corpus-refuted subset {checked} (none {none}); '
      f'witness re-checked from its tables: {ok} of {checked}')
