"""Reach (PREREGISTRATION.md, "Reach"; post hoc, nothing here enters the search): how many theories have a model in a
classical algebra under two term operations of any length, and whether that algebra is structured or weak.

    python -m soup.reach library [--jobs 4]          -> check/reach_library.json, check/reach_clones/, the hash
    python -m soup.reach hash                        -> the library's hash (printed)
    python -m soup.reach run --set controls|null|n2 [--jobs 4] [--wall S]   -> check/reach_<set>.json
    python -m soup.reach prove --set controls|n2 [--jobs 4]                -> tier 2, in the same file

Library (frozen before any target is read). Classes: R2's twelve (soup.interp.ENTRIES) and the ones below, each an
axiom set in its own signature. Members: Mace4 models on 2-6 elements (up to PER per size, SECS per size; whether a
size was exhausted is recorded) and hand-built algebras (S3, Z/4, MO2, the Heyting and MV chains, two non-medial
totally symmetric quasigroups, Lie rings, ...). Members are merged up to isomorphism (n <= 6) across classes of the same
signature; each keeps the list of classes whose axioms it satisfies. Only subdirectly irreducible members are kept.
For each: the binary clone (soup.clone.clo2) and its tier, S (structured) or P/U (weak).

Search, per theory T (as written) and member A: T's one-operation laws prune the candidates for each operation (the
clone's essentially binary operations), then ordered pairs are scanned for the bridge laws with early exit (numba). A
hit (t1, t2) is a model of T on A in which both operations are essentially binary and differ, so T is a fragment of
var(A). Ordered pairs over a transpose-closed clone cover the 8 relabellings. Pass 1 scans the S members, smallest
candidate sets first, and stops at the first hit; pass 2 scans the weak members only when pass 1 found nothing.

Verdicts: A (a model in an S member), B (models only in weak members), C (none found: 'exhausted' when every scan was
complete over a complete clone, 'cut' otherwise). Tier 2, for A: E then Vampire prove each law of T with the terms from
the member's classes' axioms (60 s each); otherwise the hit holds in var(A) only.
"""
import argparse
import hashlib
import itertools
import json
import os
import re
import subprocess
import sys
import time

import numba as nb
import numpy as np

from . import clone as cl
from .paths import data

# ---------------------------------------------------------------- classes beyond R2 (LADR syntax, variables x..v)

LAT = ['j(x,y) = j(y,x)', 'me(x,y) = me(y,x)', 'j(j(x,y),z) = j(x,j(y,z))', 'me(me(x,y),z) = me(x,me(y,z))',
       'j(x,me(x,y)) = x', 'me(x,j(x,y)) = x']
BND = ['j(x,b) = x', 'me(x,t) = x']
DIS = ['me(x,j(y,z)) = j(me(x,y),me(x,z))']
ENTRIES2 = {
    'PS': {'sig': {'me': 2, 'c': 1, 'b': 0},
           'source': 'Frink 1962; Balbes and Horn 1970 (pseudocomplemented semilattices, equational basis)',
           'ax': ['me(x,y) = me(y,x)', 'me(me(x,y),z) = me(x,me(y,z))', 'me(x,x) = x', 'me(x,b) = b',
                  'me(x,c(me(x,y))) = me(x,c(y))', 'me(x,c(b)) = x', 'c(c(b)) = b']},
    'PDL': {'sig': {'j': 2, 'me': 2, 'c': 1, 'b': 0, 't': 0},
            'source': 'Lee 1970; Jipsen: distributive p-algebras',
            'ax': LAT + BND + DIS + ['me(x,c(me(x,y))) = me(x,c(y))', 'me(x,c(b)) = x', 'c(c(b)) = b']},
    'IA': {'sig': {'j': 2, 'me': 2, 'c': 1, 'b': 0, 't': 0, 'bx': 1},
           'source': 'McKinsey and Tarski 1944; Blok 1976 (interior algebras)',
           'ax': LAT + BND + DIS + ['j(x,c(x)) = t', 'me(x,c(x)) = b', 'bx(t) = t', 'me(bx(x),x) = bx(x)',
                                    'bx(bx(x)) = bx(x)', 'bx(me(x,y)) = me(bx(x),bx(y))']},
    'OL': {'sig': {'j': 2, 'me': 2, 'c': 1, 'b': 0, 't': 0},
           'source': 'Jipsen: ortholattices; Kalmbach 1983',
           'ax': LAT + BND + ['c(c(x)) = x', 'j(x,c(x)) = t', 'me(x,c(x)) = b', 'c(j(x,y)) = me(c(x),c(y))']},
    'DM': {'sig': {'j': 2, 'me': 2, 'c': 1, 'b': 0, 't': 0},
           'source': 'Jipsen: De Morgan algebras',
           'ax': LAT + BND + DIS + ['c(c(x)) = x', 'c(j(x,y)) = me(c(x),c(y))']},
    'KL': {'sig': {'j': 2, 'me': 2, 'c': 1, 'b': 0, 't': 0},
           'source': 'Jipsen: Kleene algebras (De Morgan algebras with x ^ x\' <= y v y\')',
           'ax': LAT + BND + DIS + ['c(c(x)) = x', 'c(j(x,y)) = me(c(x),c(y))',
                                    'me(x,c(x)) = me(me(x,c(x)),j(y,c(y)))']},
    'MV': {'sig': {'p': 2, 'g': 1, 'k': 0},
           'source': 'Chang 1958; Jipsen: MV-algebras',
           'ax': ['p(p(x,y),z) = p(x,p(y,z))', 'p(x,y) = p(y,x)', 'p(x,k) = x', 'g(g(x)) = x', 'p(x,g(k)) = g(k)',
                  'p(g(p(g(x),y)),y) = p(g(p(g(y),x)),x)']},
    'TSQ': {'sig': {'m': 2}, 'source': 'Bruck 1944, 1958 (totally symmetric quasigroups)',
            'ax': ['m(x,y) = m(y,x)', 'm(x,m(x,y)) = y']},
    'STS': {'sig': {'m': 2}, 'source': 'Steiner quasigroups (idempotent totally symmetric quasigroups)',
            'ax': ['m(x,y) = m(y,x)', 'm(x,m(x,y)) = y', 'm(x,x) = x']},
    'C3R': {'sig': {'a': 2, 'n': 1, 'k': 0, 'm': 2, 'o': 0}, 'source': 'commutative rings with 1 and 3x = 0',
            'ax': ['a(a(x,y),z) = a(x,a(y,z))', 'a(x,y) = a(y,x)', 'a(k,x) = x', 'a(n(x),x) = k',
                   'm(m(x,y),z) = m(x,m(y,z))', 'm(o,x) = x', 'm(x,y) = m(y,x)', 'm(x,a(y,z)) = a(m(x,y),m(x,z))',
                   'a(a(x,x),x) = k']},
    'LIE': {'sig': {'a': 2, 'n': 1, 'k': 0, 'br': 2}, 'source': 'Lie rings (an abelian group with an alternating '
            'biadditive bracket satisfying Jacobi)',
            'ax': ['a(a(x,y),z) = a(x,a(y,z))', 'a(x,y) = a(y,x)', 'a(k,x) = x', 'a(n(x),x) = k', 'br(x,x) = k',
                   'br(a(x,y),z) = a(br(x,z),br(y,z))', 'br(x,a(y,z)) = a(br(x,y),br(x,z))',
                   'a(a(br(x,br(y,z)),br(y,br(z,x))),br(z,br(x,y))) = k']},
}


def classes():
    from .interp import ENTRIES
    return {**ENTRIES, **ENTRIES2}


# most specific first: a member's primary class is the first of its classes in this order
SPECIFIC = ['BR', 'C3R', 'CR', 'R', 'AG', 'G', 'BA', 'IA', 'PDL', 'KL', 'DM', 'OL', 'DL', 'HA', 'Hp', 'MV', 'PS',
            'STS', 'TSQ', 'Qd', 'Rk', 'Qg', 'LIE']
PER, SECS, SIZES, MAX_SI = 200, 60, range(2, 7), 20      # Mace4 per size (R2's 200), at most 20 SI members per class and size
CAP, CLO_WALL, CLO_WALL_HAND, POL_WALL = 1 << 17, 60, 600, 30    # closure wall: Mace4 members, hand-built ones
THEOREM = {'field': 'finite field (quasi-primal)', 'mv': 'MV chain (semi-primal)'}

# ---------------------------------------------------------------- equations on tables

def parse(s):
    """'me(x,c(y))' -> ('me', 'x', ('c', 'y')); variables x..v stay strings, constants become 1-tuples."""
    s = s.replace(' ', '')
    pos = 0
    def term():
        nonlocal pos
        m = re.match(r'[a-z][a-z0-9_]*', s[pos:])
        name = m.group(0); pos += len(name)
        if pos < len(s) and s[pos] == '(':
            pos += 1; args = [term()]
            while s[pos] == ',': pos += 1; args.append(term())
            assert s[pos] == ')'; pos += 1
            return (name,) + tuple(args)
        return name if name in ('x', 'y', 'z', 'w', 'u', 'v') else (name,)
    L, R = s.split('=')
    s, pos = L, 0; tl = term()
    s, pos = R, 0; tr = term()
    return tl, tr


def satisfies(M, eq):
    """Does the equation (LADR string) hold in member M?"""
    L, R = parse(eq)
    vs = sorted({v for t in (L, R) for v in _vars(t)})
    n = M['n']
    grid = np.indices((n,) * len(vs)).reshape(len(vs), -1) if vs else np.zeros((0, 1), np.int64)
    env = {v: grid[k] for k, v in enumerate(vs)}
    def ev(t):
        if isinstance(t, str): return env[t]
        ar, tab = M['ops'][t[0]]
        if ar == 0: return np.full(grid.shape[1], int(tab))
        if ar == 1: return np.asarray(tab)[ev(t[1])]
        return np.asarray(tab)[ev(t[1]), ev(t[2])]
    return bool(np.array_equal(ev(L), ev(R)))


def _vars(t):
    return {t} if isinstance(t, str) else set().union(*[_vars(a) for a in t[1:]]) if len(t) > 1 else set()


# ---------------------------------------------------------------- hand-built members

R_ = range


def member(name, n, ops, note=''):
    return {'name': name, 'n': n, 'ops': {s: (ar, (int(t) if ar == 0 else np.asarray(t, np.int64))) for s, (ar, t) in
                                          ops.items()}, 'note': note}


def _ring(name, n, add, mul, zero=0, one=1, note=''):
    neg = [next(b for b in R_(n) if add[a][b] == zero) for a in R_(n)]
    return member(name, n, {'a': (2, add), 'n': (1, neg), 'k': (0, zero), 'm': (2, mul), 'o': (0, one)}, note)


def _zn(n):
    return _ring(f'Z/{n}', n, [[(a + b) % n for b in R_(n)] for a in R_(n)], [[(a * b) % n for b in R_(n)] for a in R_(n)])


def _gf9():
    """F9 = F3[i]/(i^2 + 1), elements a + b i as 3a + b."""
    els = [(a, b) for a in R_(3) for b in R_(3)]; idx = {e: k for k, e in enumerate(els)}
    add = [[idx[((p[0] + q[0]) % 3, (p[1] + q[1]) % 3)] for q in els] for p in els]
    mul = [[idx[((p[0] * q[0] - p[1] * q[1]) % 3, (p[0] * q[1] + p[1] * q[0]) % 3)] for q in els] for p in els]
    return _ring('F9', 9, add, mul, idx[(0, 0)], idx[(1, 0)])


def _dual(p):
    """F_p[e]/(e^2), elements a + b e as p a + b."""
    els = [(a, b) for a in R_(p) for b in R_(p)]; idx = {e: k for k, e in enumerate(els)}
    add = [[idx[((x[0] + y[0]) % p, (x[1] + y[1]) % p)] for y in els] for x in els]
    mul = [[idx[((x[0] * y[0]) % p, (x[0] * y[1] + x[1] * y[0]) % p)] for y in els] for x in els]
    return _ring(f'F{p}[e]', p * p, add, mul, idx[(0, 0)], idx[(1, 0)])


def _group(name, els, mul):
    idx = {e: i for i, e in enumerate(els)}; n = len(els)
    m = [[idx[mul(a, b)] for b in els] for a in els]
    e = next(i for i in R_(n) if all(m[i][j] == j for j in R_(n)))
    inv = [next(j for j in R_(n) if m[i][j] == e) for i in R_(n)]
    return member(name, n, {'m': (2, m), 'i': (1, inv), 'e': (0, e)})


def _lattice(n, leq):
    up = lambda x, y: [z for z in R_(n) if leq(x, z) and leq(y, z)]
    dn = lambda x, y: [z for z in R_(n) if leq(z, x) and leq(z, y)]
    J = [[next(z for z in up(x, y) if all(leq(z, w) for w in up(x, y))) for y in R_(n)] for x in R_(n)]
    Mt = [[next(z for z in dn(x, y) if all(leq(w, z) for w in dn(x, y))) for y in R_(n)] for x in R_(n)]
    return J, Mt


def hand_built():
    from .mark import _perm_group, _quaternion_group, lie_rings
    out = []
    # rings
    for k in (4, 8, 9): out.append(_zn(k))
    out += [_dual(2), _dual(3), _gf9()]
    # groups
    for name, gens in (('S3', [(1, 0, 2), (1, 2, 0)]), ('D4', [(1, 2, 3, 0), (0, 3, 2, 1)]),
                       ('D5', [(1, 2, 3, 4, 0), (0, 4, 3, 2, 1)]), ('A4', [(1, 2, 0, 3), (1, 0, 3, 2)])):
        out.append(_group(name, *_perm_group(gens)))
    out.append(_group('Q8', *_quaternion_group()))
    # chains: Heyting (H3, H4), p-semilattice and p-algebra 3-chain, Kleene K3, MV chains L3..L6
    for k in (3, 4):
        J = [[max(x, y) for y in R_(k)] for x in R_(k)]; Mt = [[min(x, y) for y in R_(k)] for x in R_(k)]
        out.append(member(f'H{k}', k, {'j': (2, J), 'me': (2, Mt), 'h': (2, [[k - 1 if x <= y else y for y in R_(k)]
                                                                             for x in R_(k)]),
                                       'b': (0, 0), 't': (0, k - 1)}))
    out.append(member('PS3', 3, {'me': (2, [[min(x, y) for y in R_(3)] for x in R_(3)]), 'c': (1, [2, 0, 0]),
                                 'b': (0, 0)}))
    J3 = [[max(x, y) for y in R_(3)] for x in R_(3)]; M3 = [[min(x, y) for y in R_(3)] for x in R_(3)]
    out.append(member('PDL3', 3, {'j': (2, J3), 'me': (2, M3), 'c': (1, [2, 0, 0]), 'b': (0, 0), 't': (0, 2)}))
    out.append(member('K3', 3, {'j': (2, J3), 'me': (2, M3), 'c': (1, [2, 1, 0]), 'b': (0, 0), 't': (0, 2)}))
    for k in range(3, 7):
        out.append(member(f'L{k}', k, {'p': (2, [[min(k - 1, x + y) for y in R_(k)] for x in R_(k)]),
                                       'g': (1, [k - 1 - x for x in R_(k)]), 'k': (0, 0)}, 'mv'))
    # 2^2 (+) 1: the Boolean square with a new top, as a Heyting algebra; 0, a, b, 1', 1 as 0..4
    leq5 = lambda x, y: x == y or x == 0 or y == 4 or (y == 3 and x in (1, 2))
    J, Mt = _lattice(5, leq5)
    imp = [[max((z for z in R_(5) if leq5(Mt[x][z], y)), key=lambda z: sum(leq5(w, z) for w in R_(5)))
            for y in R_(5)] for x in R_(5)]
    out.append(member('B2+1', 5, {'j': (2, J), 'me': (2, Mt), 'h': (2, imp), 'b': (0, 0), 't': (0, 4)}))
    # ortholattices: MO2 (0, a, a', b, b', 1) and O6, the benzene ring (0 < a < b < 1, 0 < b' < a' < 1)
    leqM = lambda x, y: x == y or x == 0 or y == 5
    J, Mt = _lattice(6, leqM)
    out.append(member('MO2', 6, {'j': (2, J), 'me': (2, Mt), 'c': (1, [5, 2, 1, 4, 3, 0]), 'b': (0, 0), 't': (0, 5)}))
    chain = {(1, 2), (4, 3)}                                     # a < b, b' < a' with a=1, b=2, a'=3, b'=4
    leqO = lambda x, y: x == y or x == 0 or y == 5 or (x, y) in chain
    J, Mt = _lattice(6, leqO)
    out.append(member('O6', 6, {'j': (2, J), 'me': (2, Mt), 'c': (1, [5, 3, 4, 1, 2, 0]), 'b': (0, 0), 't': (0, 5)}))
    # the interior algebra of the Sierpinski space: subsets of {p, q} as bitmasks (1 = {p} is open)
    out.append(member('Sierpinski', 4, {'j': (2, [[x | y for y in R_(4)] for x in R_(4)]),
                                        'me': (2, [[x & y for y in R_(4)] for x in R_(4)]),
                                        'c': (1, [3 - x for x in R_(4)]), 'b': (0, 0), 't': (0, 3),
                                        'bx': (1, [0, 1, 0, 3])}))
    # the 4-element De Morgan algebra: the Boolean square 0 < a, b < 1 with a' = a, b' = b
    leqD = lambda x, y: x == y or x == 0 or y == 3
    J, Mt = _lattice(4, leqD)
    out.append(member('DM4', 4, {'j': (2, J), 'me': (2, Mt), 'c': (1, [3, 1, 2, 0]), 'b': (0, 0), 't': (0, 3)}))
    # two non-medial totally symmetric quasigroups (notes/blind12_si_t10_t12.out)
    out.append(member('TSQ6', 6, {'m': (2, [[0, 1, 3, 2, 5, 4], [1, 0, 4, 5, 2, 3], [3, 4, 2, 0, 1, 5],
                                           [2, 5, 0, 4, 3, 1], [5, 2, 1, 3, 4, 0], [4, 3, 5, 1, 0, 2]])}))
    out.append(member('TSQ7', 7, {'m': (2, [[0, 2, 1, 4, 3, 6, 5], [2, 1, 0, 5, 6, 3, 4], [1, 0, 3, 2, 5, 4, 6],
                                           [4, 5, 2, 6, 0, 1, 3], [3, 6, 5, 0, 4, 2, 1], [6, 3, 4, 1, 2, 5, 0],
                                           [5, 4, 6, 3, 1, 0, 2]])}))
    # Lie rings (soup.mark): + and the bracket, with negation and 0
    for name, (F, G) in lie_rings().items():
        n = len(F); z = next(i for i in R_(n) if all(F[i][j] == j for j in R_(n)))
        neg = [next(b for b in R_(n) if F[a][b] == z) for a in R_(n)]
        out.append(member(name, n, {'a': (2, F), 'n': (1, neg), 'k': (0, z), 'br': (2, G)}))
    return out


def _is_field(M):
    if not cl.is_comm_ring(M): return False
    m = np.asarray(M['ops']['m'][1]); z = M['ops']['k'][1]; o = M['ops']['o'][1]
    return all(any(m[a, b] == o for b in range(M['n'])) for a in range(M['n']) if a != z)


# ---------------------------------------------------------------- the library

def _sig(M):
    return tuple(sorted((s, ar) for s, (ar, _) in M['ops'].items()))


def _cpath(name, ext):
    """A member's clone file: its name with every character outside [A-Za-z0-9.+-] replaced by '_'."""
    return data('check', 'reach_clones', re.sub(r'[^A-Za-z0-9.+-]', '_', name) + '.' + ext)


def canon(M):
    """A canonical form up to isomorphism (n <= 6: the least relabelling; larger: the tables as given)."""
    n = M['n']; perms = itertools.permutations(range(n)) if n <= 6 else [tuple(range(n))]
    best = None
    items = sorted(M['ops'].items())
    for p in perms:
        p = np.array(p, np.int64)
        parts = []
        for s, (ar, T) in items:
            if ar == 0: parts.append(bytes([int(p[int(T)])]))
            elif ar == 1:
                U = np.empty(n, np.int64); U[p] = p[np.asarray(T)]; parts.append(U.astype(np.uint8).tobytes())
            else:
                U = np.empty((n, n), np.int64); U[np.ix_(p, p)] = p[np.asarray(T)]; parts.append(U.astype(np.uint8).tobytes())
        b = b''.join(parts)
        if best is None or b < best: best = b
    return (n, _sig(M), best)


def _from_mace(cls, n, Mdict):
    sig = classes()[cls]['sig']
    return member(f'{cls}{n}', n, {s: (sig[s], Mdict[s]) for s in sig})


def build_library(jobs=4):
    from concurrent.futures import ThreadPoolExecutor
    from .interp import models
    CL = classes()
    t0 = time.time()
    report = {}
    def mace(c):
        rep = {}
        Ms = models(CL[c], sizes=SIZES, per=PER, secs=SECS, report=rep)
        return c, [(_from_mace(c, n, M)) for n, M in Ms], rep
    with ThreadPoolExecutor(jobs) as ex:
        got = list(ex.map(mace, list(CL)))
    print(f'mace4: {sum(len(g[1]) for g in got)} models ({time.time() - t0:.0f} s)', flush=True)
    # merge up to isomorphism, hand-built ones first (they keep their names)
    pool = {}
    for M in hand_built():
        key = canon(M); assert key not in pool, M['name']; pool[key] = dict(M, source='hand-built')
    for c, Ms, rep in got:
        report[c] = rep
        for M in Ms:
            key = canon(M)
            if key not in pool: pool[key] = dict(M, source='mace4')
    print(f'distinct algebras: {len(pool)} ({time.time() - t0:.0f} s)', flush=True)
    # classes per algebra (same signature, axioms hold), SI, names
    lib = []
    counter = {}
    for key, M in sorted(pool.items(), key=lambda kv: (kv[1]['source'] != 'hand-built', kv[1]['n'], kv[0])):
        cls = [c for c in SPECIFIC if dict(CL[c]['sig']) == dict((s, ar) for s, (ar, _) in M['ops'].items())
               and all(satisfies(M, e) for e in CL[c]['ax'])]
        if M['source'] == 'hand-built': assert cls, (M['name'], 'satisfies no class')
        if not cls: continue
        ncong, is_si = cl.si(M)
        if not is_si: continue
        if M['source'] == 'mace4':
            if counter.get((cls[0], M['n']), 0) >= MAX_SI: continue       # in canonical order, so deterministic
            counter[(cls[0], M['n'])] = counter.get((cls[0], M['n']), 0) + 1
            M['name'] = f"{cls[0]}{M['n']}.{counter[(cls[0], M['n'])]}"
        lib.append(dict(M, classes=cls, congruences=ncong))
    print(f'subdirectly irreducible members: {len(lib)} ({time.time() - t0:.0f} s)', flush=True)
    # clones and tiers
    os.makedirs(data('check', 'reach_clones'), exist_ok=True)
    def one(M):
        t = time.time()
        C = cl.clo2(M, cap=CAP, wall=CLO_WALL_HAND if M['source'] == 'hand-built' else CLO_WALL)
        thm = THEOREM['field'] if _is_field(M) else THEOREM['mv'] if M.get('note') == 'mv' or M['classes'][0] == 'MV' else None
        ti, why = cl.tier(M, C, theorem=thm, wall=POL_WALL)
        T = C.array(); eb = cl.essbin_rows(T, M['n'])
        np.savez_compressed(_cpath(M['name'], 'npz'), tables=T, essbin=eb,
                            depth=np.array(C.depth, np.int32))
        json.dump([list(p) for p in C.parent], open(_cpath(M['name'], 'parents.json'), 'w'))
        return {'clone': len(T), 'essbin': int(eb.sum()), 'complete': C.complete, 'depth': C.depth_done,
                'method': C.method, 'tier': ti, 'why': why, 'secs': round(time.time() - t, 1)}
    with ThreadPoolExecutor(jobs) as ex:
        infos = list(ex.map(one, lib))
    out = {'built': time.strftime('%d %b %Y, %H:%M UTC', time.gmtime()), 'mace4': report,
           'params': {'per': PER, 'secs': SECS, 'sizes': list(SIZES), 'max_si': MAX_SI, 'cap': CAP,
                      'clo_wall': CLO_WALL, 'clo_wall_hand': CLO_WALL_HAND,
                      'pol_wall': POL_WALL},
           'classes': {c: {k: v for k, v in CL[c].items()} for c in SPECIFIC}, 'members': []}
    for M, info in zip(lib, infos):
        out['members'].append({'name': M['name'], 'n': M['n'], 'source': M['source'], 'classes': M['classes'],
                               'congruences': M['congruences'], 'note': M.get('note', ''),
                               'ops': {s: [ar, (t if ar == 0 else np.asarray(t).tolist())]
                                       for s, (ar, t) in M['ops'].items()}, **info})
        print(f"  {M['name']:14s} n={M['n']} {M['classes'][0]:4s} clone {info['clone']:6d} "
              f"({info['method']}, complete {info['complete']}) tier {info['tier']} {info['secs']} s", flush=True)
    json.dump(out, open(data('check', 'reach_library.json'), 'w'), indent=1)
    print(f'library: {len(lib)} members, tiers {_count(out)} ({time.time() - t0:.0f} s); hash {library_hash()}', flush=True)
    return out


def _count(lib):
    c = {}
    for m in lib['members']: c[m['tier']] = c.get(m['tier'], 0) + 1
    return c


def library_hash():
    h = hashlib.sha256()
    lib = json.load(open(data('check', 'reach_library.json')))
    for m in lib['members']:
        h.update(json.dumps({k: m[k] for k in ('name', 'n', 'classes', 'ops', 'tier')}, sort_keys=True).encode())
        z = np.load(_cpath(m['name'], 'npz'))
        h.update(z['tables'].tobytes())
    return h.hexdigest()


def load_library():
    lib = json.load(open(data('check', 'reach_library.json')))
    for m in lib['members']:
        m['ops'] = {s: (ar, (t if ar == 0 else np.asarray(t, np.int64))) for s, (ar, t) in m['ops'].items()}
    return lib


# ---------------------------------------------------------------- the search

@nb.njit(cache=True)
def _law_ok(prog, lo, mid, hi, v, F, G, n, assign):
    from_ = 0
    total = n ** v
    for c in range(total):
        r = (c * 1000003 + 7) % total                       # a fixed permutation of the instances
        for t in range(v):
            assign[t] = r % n; r //= n
        a = _run(prog, lo, mid, assign, F, G)
        b = _run(prog, mid, hi, assign, F, G)
        if a != b: return False
    return True


@nb.njit(cache=True)
def _run(prog, a, b, assign, F, G):
    stack = np.empty(16, np.int64); sp = 0
    for k in range(a, b):
        tok = prog[k]
        if tok < 10:
            stack[sp] = assign[tok]; sp += 1
        else:
            y = stack[sp - 1]; x = stack[sp - 2]; sp -= 1
            stack[sp - 1] = F[x, y] if tok == 10 else G[x, y]
    return stack[0]


@nb.njit(cache=True)
def _single(prog, lo, mid, hi, nv, C, n):
    """For each table C[k]: do all the given laws hold with F = G = C[k]? (one-operation laws)"""
    out = np.ones(C.shape[0], np.bool_)
    assign = np.zeros(8, np.int64)
    for k in range(C.shape[0]):
        for l in range(lo.shape[0]):
            if not _law_ok(prog, lo[l], mid[l], hi[l], nv[l], C[k], C[k], n, assign):
                out[k] = False; break
    return out


@nb.njit(cache=True)
def _pairs(prog, lo, mid, hi, nv, C1, C2, n, i0, i1, res):
    """The first (i, j), i in [i0, i1), with C1[i] != C2[j] and every given law true in (C1[i], C2[j]); res <- (i, j)."""
    assign = np.zeros(8, np.int64)
    for i in range(i0, i1):
        F = C1[i]
        for j in range(C2.shape[0]):
            G = C2[j]
            same = True
            for a in range(n):
                for b in range(n):
                    if F[a, b] != G[a, b]:
                        same = False; break
                if not same: break
            if same: continue
            ok = True
            for l in range(lo.shape[0]):
                if not _law_ok(prog, lo[l], mid[l], hi[l], nv[l], F, G, n, assign):
                    ok = False; break
            if ok:
                res[0] = i; res[1] = j; return True
    return False


def law_parts(T):
    """T's laws as compiled programs, split into ·-only, ∘-only and bridges (fewest variables first)."""
    from .core import _prog, _lo, _mid, _hi, _nv
    parts = {'f': [], 'g': [], 'fg': []}
    for t in T:
        toks = set(_prog[_lo[t]:_hi[t]].tolist())
        parts['fg' if {10, 11} <= toks else 'f' if 10 in toks else 'g' if 11 in toks else 'fg'].append(t)
    out = {}
    for k, L in parts.items():
        L = sorted(L, key=lambda t: _nv[t])
        out[k] = (np.array([_lo[t] for t in L], np.int64), np.array([_mid[t] for t in L], np.int64),
                  np.array([_hi[t] for t in L], np.int64), np.array([_nv[t] for t in L], np.int64))
    return _prog, out


def _clone(name):
    z = np.load(_cpath(name, 'npz'))
    return z['tables'], z['essbin']


def _term(name, i):
    par = json.load(open(_cpath(name, 'parents.json')))
    C = cl.Clo(0)
    def fix(p):                                          # json turns ('sum', i, ('mono', a, b)) into nested lists
        return tuple(fix(x) if isinstance(x, list) else x for x in p)
    C.parent = [fix(p) for p in par]
    return cl.term(C, i)


def search(T, lib, budget):
    """budget: {'member': s, 'class': s, 'theory': s}."""
    from .interp import show
    prog, P = law_parts(T)
    t0 = time.time()
    mems = [m for m in lib['members']]
    S = sorted([m for m in mems if m['tier'] == 'S'], key=lambda m: (m['essbin'], m['n']))
    W = sorted([m for m in mems if m['tier'] != 'S'], key=lambda m: (m['essbin'], m['n']))
    hits, scans = [], []
    spent = {}
    for pas, group in ((1, S), (2, W)):
        if hits: break
        for m in group:
            cls = m['classes'][0]
            if time.time() - t0 > budget['theory']:
                scans.append({'member': m['name'], 'pass': pas, 'complete': False, 'why': 'theory budget'}); continue
            if spent.get(cls, 0) > budget['class']:
                scans.append({'member': m['name'], 'pass': pas, 'complete': False, 'why': 'class budget'}); continue
            ts = time.time()
            Tb, eb = _clone(m['name'])
            n = m['n']; idx = np.flatnonzero(eb)
            Cm = Tb[idx].astype(np.int64).reshape(-1, n, n)
            k1 = np.flatnonzero(_single(prog, *P['f'], Cm, n)) if len(P['f'][0]) else np.arange(len(Cm))
            k2 = np.flatnonzero(_single(prog, *P['g'], Cm, n)) if len(P['g'][0]) else np.arange(len(Cm))
            C1, C2 = np.ascontiguousarray(Cm[k1]), np.ascontiguousarray(Cm[k2])
            res = np.full(2, -1, np.int64)
            i, step, found, complete = 0, 1, False, True
            deadline = ts + budget['member']
            while i < len(C1):
                if time.time() > deadline or time.time() - t0 > budget['theory']: complete = False; break
                a = time.time()
                if _pairs(prog, *P['fg'], C1, C2, n, i, min(i + step, len(C1)), res): found = True; break
                i = min(i + step, len(C1))
                if time.time() - a < 0.2: step *= 2
            el = time.time() - ts
            spent[cls] = spent.get(cls, 0) + el
            sc = {'member': m['name'], 'pass': pas, 'complete': complete or found, 'pairs': int(len(C1)) * int(len(C2)),
                  'first_done': int(i), 'secs': round(el, 2), 'prefix': not m['complete']}
            scans.append(sc)
            if found:
                r1, r2 = int(idx[k1[res[0]]]), int(idx[k2[res[1]]])
                t1, t2 = _term(m['name'], r1), _term(m['name'], r2)
                F, G = Tb[r1].reshape(n, n).astype(np.int64), Tb[r2].reshape(n, n).astype(np.int64)
                hits.append({'member': m['name'], 'classes': m['classes'], 'tier': m['tier'], 'n': n, 'pass': pas,
                             't1': show(t1), 't2': show(t2), 'F': F.tolist(), 'G': G.tolist()})
                break
    if any(h['tier'] == 'S' for h in hits): verdict = 'A'
    elif hits: verdict = 'B'
    else:
        exhausted = all(s['complete'] and not s.get('prefix') for s in scans) and len(scans) == len(mems)
        verdict = 'C exhausted' if exhausted else 'C cut'
    return {'verdict': verdict, 'hits': hits, 'scans': scans, 'secs': round(time.time() - t0, 1)}


# ---------------------------------------------------------------- the sets

BLIND12_FINITE = ['1238c063', 'd0e963d9', '3818b88f', 'd14ced44', '1f430506', '97a7dfcf', 'bc43fd42', '742cc445',
                  'de0c0cf3']
EARLIER = ['a9295908', 'e1d5daf1']


def theory_set(name):
    """[(key, T)]: 'controls' (16), 'null' (T3's 120 random theories), 'n2' (N2's 77 at level 7)."""
    from .mark import theory_sets
    if name == 'null':
        cal = json.load(open(data('calib_t3.json')))
        return [(f'random:{i}', sorted(c['T'])) for i, c in enumerate(cal) if c.get('kind') == 'null']
    if name == 'n2': return [(k, sorted(T)) for k, T in theory_sets()['n2_level7']]
    cands = json.load(open(data('check', 'candidates.json')))
    full = lambda s: next(c for c in cands if c['key'].startswith(s))
    out = [(full(s)['key'], sorted(full(s)['T'])) for s in BLIND12_FINITE + EARLIER]
    out += [(k, sorted(T)) for k, T in theory_sets()['c3_level7']]
    return out


BUDGET = {'member': 10, 'class': 60, 'theory': 600}


def run(setname, jobs, wall):
    lib_hash = library_hash()
    items = theory_set(setname)
    path = data('check', f'reach_{setname}.json')
    out = json.load(open(path)) if path.exists() else {'set': setname, 'library': lib_hash, 'budget': BUDGET,
                                                       'theories': {}}
    assert out['library'] == lib_hash, 'the library changed since this set started'
    todo = [(k, T) for k, T in items if k not in out['theories']]
    t0 = time.time()
    running = {}
    def start(k, T):
        tmp = data('check', f'reach_tmp_{abs(hash(k)) % 10**12}.json')
        err = open(str(tmp) + '.err', 'w')
        p = subprocess.Popen([sys.executable, '-m', 'soup.reach', 'one', '--T', ','.join(map(str, T)),
                              '--out', str(tmp)], stdout=subprocess.DEVNULL, stderr=err)
        running[k] = (p, tmp, T, time.time())
    while todo or running:
        while todo and len(running) < jobs and time.time() - t0 < wall:
            start(*todo.pop(0))
        if not running: break
        time.sleep(1)
        for k in list(running):
            p, tmp, T, ts = running[k]
            if p.poll() is None: continue
            del running[k]
            errtxt = open(str(tmp) + '.err').read() if os.path.exists(str(tmp) + '.err') else ''
            if p.returncode == 0 and os.path.exists(tmp):
                r = json.load(open(tmp)); os.remove(tmp)
            else:
                r = {'verdict': 'crashed', 'returncode': p.returncode, 'stderr': errtxt[-2000:]}
            if os.path.exists(str(tmp) + '.err'): os.remove(str(tmp) + '.err')
            r['T'] = T
            out['theories'][k] = r
            json.dump(out, open(path, 'w'), indent=1)
            h = r.get('hits') or [{}]
            print(f"  {k[:12]:12s} {r['verdict']:12s} {h[0].get('member', '')} {h[0].get('t1', '')} | "
                  f"{h[0].get('t2', '')} ({r.get('secs')} s)", flush=True)
    left = [k for k, _ in items if k not in out['theories']]
    out['not_run'] = left
    json.dump(out, open(path, 'w'), indent=1)
    vc = {}
    for r in out['theories'].values(): vc[r['verdict']] = vc.get(r['verdict'], 0) + 1
    print(f'{setname}: {len(out["theories"])} of {len(items)} done, verdicts {vc}, not run {len(left)}', flush=True)


def one(T, outfile):
    lib = load_library()
    r = search(T, lib, BUDGET)
    json.dump(r, open(outfile, 'w'))


def prove(setname, jobs):
    """Tier 2: for verdict A, E then Vampire on every law of T with the hit's terms, from each class of the member."""
    from concurrent.futures import ThreadPoolExecutor
    from .data import TREES
    from .interp import translate, prove as iprove
    CL = classes()
    path = data('check', f'reach_{setname}.json')
    out = json.load(open(path))
    jobs_ = []
    for k, r in out['theories'].items():
        if r['verdict'] != 'A' or 'tier2' in r: continue
        h = next(h for h in r['hits'] if h['tier'] == 'S')
        jobs_.append((k, r, h))
    def parse_term(s):
        return parse(f'{s} = x')[0]
    def job(item):
        k, r, h = item
        t1, t2 = parse_term(h['t1']), parse_term(h['t2'])
        res = []
        for c in h['classes']:
            laws, keep = [], []
            for t in r['T']:
                goal = translate(TREES[t], t1, t2)
                laws.append(iprove(CL[c], goal, 60, keep=keep))
            res.append({'class': c, 'proved': laws, 'all': all(laws), 'prover_output': keep})
            if all(laws): break
        return k, res
    with ThreadPoolExecutor(jobs) as ex:
        for k, res in ex.map(job, jobs_):
            out['theories'][k]['tier2'] = res
            json.dump(out, open(path, 'w'), indent=1)
            print(f"  {k[:12]}: {[(x['class'], x['all']) for x in res]}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['library', 'hash', 'run', 'one', 'prove'])
    ap.add_argument('--set', choices=['controls', 'null', 'n2'])
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--wall', type=int, default=43_200)
    ap.add_argument('--T'); ap.add_argument('--out')
    a = ap.parse_args()
    if a.cmd == 'library': build_library(a.jobs)
    elif a.cmd == 'hash': print(library_hash())
    elif a.cmd == 'run': run(a.set, a.jobs, a.wall)
    elif a.cmd == 'one': one([int(x) for x in a.T.split(',')], a.out)
    elif a.cmd == 'prove': prove(a.set, a.jobs)


if __name__ == '__main__':
    main()
