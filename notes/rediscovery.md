# Rediscovery ledger (started 22 Nov 2026)

Every case where something the search found turned out to be already known, or a disguise of something known. For
each: what it is, how it was identified, and how long that took. Times are UTC, taken from commit times. The search
and its score never read this file (rule 6). R1 (PREREGISTRATION.md) measures rediscovery systematically against a
fixed catalogue; this ledger records the cases one by one, including those R1 cannot see.

Routes:
- **automatic**: a pipeline check (`soup.fragments`, `soup.split`, `soup.relabel`, `soup.hidden`, `soup.rediscover`);
- **prover**: an E equivalence written by hand for one candidate;
- **literature**: web search, zbMATH, papers, a delegated lookup. Literature work is done outside the search, by us
  with an LLM, and counts only after a source is read or a machine check passes.

| # | Found by the search | Turned out to be | Route | Source | Time to identification |
| --- | --- | --- | --- | --- | --- |
| 1 | L1 x·(y∘(x∘z)) = x and L2 x∘(y·(x·z)) = x (first sessions) | two of the four laws of McKenzie's 1970 lattice basis | literature | McKenzie 1970, via Veroff's lattice-basis page | about a day (found in the cloud sessions, identified 21 Nov morning) |
| 2 | 330 of T4's 998 prior-arm theories | fragments of the named theories, nearly all of lattices | automatic (`soup.fragments`) | T3's named list | at the end of the run |
| 3 | `4dc33674` and 12 more of the 81 candidates | split: a ·-theory and a ∘-theory side by side, bridges in disguise | automatic (`soup.split`, written for this on 22 Nov) | none needed | about 1–5 h after verification (the check did not exist before 02:35) |
| 4 | `8a512957`, `977c3603` | idempotent left quasigroups with ∘ written as the division | automatic (`soup.relabel`), then a prover equivalence | standard notion | about 1–5 h (the check did not exist before 02:38) |
| 5 | `1ca933c1`, `3078949b`, `87137d88` | subvarieties of the absorption pairs | automatic (`soup.relabel`) | T3's named list | same night |
| 6 | `10c98c4b`'s core B = {(x·y)∘(y·x) = x, (x∘y)·(y∘x) = x} | Δ-bijective algebras with their dual operation, from the Yang–Baxter literature | prover (B isolated by E, 04:20), then literature (06:21) | Bonatto, Kinyon, Stanovský, Vojtěchovský, arXiv:1910.02148, Lemma 2.10; Rump 2005 | about 3 h after verification. The first literature pass looked only at Latin squares and missed it. |

| 7 | `69dfbd8e` (X2, rank 3) | the variety of `2dc27508` (rank 10, from the earlier runs), axiomatized differently | prover: the two convergent presentations had the same 10 rules, then E both ways | none needed | about 40 min after X2 ended. The ranking had not noticed: it deduplicates only up to the dualities. |
| 8 | `3e068fa6` (X2, rank 11) = {(x∘y)·(y∘x) = y, x·x = x, x∘x = x} | half of the Δ-bijective core (relabelled), plus idempotence; its finite models are Δ-bijective pairs | prover (E's 3-rule presentation), then the argument "injective on a finite set means bijective" | as row 6 | about 40 min after X2 ended |
| 9 | `31d6d970` (X3, rank 3) = {x·(x∘y) = x, (x∘y)·y = y, (x·x)·(y·x) = x, (x·y)·(x·x) = x} | its associative case is a rectangular band with ∘ the transpose, which is term-equivalent to the rectangular skew lattices; laws 1–2 are Leech's absorptions a∧(a∨b) = a, (b∨a)∧a = a | literature (web-only agent: Leech's book, Prop. 1.3.14), then E both ways (`notes/31d6d970_checks.py`) | Leech 2020, Zbl 1530.06001 | about 50 min after X3 ended (11:08 → 12:00 UTC) |
| 10 | `31d6d970` (X3), `69dfbd8e` (X2) and `2dc27508` (the early runs) | one variety, reached three times from different axioms. Row 9's identification covers all three. | automatic (`soup.dedupe`, 18:10 UTC), rechecked by E both ways under rev∘ and rev·, with equal model counts on 3 and 4 elements | none needed | rows 7 and 9 had two of the three; dedupe joined them about 7 h after X3 |
| 11 | `a9295908` (t4-prior; N1 rank 3) = {x·(x∘x) = x, (x∘y)·y = y, x·y = x∘(y·x)} | a fragment of Heyting algebras under a term interpretation. With · = ∧ and x∘y = (y→x)→y every Heyting algebra is a model; on chains this ∘ is the strict-order connective of Gödel logic. The theory itself is equivalent to a commutative idempotent groupoid with x∘(x·y) = x·y and (x∘y)·y = y. | structure by E and Mace4 (`notes/a9295908_checks.py`); literature (targeted web-only agent), then an argument in two lines and Lean (`heyting_model`) | Baaz, Ciabattoni and Zach, LPAR 2000, §2 (the connective) | found in T4 (21 Nov night), ranked by N1 at 18:12, identified about 1 h 40 min later (19:54 UTC, 22 Nov) |
| 12 | 18 of X5's 20 top candidates (`ebb197cc`, `379c1621`, `6005984f` and 15 more; 16 by hand, 2 more by `soup.hidden --param`) | · is a Steiner loop (commutative, x·(x·y) = y, the constant square an identity), and ∘ is the same loop translated by ∘'s identity: x∘y = (x·y)·(z∘z) and x·y = (x∘y)∘(z·z). A one-operation structure with a parameter: a disguise that `soup.hidden` misses, because its terms have no constants. 19 of the 20 have · a Steiner loop. | prover: E, 20–30 s per law (`notes/x5_top3_probe.py`, parts 1–3) | standard notion (Steiner loops, equivalent to Steiner triple systems) | after X5's post-run checks (23 Nov, recorded 01:29 UTC) |
| 13 | `71fd2cc6` (X12, arm fusion6; N1 rank 18; X12's top score) = {x·y = y·x, x∘(x·y) = y∘x, (x∘y)·z = y·(z·x)} | **WITHDRAWN as an identification (29 Nov 2026, after Blind; the user's decision).** Under Blind's rule, a named variety plus one law is neither an equivalence nor a fragment, so the theory is studied but not identified, and it is back at level 8. Blind's s8 found the same relation without a hint. The finding stays: a subvariety of commutative g-dimonoids: T is equivalent to the commutative g-dimonoid axioms (two commutative semigroups with (x·y)·z = x·(y∘z) and (x·y)∘z = x∘(y∘z), ⊣ = ·, ⊢ = ∘) plus x∘(x∘y) = x∘y, which they do not imply. Its models are a commutative semigroup with x·x·y·z = x·y·z and a free choice of one twin per class of products (a, b twins if a·z = b·z for all z), with x∘y the chosen twin of x·y; no source was found for that description. The ·-reduct variety is var{Sℓ₂, N₃} of the survey below. | structure by E and enumeration (`notes/71fd2cc6_checks.py`, parts 1–5); literature (targeted web-only agent); then E both ways against the g-dimonoid axioms (part 6), with the definition read in Gavrylkiv's paper | Movsisyan, Davidov and Safaryan, Algebra Discrete Math. 18 (2014) (g-dimonoids); Zhuchok and Zhuchok, Chebyshevskii Sb. 16(3) (2015) (commutative ones); Gavrylkiv, arXiv:2607.29641 (2026), §1–2 (definitions, read by us); Araújo, Araújo, Cameron, Lee and Raminhos, arXiv:1911.05817 (2019), variety 26 (read by the agent only) | pushed 26 Nov 19:46 UTC, verified 21:22, ranked by N1 27 Nov 04:20, identified about 06:00 UTC (about 30 min of study) |
| 14 | `e1d5daf1` (X6; N2 rank 35; drawn for Blind with seed 2911) = {x·(x∘x) = x, x·(y∘(x∘y)) = x∘x, (x∘y)·(x·y) = x·x, ((x·y)·z)∘z = y∘x} | a fragment of distributive p-algebras (pseudocomplemented distributive lattices) under a term interpretation: x·y = (x∧y*)∨(x*∧y**) and x∘y = (y·x)**. In a Boolean algebra both terms are the symmetric difference, so this goes beyond the 2-element model; on the 3-chain the two operations differ. The studier found the same terms work in all pseudocomplemented lattices, and that T is strictly weaker than the reduct | Blind study s3 (REPORT, "Blind"): a fresh session given only a disguised form (rev∘, operations renamed); E proved laws 1 and 3 directly and law 2 through the studier's 17-lemma chain, each step re-proved by E here (`soup.blind chain`, deviation 20) | Jipsen, Mathematical Structures, "Distributive p-algebras" (the definition used); Lee, Canad. J. Math. 22 (1970); Lakser, Trans. AMS 156 (1971) | pushed in X6 (23 Nov), drawn for Blind 29 Nov 15:00 UTC, identified 16:22 UTC (58 min of study); chain checked about 16:30 UTC |

Not entered, by the user's decision (29 Nov 2026): `f5fcd26b` (X9; Blind's s9) holds in rings with x³ = x under
x * y = 2x + 2y and x # y = x + 3xy² (E, all six laws). Those rings are generated by ℤ/6 = ℤ/2 × ℤ/3, and on ℤ/2 * is
constant while on ℤ/3 # = x. So the claim is one 6-element model that is a product of two degenerate ones, not an
identification.

Not rediscoveries, kept apart: the synergy pair ETP 55 + 100 (no source found), and the full `10c98c4b` theory (no
source found; `notes/10c98c4b.md`). The full `31d6d970` theory is not associative (both associativity laws fail in
its 3-element model) and has no source found. It is a non-associative weakening of rectangular skew lattices, much as
Fried's weakly associative lattices weaken lattices. Zelinka's anticommutative conservative groupoids, with ∘ their
transpose, are models.

## R1 (22 Nov 2026, 08:31 UTC; REPORT.md, R1)

Against a catalogue of 13 entries fixed in advance, the search rediscovered 7: lattice, skew lattice, absorption
pair, bisemilattice, idempotent left and right quasigroups, and weakly associative lattices. That is also 7 of the
12 entries that were not added post hoc. Exact equivalences:
- 12 different bases for lattices;
- 17 axiomatizations of absorption pairs;
- 3 of Fried's weakly associative lattices (X1; that name was not on T3's list).

All of these were found by an automatic check (`soup.rediscover`). Of the 99 top candidates, 44 are identified by
an automatic route: split, division, or a catalogue relation. The ledger rows above are the cases that needed a
prover by hand or the literature.
