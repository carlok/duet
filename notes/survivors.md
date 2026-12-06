# What was left open at the close: twins, and truths that hold only in finite models

Post hoc, 6 Dec 2026, after the close: a one-hour look the user asked for, to have something to say in the reply to
Wenlin Zhang. Not preregistered. Nothing here is called new, and no literature search was made for it.

The four theories: the two left at level 8 (`71fd2cc6`, `1d0a5211`) and the two the Det scan left open (`6c18738a`,
`48c8f156`).

Checks (each `.py` has its output in the `.out` of the same name):
- `notes/survivors_e.py`: E, 60 s per goal, 20 goals, 17 proved. The 3 left open are settled in part 2 below.
- `notes/survivors_faith.py`: E, 60 s per goal, 20 goals, all proved; and a count of twin-free models.
- `notes/survivors_counts.py`: every model on 2–4 elements (Mace4, complete) against each description, as a set.
- `notes/survivors_austin.py`: E on the finite-only proofs (9 of 10 goals proved, the tenth is the non-theorem);
  z3 on the model over the rationals (7 of 7 statements).
- `notes/survivors_lq.py`, `notes/survivors_lq1.py`: the searches that found neither a proof nor a model.
- `notes/survivors_rho.py`: the last section.
- `notes/survivors_s11.py`: E on S11's finite-only proof (9 of 10 goals proved, the tenth is the non-theorem).

## 1. Without twins, three of the four are one-operation theories

Two elements are **twins** when they multiply every element in the same way: a·z = b·z for all z (the same row of
the table of ·). For `48c8f156` the side is the other one, z·a = z·b (the same column).

| Theory | What · cannot see | Its models without twins (E, both ways) |
| --- | --- | --- |
| `71fd2cc6` | x∘y is a twin of x·y | the semilattices, with ∘ = · |
| `48c8f156` | z∘y is a (column) twin of y·z | the Steiner loops, with ∘ = · |
| `6c18738a` | x·x is a twin of x | the 2-semilattices, with ∘ = · |
| `1d0a5211` | not twins: see part 2 | 80 of its 838 models on 4 elements have no twins at all |

So each of the first three is a classical variety with one operation, and a model can leave it only at twins. The
second operation is then a choice made inside what the first cannot tell apart. That is why the model counts below
are products, like the n^(n(n−1)/2) that Wenlin Zhang and Haobo Ma found for `de0c0cf3`.

"Both ways" means: the theory plus "no twins" proves the laws in the third column and ∘ = ·, and the variety in the
third column with ∘ = · proves the theory. Semilattices, 2-semilattices (commutative, idempotent, x(xy) = xy) and
Steiner loops (commutative, x(xy) = y, x(yy) = x) have no twins.

### The descriptions

Each one was derived by hand from the E lemmas, then compared as a set with every model on 2, 3 and 4 elements.

**`6c18738a`**: x·y = y·x, x∘y = y∘x, x·(y∘x) = y∘x, x·y = (y·y)∘x. Let I be the set of values of ∘.
- (I, ∘) is a 2-semilattice, and · = ∘ whenever one argument is in I.
- Every x outside I has its square e(x) = x·x in I and multiplies like it: x·y = e(x)∘e(y) for all x and y (with
  e(z) = z on I), and x∘z = e(x)∘z for z in I.
- For x and y both outside I (x = y allowed), x∘y is any w in I with e(x)∘w = w and e(y)∘w = w. Nothing else is
  required.
- Count over a fixed (I, ∘) and a fixed e: the product, over the unordered pairs {x, y} outside I, of the number of
  such w. With I a chain of m elements and k outside elements all sent to its bottom: m^(k(k+1)/2).
- The operations differ only on pairs outside I. ∘ determines · (e(x) is the least element of x∘S), and · does not
  determine ∘.
- Models on 2, 3, 4 elements: 4, 32, 600 labelled (2, 7, 33 up to isomorphism). The description gives the same sets.

**`48c8f156`**: x·(y·y) = x, (x·(y·z))·(z∘y) = x, ((x·x)∘y)·(y·x) = x. It is equivalent to
{ x·(y·y) = x, (y·x)·x = y, x·(z∘y) = x·(y·z), (x·x)∘y = x·(y·x) } (E, both ways).
- Every column of · is an involution and squares are right identities.
- x·(y·x) is a column twin of y, and depends on x only through x·x.
- Row z of ∘: if z = x·x then z∘y = x·(y·x). If z is not a square, z∘y is any column twin of y·z, chosen freely
  for each y.
- Count over a fixed ·: the product, over the non-squares z and all y, of the size of the twin class of y·z.
- Models on 2, 3, 4 elements: 3, 1, 3,077 labelled (2, 1, 138 up to isomorphism). The description gives the same
  sets. On 4 elements 3,060 of the 3,077 have ∘ different from · and from · reversed.

**`1d0a5211`**: A x·(x∘y) = y∘x, B (x∘(y·z))∘z = z. Here ∘ is the base and · is built on it.
- A says y·z = u∘y whenever z = y∘u. So · is the left division of ∘ read backwards, y·z = (y\z)∘y, wherever a
  quotient y\z exists.
- In the other cells B says only that y·z is some p with (x∘p)∘z = z for all x. Each such cell is chosen freely.
- Count of · over a fixed ∘: the product, over the cells (y, z) with z not in row y of ∘, of the number of such p.
  It matches the true count on each of the 1, 25 and 1,833 tables of ∘ that occur on 2, 3 and 4 elements, and on
  all 19,683 tables on 3 elements (25 admit a ·, 43 models). Models: 1, 43, 19,453 labelled (1, 8, 838 up to
  isomorphism).
- E: (x∘y)∘(y∘x) = y∘x. If every column of · is onto, then x∘y = y and x·y = x, so the model has one element. So ·
  is never a quasigroup on more than one element, which answers the question at the end of `notes/1d0a5211.md`.

**`71fd2cc6`**: the description is in `notes/71fd2cc6.md` (27 Nov): a commutative semigroup with x·x·y·z = x·y·z,
and x∘y is one chosen element of the twin class of x·y. New here: without twins it is a semilattice with ∘ = ·.

## 2. A statement true in every finite model and false in an infinite one

In `1d0a5211` the freedom sits where ∘ has no left quotient. So what if all quotients exist?

**Finite models.** In a finite model of `1d0a5211`, if every row of ∘ is a permutation, then x∘y = y and x·y = x.

Proof. With left division, A reads x·y = (x\y)∘x and B becomes a law of ∘ alone, L1: (x∘(u∘y))∘(y∘u) = y∘u. From
L1 and left division E proves: (u∘y)∘(y∘u) = y∘u; if p∘q = q then q∘p = p; if p∘q = q then (x∘p)∘q = q. Fix q
and let F(q) be the set of p with p∘q = q. By the third lemma every row maps F(q) into itself. By the first,
(y\q)∘y is in F(q) for every y. A row is one-to-one, so on the finite set F(q) it is onto. The row of y\q sends y
into F(q), so y is in F(q). Hence F(q) is everything, for every q. ∎
(E proves the conclusion from the laws plus that one finite step, written as "u∘p in F(q) only if p in F(q)".)

**An infinite model.** On the rationals let
- x∘y = y if x + y ≥ 0, and (y − 3x)/4 otherwise;
- x·y = x if x + y ≥ 0, and −2x − 3y otherwise.

This is a model of `1d0a5211`. Every row of ∘ is a bijection, with x\y = y if x + y ≥ 0 and 4y + 3x otherwise, and
(−1)∘0 = 3/4. z3 proves each identity for all reals. Two elements with x + y ≥ 0 leave each other alone; otherwise
each moves the other up, to a pair with positive sum. Rows only move elements up (x∘y ≥ y), so F(q) = [−q, ∞) is
mapped into itself and never onto.

So E and Vampire (300 s and 600 s) found no proof because there is none, and Mace4 found no model because every
finite model obeys the statement. Mace4 searched 2–8 elements completely (size 9 unfinished in 600 s and in 900 s).

**The pilot's four implications A–D are of the same kind.** They were refuted on 21 Nov by saturations, so none is
a theorem, and no finite countermodel was ever found. Each holds in every finite model (goal x·x = x):
- **A** (x·(x∘x) = x, x∘(x∘y) = y, ((x∘y)∘x)·y = x). Law 3 says w ↦ w·y undoes x ↦ (x∘y)∘x. On a finite set it
  undoes it on both sides: ((w·y)∘y)∘(w·y) = w. With w = x, y = x∘x and law 1 this is (x∘(x∘x))∘x = x, and
  x∘(x∘x) = x by law 2, so x∘x = x. Law 3 with y = x then gives x·x = x.
- **B** ((x·y)·y = x, (x·x)∘x = x, x∘(y·(x·y)) = y). Law 3 says w ↦ x∘w undoes y ↦ y·(x·y). Finite:
  (x∘w)·(x·(x∘w)) = w. Put s = x·x in place of x, and w = x: s∘x = x by law 2, so x·(s·x) = x, and s·x = x by
  law 1. So x·x = x.
- **C** (x·(x·x) = x, (x·y)·y = x, (x∘y)·(y∘x) = y). Law 3 makes (a, b) ↦ (b·a, a·b) onto S × S, so it is
  one-to-one when S is finite. With s = x·x, laws 1 and 2 give x·s = x and s·x = x, so (x, s) and (s, x) have
  the same image (x, x). So s = x.
- **D** (x·(x∘x) = x, (x∘y)·x = y, x·((y∘y)∘x) = x). Law 2 says w ↦ w·x undoes y ↦ x∘y. Finite: x∘(w·x) = w.
  Put c = x∘x in place of x, and w = x: c∘(x·c) = x, and x·c = x by law 1, so (x∘x)∘x = x. Law 3 with y = x then
  gives x·x = x.

E proves each goal from the laws plus the finite step (11–13 steps).

**S11 is the same, with an induction.** Its six laws (`prompts/survivors.md`) make p(x) = x·x and q(x) = x∘x
inverse to each other, and its three claims say that both are the identity. The model on the integers has
p(x) = x + 1. For every k ≥ 1 the laws prove z·p^k(z) = p^k(z): E proves the case k = 1 and the step from k − 1 to
k, together with the matching statements for ∘. In a finite model p^m is the identity for some m, and the statement
for k = m is z·z = z. So all three claims hold in every finite model.

In one operation such pairs are the Austin pairs of the Equational Theories Project. `3e068fa6` was an earlier
case, noted on 22 Nov (REPORT, "X2"). That makes seven: A–D, S11, the statement about `1d0a5211`, and `3e068fa6`.

## 3. Conjecture

**Every claim the project refuted only by an infinite model holds in every finite model.** Seven of the seven
looked at do. Two are left to check: S1 and S9 (laws in `prompts/survivors.md`; piecewise-linear countermodels on
ℤ; Mace4 complete to 9 and to 7–8 elements). S7 rests on a sampled hand proof and would come after.

The conjecture is not that every stubborn claim is of this kind. Of the 32 claims that resisted the first provers,
16 fell to finite models of 5 to 13 elements. So for **S12** the question stays open three ways: x·x = x∘x may be a
theorem, true in finite models only, or false on some model of 7 or more elements. Its sibling claim x·x = x looked
the same until a 10-element model refuted it.

How to test a claim of this kind: for every law that says one map undoes another, add the reverse as an axiom and
run E again (for S11, use that a permutation of a finite set has finite order). A claim proved that way is true in
every finite model, and no finite search will ever refute it. A saturation, or a piecewise-linear model on ℤ or on
the rationals, settles the other half.

## What this does not cover

The picture "one operation is a base, the other a choice cell by cell" fits these four and the two theories with a
count from Wenlin Zhang and Haobo Ma. It does not fit all of level 7. Free (28 Nov) measured it as the
rectangularity ρ of one operation over the other: of N2's 77 theories, 26 have ρ = 1 in the better direction and 9
are below 0.5 in both (`notes/survivors_rho.out` lists them with their laws). The lowest is `f5fcd26b` (0.045), the
theory that holds in rings with x³ = x. A low ρ can also come from cells tied to each other, as in `de0c0cf3`
(0.72 and 0.02), so it does not show that a theory has no count formula. Those 9 were not looked at.

## Caveats

- The comparison with models stops at 4 elements. Beyond that the descriptions rest on the hand derivations.
- The finite-only proofs are by hand, with E on every step except the pigeonhole one. No Lean.
- No literature search. Inflations of semigroups and choice functions on them are standard, and so are
  finite-only implications, so the mechanisms are probably folklore. The theories are described, not identified:
  funnel, ledger and paper are unchanged.
- Seven cases are a small sample, and they are the ones whose proofs were short.
- The four theories were picked by the project's own filters, and the look was made after seeing them.
