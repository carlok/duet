# Open problems

[← README](../README.md)

Each one defeated E, Vampire, Prover9 and finite-model search in our budgets. A proof, a finite countermodel, or an
infinite one with a checkable construction settles it.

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
