# Candidates studied closely

[← README](../README.md)

Each has a memo in [`notes/`](../notes). Identifications go into the ledger
[`notes/rediscovery.md`](../notes/rediscovery.md). None of these theories is claimed new.

**Set-operation models of the twelve (29 Nov 2026).** All 256 pairs of 2-element tables were checked
(`notes/review_bd131ec_checks.py`, part 1; `71fd2cc6` after Blind). Seven of the twelve have a non-degenerate 2-element model, so a model by set
operations on the subsets of any set. Each also has its De Morgan dual.

| theories | · | ∘ |
| --- | --- | --- |
| `3818b88f`, `de0c0cf3` | symmetric difference x △ y | union x ∪ y |
| `bc43fd42`, `d0e963d9`, `d14ced44` | difference x ∖ y | the reversed difference y ∖ x |
| `1f430506`, `1238c063` | the reversed difference y ∖ x | intersection x ∩ y |
| `55cb2c91`, `1d0a5211`, `742cc445`, `97a7dfcf`, `71fd2cc6` | only degenerate 2-element models | |

So a specialist can read the seven as weakenings of a familiar pair on sets, and the five have no such reading. For
the seven, the next question is which laws of the set pair the theory does not imply. That is the planned "Gap"
measurement (PREREGISTRATION.md, "Review of bd131ec").

**Which set laws they lack** (Wenlin Zhang, by email, 30 Nov 2026; machine-checked, `notes/wenlin_setlaws.py`):
- The three difference candidates lack the overlap law x·(x·y) = y·(y·x), which on sets is u∖(u∖v) = v∖(v∖u). With
  it, each proves x∘y = y·x, so ∘ becomes the transpose of · (E). Without it, ∘ is not determined: a 3-element model
  of all three has ∘(0,2) = 1 while 2·0 = 2.
- `1f430506` and `1238c063` prove neither idempotence nor associativity of ∘.
- `3818b88f` and `de0c0cf3` prove neither associativity of · nor commutativity of ∘.

**The automatic marks have a measured leak.** Fragments of seven known structures reached level 7 in 5 of 65 cases
(REPORT, "C3"). So these candidates rest on the close look. A blind test of it (REPORT, "Blind") gave fresh sessions
nine disguised theories. They named 6 of the 7 known ones, and described the seventh, `71fd2cc6`, exactly as the
ledger does. Those 7 were easier than these candidates.

**Blind12 (30 Nov 2026): ten of the twelve are fragments of named classes** (REPORT, "Blind12"). Each theory went to a
fresh session in a disguised form. By the preregistered rule, ten are identified as fragments: the laws hold in a named
class under the terms below, E proves it, and the terms are non-degenerate on a subdirectly irreducible member. Not
one is an equivalence. Each study, like each memo below, found that the theory itself is no named variety.

| theory | named class | x · y | x ∘ y | ledger |
| --- | --- | --- | --- | --- |
| `1238c063` | pseudocomplemented semilattices | y ∧ x* | x ∧ y | 15 |
| `d0e963d9` | interior (S4) algebras | □y → x | □(□x → y) | 16 |
| `3818b88f` | rings of characteristic 3 | −(x + y) | x + (x − y)² | 17 |
| `d14ced44` | pseudocomplemented semilattices | x ∧ y* | (y ∧ x*)** | 18 |
| `55cb2c91` | Jónsson–Tarski algebras | ⟨p₁x, p₁p₁y⟩ | ⟨⟨p₂x, p₂p₁y⟩, p₁p₁x⟩ | 19 |
| `1f430506` | ortholattices | y ∧ x′ | x ∧ y | 20 |
| `97a7dfcf` | the group variety of S₃ | xy²x⁻¹y⁻² | (yx)²((xy)²)⁻¹ | 21 |
| `bc43fd42` | Heyting algebras | ¬¬y → x | x → y | 22 |
| `742cc445` | the ring ℤ/4ℤ | x + (x+y)(y+y²) | x + (x+y)(x+x²) | 23 |
| `de0c0cf3` | totally symmetric quasigroups | xy | y((xx)((xy)(xy))) | 24 |

**12 Dec 2026: the other two, by a second look that was not blind** (REPORT, "Settling"; the user's decision to count
them). Level 8 is now empty.

| theory | named class | x·y | x∘y | ledger row |
|---|---|---|---|---|
| `1d0a5211` | abelian lattice-ordered groups with halves | x ∨ (−y) | y ∨ (y − x)/2 | 25 |
| `71fd2cc6` | interior (S4) algebras | □◊x ∧ □◊y | ◊(x·y) | 26 |

Blind12 itself found `71fd2cc6` to be commutative g-dimonoids plus one law, again, and no fragment for `1d0a5211`.
The Jónsson–Tarski one counts by the rule as written, but those algebras realize every coordinate
selection, so it says little more than that the theory has a non-degenerate model.

**Fragments are nearly universal (Reach, 30 Nov 2026; REPORT, "Reach").** With terms of any length, 75 of the 77
theories at level 7 and 117 of 120 random theories have a model in a small structured algebra of a named class, for
example the 3-element p-semilattice, MO2, or the 8-element Heisenberg Lie ring over 𝔽₂. `1d0a5211` has one too, on a
4-element quasigroup. So a fragment is no evidence that a theory is known, and a missing classical model was evidence
of novelty only because our probes used short terms. What would count is an equivalence with a named variety, and
none has been found for any of the twelve.

## X6's top entries (N1 ranks 1, 3, 4, 5), and X7's `de0c0cf3` (rank 2)

- **`3818b88f`: a triple system with a selector.** It is equivalent to a totally symmetric quasigroup `·`
  (commutative, `x · (x · y) = y`) with an idempotent `∘` such that `x ∘ (x · y) = x ∘ y` and `(x · x) ∘ x = x` (E,
  both ways). So `x ∘ y` depends only on `x` and the block `{x, y, x · y}`. No source pairs a triple system with
  such an operation. But ∘ is very free: on 4 elements, any choice of one value per (point, block) works
  (`notes/3818b88f_models.py`), so this may be a known kind of structure, a choice function on a triple system.
- **A family of three (`bc43fd42`, `d0e963d9`, `d14ced44`).** All three strengthen a common core in different ways:
  every square is a right identity for `·`, and left multiplication cannot tell `y · z` from `z ∘ y`. With `·` =
  `∘` each becomes the left-zero band.

The close look identified none of them. Blind12 found a fragment for each: `3818b88f` in rings of characteristic 3,
`d0e963d9` in interior algebras, `d14ced44` in pseudocomplemented semilattices, `bc43fd42` in Heyting algebras
(ledger rows 17, 16, 18, 22). Memo: [`notes/x6_top4.md`](../notes/x6_top4.md).

## `de0c0cf3` (X7, N1 rank 2): `3818b88f` with one law fewer

T = {x·(x·y) = y, (x·y)∘y = x∘y, (((x·x)∘x)·y)·y = x}.
- **Plain reading** (E both ways): `·` is a totally symmetric quasigroup, and `∘` is idempotent and, for each `y`,
  constant on the pairs `{x, x · y}`.
- **Against `3818b88f`:** with `∘` reversed, `3818b88f` implies T, but not the other way. `3818b88f`'s extra law
  fails on a 3-element model of T, and E saturates on it.
- **Models:** ∘ is even freer: 65,536 models on 4 elements, against `3818b88f`'s 1,024. In closed form (Wenlin
  Zhang, [AlyciaBHZ](https://github.com/AlyciaBHZ), and Haobo Ma (ChronoAI), by email, 29 Nov 2026): a labelled base with n elements, m of
  them not idempotent, carries n^k models of T with k = n(n−1)/2, and n^(k−m) of `3818b88f`. We checked this on every
  base up to 6 elements (`notes/review_bd131ec_checks.py`, part 3). Her pointer for the base: Raines and Rodger,
  Discrete Math. 176 (1997).
- **Shadow:** with `·` = `∘`, only one-element models remain.

The close look did not identify it. With `3818b88f` it forms the first two-member family of the
[families statistic](families.md). Blind12 found it a fragment of totally symmetric quasigroups, with `∘` a 6-operation
term that is a projection on the medial ones (ledger row 24). Memo: [`notes/de0c0cf3.md`](../notes/de0c0cf3.md).

## `1f430506` (X11, N1 rank 1): squares are left identities, and ∘ is a commutative choice

- **The claim.** `(x · y) · (x ∘ z) = z ∘ x` and `((x ∘ y) · (z · z)) · x = x`. Together they imply
  `(x · x) · y = y` (every square is a left identity; ETP Equation 31), and then `x ∘ y = y ∘ x`. Neither law alone
  implies either.
- **The models (a theorem, checked against Mace4 for n ≤ 3).** A magma plus a commutative `∘` that picks each `x ∘ y`
  from a set `W(x, y)` fixed by `·`. The `·`-parts are exactly the magmas with `(x · x) · y = y` that have a right
  zero.
- **Its shadows are weak.**
  - The laws of `·` alone that it implies are exactly those of Equation 31.
  - Of `∘` alone it implies only commutativity.
  - With `x · y = x ∘ y`, only one-element models are left, and an associative `·` collapses to `x · y = y`.
- **Literature.** Equation 31 is studied for semigroups and quasigroups, and neither fits here. No source was found for
  the whole theory.
- **Blind12.** A fragment of ortholattices, with `x · y = y ∧ x′` and `x ∘ y = x ∧ y` (ledger row 20).
- **Sibling.** `1238c063` (N1 rank 2) shares the first law and both emergent laws, but it is a different variety.

Memo: [`notes/1f430506.md`](../notes/1f430506.md).

## `1238c063` (X11, N1 rank 2): the sibling, with another condition on ∘

- **The claim.** `(x · y) · (x ∘ z) = z ∘ x` and `(x · ((x ∘ y) · x)) · y = y`. The first law is `1f430506`'s. Together
  they imply the same `(x · x) · y = y` and `x ∘ y = y ∘ x`, and neither law alone does. Hand proof: 1 step for
  commutativity, 8 for the rest.
- **The models (a theorem, checked against Mace4 for n ≤ 3).** Again a magma plus a commutative `∘` that picks each
  `x ∘ y` from a set fixed by `·`. Only the second condition differs: `x · ((x ∘ y) · x)` must fix `y` from the left,
  and the same with `x` and `y` swapped.
- **The same shadows.** The `·`-parts, the laws of `·` alone and the laws of `∘` alone are exactly those of `1f430506`.
- **One family of three.** Both theories are proper subvarieties of V = {`(x · y) · (x ∘ z) = z ∘ x`,
  `(x · x) · y = y`}. On 2 and 3 elements all three have the same models (12 and 1,491). On 4 every model of V
  satisfies one of the two second laws; on 5 one satisfies neither.
- **Literature.** With the operations identified, the second law is ETP Equation 2533, which has no name. No source was
  found for the theory.
- **Blind12.** A fragment of pseudocomplemented semilattices, with `x · y = y ∧ x*` and `x ∘ y = x ∧ y` (ledger row 15).

Memo: [`notes/1238c063.md`](../notes/1238c063.md).

## `71fd2cc6` (X12, N1 rank 18, X12's top score): a commutative g-dimonoid with one more law, a fragment of interior algebras

T = {x·y = y·x, x∘(x·y) = y∘x, (x∘y)·z = y·(z·x)}.
- **Structure** (E): both operations are commutative semigroups, and both associativities are emergent. Each
  operation cannot tell the other's products from its own one level down: `x · (y ∘ z) = x · (y · z)` and
  `x ∘ (y · z) = x ∘ (y ∘ z)`. With `x ∘ (x ∘ y) = x ∘ y` that is the whole theory (E, both ways).
- **The models, in general:**
  - Call `a` and `b` twins if `a · z = b · z` for every `z`.
  - The models are exactly a commutative semigroup with `x·x·y·z = x·y·z`, together with any choice of one element in
    each twin class of products. Then `x ∘ y` is the chosen twin of `x · y`.
  - Proved by hand from two lemmas E proves, and checked on every model with up to 4 elements (764 labelled models,
    324 non-degenerate).
- **A subvariety of a named variety, so not identified.** T is equivalent to the axioms of commutative g-dimonoids
  plus `x ∘ (x ∘ y) = x ∘ y` (E both ways). Ledger row 13 counted this as an identification until 29 Nov 2026. Blind's
  rule counts only an equivalence with a named structure or a fragment of one, so the row is withdrawn and the theory
  went back to level 8 until 12 Dec. A blind session found the same relation without a hint (REPORT, "Blind", s8). g-dimonoids are Loday's dimonoids without their middle axiom (Movsisyan, Davidov and Safaryan 2014;
  the commutative ones Zhuchok and Zhuchok 2015; counts of small ones, Gavrylkiv 2026). The middle axiom fails in most
  models of T, which is why our catalogue, which has dimonoids, found no relation.
- No source was found for the description of the models by twins.
- **Blind12** found the same relation again, without a hint (E both ways, 10/10). It stayed at level 8 until 12 Dec.
- **A natural model (12 Dec).** In any topological space, x·y = □◊x ∧ □◊y and x∘y = ◊(x·y): one region, written as a
  regular open set and as a regular closed set. E proves the laws in interior algebras, so this is a fragment of them
  (ledger row 26; [`notes/settle.md`](../notes/settle.md)).

∘ is a selector on classes defined by ·, as in `3818b88f` and `de0c0cf3`, where it chooses on the blocks of a triple
system. Memo: [`notes/71fd2cc6.md`](../notes/71fd2cc6.md).

## `55cb2c91` (N1 rank 6): the nearest thing to the jazz aim so far

- **The claim.** Two laws, `x · (x ∘ y) = x` and `x · y = ((y · z) · x) ∘ x`. Together they imply
  `(x · y) · y = x · y`.
- **Plain reading (E, both ways).** The theory is equivalent to `x · (y · z) = x · y`, `x · (x ∘ y) = x` and
  `x · y = (y · x) ∘ x`.
- **Structure (Lean `reduct_iff`).** The `·`-parts of its models are characterized exactly. `∘` acts as a partial
  swap `y · x ↦ x · y`: forced wherever the swap is defined, and free elsewhere.
- **Its one-operation shadow is trivial.** With `x · y = x ∘ y`, only one-element models are left.
- **Literature.** Related in pieces only: ETP Equations 327 and 378, and Waldhauser's idempotent case. No source was
  found for the whole theory.
- **Blind12.** A fragment of Jónsson–Tarski algebras (a bijection A ≅ A × A), counted by the rule as written (ledger
  row 19). Those algebras realize every coordinate selection, so this adds little to the reading above.

Memo: [`notes/55cb2c91.md`](../notes/55cb2c91.md).

## `1d0a5211` (N1 rank 7): Stein's law split across two operations

- **The claim.** `x · (x ∘ y) = y ∘ x` and `(x ∘ (y · z)) ∘ z = z`.
- **Reading.** With one operation, the first law is Stein's first law, `x(xy) = yx` (ETP 335). The second law alone
  gives `(x · y) ∘ y = y`.
- **Synergy.** The emergent law `x · (x ∘ (y · x)) = x` takes two rewriting steps: real, but shallow.
- **Shadow.** With `x · y = x ∘ y`, only one-element models are left. Not identified.
- **Blind12.** Not identified again. The study reduced the theory to the same two laws (E both ways) and found no
  fragment. It stayed at level 8 until 12 Dec.
- **Reach.** It has a model on a 4-element quasigroup, with x · y = y(xx) and x ∘ y = (yy)(xx). As with almost every
  theory, that is a fragment of var(Q), not a name.
- **A natural model (12 Dec).** On the reals, x·y = max(x, −y) and x∘y = max(y, (y − x)/2), the nearest-point
  projection onto x + y ≥ 0. It holds in every abelian lattice-ordered group with halves (E). And `55cb2c91` is this
  theory plus one law, up to relabelling. Ledger row 25 ([`notes/settle.md`](../notes/settle.md)).

Memo: [`notes/1d0a5211.md`](../notes/1d0a5211.md).

## `a9295908` (N1 rank 8): a fragment of Heyting algebras, reached from an odd angle

- **The claim.** `x · (x ∘ x) = x`, `(x ∘ y) · y = y` and `x · y = x ∘ (y · x)`.
- **Plain reading (E, both ways).** A commutative, idempotent `·` that need not be associative, with
  `x ∘ (x · y) = x · y` and `(x ∘ y) · y = y`.
- **Models.** Read `·` as ∧ and `x ∘ y` as `(y → x) → y`: every Heyting algebra is a model (Lean). On chains this `∘`
  is the strict-order connective of Gödel logic (Baaz, Ciabattoni and Zach, 2000).
- **Verdict.** Identified (ledger row 11). The search knew nothing of Heyting algebras.

Memo: [`notes/a9295908.md`](../notes/a9295908.md).

## `742cc445` (N1 rank 9): McKenzie's L1 with a non-lattice partner

- **The claim.** `x · (y ∘ (x ∘ z)) = x`, which is McKenzie's lattice law L1, and `x ∘ ((x ∘ y) · (z ∘ x)) = x`, which
  fails in the 2-element lattice.
- **Synergy.** Together they force one absorption law, idempotence of both operations and `x ∘ (x ∘ y) = x`. Neither
  law alone gives any of these (E).
- **∘ is never associative.** With ∘ associative, the theory collapses to `·` = `∘` (E). That rules out every
  band-based family: skew lattices, quasilattices, paralattices.
- **Literature.** No source found.
- **Blind12.** A fragment of the ring ℤ/4ℤ, with terms of degree 3 (ledger row 23).

Memo: [`notes/742cc445.md`](../notes/742cc445.md).

## `97a7dfcf` (N1 rank 10): a nilpotent pair

- **Plain reading (E, both ways).** With 0 = `x · x`: `(x · y) · z = 0`, `x ∘ (y · z) = 0` and
  `x · (y ∘ x) = x ∘ y`.
- **Shadow.** With `·` = `∘` it is a null semigroup.
- **Literature.** No source found.
- **Blind12.** A fragment of the group variety generated by S₃, with `x · y = [x, y²]` (ledger row 21).

Memo: [`notes/97a7dfcf.md`](../notes/97a7dfcf.md). The light look at rank 6, `7ec7f8f5` (the same nilpotent family), is
in [`notes/n1_ranks4-6.md`](../notes/n1_ranks4-6.md).

## Other identifications

- **X5's top candidates** (ledger row 12). `·` is a Steiner loop, and `∘` is the same loop translated by a constant.
- **`31d6d970`.** One variety, found three times. With associativity it is exactly Leech's rectangular skew lattices.
- **`10c98c4b`.** Its core is a Δ-bijective pair, from the Yang–Baxter literature.
- **`e1d5daf1`** (ledger row 14; Blind). A fragment of distributive p-algebras: x·y = (x∧y*)∨(x*∧y**), x∘y = (y·x)**.

Next: [patterns across the runs and families](patterns.md).
