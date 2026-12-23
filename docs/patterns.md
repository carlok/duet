# Patterns across the runs and families

[← README](../README.md)

What the project found at the end (1 Dec 2026), beyond single theories. Each pattern has its numbers in
[`REPORT.md`](../REPORT.md), under the section named. Most describe the search's own sample, a small and biased corner
of the space. Only the cores are theorems, and only Reach, Det and C3 of Cores are calibrated tests. No conjecture is
stated here. One was added after the close (section 7). Section 8, also after the close, covers every pair of laws
rather than the search's sample.

## 1. Direction mattered more than volume

The runs up to X3, with a prior toward dualities, made 51.0M cheap evaluations and found 6 structured families. The
fusion arms X4–X7 made 12.5M and found 116. X8 and X9 then added 51.5M and only 28 families. Steering the search
away from what it already finds was worth more than running it longer (paper, Table 4; REPORT "X8 + x8b").

## 2. The search falls into attractors, one after another

Each screen moved the search to the next easy way to score:
- **The diagonal** (T4–X3): 97% of scored theories prove a law in one variable, and none proves emergent
  associativity. In Cores, its commonest mechanism is two idempotences meeting: x·x = x with x∘x = x gives
  x·x = x∘x (114 theories).
- **Squares as one-sided identities** (X4): laws like x·(x·y) = x·x.
- **Steiner loops in disguise** (X5): 19 of the top 20.
- **A parameter disguise** (X10): half of 578 verified theories match one term, x∘y = x·((z·z)·(y·(z∘z))).
- **The Steiner corner stays** after the disguises are skipped (X11's largest family). Its laws give the two commonest
  cores of all:
  commutativity with x·(x·y) = y, the laws of totally symmetric quasigroups (137 and 100 theories, 24 and 23
  families).

## 3. Pressure toward rare families works, at a cost

Against a control arm, X12's family pressure doubled the families at equal size (131 against 63) and kept the
scores (55.6% against 47.5% positive, p = 0.004). Its theories also reach their emergent laws by routes the earlier
runs never used more often: 91% against 82% (Cores, C3, p = 3 × 10⁻⁶). It did not give better candidates by the
automatic marks, and it cost 38% of searcher time (REPORT "X12", "Cores").

## 4. Synergy runs through the bridge, by routes that rarely recur

From minimal proving subsets (cores) of about 19,000 (theory, law) pairs, each proved by E (REPORT "Cores"):
- 94% of the structured theories' distinct cores contain a bridge, and in 82% of their pairs every core does. In 12%
  of structured theories the synergy sits in one operation and the bridge adds nothing to it.
- **The laws recur, the routes do not.** 97% of the later runs' emergent laws are proved by some earlier core, but
  only 5% of their cores are earlier cores. Each run reaches the same laws mostly by its own routes. That is why a
  catalogue of early mechanisms did not predict later ones (C1 failed: 16% against the 50% predicted).
- Mechanisms are specific to their family type: 0.6% of the structured theories' cores also occur among the
  diagonal, argument-ignoring or known theories.
- Caveat: cores are syntactic, so an equivalent law written differently counts as a new route.

## 5. New families keep appearing

241 structured families, still rising at the last run (X12-f6 added 68). Chao1 gives 305, but only as a descriptive
index, since the search skips what it has seen. The laws emerging most across runs: x·(y·x) = y, x·(x·x) = y·(x·y)
and commutativity ([families](families.md)).

## 6. Having a classical model is common; being a named variety is not

- **Reach:** 75 of the 77 theories at level 7, and 117 of 120 random theories, have a model in a structured small
  algebra of a named class (Fisher p = 1).
- **Blind12:** fresh sessions identified 10 of the 12 most-studied theories as fragments of named classes (Heyting and
  interior algebras, ortholattices, ℤ/4ℤ, S₃, ...), and none as equivalent to a named variety.
- **R2:** 79 of 120 random theories are fragments of a classical structure under terms of 3 symbols.
- **Det:** what does mark named theories is that one operation determines the other: 7 of 13 catalogue entries,
  8 of 120 random theories (p = 6 × 10⁻⁵), none of the 77 at level 7. After the close, the Det scan tested every
  structured theory: 26 of 3,401 (0.8%) are determined. 19 of those are quasigroup theories with the other operation
  defined from the divisions, and 2 are open (REPORT, "Det scan").

So "fragment of a named class" says little about whether a theory is known. Only an equivalence would, and none was
found for any of the twelve theories that reached level 8, the last two included (12 Dec).

## 7. The long prover runs settle little

Stage c, the long E, Mace4 and z3 runs on claims left open, settled about 14 of 216 claims from T4 to the end (the
X12-f6 drain: 4 of 65). The open claims are listed in [open problems](open-problems.md).

After the close (6 Dec 2026): seven claims that only infinite models refute hold in every finite model. They are
the pilot's A–D, S11, one statement about `1d0a5211`, and the missing half of the Δ-bijective core in `3e068fa6`.
No proof search can prove such a claim and no finite search can refute it. Only a saturation or an infinite model
settles it. The conjecture is that every claim the project refuted only by an infinite model is of this kind; S1
and S9 are left to check (REPORT, "The four open theories").

## 8. Across every pair of laws, synergy is common

After the close (13–14 Dec 2026), a GPU ran duet's cheap test on all 2,546,731,396 theories of two laws of order at
most 4, twice. Provers then checked a random sample of 500 pairs (REPORT, "Pairs" and "Pairs, round 2").
- **At least 5.1% of all pairs have real synergy** (95% 4.7–5.6%, about 130M pairs): E proves a law from the two
  laws together, and a finite model refutes it for each law alone. Leaving out pairs where one law defines ∘ as a term
  in ·, which the search filters, gives 5.07%.
- **The cheap test does not settle.** With the 12,509 base probes, 5.6% of pairs look synergetic; with the search's
  corpora added (76,511 probes), 10.1%. Pairs whose probe models were all degenerate gain real ones and start to look
  synergetic. The guesses do improve: the provers refute 47% of the sampled laws, against 75%.
- **The top of the list is definitions.** Of the 200 pairs with the most guessed laws, 184 have one law that defines ∘
  in terms of ·, so every consequence of the other law shows up twice. A random sample has 4 such pairs in 500.
- The census says how common synergy is in the whole space, not where the interesting theories are, and no pair in it
  is claimed new. 152 of the sampled items stayed open ([open problems](open-problems.md)).

## 9. Finite models miss laws in a regular way

After the close (20 Dec 2026), from an idea in Wenlin Zhang and Haobo Ma's infinite models (REPORT, "Rotations and Settle").
- **Rotations.** Take a law s = y with y once in s, and read it as a product of translations equal to the identity. On a
  finite set a one-sided inverse is two-sided, so every rotation of the product is the identity too. The Equational Theories
  Project knew the single step for one operation.
- **The census.** Of the 4,146 pairs (law, rotation) of order at most 4, 2,350 hold in every model. At least 1,597 (39%) hold in
  every finite model and fail in an infinite one; 199 are open. For at least 1,104 of the 1,597 the law has a finite model with 2 or more elements.
- **The path can forbid it.** A short test on the path from the root to y says when no law with that path, whatever its other
  subterms, implies any of its rotations ([Lean](../lean/Duet/Rotation.lean)). When the test fails, it depends on the law.
- **It is common enough to count.** At least 9,058,840 of the 2,546,731,396 pairs of laws (0.356%) have a consequence that is
  true in every finite model and false in an infinite one ([Lean](../lean/Duet/RotationSets.lean), and a program for the count).
- **Rotations are not the whole story.** Six laws of (ℤ; x − y, max) have only one-element finite models, and no rotation shows it.
- **One law can already do it.** With two operations, x·(y∘(z∘w)) = z has infinite models but only one-element finite ones. For two binary operations order 3 is the
  minimum, against order 5 for one operation, and there are 1,296 such laws up to order 4 ([Lean](../lean/Duet/Austin.lean) for the shortest).
  Laws this short were known in other forms: x·(y·(z∘z)) = y is one of J. Dudek (1988) with z∘z as a unary operation, and the law above was
  in [another repository](https://github.com/Math-Problem-Solving-Using-AI/eq-laws-without-small-models) in November 2026, with a unary operation in place of · (REPORT, "Austin laws with two operations").
- **Two order-5 laws are still open.** The Equational Theories Project's order-5 chapter has no finite answer yet for E20911 and E23357.
  E20911's finite models are loops with x·(x·(z·(e/x))) = z. The left alternative ones are exactly the finite models of E13102, which have
  one element (singlelektron, 2026), so the open question contains that theorem ([Lean](../lean/Duet/Loop20911.lean); REPORT, "Open24").
  A SAT search for models with a large symmetry found none of either law.

Next: [open problems](open-problems.md).
