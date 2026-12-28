# Open problems

[← README](../README.md)

Each one defeated E, Vampire, Prover9 and finite-model search in our budgets. A proof, a finite countermodel, or an
infinite one with a checkable construction settles it. The first one is a question for specialists.

## The last two theories at level 8: named varieties or not?

The project closed (1 Dec 2026) with two theories that no check, close look or blind study had identified. On 12 Dec
both turned out to be fragments of named classes (below), so level 8 is empty. Their equivalence question is open
([`candidates.md`](candidates.md)):
- **`71fd2cc6`:** commutative g-dimonoids (Movsisyan et al. 2014; Zhuchok and Zhuchok 2015) plus x∘(x∘y) = x∘y,
  proved equivalent by E both ways. Is this expansion studied under some name?
- **`1d0a5211`:** x·(x∘y) = y∘x and (x∘(y·z))∘z = z. With one operation, the first law is Stein's law x(xy) = yx.
  Blind12 found no fragment of a named class; Reach found a model on a 4-element quasigroup, as it does for almost
  every theory.

Having a model in a named class is common, even for random theories (REPORT, "Reach"). What would settle either
theory is an equivalence with a named variety, or a reason to think there is none.

Both now have a description of all their models ([`notes/survivors.md`](../notes/survivors.md), 6 Dec 2026).
Without twins (elements that multiply everything alike) `71fd2cc6` is a semilattice with · = ∘. In `1d0a5211`, · is
the left division of ∘ read backwards where a quotient exists, and free elsewhere. With all quotients, a finite model
is a pair of projections, and an infinite one need not be.

On 12 Dec each got a natural classical model ([`notes/settle.md`](../notes/settle.md)): projection onto x + y ≥ 0 for
`1d0a5211`, and the regular open and regular closed forms of one region for `71fd2cc6`. They are ledger rows 25 and 26.
One more question came out of it: S, W10 and W01 together say that one sweep of
pairwise updates settles any finite graph. Does that variety of groupoids have a name?

## Two theories where one operation fixes the other, with no quasigroup behind it

The Det scan after the close (REPORT, "Det scan") found 26 structured theories where one operation determines the
other. Most are quasigroup theories with the other operation defined from the divisions. Two have almost no Latin
models and remain:
- **`6c18738a`:** x·y = y·x, x∘y = y∘x, x·(y∘x) = y∘x, x·y = (y·y)∘x. Here x·x is the identity element of the
  ideal x∘S, and x·y = (x·x)∘y. Determination is the uniqueness of that identity. All its models are now described
  ([`notes/survivors.md`](../notes/survivors.md)): a 2-semilattice (the values of ∘) plus further elements that
  multiply like their squares, with ∘ free on pairs of them. Without those elements it is a 2-semilattice with
  · = ∘. Is this construction studied?
- **`48c8f156`:** x·(y·y) = x, (x·(y·z))·(z∘y) = x, ((x·x)∘y)·(y·x) = x. Every right translation of · is an
  involution, and z∘y multiplies on the right like y·z. All its models are described in the same memo. Without
  twins it is a Steiner loop with · = ∘. ∘ determines ·, and no term for that is known.

Four more (`6f87fe8b`, `e4451427`, `7f55d3ca`, `68c5926e`) have a term in the divisions that holds on every small model
but that E and Vampire did not prove in 300 s.

## Claims stage c left open

X12-f6's drain left 59 claims open and 38 results not reached (REPORT, "A stage-c drain of X12-f6"). They and the
open claims of earlier runs are in the result files: `work/*/results/`, released up to 29 Nov 2026 in
`data-2026-11-29`.

## S12

Do `x·(y∘(y∘(x∘y))) = x`, `x∘(y·(y·(x·y))) = x`, `(((x∘y)∘x)∘x)·y = y` and `(((x·y)·x)·x)∘y = y` imply
`x·x = x∘x`?
- They do not imply `x·x = x`: a 10-element model refutes it (`tests/test_round2.py`). That model satisfies
  `x·x = x∘x`.
- No model on 2–6 elements has `x·x ≠ x`.
- Neither Vampire FMB nor Mace4 finds a countermodel to `x·x = x∘x` on ≤ 6 elements.
- E, Vampire, Prover9 and Twee found no proof. The longest runs were 2 h each (23 Nov 2026, REPORT "T6").
- With `x·y = x∘y` the laws become ETP Equations 437 and 3115. Whether they imply `x = x◇x` is also open.
- Three outcomes are possible (6 Dec 2026): a theorem, true in every finite model only (as A–D and S11 below), or
  false on a model of 7 or more elements. The sibling claim `x·x = x` looked the same until the 10-element model.

## Infinite-only non-implications

A–D, S1, S9 and S11 in [`REPORT.md`](../REPORT.md): claims that are not theorems, with certified countermodels that
are all infinite. They are candidates for the TPTP library's non-theorem problems.
- **A–D hold in every finite model** (6 Dec 2026, [`notes/survivors.md`](../notes/survivors.md)). In each, one law
  says that a map undoes another, and on a finite set it then undoes it on both sides. So their countermodels are
  necessarily infinite. The same holds for one statement about `1d0a5211`, with an explicit model on the rationals.
- **S11 holds in every finite model** too. There x·x is a permutation p, the laws prove z·p^k(z) = p^k(z) for every
  k, and on a finite set some p^m is the identity.
- **S1 and S9:** only piecewise-linear countermodels on ℤ are known, and Mace4 is complete to 9 and to 7–8
  elements. Does each hold in every finite model? S7's countermodel rests on a sampled hand proof.
- **A conjecture that fell.** On 6 Dec we guessed that every claim refuted only by an infinite model holds in every finite model
  (seven of seven checked). On 20 Dec, eight goals with a checked infinite model and no finite one after Mace4 and Vampire turned
  out to fail on 10, 12, 25 and 60 elements. The proofs for A–D and S11 stand. S1, S7 and S9 are undecided in finite models.

## Three pairs of candidates: one variety or two?

Three pairs of candidates are neither proved equivalent (E and Vampire, both ways) nor separated by a model:
`7baa92ae`–`af1aa275`, `7baa92ae`–`07aaa4d8` and `7e9c798d`–`725830a5`. Their model counts agree on every size from 2
to 5, Mace4 finds no separating model up to 4–6 elements, and Vampire FMB finds none in 60 s (REPORT, "Phase 1 of the
review of bd131ec", Sep). Level 5 is a range (260–262) because of them. A fourth pair, `98c6b324`–`cf580ad5`, was
separated by an 8-element model.

## Is a selector on a triple system a named structure?

`de0c0cf3` and `3818b88f` are a totally symmetric quasigroup plus an operation that is constant on the blocks, with
exact model counts (n^(n(n−1)/2) per labelled base; Wenlin Zhang and Haobo Ma (ChronoAI), by email). Neither they
nor our searches know a name for the
expansion ([`candidates.md`](candidates.md)).

## A conjunction

ETP 55 ∧ 100 implies `x = x◇x`, though neither law does alone (E: 10 steps). The order-≤ 2 conjunction census on
the Lean Zulip does not cover it. Is it recorded somewhere?

## Six open items from the census of pairs

The second prover check of the census (REPORT, "Pairs, round 2") left 152 items open, in 70 of its 500 random pairs. Each item is two
laws A, B and a goal L. L holds in every probe structure that satisfies A and B, and a finite probe refutes it for A alone and for
B alone. Do A and B imply L? (List: [`notes/pairs_open_items.txt`](../notes/pairs_open_items.txt).) A longer run decided 75 (REPORT,
"Deep"). On 20 Dec 2026, 69 of the 77 left were refuted (REPORT, "Rotations and Settle"; status of each in
[`notes/settle_summary.out`](../notes/settle_summary.out)), 8 of them by three models from Wenlin Zhang and Haobo Ma (ChronoAI), by email.
On 28 Dec a fourth model of theirs refuted both goals of pair 713501167 ([Lean](../lean/Settled/Infinite713501167.lean)). Six are open:

| pair | laws A ; B | goals |
| --- | --- | --- |
| 717520548 | x·(x∘(x∘y)) = y·x ; (x∘y)∘((x·y)·z) = z | (x∘(x∘x))∘x = x∘x ; x∘((x∘(x∘x))∘x) = x ; (x·x)·x = (x∘x)∘x |
| 1529556819 | x·(y·(z·(z∘y))) = x ; (x∘((y·x)∘x))·x = y | x·(((x∘x)·x)∘x) = x ; x·((y∘y)·(y·y)) = x |
| 357778017 | x·(y·x) = (x·x)∘y ; ((x·y)∘z)∘(z∘y) = y | ((x∘y)∘x)∘(x∘x) = x |

- All goals of the first pair, and the first goal of the second, hold in every finite model. Only an infinite model can refute them.
- For the other two, nothing is known in either direction.
- **Finite or not?** Three goals of one more pair fail in an infinite model and are undecided in finite ones: A is
  x∘(y·((y∘x)·y)) = x, B is (x·((y·z)∘z))∘y = x, and the goals are x∘((x·x)∘x) = x, x∘(x∘((x∘x)∘x)) = x and (x∘x)·x = x·(x∘x).

## When is a law true in every finite model only?

A law s = y, with y once in s, implies in every finite model each rotation of its path (REPORT, "Rotations and Settle").
- **Open pairs.** For 199 of the 4,146 pairs (law, rotation) of order at most 4 we do not know whether the rotation is a theorem.
- **One law.** Some single law has only one-element finite models although no chain of rotations proves x = y from it: McKenzie's
  1975 undecidability theorem forces one to exist, already with one operation. Nobody has shown us an explicit one. It has order 5 or more:
  for all 1,296 laws of order at most 4 with only one-element finite models and an infinite one, inverting translations proves it
  (REPORT, "Austin laws with two operations"). What is the smallest?

## The two order-5 laws with an open finite side

The Equational Theories Project's chapter on order 5 still asks whether E20911, x = (y·y)·(((z·x)·x)·z), and E23357,
x = ((y·x)·y)·(x·(y·z)), have a finite model with more than one element (REPORT, "Open24").
- **E20911.** Its finite models are the loops with x·(x·(z·(e/x))) = z, and the left alternative ones are exactly the finite models of
  E13102, which have one element (singlelektron, 2026). So a proof for E20911 would contain that theorem. 22 classical loop classes
  are excluded ([Lean](../lean/Duet/Loop20911.lean)). Is there a finite model, and if not, does the E13102 argument extend? That
  argument needs the right inverse J(x) = x\e to be an automorphism with (x·y)·J(x) = y. Does a finite E20911 loop have either?
- **E23357.** No model with a large free symmetry was found on 15 to 60 elements, and the search decided no instance there. Which
  structure must the rows of a finite model have?

Next: [how this was made](how-made.md).
