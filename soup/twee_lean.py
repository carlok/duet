"""Turn a Twee proof of an equational TPTP problem into a Lean 4 theorem with a `calc` proof (core Lean, no Mathlib).

Each step of Twee's proof rewrites one subterm with one instance of an axiom or lemma. The translator finds the place and the
instance by matching, and writes the step as `congrArg (fun w => C[w]) (h _ .. _ : a = b)`, so Lean checks every step on its own
and nothing depends on Twee. Lemmas become `have`s. Variables that occur only inside a proof are replaced by a bound one.

  python3 -m soup.twee_lean PROBLEM.p TWEE_OUTPUT NAME     print the theorem

The problem must be `fof` axioms and one conjecture, each a universally quantified equation (TPTP, as notes/open24.py writes them).
"""
import re
import sys

TOK = re.compile(r'\s*([A-Za-z_][A-Za-z0-9_]*|[(),])')


def parse(s):
    """A term: a variable (capital), a constant or an application, as nested tuples ('f', args) or a string."""
    toks = TOK.findall(s)
    pos = 0

    def term():
        nonlocal pos
        name = toks[pos]
        pos += 1
        if pos < len(toks) and toks[pos] == '(':
            pos += 1
            args = [term()]
            while toks[pos] == ',':
                pos += 1
                args.append(term())
            assert toks[pos] == ')', s
            pos += 1
            return (name, tuple(args))
        return name

    t = term()
    assert pos == len(toks), s
    return t


def isvar(t):
    return isinstance(t, str) and t[0].isupper()


def variables(t, out=None):
    out = [] if out is None else out
    if isvar(t):
        if t not in out:
            out.append(t)
    elif isinstance(t, tuple):
        for a in t[1]:
            variables(a, out)
    return out


def subst(t, s):
    if isinstance(t, str):
        return s.get(t, t)
    return (t[0], tuple(subst(a, s) for a in t[1]))


def match(p, t, s):
    if isvar(p):
        if p in s:
            return s if s[p] == t else None
        return {**s, p: t}
    if isinstance(p, str) or isinstance(t, str):
        return s if p == t else None
    if p[0] != t[0] or len(p[1]) != len(t[1]):
        return None
    for a, b in zip(p[1], t[1]):
        s = match(a, b, s)
        if s is None:
            return None
    return s


def positions(t, path=()):
    yield path
    if isinstance(t, tuple):
        for i, a in enumerate(t[1]):
            yield from positions(a, path + (i,))


def at(t, p):
    for i in p:
        t = t[1][i]
    return t


def put(t, p, u):
    if not p:
        return u
    args = list(t[1])
    args[p[0]] = put(args[p[0]], p[1:], u)
    return (t[0], tuple(args))


def lean(t, top=True):
    if isinstance(t, str):
        return t
    s = t[0] + ' ' + ' '.join(lean(a, False) for a in t[1])
    return s if top else f'({s})'


def equation(s):
    l, r = s.split('=')
    return parse(l), parse(r)


def tptp(text):
    """Axioms [(name, vars, lhs, rhs)] and the conjecture (vars, lhs, rhs); all symbols with their arities."""
    axioms, goal, arity = [], None, {}
    for name, role, body in re.findall(r'fof\((\w+),\s*(\w+),\s*(.*?)\)\.\s*$', text, re.M):
        m = re.match(r'!\[([A-Z, ]+)\]:\s*(.*)$', body)
        vs, eq = ([v.strip() for v in m.group(1).split(',')], m.group(2)) if m else ([], body)
        l, r = equation(eq)
        used = variables(l) + variables(r)
        vs = [v for v in vs if v in used]   # Lean cannot infer an argument that occurs nowhere
        for t in (l, r):
            for p in positions(t):
                u = at(t, p)
                if not isvar(u):
                    arity[u if isinstance(u, str) else u[0]] = 0 if isinstance(u, str) else len(u[1])
        if role == 'conjecture':
            goal = (vs, l, r)
        else:
            axioms.append((name, vs, l, r))
    return axioms, goal, arity


def twee(out):
    """The proof part of Twee's output: blocks (kind, number, name, (lhs, rhs), steps); a step is (term, ref, reversed)."""
    text = out[out.index('\n\n', out.index('Here is the input problem:')):] if 'Here is the input problem:' in out else out
    head = re.compile(r'^(Axiom|Lemma|Goal) (\d+)(?: \((\w+)\))?: (.*)\.$')
    blocks, cur = [], None
    for line in text.splitlines():
        m = head.match(line)
        if m:
            cur = [m.group(1).lower(), int(m.group(2)), m.group(3), equation(m.group(4)), []]
            blocks.append(cur)
            continue
        s = line.strip()
        if s.startswith(('RESULT:', 'SZS')):
            break
        if cur is None or not s or s == 'Proof:':
            continue
        m = re.match(r'= \{ by (axiom|lemma) (\d+)(?: \((\w+)\))?( R->L)? \}$', s)
        if m:
            cur[4].append(['ref', (m.group(1), int(m.group(2))), bool(m.group(4))])
        elif s[0].isalpha():
            cur[4].append(['term', parse(s)])
    return blocks


def step_proof(a, b, eq, nargs, hname, rev, ctx_var='w'):
    """A proof of a = b by one instance of eq (lhs, rhs) at one place."""
    src, tgt = (eq[1], eq[0]) if rev else eq
    for p in positions(a):
        try:
            bp = at(b, p)
        except (IndexError, TypeError):
            continue
        if put(a, p, ctx_var) != put(b, p, ctx_var):
            continue
        s = match(src, at(a, p), {})
        s = s is not None and match(tgt, bp, s)
        if not s:
            continue
        us = ' '.join(['_'] * nargs)
        inst = f'({hname} {us} : {lean(bp)} = {lean(at(a, p))}).symm' if rev else f'({hname} {us} : {lean(at(a, p))} = {lean(bp)})'
        if not p:
            return inst
        return f'congrArg (fun ({ctx_var} : α) => {lean(put(a, p, ctx_var))}) {inst}'
    raise ValueError(f'no single rewrite from {lean(a)} to {lean(b)}')


def theorem(problem, out, name):
    axioms, (gvars, gl, gr), arity = tptp(problem)
    blocks = twee(out)
    low = {v.lower() for v in gvars}   # the goal's variables are introduced under these names
    ren = {nm: 'h_' + nm if nm in low else nm for nm, *_ in axioms}
    hyps = {}   # Twee's axiom number -> (Lean name, number of binders, equation as Twee prints it)
    for kind, k, nm, eq, _ in blocks:
        if kind == 'axiom':
            ax = next((a for a in axioms if a[0] == nm), None)
            if ax is None:
                raise ValueError(f'axiom {nm} is not in the problem')
            hyps[('axiom', k)] = (ren[nm], len(ax[1]), eq)
    axioms = [(ren[nm], *rest) for nm, *rest in axioms]
    consts = {v.lower(): v for v in gvars}
    lines = []
    sig = ' '.join(f'({nm} : ∀ {" ".join(vs)} : α, {lean(l)} = {lean(r)})' if vs else f'({nm} : {lean(l)} = {lean(r)})'
                   for nm, vs, l, r in axioms)
    stmt = f'∀ {" ".join(gvars)} : α, {lean(gl)} = {lean(gr)}' if gvars else f'{lean(gl)} = {lean(gr)}'
    lines.append(f'theorem {name} {sig} :\n    {stmt} := by')
    if gvars:
        lines.append(f'  intro {" ".join(v.lower() for v in gvars)}')
    for kind, k, nm, eq, steps in blocks:
        if kind == 'axiom':
            continue
        vs = variables(eq[0]) + [v for v in variables(eq[1]) if v not in variables(eq[0])]
        bound = vs if kind == 'lemma' else list(consts)
        terms = [s[1] for s in steps if s[0] == 'term']
        free = sorted({v for t in terms for v in variables(t)} - set(vs))
        fill = {v: bound[0] if bound else 'e' for v in free}
        terms = [subst(t, fill) for t in terms]
        refs = [(s[1], s[2]) for s in steps if s[0] == 'ref']
        assert len(terms) == len(refs) + 1, (kind, k)
        body = [f'calc {lean(terms[0])}']
        for (ref, rev), a, b in zip(refs, terms, terms[1:]):
            hname, nargs, heq = hyps[ref]
            body.append(f'  _ = {lean(b)} := {step_proof(a, b, heq, nargs, hname, rev)}')
        if kind == 'lemma':
            hyps[('lemma', k)] = (f'L{k}', len(vs), eq)
            lines.append(f'  have L{k} : ∀ {" ".join(vs)} : α, {lean(eq[0])} = {lean(eq[1])} := by' if vs else
                         f'  have L{k} : {lean(eq[0])} = {lean(eq[1])} := by')
            if vs:
                lines.append(f'    intro {" ".join(vs)}')
            lines += ['    ' + b for b in body]
        else:
            low = {v: v.lower() for v in gvars}
            if terms[0] != subst(gl, low):   # Twee may state the goal the other way round
                assert (terms[0], terms[-1]) == (subst(gr, low), subst(gl, low)), 'goal does not match the problem'
                lines.append('  refine Eq.symm ?_')
            else:
                assert terms[-1] == subst(gr, low), 'goal does not match the problem'
            lines += ['  ' + b for b in body]
    used = set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', '\n'.join(lines[1:])))
    for nm, *_ in axioms:   # Lean's linter rejects named hypotheses that the proof never uses
        if nm not in used:
            lines[0] = lines[0].replace(f'({nm} : ', f'(_{nm} : ', 1)
    return '\n'.join(lines)


if __name__ == '__main__':
    print(theorem(open(sys.argv[1]).read(), open(sys.argv[2]).read(), sys.argv[3]))
