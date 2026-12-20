"""Rotations: laws that finite models cannot tell apart (PREREGISTRATION.md "Rotations").

A law s = y with the variable y exactly once in s reads w1 w2 ... wk (y) = y, where the wi are the translations on the
path from the root of s to y (their other arguments are subterms without y). Fix the other variables. If the maps of
C = w1...wj and D = wj+1...wk satisfy C(D(y)) = y for all y, then D is one-to-one, so on a finite set it is onto, and
D(C(y)) = y. So in every finite model the law implies each of its k - 1 rotations D(C(y)) = y. A rotation uses the same
operations once each, so it has the same order and is in the list of laws too; rotating is invertible, so all laws of
a rotation class hold in the same finite models. In infinite models they need not.

  python3 -m soup.rotations classes                     # counts, and the probe-matrix check; check/rotations.json
  python3 -m soup.rotations run [--jobs 6] [--wall S]   # E both ways inside each class; check/rotations.jsonl
  python3 -m soup.rotations summary
"""
import json
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

from .data import meta
from .laws import canon_vars
from .named import KEY
from .paths import data

TREES = meta['law_trees']
OUT, LOG = 'check/rotations.json', 'check/rotations.jsonl'
E_SECS, E_CLAUSES, CONF_SECS, SEED = 10, 10 ** 6, 30, 2012


def occ(t, v): return int(t[1] == v) if t[0] == 'v' else occ(t[1], v) + occ(t[2], v)


def word(s, v):
    """The path from the root of s to its single v: a list of (op, side of the path, other argument)."""
    w = []
    while s[0] != 'v':
        k = 1 if occ(s[1], v) else 2
        w.append((s[0], k, s[3 - k])); s = s[k]
    return w


def build(w, v):
    t = ('v', v)
    for op, k, other in reversed(w): t = (op, t, other) if k == 1 else (op, other, t)
    return t


def index(L, R): return KEY[min(repr(canon_vars(L, R)), repr(canon_vars(R, L)))]


def rotations(i):
    """Law indices of the rotations of law i (i itself left out); empty if it has no side that is a lone variable."""
    res = set()
    L, R = TREES[i]
    for s, y in ((L, R), (R, L)):
        if y[0] != 'v' or s[0] == 'v' or occ(s, y[1]) != 1: continue
        w = word(s, y[1])
        for j in range(1, len(w)): res.add(index(build(w[j:] + w[:j], y[1]), y))
    res.discard(i)
    return res


def path(i):
    """The path word of law i: (operation, side) per step from the root to its lone variable; None if it has none."""
    for s, y in (TREES[i], TREES[i][::-1]):
        if y[0] == 'v' and s[0] != 'v' and occ(s, y[1]) == 1: return tuple((op, k) for op, k, _ in word(s, y[1]))


def simple(W):
    """The criterion of lean/Duet/Rotation.lean: then no law with path word W implies any of its proper rotations."""
    n = len(W)
    if any(W[:k] == W[n - k:] for k in range(1, n)): return False
    suf = lambda a, b: len(a) <= len(b) and b[len(b) - len(a):] == a
    return not any(W[i][0] == W[j][0] and W[i][1] != W[j][1] and (suf(W[:i], W[:j]) or suf(W[:j], W[:i]))
                   for i in range(n) for j in range(n))


def relabel(t, swap, tf, tg):
    """One of the 8 relabellings: exchange the operations, transpose each."""
    if t[0] == 'v': return t
    a, b = relabel(t[1], swap, tf, tg), relabel(t[2], swap, tf, tg)
    if (tf if t[0] == 'f' else tg): a, b = b, a
    return ({'f': 'g', 'g': 'f'}[t[0]] if swap else t[0], a, b)


SYM = [(s, a, b) for s in (0, 1) for a in (0, 1) for b in (0, 1)]


def orbit(i, j):
    """The pair (i, j) under the 8 relabellings."""
    return {tuple(index(*(relabel(t, *g) for t in TREES[k])) for k in (i, j)) for g in SYM}


def classes():
    rot = {i: rotations(i) for i in range(len(TREES))}
    shaped = [i for i in rot if any(y[0] == 'v' and s[0] != 'v' and occ(s, y[1]) == 1
                                    for s, y in (TREES[i], TREES[i][::-1]))]
    cls, seen = [], set()
    for i in sorted(rot):
        if i in seen or not rot[i]: continue
        c, todo = {i}, [i]
        while todo:
            for j in rot[todo.pop()]:
                if j not in c: c.add(j); todo.append(j)
        seen |= c; cls.append(sorted(c))
    return shaped, cls


def main_classes():
    shaped, cls = classes()
    LM = np.load(data('M_law_major.npy'), mmap_mode='r')
    bad = [c for c in cls if any((LM[j] != LM[c[0]]).any() for j in c[1:])]
    pairs = [(i, j) for c in cls for i in c for j in c if i != j]
    reps, seen = [], set()
    for p in sorted(pairs):
        if p in seen: continue
        o = orbit(*p); seen |= o; reps.append([list(p), len(o)])
    assert sum(n for _, n in reps) == len(pairs)
    one = lambda i: len({c for c in repr(TREES[i]) if c in 'fg'}) == 1
    r = {'laws': len(TREES), 'shaped': len(shaped), 'in_classes': sum(map(len, cls)), 'classes': len(cls),
         'class_sizes': dict(sorted(Counter(map(len, cls)).items())), 'ordered_pairs': len(pairs),
         'pairs_up_to_relabelling': len(reps), 'one_operation_laws_in_classes': sum(one(i) for c in cls for i in c),
         'probe_check': {'structures': int(LM.shape[1] * 8), 'classes_with_different_rows': len(bad)}}
    json.dump({**r, 'cls': cls, 'reps': reps}, open(data(OUT), 'w'))
    print(json.dumps(r, indent=1))


def step(i, j):
    from .confluence import check
    from .provers import prove_e
    t0 = time.monotonic()
    e = prove_e([i], j, processed_limit=E_CLAUSES, cpu_limit=E_SECS)
    r = {'i': i, 'j': j, 'e': e['status'], 'steps': e.get('proof_steps'), 'outcome': 'open'}
    if e['status'] == 'proved': r['outcome'] = 'proved'
    elif e['status'] == 'countersatisfiable':
        c = check([i], j, cpu=CONF_SECS)
        r['confluence'] = {k: c.get(k) for k in ('ok', 'why', 'rules')}
        r['outcome'] = 'finite_only' if c.get('ok') else 'saturated'
    r['secs'] = round(time.monotonic() - t0, 2)
    return r


def run(jobs=6, wall=7200.0):
    reps = json.load(open(data(OUT)))['reps']
    reps = [reps[k] for k in np.random.default_rng(SEED).permutation(len(reps))]
    try: done = {(r['i'], r['j']) for r in map(json.loads, open(data(LOG)))}
    except FileNotFoundError: done = set()
    todo = [(p, n) for p, n in reps if tuple(p) not in done]
    print(f'{len(reps)} pairs, {len(todo)} to do', flush=True)
    t0 = time.monotonic()
    def job(p, n): return None if time.monotonic() - t0 > wall else {**step(*p), 'weight': n}
    with open(data(LOG), 'a') as fh, ThreadPoolExecutor(jobs) as ex:
        for k, f in enumerate(as_completed([ex.submit(job, p, n) for p, n in todo]), 1):
            r = f.result()
            if r is None: continue
            fh.write(json.dumps(r) + '\n'); fh.flush()
            if k % 500 == 0: print(k, round(time.monotonic() - t0), flush=True)
    print('end', round(time.monotonic() - t0), flush=True)


def summary():
    d = json.load(open(data(OUT)))
    rows = [json.loads(l) for l in open(data(LOG))]
    by = Counter(); wt = Counter()
    for r in rows: by[r['outcome']] += 1; wt[r['outcome']] += r['weight']
    split = {}                                                   # classes with a certified finite-only pair
    of = {i: k for k, c in enumerate(d['cls']) for i in c}
    fo = {p for r in rows if r['outcome'] == 'finite_only' for p in orbit(r['i'], r['j'])}
    pr = {p for r in rows if r['outcome'] == 'proved' for p in orbit(r['i'], r['j'])}
    k1 = {of[i] for i, _ in fo}
    k2 = [k for k, c in enumerate(d['cls']) if all((i, j) in pr for i in c for j in c if i != j)]
    print(json.dumps({'pairs_done': len(rows), 'of': len(d['reps']), 'outcomes': by, 'weighted_outcomes': wt,
                      'weighted_total': d['ordered_pairs'], 'classes': d['classes'],
                      'classes_with_a_certified_finite_only_pair': len(k1),
                      'classes_proved_equivalent_in_general': len(k2),
                      'laws_with_a_certified_finite_only_rotation': len({i for i, _ in fo}),
                      'longest_proofs': sorted((r['steps'] or 0 for r in rows), reverse=True)[:5]}, indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda n, t, d: t(a[a.index(n) + 1]) if n in a else d
    {'classes': main_classes, 'summary': summary,
     'run': lambda: run(opt('--jobs', int, 6), opt('--wall', float, 7200.0))}[a[0]]()
