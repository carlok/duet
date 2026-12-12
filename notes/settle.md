# The two survivors, second look: what they are (12 Dec 2026)

Post-close, post hoc except where marked. The two theories left at level 8, with f = · and g = ∘:
- `1d0a5211` = { A: x·(x∘y) = y∘x, B: (x∘(y·z))∘z = z }
- `71fd2cc6` = { x·y = y·x, x∘(x·y) = y∘x, (x∘y)·z = y·(z·x) }

**Short answer.** They are not the tip of something unknown. Each has a natural classical model that the project had
missed, proved below. They share one law that is fairly rare in the collection, but otherwise they are not alike.
The law leads to a small theorem about pairwise updates on graphs.

Scripts (each with its `.out`): `settle_e.py` (the laws on the two theories), `settle_models.py` (the models and the
relative), `settle_lgroup.py` (ordered groups; where the laws live), `settle_theorem.py` (brute force for the theorem,
the step c), `settle_scan.py` (preregistered base rates), `settle_confirm.py` (E on its hits), `settle_scan2.py`
(every verified theory; containments).

## 1. `1d0a5211` is projection onto a constraint

Take the real numbers and the constraint x + y ≥ 0. Let

    x·y = max(x, −y),    x∘y = max(y, (y − x)/2).

The pair (y∘x, x∘y) is the point of the half-plane x + y ≥ 0 nearest to (x, y). Both laws hold (z3).
- **Why A holds.** The two sides move by the same amount, so my old state and your new one give my new one.
- **Why B holds.** y·z is the least change of y that satisfies the constraint with z. A further update only raises it,
  and the constraint survives raising.
- **The step.** Let each side move by c times the deficit −x − y, and · by c/(1 − c) times it. For 0 < c, law A holds
  when c < 1, and law B also needs c ≥ 1/2. So the theory holds exactly for 1/2 ≤ c < 1 (z3 with c a variable for
  c ≥ 1/2; below 1/2 by hand: B fails when y + z < 0 and x is large). The model on the rationals in `notes/survivors.md` is
  c = 3/4. In the relaxation method for linear inequalities (Agmon; Motzkin and Schoenberg, 1954) this is a
  relaxation parameter 2c from 1 up to, not including, 2.
- **Named class.** The terms x ∨ (−y) and y ∨ (y − x)/2 satisfy A and B in every abelian lattice-ordered group with
  halves, so in every vector lattice (E, 14 lemmas; distributivity of the lattice is a standard theorem, taken as an
  axiom). On ℝ, a chain and so subdirectly irreducible, both are essentially binary and they differ.

**A relative nobody had noticed.** `55cb2c91`, N1's first rank 1, is `1d0a5211` plus one law, after the relabelling
x·y → y∘x, x∘y → y·x (E, both ways, 9–10 steps):

    N: (z∘y)∘x = y∘x        (your earlier updates do not matter to me)

N fails in a 3-element model of `1d0a5211`, so the containment is proper. `55cb2c91` is in the ledger (row 19) as a
fragment of Jónsson–Tarski algebras, and its models are models of `1d0a5211`. So `1d0a5211` was already a fragment of a
named class by Blind12's rule, through a theory we had identified. `soup.dedupe` tests equivalence only, so it could
not see this.

## 2. `71fd2cc6` is one region written in two ways

In a topological space (an interior algebra, with interior □ and closure ◊) let

    x·y = □◊x ∧ □◊y,    x∘y = ◊(x·y).

□◊x is the regular open set of x. So x·y is the common part of two regions, written as a regular open set, and x∘y is
the same region written as a regular closed set. This is the twin choice of the 27 Nov theorem made visible: a set and
its closure multiply alike, and ∘ always picks the closed representative.
- E proves the three laws from the interior algebra axioms through 12 lemmas. They hold in all 389 topologies on 1–4
  points.
- The two operations differ already on 3 points (opens ∅, a, b, ab, abc: a·a = {a}, a∘a = {a, c}). That 8-element
  interior algebra is subdirectly irreducible (computed), and both operations are essentially binary on it.

## 3. The law they share

Read x∘y as the new state of y after it meets x, so a meeting takes (x, y) to (y∘x, x∘y).
- **S:** (x∘y)∘(y∘x) = y∘x. One meeting settles a pair.
- **W10:** (z∘(x∘y))∘(y∘x) = y∘x. My partner's later updates do not unsettle me.
- **W01:** (x∘y)∘(z∘(y∘x)) = z∘(y∘x). My later updates do not unsettle me towards my old partner.

| | S | W10 | W01 |
| --- | --- | --- | --- |
| `1d0a5211` | yes (E) | yes (E) | no (3-element model) |
| `71fd2cc6` | yes (E) | no (2-element model) | yes (E) |

Each proves S and one half, and not the same half.

**Theorem.** For a groupoid (Q, ∘) these are equivalent:
1. S, W10 and W01 hold;
2. on every finite graph, for all initial states, any sequence of meetings that visits every edge at least once ends
   with every edge settled (a further meeting on it changes nothing);
3. the same for the path with two edges.

*Proof.* Write p R q if p∘q = q and q∘p = p.
- (1 ⇒ 2) S, for (x, y) and (y, x), says that a meeting ends in R. If p R q, then p = q∘p and q = p∘q, so W10 with
  x = q, y = p gives (z∘p)∘q = q, and W01 with x = p, y = q gives q∘(z∘p) = z∘p. So (z∘p) R q: no later update
  breaks R.
- (2 ⇒ 3) is a special case.
- (3 ⇒ 1) Let x meet y, then y meet z. The edge xy is settled when W10 holds for (x, y, z) and W01 for (y, x, z).
  W10 implies S (E, 7 steps). ∎

Checked by brute force: of the 16 groupoids on 2 elements and the 19,683 on 3, exactly 5 and 229 satisfy the three
laws, and exactly those settle the two-edge path. They also settle the triangle, the 4-vertex star, path and square,
and K₄ (on 3 elements, K₄ with 103 of its 720 orders).

**Where the three laws live already (E).**
- Implication in Hilbert algebras (intuitionistic logic), x∘y = x → y.
- Truncated subtraction, x∘y = y ⊖ x, in commutative BCK-algebras with S. There S is a known law: it is the
  prelinearity identity that defines the Łukasiewicz BCK-algebras (V. Cenker, arXiv:2501.12017, section 2).
- The projection of section 1, for every step from 1/2 to 1.

No source was found for the theorem, or for a name for S outside BCK-algebras. That is five web searches, so weak
evidence. The proof is four lines, so it may well be folklore.

## 4. Is it a signature? (preregistered)

- **G1 holds, narrowly.** 7 of the other 76 level-7 theories have S in some orientation (9.2%; the bound was 10%). E
  confirms every hit. Base rates elsewhere: structured theories 113 of 3,401 (3.3%), random 6 of 120 (5.0%), R1's
  catalogue 3 of 13.
- **G2 fails, clearly.** By the similarity of all their consequences of order ≤ 4, 72% of the 3,003 pairs at level 7
  are at least as alike as these two (cosine 0.026; median 0.074). The nearest theory to `1d0a5211` is `55cb2c91`
  (0.785), which led to section 1.
- **Exploratory: is there an iceberg behind W10?** 68 of the 11,082 distinct verified theories have it, none of them
  structured, and all from the runs up to X3, before the fusion arms. So this is a corner the search visited and
  left, not one it missed.

## 5. What the containments show

Up to relabelling, E proves 25 containments among the 78 theories, and 60 of the 78 lie inside no other. A fragment
passes upwards: if a theory contains a fragment of a named class, it is one too, with the same terms. So `83e82b8f` and
`b1cf6dc0`, which contain `e1d5daf1` (ledger row 14), are fragments of distributive p-algebras as well. The gate passes
"known" only between equivalent candidates.

## Caveats

- S, W10 and W01 were read off the two theories before the scan. Only the base rates were unknown.
- "Fragment" is a low bar: Reach found structured classical models for almost every theory, random ones included. These
  two models say more than most, because each explains every law of its theory. That is a judgement, not a measurement.
- No equivalence with a named class is claimed. `1d0a5211` has finite models, and a non-trivial ordered group has none.
- The ledger and the funnel are unchanged. By Blind12's rule both theories would now count as identified, and level 8
  would be 0. That is the user's decision, as it was on 30 Nov.
