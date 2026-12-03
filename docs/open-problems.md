# Open problems

[← README](../README.md)

Each one defeated E, Vampire, Prover9 and finite-model search in our budgets. A proof, a finite countermodel, or an
infinite one with a checkable construction settles it. The first one is a question for specialists.

## The two theories left at level 8: named varieties or not?

The project closed (1 Dec 2026) with two theories that no check, close look or blind study identified
([`candidates.md`](candidates.md)):
- **`71fd2cc6`:** commutative g-dimonoids (Movsisyan et al. 2014; Zhuchok and Zhuchok 2015) plus x∘(x∘y) = x∘y,
  proved equivalent by E both ways. Is this expansion studied under some name?
- **`1d0a5211`:** x·(x∘y) = y∘x and (x∘(y·z))∘z = z. With one operation, the first law is Stein's law x(xy) = yx.
  Blind12 found no fragment of a named class; Reach found a model on a 4-element quasigroup, as it does for almost
  every theory.

Having a model in a named class is common, even for random theories (REPORT, "Reach"). What would settle either
theory is an equivalence with a named variety, or a reason to think there is none.

## Two theories where one operation fixes the other, with no quasigroup behind it

The Det scan after the close (REPORT, "Det scan") found 26 structured theories where one operation determines the
other. Most are quasigroup theories with the other operation defined from the divisions. Two have almost no Latin
models and remain:
- **`6c18738a`:** x·y = y·x, x∘y = y∘x, x·(y∘x) = y∘x, x·y = (y·y)∘x. Here x·x is the identity element of the
  ideal x∘S, and x·y = (x·x)∘y. Determination is the uniqueness of that identity. With ∘ associative it collapses to
  · = ∘. Are commutative magmas whose principal ideals contain their own identity studied?
- **`48c8f156`:** x·(y·y) = x, (x·(y·z))·(z∘y) = x, ((x·x)∘y)·(y·x) = x. Every right translation of · is an
  involution, and ∘ determines ·. How does it?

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

## Infinite-only non-implications

A–D, S1, S9 and S11 in [`REPORT.md`](../REPORT.md). Their countermodels are certified, but they are necessarily
infinite. They are candidates for the TPTP library's non-theorem problems.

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

Next: [how this was made](how-made.md).
