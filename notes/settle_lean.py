"""Settle: for every <pair>.lean from the offline solvers, a Lean file that restates the result from the census's law trees.

    COPYFILE_DISABLE=1 tar -C "$OFFLINE/settle" -cf - s1 s2 ... | podman run --rm -i -e PYTHONPATH=/app \
        -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes/settle_lean.py:/c.py:ro" -v "$OUT:/out" soup:fn python3 -I /c.py
    podman run --rm --network none -v "$OUT:/w" -w /w soup-lean sh /w/run.sh

The file is the solver's text followed by, per item, `Refutes A B L`: some type has two operations satisfying A and B and not
L. A, B and L are printed here from the law trees, and Lean finds the type and the operations in the solver's theorems by
unification, so a solver's misread law cannot pass. A theorem fin_L<n> is compared in
the same way with "A and B imply L for all operations on Fin n, for every n" (the folders fin1, fin2). Files with sorry, axiom, native_decide, unsafe, macro, elab or
run_cmd are refused. run.sh compiles everything and prints the axioms of each generated theorem.
"""
import io
import re
import sys
import tarfile

sys.path.insert(0, '/app')
from soup.data import meta                                                                    # noqa: E402
from soup.pairs_gpu import deep                                                               # noqa: E402

TREES = meta['law_trees']
SIG = '{M : Type} (f g : M → M → M)'
BAN = re.compile(r'\b(sorry|admit|axiom|native_decide|unsafe|macro|elab|run_cmd|run_tac|initialize|implemented_by|extern|csimp|skipKernelTC)\b')


def vs(t): return [t[1]] if t[0] == 'v' else vs(t[1]) + vs(t[2])


def law(i):
    L, R = TREES[i]
    def t(u): return 'xyzwuv'[u[1]] if u[0] == 'v' else f'({u[0]} {t(u[1])} {t(u[2])})'
    names = ' '.join('xyzwuv'[v] for v in dict.fromkeys(vs(L) + vs(R)))
    return f'∀ {names} : M, {t(L)} = {t(R)}'


def theorems(code):
    """Short name -> full name of every theorem, following namespace and end."""
    ns, out = [], {}
    for l in code.split('\n'):
        if m := re.match(r'(namespace|section)\b *(\S*)', l): ns.append((m[1], m[2]))
        elif re.match(r'end\b', l) and ns: ns.pop()
        elif m := re.match(r'(?:@\[[^\]]*\] *)?(?:theorem|lemma) (\S+)', l):
            out[m[1]] = '.'.join([n for k, n in ns if k == 'namespace'] + [m[1]])
    return out


def main():
    pairs, ok = {}, []
    for it in deep.items(): pairs.setdefault(it['id'].split(':')[0], []).append(it)
    with tarfile.open(fileobj=io.BytesIO(sys.stdin.buffer.read())) as tf:
        for m in tf:
            p = m.name.lstrip('./').split('/')
            if not (m.isfile() and len(p) == 2 and re.fullmatch(r'\d+\.lean', p[1])) or p[1][:-5] not in pairs: continue
            text, pair = tf.extractfile(m).read().decode('utf8'), p[1][:-5]
            code = re.sub(r'/-.*?-/|--[^\n]*', '', text, flags=re.S)
            bad = BAN.findall(re.sub(r'#print axioms', '', code))
            if bad: print(p, 'REFUSED', set(bad)); continue
            full = theorems(code); names = set(full)
            its = pairs[pair]
            out = [text, '', 'namespace CensusCheck',
                   f"def A {SIG} : Prop := {law(its[0]['A'])}", f"def B {SIG} : Prop := {law(its[0]['B'])}"]
            for it in its:
                n, have = it['L'], []
                if {'A_holds', 'B_holds', f'not_L{n}'} <= names:
                    have += [f'theorem settled_{n} : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L{n} f g :=',
                             f'  ⟨_, _, _, @{full['A_holds']}, @{full['B_holds']}, @{full[f'not_L{n}']}⟩', f'#print axioms settled_{n}']
                if f'fin_L{n}' in names:
                    have += [f'theorem settled_finite_{n} : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L{n} f g :=',
                             f'  fun n f g hA hB => {full[f'fin_L{n}']} n f g hA hB', f'#print axioms settled_finite_{n}']
                if have: out += [f'def L{n} {SIG} : Prop := {law(n)}'] + have; ok.append((p[0], it['id']))
            open(f"/out/Check{'Fin' if p[0].startswith('fin') else ''}{pair}.lean", 'w').write('\n'.join(out + ['end CensusCheck', '']))
    open('/out/run.sh', 'w').write('for f in Check*.lean; do timeout 600 lean -DmaxHeartbeats=1000000 $f > $f.out 2>&1; '
                                   'echo "$f rc $?"; grep -A1 "CensusCheck.settled" $f.out; done\n')
    print(len(ok), 'items with a Lean file:', ' '.join(i for _, i in ok))


main()
