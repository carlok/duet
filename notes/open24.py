"""The open laws among the 24 of the ETP's order-five chapter: plan, loop facts, second checks and summary.

  python3 - plan                  the preregistered grid, as JSON lines
  python3 - facts                 the loop form of E20911, its link to E13102 (both ways), and loop identities that collapse it
  python3 - again FILE            CaDiCaL on the instances Kissat called empty in under 300 s
  python3 - summary               counts for REPORT
"""
import json
import os
import random
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

D = '/data/orbits/'
GRID = {
    (20911, 1): 'f5.4 d11 d12 s4 a4xc2 d13 d14 q8xc3 d3xc5 d5xc3 d15 d16 q8xc4 d3xd3 a4xc3 f13.3 f5.4xc2 f7.6 f7.3xc2 '
                'sl23xc2 f13.4 f11.5 f19.3 a5',
    (20911, 2): 'c11 c12 c13 c15 c17 c20 d6 a4 d7 d8 f7.3',
    (20911, 3): 'c7 c8 c9 c10 c11 c13 d4 q8 d5 a4',
    (20911, 4): 'c5 c6 c7 c8 c10 d3 q8 d5',
    (23357, 1): 'd3xc5 d5xc3 d17 d3xd3 a4xc3 d19 f13.3 f5.4xc2 f7.6 f7.3xc2 sl23xc2 f13.4 f11.5 a5',
    (23357, 2): 'c9 c3xc3 d5 c10 c12 a4 d6 d7 f5.4 f7.3 c15 c25',
    (23357, 3): 'c5 c6 d3 c7 q8 c10 a4',
    (23357, 4): 'c5 d3 q8 c10',
}


def plan():
    items = [dict(law=l, group=g, k=k, secs=600) for (l, k), gs in GRID.items() for g in gs.split()]
    random.Random(3301).shuffle(items)
    return items


QUASI = '''fof(q1,axiom,![X,Y]: m(X,l(X,Y))=Y).
fof(q2,axiom,![X,Y]: l(X,m(X,Y))=Y).
fof(q3,axiom,![X,Y]: m(r(X,Y),Y)=X).
fof(q4,axiom,![X,Y]: r(m(X,Y),Y)=X).
fof(re,axiom,![X]: m(X,e)=X).
'''
# t = J^-1: t(x)*x = e, and x*(x*(z*t(x))) = z. J is a bijection because the model is finite.
LAW = '''fof(t1,axiom,![X]: m(t(X),X)=e).
fof(law,axiom,![X,Z]: m(X,m(X,m(Z,t(X))))=Z).
fof(j1,axiom,![X]: j(t(X))=X).
fof(j2,axiom,![X]: t(j(X))=X).
'''
LEFT = 'fof(le,axiom,![X]: m(e,X)=X).\n'
# Q0: a quasigroup with divisions; LQ0: a left quasigroup only. In both, l(a,b) = a\b.
Q0 = QUASI.replace('fof(re,axiom,![X]: m(X,e)=X).\n', '')
LQ0 = 'fof(q1,axiom,![X,Y]: m(X,l(X,Y))=Y).\nfof(q2,axiom,![X,Y]: l(X,m(X,Y))=Y).\n'
EE = 'fof(ee,axiom,![X]: l(X,X)=e).\n'
ALT = 'fof(a,axiom,![X,Y]: m(m(X,X),Y)=m(X,m(X,Y))).\n'
# E20911, x = (y<>y)<>(((z<>x)<>x)<>z), read with x<>y = y\x
E20911 = 'fof(e20911,axiom,![X,Y,Z]: l(l(Z,l(X,l(X,Z))),l(Y,Y))=X).\n'
G20911 = '![X,Y,Z]: l(l(Z,l(X,l(X,Z))),l(Y,Y))=X'
# E13102, x = y<>((z<>(x<>(x<>z)))<>y) (singlelektron's statement), read with x<>y = x\y
E13102 = 'fof(e13102,axiom,![X,Y,Z]: l(Y,l(l(Z,l(X,l(X,Z))),Y))=X).\n'
G13102 = '![X,Y,Z]: l(Y,l(l(Z,l(X,l(X,Z))),Y))=X'
# A finite E20911 magma is a quasigroup (Ivers, issue 1549, in Lean). A finite E13102 magma is a left quasigroup: each
# left translation is onto by the law itself. So the chains below start from those.
GOALS = {
    'A1 E20911 quasigroup: x<>x is one element e': (Q0 + E20911, '![X,Y]: l(X,X)=l(Y,Y)'),
    'A2 E20911 quasigroup: e is an identity': (Q0 + E20911 + EE, '![X]: (m(e,X)=X & m(X,e)=X)'),
    'A3 E20911 quasigroup: the loop law, t(x) = e/x': (Q0 + E20911 + EE, '![X,Z]: m(X,m(X,m(Z,r(e,X))))=Z'),
    'A4 a loop with the loop law: E20911 back': (QUASI + LAW + LEFT, G20911),
    'A5 the loop law and a right identity: two-sided': (QUASI + LAW, '![X]: m(e,X)=X'),
    'B1 E13102 left quasigroup: x\\x is one element e': (LQ0 + E13102, '![X,Y]: l(X,X)=l(Y,Y)'),
    'B2 E13102 left quasigroup: e is an identity': (LQ0 + E13102 + EE, '![X]: (m(e,X)=X & m(X,e)=X)'),
    'B3 E13102 left quasigroup: right cancellation': (LQ0 + E13102 + EE, '![X,Y,Z]: (m(X,Z)=m(Y,Z) => X=Y)'),
    'B4 E13102 loop: the loop law, t(x) = e/x': (QUASI + LEFT + E13102, '![X,Z]: m(X,m(X,m(Z,r(e,X))))=Z'),
    'B5 E13102 loop: left alternative': (QUASI + LEFT + E13102, '![X,Y]: m(m(X,X),Y)=m(X,m(X,Y))'),
    'B6 left alternative loop with the loop law: E13102': (QUASI + LAW + LEFT + ALT, G13102),
    'B7 E13102 loop: E20911 on the same set, x<>y = y\\x': (QUASI + LEFT + E13102, G20911),
}
IDS = {
    'left alternative': 'm(m(X,X),Y)=m(X,m(X,Y))', 'right alternative': 'm(m(Y,X),X)=m(Y,m(X,X))',
    'flexible': 'm(m(X,Y),X)=m(X,m(Y,X))', 'commutative': 'm(X,Y)=m(Y,X)',
    'J is an automorphism': 'j(m(X,Y))=m(j(X),j(Y))', 'J reverses products': 'j(m(X,Y))=m(j(Y),j(X))',
    'left inverse property': 'm(t(X),m(X,Y))=Y', 'right inverse property': 'm(m(Y,X),j(X))=Y',
    'weak inverse property': 'm(Y,j(m(X,Y)))=j(X)', 'x*x commutes with x': 'm(m(X,X),X)=m(X,m(X,X))',
    'squares multiply': 'm(m(X,X),m(Y,Y))=m(m(X,Y),m(X,Y))', 'left Bol': 'm(X,m(Y,m(X,Z)))=m(m(X,m(Y,X)),Z)',
    # added after the entry (exploratory): more classical loop classes
    'right Bol': 'm(m(m(Z,Y),X),Y)=m(Z,m(m(Y,X),Y))', 'C-loop': 'm(X,m(Y,m(Y,Z)))=m(m(m(X,Y),Y),Z)',
    'left conjugacy closed': 'm(X,m(Y,Z))=m(r(m(X,Y),X),m(X,Z))',
    'right conjugacy closed': 'm(m(Z,Y),X)=m(m(Z,X),l(X,m(Y,X)))',
    'squares in the left nucleus': 'm(m(m(X,X),Y),Z)=m(m(X,X),m(Y,Z))',
    'squares in the right nucleus': 'm(m(Y,Z),m(X,X))=m(Y,m(Z,m(X,X)))',
    'two-sided inverses': 'm(X,t(X))=e', 'every square is e': 'm(X,X)=e',
}


def power(n):
    s = 'Y'
    for _ in range(n):
        s = f'm(X,{s})'
    return s + '=Y'


def prove(name, axioms, goal, prover, secs):
    f = f'/tmp/{abs(hash((name, prover)))}.p'
    open(f, 'w').write(axioms + f'fof(g,conjecture,{goal}).\n')
    cmd = (['eprover', '--auto-schedule=1', f'--cpu-limit={secs}', '-s', '--tstp-format', f] if prover == 'E'
           else ['vampire', '--mode', 'casc', '-t', str(secs), f])
    t = time.monotonic()
    m = re.search(r'SZS status (\w+)', subprocess.run(cmd, capture_output=True, text=True).stdout)
    return name, prover, m.group(1) if m else 'none', round(time.monotonic() - t, 1)


def facts(secs=240, jobs=3):
    B = QUASI + LAW + LEFT
    todo = [(n, a, g) for n, (a, g) in GOALS.items()]
    todo += [(n, B + f'fof(x,axiom,![X,Y,Z]: {f}).\n', '![X]: X=e') for n, f in IDS.items()]
    todo += [(f'L^{n} = 1', B + f'fof(x,axiom,![X,Y]: {power(n)}).\n', '![X]: X=e') for n in range(1, 14)]
    todo += [(f'J^{n} = 1', B + f'fof(x,axiom,![X]: {"j(" * n}X{")" * n}=X).\n', '![X]: X=e') for n in range(5, 13)]
    res = {}
    with ThreadPoolExecutor(jobs) as ex:
        for fu in as_completed([ex.submit(prove, *t, p, secs) for t in todo for p in 'EV']):
            n, p, s, dt = fu.result()
            res.setdefault(n, {})[p] = (s, dt)
    for n, *_ in todo:
        print(f'{n:48s}', *(f'{p}: {res[n][p][0]} ({res[n][p][1]} s)' for p in 'EV'))


def load():
    return [json.loads(l) for l in open(D + 'run.jsonl')]


def again(out, jobs=3):
    sys.path.insert(0, '/app')
    from soup import orbits
    done = {tuple(json.loads(l)[k] for k in ('law', 'group', 'k')) for l in open(out)} if os.path.exists(out) else set()
    items = [r for r in load() if r['status'] == 'none' and r['secs'] < 300 and (r['law'], r['group'], r['k']) not in done]
    with ThreadPoolExecutor(jobs) as ex, open(out, 'a') as f:
        for fu in as_completed([ex.submit(orbits.solve, r['law'], r['group'], r['k'], 1800, 0, 'cadical') for r in items]):
            r = fu.result()
            r.pop('table', None)
            f.write(json.dumps(r) + '\n')
            f.flush()
    print(open(out).read())


def summary():
    runs = load()
    second = {(r['law'], r['group'], r['k']): r['status'] for r in map(json.loads, open(D + 'again.jsonl'))}
    for (law, k), gs in GRID.items():
        rs = [r for r in runs if (r['law'], r['k']) == (law, k)]
        by = {s: sorted((r['n'], r['group'], round(r['secs'])) for r in rs if r['status'] == s)
              for s in ('model', 'none', 'unknown', 'error')}
        print(f'E{law} k={k}: {len(rs)} of {len(gs.split())} run; ' + ', '.join(f'{s} {len(v)}' for s, v in by.items()))
        print('   none:', ' '.join(f'{g}({n})' for n, g, _ in by['none']))
        print('   CaDiCaL on these:', {s: sum(second.get((law, g, k)) == s for _, g, _ in by['none'])
                                       for s in ('none', 'unknown', 'model')})
        print('   open:', ' '.join(f'{g}({n})' for n, g, _ in by['unknown']))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'plan':
        print('\n'.join(json.dumps(i) for i in plan()))
    elif a[0] == 'again':
        again(a[1])
    else:
        {'facts': facts, 'summary': summary}[a[0]]()
