"""Tree models by completion (20 Dec 2026, exploratory): an infinite model of a few equations, without a prover.

Give a name to some inner terms t of the equations, t = d(variables of t), where d is a new symbol (a tree label), possibly forgetting some of the variables. Complete
the system by Knuth-Bendix under a lexicographic path order (LPO), over all choices of terms and precedences. If it closes,
`certify` checks the result on its own, whatever completion did: every rule decreases in the LPO (so rewriting stops), every
critical pair joins (so normal forms are unique), and both sides of every equation have the same normal form. Then the
normal forms are a model of the equations, and two different variables stay different. soup.confluence does the same for E's
saturations, but only when every rule makes terms shorter.
"""
import itertools
import time

from .confluence import critical_pairs, match, normal, positions, size, subst, tvars

OPS = ('f', 'g')


def term(t): return ('v', 'XYZWUV'[t[1]]) if t[0] == 'v' else (t[0], (term(t[1]), term(t[2])))


def lpo(s, t, prec):
    """s > t in the lexicographic path order with precedence prec (a dict of distinct numbers)."""
    if t[0] == 'v': return s != t and t[1] in tvars(s)
    if s[0] == 'v': return False
    if any(a == t or lpo(a, t, prec) for a in s[1]): return True
    if not all(lpo(s, b, prec) for b in t[1]): return False
    if s[0] != t[0]: return prec[s[0]] > prec[t[0]]
    for a, b in zip(s[1], t[1]):
        if a != b: return lpo(a, b, prec)
    return False


def canon(l, r):
    names = {}
    for _, u in itertools.chain(positions(l), positions(r)):
        if u[0] == 'v': names.setdefault(u[1], ('v', f'V{len(names)}'))
    return subst(l, names), subst(r, names)


def complete(eqs, prec, rules=30, steps=400, big=40):
    """Knuth-Bendix completion; the rules, or None if an equation cannot be oriented or a limit is reached."""
    R, E = [], [canon(*e) for e in eqs]
    for _ in range(steps):
        if not E: return R
        E.sort(key=lambda e: size(e[0]) + size(e[1]))
        l, r = E.pop(0); l, r = normal(l, R), normal(r, R)
        if l == r: continue
        if size(l) + size(r) > big: return None
        if not lpo(l, r, prec): l, r = r, l
        if not lpo(l, r, prec): return None
        new = canon(l, r); keep = []
        for a, b in R:
            if any(u[0] != 'v' and match(new[0], u, {}) is not None for _, u in positions(a)): E.append((a, b))
            else: keep.append((a, b))
        R = keep + [new]
        R = [(a, normal(b, R)) for a, b in R]
        if len(R) > rules: return None
        fresh = critical_pairs_with(new, R)
        E += [canon(a, b) for a, b in fresh if normal(a, R) != normal(b, R)]
    return None


def critical_pairs_with(new, R):
    for q in R:
        for a, b in critical_pairs([new, q] if q != new else [new]): yield a, b


def certify(eqs, R, prec):
    """The three checks of the docstring; True or the reason of the failure."""
    if any(l[0] == 'v' or not lpo(l, r, prec) for l, r in R): return 'a rule does not decrease'
    if any(normal(a, R) != normal(b, R) for a, b in critical_pairs(R)): return 'a critical pair does not join'
    if any(normal(a, R) != normal(b, R) for a, b in eqs): return 'an equation does not hold'
    return True


def inner(t): return [] if t[0] == 'v' else [t] + [u for a in t[1] for u in inner(a)]


def labels(T):
    """Names for the terms T: each label keeps all the variables of its term, or forgets some of them (fewest first)."""
    V = [sorted(tvars(t)) for t in T]
    keep = [[c for n in range(len(v), -1, -1) for c in itertools.combinations(v, n)] for v in V]
    for c in sorted(itertools.product(*keep), key=lambda c: -sum(map(len, c))):
        yield [(t, (f'd{n}', tuple(('v', v) for v in vs))) for n, (t, vs) in enumerate(zip(T, c))]


def model(laws, limit=3, secs=60.0):
    """laws: pairs of trees of soup.laws. Returns {'names', 'prec', 'rules'} of a certified model, or None. (or after `secs`)."""
    eqs = [(term(l), term(r)) for l, r in laws]
    stop = time.monotonic() + secs
    T = list(dict.fromkeys(u for e in eqs for s in e for u in inner(s)[1:]))
    for k in range(min(limit, len(T)) + 1):
        for S in itertools.combinations(T, k):
            for names in labels(S):
                for order in itertools.permutations(OPS + tuple(f'd{n}' for n in range(k))):
                    if time.monotonic() > stop: return None
                    prec = {o: p for p, o in enumerate(order)}
                    R = complete(eqs + names, prec)
                    if R and certify(eqs + names, R, prec) is True: return {'names': names, 'prec': prec, 'rules': R}
    return None


def show(t): return t[1] if t[0] == 'v' else (f'({show(t[1][0])}{"·" if t[0] == "f" else "∘"}{show(t[1][1])})' if t[0] in OPS
                                             else f'{t[0]}({",".join(map(show, t[1]))})')
