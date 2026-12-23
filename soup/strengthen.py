"""Strengthen: infinite countermodels by completing a stronger theory (PREREGISTRATION.md "Rotations and Settle").

Wenlin Zhang and Haobo Ma's tree models make the open pairs collapse on purpose: x∘x = 0, everything unmatched = 0. The mechanical
version: add one or two simplifying laws S to {A, B}, let E saturate, and let soup.confluence certify the result as a
convergent rewrite system in which the two sides of the goal have different normal forms. Its normal forms are a model
of A, B and S in which L fails, whatever E did. S is either a law of order <= 2 from the list, or one or two laws with a
constant e.

  python3 -m soup.strengthen run [--jobs 6] [--secs 2] [--wall S]      # one line per item: check/strengthen.jsonl
  python3 -m soup.strengthen rotations [same options]                  # check/strengthen_rotations.jsonl
  python3 -m soup.strengthen names [same options]                      # check/strengthen_names.jsonl

names (amendment 3c, a tip from a solver agent): S gives a name to one or two inner terms t of A and B, t = d(e, variables of t).
The dummy constant e keeps E from unfolding the definition again. Items: the census items and the rotation pairs that the first family left open (run it again as `rotations` goes on).
"""
import itertools
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from .data import fof, meta
from .paths import data

TREES = meta['law_trees']
LOG = 'check/strengthen.jsonl'
CONST = [f'{o}({a}) = {b}' for o in 'fg' for a, b in (('X,X', 'e'), ('X,e', 'X'), ('e,X', 'X'), ('X,e', 'e'), ('e,X', 'e'))]
SETTLED = ('407886234:', '471060994:', '461635251:')             # Wenlin Zhang and Haobo Ma's models


def order(t): return 0 if t[0] == 'v' else 1 + order(t[1]) + order(t[2])


def strengthenings():
    c = [f'fof(s0,axiom,! [X] : ({a})).' for a in CONST]
    yield from ([l] for l in c)
    yield from ([a, b.replace('s0', 's1')] for a, b in itertools.combinations(c, 2))
    for i, (L, R) in enumerate(TREES):
        if order(L) + order(R) <= 2: yield [fof(i, 's0', 'axiom')]


def names(it):
    """One or two named inner terms of A and B, or one of them with one constant law."""
    from .data import tptp
    def inner(t): return [] if t[0] == 'v' else [t] + inner(t[1]) + inner(t[2])
    def vs(t): return [t[1]] if t[0] == 'v' else vs(t[1]) + vs(t[2])
    T = list(dict.fromkeys(t for k in ('A', 'B') if k in it for s in TREES[it[k]] for t in inner(s)[1:] if order(t) > 1
                           or len(set(vs(t))) < 2)) + [('f', ('v', 0), ('v', 1)), ('g', ('v', 0), ('v', 1))]
    def law(t, n):
        V = ','.join(dict.fromkeys(tptp(('v', v)) for v in vs(t)))
        return f'fof(s{n},axiom,! [{V}] : ({tptp(t)} = d{n}(e,{V}))).'
    yield from ([law(t, 0)] for t in T)
    yield from ([law(t, 0), law(u, 1)] for t, u in itertools.combinations(T, 2))
    yield from ([law(t, 0), f'fof(s1,axiom,! [X] : ({a})).'] for t in T for a in CONST)


def item(it, secs, stop, family=None):
    from .confluence import check
    base = [fof(it[k], f"a{n}", "axiom") for n, k in enumerate(("A", "B")) if k in it]
    goal = fof(it['L'], 'goal', 'conjecture')
    t0, tried = time.monotonic(), 0
    for S in family(it) if family else strengthenings():
        if time.monotonic() > stop: return {'id': it['id'], 'outcome': 'stopped', 'tried': tried}
        tried += 1
        src = '\n'.join(base + S + [goal]) + '\n'
        c = check(None, None, cpu=secs, src=src)
        if c.get('ok'):
            return {'id': it['id'], 'outcome': 'refuted', 'S': S, 'rules': c['rules'], 'normal_forms':
                    c['goal_normal_forms'], 'tried': tried, 'secs': round(time.monotonic() - t0, 1)}
    return {'id': it['id'], 'outcome': 'open', 'tried': tried, 'secs': round(time.monotonic() - t0, 1)}


def rotation_items():
    """The rotation pairs left open or uncertified and not refuted by the path criterion (notes/rotations_criterion.py)."""
    rows = [json.loads(l) for l in open(data("check/rotations.jsonl"))]
    from .rotations import path, simple
    return [{"id": f"{r['i']}>{r['j']}", "A": r["i"], "L": r["j"]} for r in rows
            if r["outcome"] in ("open", "saturated") and not (simple(path(r["i"])) and path(r["i"]) != path(r["j"]))]


def run(jobs=6, secs=2, wall=7200.0, rotations=False, named=False):
    log = data("check/strengthen_names.jsonl" if named else "check/strengthen_rotations.jsonl" if rotations else LOG)
    if rotations: its = rotation_items()
    elif named:
        left = {r["id"] for r in map(json.loads, open(data("check/strengthen_rotations.jsonl"))) if r["outcome"] == "open"}
        from .pairs_gpu import deep
        census = {r["id"] for r in map(json.loads, open(data(LOG))) if r["outcome"] == "open"}
        its = [it for it in deep.items() if it["id"] in census] + [it for it in rotation_items() if it["id"] in left]
    else:
        from .pairs_gpu import deep
        its = {it["id"]: it for it in deep.items()}
        res = deep.outcomes("pairs/r2b/deep", list(its.values()))
        its = [its[k] for k, v in res.items() if v["outcome"] == "open" and not k.startswith(SETTLED)]
    try: done = {json.loads(l)["id"] for l in open(log) if '"stopped"' not in l}
    except FileNotFoundError: done = set()
    todo = [it for it in its if it["id"] not in done]
    print(f'{len(todo)} items, {sum(1 for _ in strengthenings())} strengthenings' if not named else f'{len(todo)} items', flush=True)
    stop = time.monotonic() + wall
    with open(log, "a") as fh, ThreadPoolExecutor(jobs) as ex:
        for f in as_completed([ex.submit(item, it, secs, stop, names if named else None) for it in todo]):
            r = f.result(); fh.write(json.dumps(r) + '\n'); fh.flush(); print(json.dumps(r)[:300], flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda n, t, d: t(a[a.index(n) + 1]) if n in a else d
    run(opt('--jobs', int, 6), opt('--secs', int, 2), opt("--wall", float, 7200.0), "rotations" in a, "names" in a)
