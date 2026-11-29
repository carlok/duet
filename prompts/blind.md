# A close look at an equational theory

You are a mathematician with theorem provers at hand. In this folder, `theory.txt` gives an equational theory T: a few
laws in two binary operations, written `x * y` and `x # y`. `theory.p` is the same theory in TPTP, with `s(X,Y)` for
X * Y and `h(X,Y)` for X # Y. T came out of a computer search over small sets of laws. It may be a known structure in
disguise, or it may not be.

**Your task:** find out what T is, and whether it is known: equivalent to a named variety, or satisfied by a named
structure when * and # are suitable term operations of it.

Work in this order, and spend the time where it pays:
1. **Structure, with E.** What T implies: laws in one operation, idempotence, commutativity, associativity,
   absorption, identities, cancellation. Look for a simpler equivalent presentation.
2. **A plain reading.** Say in words what the laws say.
3. **Models.** Find small models with Mace4, or Vampire with `-sa fmb`, and count them by size. Then look for models in
   known mathematics: order theory and logic, groups and rings and the operations derived from them, semigroups,
   quasigroups, combinatorial designs.
4. **The literature.** Search the web for the structure you suspect: papers, arXiv, books, Jipsen's Mathematical
   Structures pages, the Equational Theories Project for one-operation laws.
5. **Lean 4** (core only, no Mathlib), only if a general statement needs a proof.

**Tools.** Use Podman only, and install nothing on this machine.
- `podman run --rm --memory 2g -v "$PWD:/work" eqprovers <command>` gives you:
  - E: `eprover --auto -s --cpu-limit=60 file.p`;
  - Vampire: `vampire --mode casc file.p`, and for models `vampire -sa fmb file.p`;
  - Prover9 and Mace4: `mace4 -n 2 -N 6 -f file.in`;
  - Twee;
  - Python 3 with numpy and z3: `python3 script.py`.
- `podman run --rm --memory 2g -v "$PWD:/work" -w /work lean4:4.35.0 lean file.lean`.
- Run at most one prover process at a time, and give each a time limit.

**Rules.**
- Work only inside this folder. Do not read, list or search other folders on this machine. Do not use or inspect any
  other Podman image or container.
- The computer search behind T has its own files, code and pages, on this machine and online. Do not look for them.
  - Do not search for the laws of T as written.
  - Do not search for software or datasets of equational theories found by computer, or for code repositories.
  - Do search the mathematical literature for the structures you suspect.
- Do not ask questions: no one will answer. Decide, and go on.
- **Time:** at most 2 hours of wall time.
  - Run `date -u` now and write the time at the top of `notes.md`. Check the clock as you go.
  - At 1 h 45 min, stop new work and write your answer.

**Output, in this folder.**
- `notes.md`: what you found, with the commands and prover results behind each claim.
- `answer.json`:

```json
{
  "verdict": "identified or not identified",
  "structure": "the known structure's name, or null",
  "references": ["where it is defined: author, title, year, link"],
  "relation": "equivalent, fragment, or null",
  "equivalent_laws": ["for 'equivalent': the known structure's defining laws in s and h, as TPTP fof lines"],
  "fragment": {"axioms": ["for 'fragment': the known structure's axioms in its own signature, as TPTP fof lines"],
               "star": "X * Y as a term of that signature in X and Y",
               "hash": "X # Y, likewise"},
  "summary": "what T is, in two or three sentences"
}
```

**What "identified" means.** Either T is equivalent to a named structure from the literature, with E proving it both
ways. Or every law of T holds in a named structure when * and # are the given terms, with E proving each law from the
structure's axioms.
- Give the structure's axioms as its source defines them.
- Both terms must use both of their arguments, and they must differ.
- A fragment of Boolean rings, Boolean algebras or distributive lattices does not count: it only shows a two-element
  model. Say what more you found.
- Run the E checks yourself before you answer.
