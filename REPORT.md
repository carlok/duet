# REPORT

Newest first. Every number has the command that produced it. Times in the journal are UTC.

## Austin laws with two operations (20 Dec 2026, evening; post-close; exploratory, not preregistered)

An *Austin law* is one identity that has an infinite model, while its finite models all have one element (Austin 1965). With one
operation the shortest have order 5: one is due to Kisielewicz (1997), and the Equational Theories Project's search found none of
order 4 or less. The question here: what happens with two operations? All 71,369 laws of order at most 4 are decided.

| laws of order ≤ 4 | laws | classes (8 relabellings) |
| --- | ---: | ---: |
| with a non-trivial model among the 12,509 probes | 53,373 | |
| E proves x = y from the law alone | 16,617 | |
| left: a finite model with 4 or 7 elements | 83 | 15 |
| left: **Austin laws**, all with two operations | **1,296** | **172** |

- **Order 3 is enough.** Five classes: x·(y·(z∘z)) = y, x·(y·(z∘w)) = y, x·(x∘(y∘z)) = y, x·(y∘(z∘x)) = z and x·(y∘(z∘w)) = z.
  Both halves of all five are in `lean/Duet/Austin.lean` (core Lean, no `sorry`). None has order 2 or less.
- **How the finite side is shown.** If s = y and h is a subterm of s on the way to y, reached through arguments without y, then
  C(h(y)) = y. On a finite set h is then a bijection with inverse C: h(C(y)) = y. E proves x = y from the law and these axioms for all 172 classes
  (8–16 steps), and Vampire confirms the 172 (`notes/austin_second.out`). The 15 finite models are evaluated on their tables there. Control: 3,295 such axioms evaluated on finite models of
  other laws, 0 failures.
- **How the infinite side is shown.** For 162 classes E saturates and `soup.confluence` certifies it. A second route uses no prover:
  `soup.trees` labels inner terms, completes the rules under a path order and certifies the result. It gives a tree model for 171
  of the 172. The last, x·((x∘y)·(z·x)) = y, is done by hand in Lean (`hard_infinite`).
- **Check against the Equational Theories Project:** all one-operation laws left over have a finite model, as their result requires.

**Why two operations do it sooner** (Lean, same file). Take the laws whose arguments beside the path to y are independent variables.
- `path_finite_iff`: all finite models have at most one element exactly when some operation is met from both sides along the path.
  Reason: in a finite model no translation on the path can depend on its parameter, so that operation is constant and injective.
- `first_letter`, `one_operation`: if that operation is the first one met, *all* models are trivial. With one operation this is
  always so: such a law is never an Austin law. A second operation, met first and from one side only, leaves room.
- The census agrees on all 340 laws of this kind (`notes/austin_paths.py`): 104 have a finite model, 236 do not, 40 of these are Austin laws.

**A question answered by the literature.** We had asked whether a single law can have only one-element finite models while no chain
of rotations proves it. It can. McKenzie (J. Symbolic Logic 40, 1975, 186–196) shows that no algorithm decides whether an identity in one
operation has a finite non-trivial model. Chains of rotations can be listed by a program, and so can finite models. If the chains always
sufficed, the two lists together would decide it. This gives no example. By the census, an example has order 5 or more.

- **Caveats.** The search for prior work was short: the project's blueprint and Zulip, Veroff's examples, arXiv 2609.05690. None mentions two
  operations. Kisielewicz's paper was not accessible, and McKenzie's was read only in its abstract. The proofs are easy, so the minimum may be known.
- Commands: in the heads of `notes/austin.py`, `notes/austin_second.py` and `notes/austin_paths.py` (outputs `.out`, `austin.jsonl`);
  `lean/check_core.sh` (740 declarations pass the audit); `tests/test_trees.py`.

## Rotations and Settle: what finite models cannot see (20 Dec 2026; post-close; preregistered)

Wenlin Zhang answered the Deep mail with three infinite countermodels, one for each pair whose goals E proves with a
finiteness axiom while saturating without it. The user asked for a check and for something larger built on the idea.
Preregistration: "Rotations and Settle", commit c8ebde3, with three dated amendments and deviation 30.

**The three models are correct.** They settle all 8 goals: each holds in every finite model of its pair and fails in an
infinite one. `lean/Duet/FiniteOnly.lean` proves it for the trees and, for two of the pairs, for models on ℕ
(x∘y = x + y with x·y = |x − y|, and the two operations exchanged). `notes/wenlin_trees.py` evaluates the rules from
the text of the mail, separately from Lean: no two rules disagree, and all 8 goals fail at a small point.

**The idea made general.** Write a law s = y, with y once in s, as a word of translations: w1 w2 … wk(y) = y. On a
finite set a one-sided inverse is two-sided, so every rotation w(j+1) … wk w1 … wj(y) = y holds in the same finite
models. The single step is known: the Equational Theories Project uses it for one operation (paper, arXiv 2512.07087,
Section 7.3.8; Zulip, "Austin pairs", Oct–Nov 2024), and Janota, Rawson and Schulz (arXiv 2602.16324) have a worked
example. We found no count of rotation classes, and no study of finite-only implications for two operations.

| step 1, all rotations of order ≤ 4 (`soup.rotations`, 547 s, 7 jobs) | pairs up to relabelling | all ordered pairs |
| --- | ---: | ---: |
| proved by E: the rotation follows in every model | 2,350 | 14,540 |
| **finite-only**: follows in finite models, refuted by a certified infinite one | **1,407** | **11,048** |
| E saturates, not certified | 42 | 336 |
| open | 347 | 2,592 |
| total | 4,146 | 28,516 |

- 17,652 of the 71,369 laws have the shape, and 14,988 of them lie in 5,550 classes of 2 to 4 laws. No class is split
  by any of the 12,512 finite probes, as the theorem says it must be.
- **R1 holds, narrowly:** 3,757 of 4,146 decided (90.6%; the prediction was at least 90%).
- **R2 fails:** 33.9% are finite-only, against a predicted majority. Most rotations follow in general.
- 4,028 of the 5,550 classes contain a certified finite-only pair.
- **A thin part.** If a law has only one-element finite models, "its rotation holds in every finite model" says little. For 1,104 of
  the 1,407 pairs (8,696 of 11,048) the law has a finite model with 2 or more elements among our probes; for the other 303 we
  have none.
- Check against the ETP: our one-operation slice has the same 361 classes and 960 laws as a count on their data, 1,712
  ordered pairs proved and 68 not, and their list has exactly 68 finite-only pairs there (`notes/rotations_etp.py`).

**When can a rotation follow? The path decides** (`lean/Duet/Rotation.lean`, core Lean, no `sorry`; found offline
by an LLM agent, statements read and rechecked here). Read the law from the root to y: which operation, and on which
side y lies. That word of letters W decides whether any law with this path can imply the rotation. It does not settle each single law:
49 of the census's 155 pairs of paths contain both a theorem and a finite-only rotation (`notes/rotations_path.py`).
- `path_decides`: a law with path W can imply one with path V exactly when V = 1 in the monoid ⟨letters | W = 1⟩, or
  when that monoid forces a collapse. Otherwise one algebra satisfies every law with path W and refutes every V.
- `criterion`: if W is *simple*, no law with path W implies any of its proper rotations. Simple means: no proper prefix of W is
  also a suffix, and, where the same operation is met from opposite sides, neither of the two prefixes before it is a suffix of
  the other. If W is not simple, some law with path W does imply a rotation (`simple_iff`).
- Example: p∘(y·q) = y never gives (p∘y)·q = y, whatever p and q are. On ℕ: x·y = x + 1, x∘y = max(y − 1, 0).
- Against the census (`notes/rotations_criterion.py`, written separately from the agent's code): the test refutes 1,207 of
  the 4,146 pairs, 1,094 of them already finite-only and 113 that were open. It contradicts none of E's 2,350 proofs.
- It is not the whole story. Six laws of (ℤ; x − y, max) have only one-element finite models, yet ℤ satisfies every
  rotation of every law it satisfies (`finite_trivial`, `zop_rotation`). So rotations do not give everything that holds in all
  finite models. The audit has a one-law example, by hand and by program but not in Lean: a law whose path word gives the
  Baumslag–Solitar group BS(2,−3).

**What was left of the census** (`notes/rotations_final.py`). Step 3b added one or two simplifying laws at a time (220 choices)
to the 276 rotation pairs that neither E nor the path test had decided. A certified convergent system then refutes the
rotation, and 65 fell this way; step 3c (naming inner terms, below) refuted 12 more. With the 113 from the path test, 1,597 of the
4,146 pairs are finite-only (38.5%), 2,350 are theorems and 199 stay open. R1 and R2 are judged on step 1 alone, as written. R2's majority is now ruled out: it would fail
even if all 199 open pairs were finite-only (43.3%).

**Pairs of laws: a proved lower bound** (`lean/Duet/RotationSets.lean`; `notes/rotations_pairs.py`, written separately from the
agent's count, same numbers). Let A have a simple path word that uses each operation from one side only, and let B pass a
simple test on its two spines. Then one infinite algebra satisfies A and B and refutes every proper rotation of A
(`simple_with_others`), although the rotations hold in every finite model. With the pairs whose two laws have the same simple
path word, this covers **9,058,840 of the 2,546,731,396 pairs (0.356%)**. 9,024,532 of them (0.354%) have a common finite model
with 2 or more elements. So at least one two-law theory in 283 has a consequence that no finite model can refute and that is
still not a theorem.
- It is a lower bound: the other pairs are undecided here. Lean proves the criterion; Python evaluates it on the 71,369 laws.
- The consequence already follows in finite models from A alone. What the count adds is that B does not make it a theorem.
- The agent's wider count, resting on hand proofs and a program, is 17,681,040 pairs (0.694%). We did not recheck it.

**Settle: the 77 items Deep left open** (`notes/settle_summary.py`, `.out`; it reads machine checks only). Wenlin Zhang's three
models settle 8. Step 3 (`soup.strengthen`: 220 choices of one or two simplifying laws, E saturates, `soup.confluence` certifies)
refutes 16 of the other 69 in minutes. Eight LLM agents, working outside the repository, then settled **45 of the 53 left**: 37 by an
infinite model proved in Lean, 8 by a finite model.

| the 77 items now | items |
| --- | ---: |
| **finite-only**: false in an infinite model, true in every finite one | **52** |
| false in a finite model (10, 11, 12, 25, 36 or 60 elements) | 14 |
| false in an infinite model, finite models undecided (pair 1734534542) | 3 |
| open, but true in every finite model (pairs 713501167, 717520548; 1529556819:39904) | 6 |
| open (1529556819:32901, 357778017:54978) | 2 |

- **What counts as settled.** `lean/Settled/` has 58 theorems in core Lean: 37 infinite models and 21 proofs for every finite model.
  Their statements are generated from the census's law trees (`notes/settle_lean.py`), so a solver cannot settle a misread law;
  `lean/check_settled.sh` recompiles them and rejects any axiom beyond the usual three. The other finite halves are E proofs from
  finiteness facts that `notes/settle_check.py` generates itself. `notes/settle_models.py` evaluates the finite models.
- **S1 holds:** 45 of 53 (the prediction was at least half).
- **S2 is not refuted and not established:** 52 of the 55 items refuted only by infinite models are proved true in every finite model;
  three are undecided.
- **The 6 Dec conjecture, read as "what we refuted only by an infinite model holds in every finite one", was wrong.** Seven goals had
  a certified infinite model and no finite one after Mace4 and Vampire's model builder. They fail on 12 (908769435, three goals), 25
  (1879757993:61016) and 60 elements (808487906, three goals). "No finite model found" is weak evidence.
- **R3 holds:** E proves 15 of Deep's 25 certified infinite refutations from the pair plus its rotations, so they are finite-only.
- One model, on ℤ with φ the golden ratio: x·y = x − y and x∘y = x + y + b(x), with b(x) = −⌊φx⌋, or −⌊φx⌋ − 1 when y = 0. It
  refutes 2210249559:13810 and 64061 (`notes/golden_model.py`, exact arithmetic, and Lean).

**Finite models by linear algebra** (`soup.cocycle`, step 3d, exploratory; the idea is a solver agent's, the code is separate). Take
a small model M of the two laws and put on M × GF(q) the operations (x·y, au + bv + P[x,y]) and (x∘y, cu + dv + Q[x,y]). Each law
becomes linear equations in the unknown tables P and Q, so elimination decides whether some extension of this kind breaks the goal.
Nothing is searched. It finds the 25-element model in 2 s, where SAT had found nothing.
On all 152 items of Deep (`notes/cocycle_summary.py`; 4 jobs, up to 600 s each, 3.4 h of CPU):
- It refutes 46, with a median of 0.3 s each: 40 of the 42 that Deep's linear stage had, and 4 of the 14 finite refutations that Deep's
  7 hours had missed (25, 36 and 45 elements). For the other 10 of the 14 it found nothing, and it decided none of the 5 goals whose
  finite case is open. So it adds to SAT and Mace4 and does not replace them.
- **An eighth goal like the seven above:** 1603436769:9282, which Deep had refuted by a certified infinite system, fails on 10 elements. The
  two other goals of its pair, proved finite-only under R3, hold in that same model.
- **Control:** no hit among the 5 goals Deep proved, the 58 of the 77 that hold in every finite model, or R3's 15.

**Naming inner terms** (step 3c): adding t = d(e, variables of t) for an inner term t, with a dummy constant e so that E does not unfold
it, settles the pair it was invented for (2 items) and none of the other 51. On the 211 rotation pairs left by 3b it refutes 12.

**Audit.** A second agent tried to break the theorem. Its own code agrees with the criterion on all 340 words of up to 4 letters,
and E agrees on 1,240 pairs of words (412 predicted implications all proved, 828 predicted refutations none proved). It found no
error in the Lean statements and several overstatements in the agent's prose, corrected above.

## Deep: the census's 152 open items with long budgets (14–15 Dec 2026; post-close; preregistered)

The user approved the overnight run ("ok but caffeinate", "one stage at a time with output saved progressively").
Preregistration: "Deep", commit 0b17a9a; code `soup/pairs_gpu/deep.py` at that commit. One container, 4 jobs, under
`caffeinate`; 14 Dec 08:04–15:17 UTC, 26,007 s, all six stages finished, no stop, no error step, no deviation.

    podman run -d --name soup-deep -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" -e PYTHONPATH=/app \
      -e PAIRS_STORE=pairs/r2b/deep/corpus soup:fn python3 -m soup.pairs_gpu.deep run --jobs 4 --wall 43200 --out pairs/r2b/deep
    ... python3 -m soup.pairs_gpu.deep summary --out pairs/r2b/deep      # copied to notes/deep_summary.json

**Outcome** (first decision over the stages):

| | items | stage |
| --- | ---: | --- |
| refuted | 70 | linear models 42 (7–25 elements), E saturation + certified convergent system 25 (infinite models), Vampire FMB 3 |
| proved | 5 | Twee 4 (401–638 steps; 3 in one pair), E 1 (20 steps) |
| open | 77 | in 36 of the 70 pairs |

- **D1 fails by one item:** 75 of 152 decided (49.3%, 95% 41.2–57.6%); the prediction was at least 76.
- **D2 holds:** 70 refutations against 5 proofs.
- Vampire `casc` (300 s) and Mace4 on 2–10 elements (300 s) decided nothing that the earlier stages had left.
  Every finite model of up to 13 elements passed `check_finite` with the law vector; larger linear models were checked
  by `soup.linear` on their tables. 31 pairs ended with every item refuted, 3 with a proved item.
- E saturated on 36 items; the convergence check certified 25. The other 11 are open with an uncertified saturation.

**The FIN test on the 77** (exploratory, as preregistered; `notes/deep_fin.py`, `.out`). The 6 Dec test with its
axioms made mechanically: for a law s = y with y once in s, and a subterm D on y's path (s = C[D[y]]), the map
y ↦ D[y] is one-to-one, so on a finite set it is onto, and D[y := C[h]] = h holds in every finite model. E gets the
pair plus these axioms (120 s together, then 60 s each alone).
- Soundness: 35 (axiom, model) checks on the run's own finite models of the same laws, 0 failures.
- 54 of the 77 have at least one such axiom. **E proves the goal from FIN in 36 of them** (13–52 steps), in 17 pairs.
  No finite search can refute these 36: each is either a theorem not yet proved, or true in every finite model and
  false in some infinite one.
- **8 of the 36 (3 pairs: 407886234, 461635251, 471060994) also have an E saturation without FIN**, which says the
  goal is not a theorem. If those saturations are right, the 8 hold in every finite model and fail in an infinite
  one: new instances of the 6 Dec conjecture's kind ("The four open theories"). The saturations are not certified
  (the convergence check failed at 300 s), so this is probable, not proved.
- 41 items stay open with no FIN proof (18 with an axiom, 23 without).

Caveats: the budgets are longer, not unbounded. The FIN axioms are only the one-law, one-path kind; the C-type
argument of 6 Dec (a pair map) is not generated. A FIN proof does not say which of the two cases holds. The 152 come
from one random sample of 500 pairs.

## Pairs, round 2: the census again with more probes (14 Dec 2026; post-close; preregistered)

The user approved a second GPU round with the check's countermodels added to the probes ("Yes, after the check").
Preregistration: "Pairs, round 2", commit 1a3f3d1; deviation 29. Code: `soup/pairs_gpu/` at 1df6884, plus the data-root fix
of the comparison step (6f2968c). Same pairs, classes and outputs as round 1 (below).

**Arms:**

| Arm | Probes | Extra structures | of them non-degenerate |
| --- | ---: | ---: | ---: |
| Round 1 | 12,509 | 0 | 0 |
| R2a: + the round-1 check's countermodels | 13,592 | 1,083 | 938 |
| R2b: + duet's union corpus, then R2a's | 76,511 | 64,002 | 63,477 |

**Validation.** Every check found 0 mismatches.
- **Regression:** on the pod, the new kernel ran round 1's bundle (rebuilt there from the first 12,509 probe rows).
  All 26 tiles gave round 1's four stream hashes (179 s).
- **Gates, in both arms:**
  - Gate 0: CPU against duet's `Corpus` over the same stores (43,642 pairs).
  - Gate 1: GPU against duet.
  - Gate 2: GPU against the CPU reference on 10⁶ pairs.
  - Gate 3: 40 whole rows.
  - Gate 4: all 1,677 refuted (pair, law) items of round 1 have the law out of E.
- **Replication:**
  - R2a in full on the Mac's CPU (8 threads, 6,706 s; GPU 197 s): all four streams, the 26 tiles re-hashed (104 of 104)
    and every aggregate equal (`notes/pairs_r2a_replication.out`).
  - R2b: the first tile of 2 × 10⁷ pairs gave the same hashes on the pod's GPU and CPU.
  - R2b's bundle, rebuilt on the Mac for the check, equals the pod's in every array, and I(A) has the same hash.
- **Round 1's laws** (`notes/pairs_r2_stay.py`, `.out`):
  - All 255 laws round 1 proved emergent are still in E in both arms, as they must be.
  - The new probes refute 33 of round 1's 154 open laws (S1 22 of 36, S2 11 of 118).

**Classes** (`notes/pairs_summary.py` with `PAIRS_OUT`, `notes/pairs_r2a_summary.out`, `notes/pairs_r2b_summary.out`):

| Class | Round 1 | R2a | R2b |
| --- | ---: | ---: | ---: |
| 0: no probe model | 1,641,541,480 | 1,640,476,887 | 1,637,862,826 |
| 1: degenerate models only | 755,959,190 | 715,886,175 | 630,916,053 |
| 2: E empty | 6,564,777 | 7,741,213 | 20,769,466 |
| 3: guessed synergy | 142,665,949 (5.602%) | 182,627,121 (7.171%) | 257,183,051 (10.099%) |
| class 3 among pairs with a non-degenerate model | 95.6% | 95.9% | 92.5% |
| distinct I(A,B) in class 3 | 20,986,037 | 30,282,024 | 73,702,008 |
| median \|E\| / median \|M\| in class 3 | 203 / 67 | 211 / 63 | 155 / 296 |
| laws emergent in some pair | 30,538 | 32,935 | 34,648 |

- **Q1 fails:** the class-3 share rose at each step, 5.602% → 7.171% → 10.099%.
- **Q2 fails:** R2b is 80% above round 1, not 10% below.
- **Q3 holds:** among the 132,365,397 pairs in class 3 in both round 1 and R2b, |E| fell for 107,385,105 (81.1%) and rose
  for 14,228,258 (10.7%).
- **Why class 3 grew** (`notes/pairs_r2_compare.py`, `.out`; tables made on the pod by `soup.pairs_gpu.compare`):
  - Of round 1's 142.7M class-3 pairs, only 10.3M (7.2%) left class 3 in R2b, all of them to class 2.
  - 124.8M pairs entered, 120.4M of them from class 1: pairs whose round-1 models were all degenerate got their first
    non-degenerate ones from duet's corpora.
  - A pair with a few models shows many emergent laws. So more probes thin E where a pair already had models, and
    create new candidates where it had none. Guessed synergy depends on the probe set; it does not settle at a fixed
    share.

**The second prover check** (R2b only; `soup.pairs_gpu.check` with `PAIRS_ROOT=pairs/r2b`; `notes/pairs_r2_check.py`,
`.out`). The protocol was as in round 1, with 657 new models, all passing `check_finite`. It took 7,976 s for 2,047 laws,
none left unreached.

| Sample | Laws | Proved | Refuted | Open | Refuted / checked (95%) | Pairs confirmed | Pairs false |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| S1′: R2b's top 200 by \|E\| | 600 | 210 | 390 | 0 | 65.0% (61.0–68.8%) | 116 | 84 |
| S2′: 500 from R2b's reservoir | 1,447 | 609 | 686 | 152 | 47.4% (44.8–50.0%) | 253 | 190 |

- **Q4 holds:**
  - S1′ against S1: 65.0% against 94.0% (Fisher two-sided p = 5.8 × 10⁻³⁸).
  - S2′ against S2: 47.4% against 74.9% (p = 2.6 × 10⁻⁵³).
  - Half of S2′'s pairs are confirmed (253 of 500, against 125).
- **The top of the |E| list is mostly definitions:**
  - 184 of S1′'s 200 pairs have one law that defines ∘ as a term in · (x·(x·y) = y∘x in 47, (x·y)·y = x∘y in 42), which
    duet's search filters out.
  - The other law is then a ·-law, and every consequence of it reappears written with ∘. 105 of S1′'s 116 confirmed
    pairs are of this kind.
  - The reservoir has 4 such pairs in 500.
- **A lower bound on real synergy.**
  - A confirmed pair has a law that A and B prove together, and a probe refutes it for A alone and for B alone.
  - So the class-3 share times the reservoir's confirmed share bounds from below the share of all pairs with a proved
    emergent law:
    - round 1: 1.40% (95% 1.19–1.63%);
    - **R2b: 5.11% (4.66–5.56%)**, about 130M of the 2.55 × 10⁹ pairs;
    - **without definitional pairs: 5.07% (4.62–5.52%).**
  - The interval covers only the sampling of the 500 pairs, and at most 3 laws were checked per pair.
- **What the confirmed pairs look like:**
  - 185 of the 253 confirmed S2′ pairs are two bridges, against 377 of all 500.
  - 94 of the 609 proved laws have one variable, so the diagonal attractor of duet's search is not what dominates here.

**Cost.** The Community pod got no direct SSH and was deleted (billed $0.02); no Community 4090 was then left. Round 2
ran on a Secure 4090 at $0.89/h, from 01:19 to 02:11 UTC: 52 min, about $0.77 by the clock (the bill had not caught up
at writing). The benchmark had projected 0.12 GPU-hours, with the sweeps taking 197 s and 281 s. GPU spending over
both rounds was about $1.05 of the $10. No pod or network volume is left.

**Caveats:**
- duet's corpora are the search's own countermodels, so R2b's probes are not a uniform sample of anything.
- The lower bound counts a pair only when one of its 3 checked laws was proved.
- A proved emergent law can still be cheap: a law that makes an operation ignore an argument (duet's IGNORE set) is
  not filtered here, and neither are definitions in longer terms.
- Nothing here is called new.

**Data:** `work/pairs/r2a/gpu/` (2.2 GB) and `work/pairs/r2b/gpu/` (3.1 GB): the four streams in zstd, the
aggregates, the transition tables (`vs_r1.json`, `vs_r2a.json`) and SHA256SUMS. Pod logs are in `work/pairs/r2pod/`.
- **GitHub release `pairs-2026-12-14`** (20 assets, 7.9 GB; built by `soup.pairs_gpu.release` per arm, then tar):
  - the four streams of each arm (r1, r2a, r2b);
  - each arm's tables, with the reservoir's and top lists' sets recomputed and checked;
  - the two prover checks with their models;
  - the probe files;
  - a README and SHA256SUMS. GitHub's asset digests match SHA256SUMS (18 of 18).

## Pairs: a census of guessed synergy over every pair of laws (13–14 Dec 2026; post-close; preregistered)

The user asked for an exhaustive GPU census of level-0 synergy in every two-law theory, on a RunPod GPU with a $10
budget. Preregistration: "Pairs", commit 5278de9; deviation 28. Code: `soup/pairs_gpu/`. It is a post-close addendum.
The funnel, the families and the paper are unchanged.

**What was computed.** The census covers all C(71,369, 2) = 2,546,731,396 pairs {A, B} over duet's 12,509 base probes.
- M(A,B) is the set of probes that satisfy both laws.
- I(A,B) is the set of laws true on all of M.
- E(A,B) is I(A,B) minus I(A) and I(B).

This is duet's level 0 exactly, `Corpus(None).emergent([A, B])`. duet's searches had made about 200M cheap evaluations
of theories they chose. This census evaluates every two-law theory once.

**Validation.**
- **Gates:** every gate found 0 mismatches.
  - Gate 0 compared the CPU reference with duet's `Corpus` on 43,642 pairs.
  - Gate 1 compared the GPU with duet on the same pairs.
  - Gate 2 compared the GPU with the CPU reference on 10⁶ random pairs, field by field.
  - Gate 3 ran 40 whole rows through the sweep's own code path.
- **Replication:** the full sweep, rerun on the Mac's CPU (8 threads, 4.1 h; the GPU took 352 s), is identical. All
  four stream hashes match, and so do the 26 GPU tiles re-hashed from the CPU's raw streams (104 of 104), the per-law
  counts and every aggregate array (`notes/pairs_replication.py`, `.out`).

**Classes** (`notes/pairs_summary.py`, `.out`):

| Class | Pairs | Share |
| --- | ---: | ---: |
| 0: no probe model | 1,641,541,480 | 64.46% |
| 1: degenerate models only (collapse) | 755,959,190 | 29.68% |
| 2: E empty | 6,564,777 | 0.26% |
| 3: guessed synergy (E non-empty) | 142,665,949 | 5.60% |

- **P1 holds:** 5.60192%, against the predicted 5.60% ± 0.05%.
- **P2 fails as written:** over all pairs, two bridges are in class 3 less often than two one-operation laws (5.29%
  against 6.70%). Over pairs with a non-degenerate model it holds (96.4% against 82.0%).
- **Shape of class 3:**
  - |E| has median 203 and maximum 5,228, and |M| has median 67.
  - In the reservoir, log |M| and log |E| correlate at −0.47.
  - 30,538 of the 71,369 laws are emergent in some pair. The commonest are one-variable laws such as
    ((x∘x)∘x)∘x = x∘x (47.6M pairs).
  - The 142.7M pairs fall into 20,986,037 distinct I(A,B); the largest class has 1,377,765 pairs.
  - The top 1,000 pairs by |E| all have |M| = 21 (4 models on 2 elements, 17 on 4).

**The prover check** (`soup.pairs_gpu.check`, `notes/pairs_check_summary.json`). Up to 3 emergent laws were checked per
pair, each with E (20 s), then Mace4 on 2–8 elements (30 s), then Vampire's finite model builder (30 s). All 2,086
laws ran within the 6-hour budget, and every model passed `check_finite`.

| Sample | Laws | Proved | Refuted | Open | Refuted / checked (95%) | Pairs confirmed | Pairs false |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| S1: top 200 by \|E\| | 600 | 0 | 564 | 36 | 94.0% (91.8–95.8%) | 0 | 171 |
| S2: 500 from the reservoir | 1,486 | 255 | 1,113 | 118 | 74.9% (72.6–77.1%) | 125 | 327 |

- **P3 holds:** at least 90% of S1's checked laws are refuted, and at least 50% of S2's.
- A pair counts as confirmed if one checked law is proved, and as false if every checked law is refuted. S2 has 125
  confirmed pairs (25%) and 327 false ones (65.4%, 95% 61.1–69.6%). For a random guessed-synergy pair, the laws of E are
  mostly artifacts of the probe set, but a quarter of the pairs have at least one law that two laws imply and neither
  implies alone.
- **Where the refutations come from:**
  - S2's refuting models are mostly on 3 elements (852 of 1,113). The base probes contain only a sample of the
    3-element structures, and that gap does most of the damage.
  - S1's are mostly on 4 elements (395 of 564). The top of the |E| list is an artifact of pairs with 21 probe models,
    and none of their 600 checked laws is true.
- **Rescore** (descriptive): the 1,083 distinct models remove 93% of S1's emergent laws and 53% of S2's. 41 of the 500
  S2 pairs are left with E empty.

**Cost:**
- The sweep ran on a Secure Cloud RTX 4090 at $0.89/h. Two Community pods on one machine failed CUDA initialisation,
  and then no Community 4090 was left.
- Three pods and about 23 minutes of pod time cost about $0.27 in all. None of them is left, and no network volume was
  created.

**Caveats:**
- The base probes have 2–6 elements only, so I(A,B) overstates what a pair implies, as the check shows.
- A class-3 pair is a candidate until a prover confirms it.
- "False" means the checked laws were refuted, not that E holds no true law.
- Nothing here is called new without duet's equivalence and literature checks.

**Data:**
- `work/pairs/gpu/`: the four streams, zstd, 1.9 GB.
- `work/pairs/release/`: the sets of the reservoir and the two top lists, the aggregates and SHA256SUMS.
- Published with round 2 in the GitHub release `pairs-2026-12-14` (above).
- Round 2 (preregistered 1a3f3d1; the section above) reran the census with the check's countermodels and with duet's
  union corpus.

## Settling: what the two survivors are (12 Dec 2026; post-close; G1 and G2 preregistered, the rest post hoc)

The user asked for a deeper look at the two theories left at level 8, `1d0a5211` and `71fd2cc6`: do they share a
signature that hints at something unknown? Preregistration: "Settling", commit 74863a3. Memo with statements and proofs:
`notes/settle.md`. Level 8 went from 2 to 0 on the user's decision (point 5).

**Answer.** No. Each has a natural classical model the project had missed, and apart from one shared law they are not
alike.

**1. The models.**

| Theory | Model | Class | Check |
| --- | --- | --- | --- |
| `1d0a5211` | x·y = max(x, −y), x∘y = max(y, (y − x)/2): nearest-point projection onto x + y ≥ 0 | abelian lattice-ordered groups with halves | z3 on ℝ (`notes/settle_models.py`); E from the axioms, a chain of 28 proofs (`notes/settle_lgroup.py`) |
| `71fd2cc6` | x·y = □◊x ∧ □◊y, x∘y = ◊(x·y): one region as a regular open and as a regular closed set | interior algebras | E, 12 lemmas and the 3 laws; all 389 topologies on 1–4 points (`notes/settle_models.py`) |

- For `1d0a5211` the step can be any c from 1/2 up to, not including, 1 (z3 with c a variable). These are the
  relaxation parameters 1 ≤ 2c < 2 of the relaxation method for linear inequalities.
- `55cb2c91` is `1d0a5211` plus (z∘y)∘x = y∘x, up to relabelling (E both ways; a 3-element model shows the containment
  is proper). `55cb2c91` is ledger row 19, so `1d0a5211` was already a fragment of Jónsson–Tarski algebras. The gate
  compares candidates for equivalence only and could not see it.

**2. The shared law.** Read x∘y as the new state of y after it meets x. Both theories prove S: (x∘y)∘(y∘x) = y∘x, one
meeting settles a pair. Beyond S, `1d0a5211` proves W10 (my partner's later updates do not unsettle me) and
`71fd2cc6` proves W01 (mine do not unsettle me towards my partner). Neither proves the other half
(`notes/settle_e.py`).
- **Theorem (hand proof, four lines).** S, W10 and W01 hold if and only if one sweep of meetings over the edges of
  any finite graph, in any order, settles every edge. Brute force agrees on all 16 groupoids on 2 elements and all
  19,683 on 3 (`notes/settle_theorem.py`: 5 and 229 satisfy both sides).
- Hilbert algebras (x → y) and commutative BCK-algebras with S (y ⊖ x) satisfy all three (E). In the second class S is
  the known prelinearity identity of Łukasiewicz BCK-algebras (arXiv:2501.12017). No source was found for the theorem
  in five searches. It may be folklore.

**3. Predictions.**
- **G1 holds, narrowly:** 7 of the other 76 level-7 theories have S (9.2%, bound 10%). E at 30 s confirms all 15
  hits in the 9 theories (`notes/settle_scan.py`, `notes/settle_confirm.py`). Structured: 113 of 3,401; random: 6 of
  120; catalogue: 3 of 13.
- **G2 fails:** cosine 0.026 between the two. 2,152 of 3,003 pairs at level 7 are at least as alike.

**4. Exploratory** (`notes/settle_scan2.py`, corpus-implied). 68 of 11,082 distinct verified theories have W10, none
structured, all from the runs up to X3. E proves 25 containments among the 78 theories; 60 lie inside no other.

**5. Level 8 is 0** (the user's decision, "Yes, mark both", 12 Dec). By Blind12's rule both theories count as
identified: ledger rows 25 and 26.
- For `1d0a5211`, E now proves both laws from the axioms of the class, distributivity included
  (`notes/settle_lgroup.py`, nothing assumed). E also proves them directly in Jónsson–Tarski algebras, where each way
  of making the terms degenerate forces a one-element algebra (`notes/settle_ledger.py`, 7 of 7).
- Blind12's result stays 10 of 12, since this look was made by a session that knew the theories.
- `soup.funnel`: level 8 went from 2 to 0, levels 0–7 are unchanged (N1 keeps its frozen ledger set).
  `soup.taxonomy build --confirm`: one theory, `1d0a5211`, moved from diagonal to known. Still 3,416 structured
  theories in 241 families, Chao1 305.
- The paper (7 pages) and the introduction (10 pages) follow.

**Caveats.** S, W10 and W01 were read off the two theories, so only the base rates were open. "Fragment" is a low bar
(Reach). No equivalence with a named class is claimed. The look was not blind.

## The four open theories, and claims true only in finite models (6 Dec 2026; post hoc, post-close)

The user asked for a last look at the theories still open, for the closing reply to Wenlin Zhang: about an hour, a
result and a conjecture. Not preregistered. The funnel, the ledger, the families and the paper stay as they were.
Memo with the statements and proofs: `notes/survivors.md`.

**Set.** The two theories at level 8 (`71fd2cc6`, `1d0a5211`) and the two the Det scan left open (`6c18738a`,
`48c8f156`).

**1. Without twins, three of the four are one-operation theories.** Two elements are twins when they multiply every
element in the same way (the same row of ·; for `48c8f156` the same column).

| Theory | What · cannot see | Models without twins (E, both ways) |
| --- | --- | --- |
| `71fd2cc6` | x∘y is a twin of x·y | semilattices with ∘ = · |
| `48c8f156` | z∘y is a column twin of y·z | Steiner loops with ∘ = · |
| `6c18738a` | x·x is a twin of x | 2-semilattices with ∘ = · |
| `1d0a5211` | not twins | 80 of its 838 models on 4 elements have no twins |

- E: 20 of 20 goals (`notes/survivors_faith.py`, 60 s each) and 17 of 20 (`notes/survivors_e.py`); the 3 left are
  point 2.
- Each theory has a description of all its models with a count that is a product over cells, like the count of
  Wenlin Zhang and Haobo Ma for `de0c0cf3`. The descriptions give exactly the models Mace4 finds on 2, 3 and 4
  elements (`notes/survivors_counts.py`, complete enumerations): `6c18738a` 4, 32, 600 labelled models; `48c8f156`
  3, 1, 3,077; `1d0a5211` 1, 43, 19,453, with the count of · equal to the product on each of the 1, 25 and 1,833
  tables of ∘.
- `48c8f156` is equivalent to { x·(y·y) = x, (y·x)·x = y, x·(z∘y) = x·(y·z), (x·x)∘y = x·(y·x) } (E, both ways).
- In `1d0a5211`, · is the left division of ∘ read backwards wherever a quotient exists, and free elsewhere. If every
  column of · is onto, the model has one element (E), so · is never a quasigroup.

**2. In `1d0a5211`, "left division makes it trivial" is true in every finite model and false in an infinite one.**
- Finite: if every row of ∘ is a permutation, then x∘y = y and x·y = x. The proof is three E lemmas and one
  pigeonhole step; E proves the conclusion from the laws plus that step (13 steps).
- Infinite: on the rationals, x∘y = y if x + y ≥ 0 and (y − 3x)/4 otherwise, x·y = x if x + y ≥ 0 and −2x − 3y
  otherwise. z3 proves A, B and the left division x\y for all reals (7 of 7 statements), and (−1)∘0 = 3/4.
- Before the proof: E and Vampire found nothing in 300 s and in 600 s, and Mace4 found no other model on 2–8
  elements (size 9 unfinished in 600 s and in 900 s). Scripts: `notes/survivors_austin.py`, `notes/survivors_lq.py`,
  `notes/survivors_lq1.py`.

**3. The pilot's A–D are the same case.** Saturations refuted them on 21 Nov ("T2" below), and no finite
countermodel was ever found. Each holds in every finite model: one law says that a map undoes another, and on a
finite set it then undoes it on both sides. E proves x·x = x from each theory plus that step (A 12, B 11, C 13,
D 12 steps).

**4. S11 is the same case, with an induction.** Its laws make p(x) = x·x and q(x) = x∘x inverse to each other, and
its three claims say that both are the identity (refuted by a model on ℤ with p(x) = x + 1). The laws prove
z·p^k(z) = p^k(z) for every k ≥ 1: E proves k = 1 (12 steps) and the step from k − 1 to k (20 steps), with the
matching statements for ∘. In a finite model p^m is the identity for some m, so z·z = z. Script:
`notes/survivors_s11.py` (9 of 10 goals; the tenth is the non-theorem). With `3e068fa6` (see "X2") that makes
seven cases of seven.

**Conjecture.** Every claim the project refuted only by an infinite model holds in every finite model. Left to
check: S1 and S9 (Mace4 complete to 9 and to 7–8 elements), then S7. It is not a statement about every open claim:
16 of the 32 survivor claims fell to finite models of 5 to 13 elements. So for S12, x·x = x∘x may be a theorem,
true in finite models only, or false on a model of 7 or more elements. The 59 claims of the last stage-c drain were
not looked at.

**Caveats.**
- Post hoc, one hour, and the four theories were picked by the project's own filters.
- The model comparison stops at 4 elements. The finite-only proofs are by hand, with E on every step except the
  pigeonhole one.
- No literature search. Inflations with a choice function and finite-only implications (the Austin pairs of the
  Equational Theories Project, in one operation) are standard, so nothing here is called new.
- The seven cases are the ones whose proofs were short.

Commands: `podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn
python3 - < notes/survivors_X.py > notes/survivors_X.out`, for X in `e`, `faith`, `austin`, `lq`, `lq1`, `rho`, `s11`, and
with `-e NMAX=4` for `counts`.

## Det scan: does one operation determine the other? (3 Dec 2026; preregistered, post-close; deviation 27)

After the close, the user asked for one more night run "just in case you find something". Det was the one mark that
separated named theories from random ones on a fresh sample (catalogue 7/13, random 8/120; "Phase 1" below). A
structured theory where one operation fixes the other with no term for it would have the quasigroup pattern. The scan
looked for such theories among all of them. Nothing else changes: the funnel, the families and the paper stay as they
were.

**Run** (`soup.det scan --jobs 4 --secs 30 --wall 28800`, seed 3201, image `soup:fn` with `soup/` mounted read-only):
- **Coverage:** all 3,401 distinct structured theories, in all 241 families. It took 20,496 s of VM time (22.7
  job-hours, 0 errors). One theory per family went first.
- **Outcomes:** 26 determined, 2,437 not determined and 938 unknown (27.6%).
- **Routes per direction** (`notes/det_scan_summary.out`):
  - ∘ fixed by ·: certificate 2,317, E saturation 494, unknown 573, E proof 17.
  - · fixed by ∘: certificate 2,072, E saturation 552, Vampire saturation 5, unknown 762, E proof 10.
  - Certificates come from Mace4 models with n ≤ 3. 20 sampled certificates re-check on their tables (20/20).
- **Confirm** (`soup.det confirm --jobs 2`): all 26 are determined again at 120 s. `soup.hidden` and
  `hidden_param` were run on each.

**Predictions** (`notes/det_scan_summary.py`, written before the run):

| | prediction | result | verdict |
|---|---|---|---|
| D1 | determined share below the random sample's 6.7% | 26/3,401 = 0.8% (95% CI 0.5–1.1%); 1.1% of the 2,463 decided | holds |
| D2 | ≥ 80% of the determined have a term definition | 1/26 (`7e9c798d`, the parameter disguise of X8) | fails |
| D3 | determined at 30 s and 120 s, no term found (exploratory) | 25 theories, 14 of them from X7 | 25 |

**Why D2 failed: division disguises** (post hoc; `notes/det_d3_division.py`, `notes/det_d3_residue.py` and
`notes/det_6c18_assoc.py`, with their `.out`). In 24 of the 25 theories, one law says that a composite of translations is the identity, as in
`4064da52`: (x·y)·((x∘y)·z) = z. Such a law fixes the other operation as the inverse of a translation. A quasigroup's
divisions express that inverse. A term in the multiplication alone does not, because the inverse of a permutation is a
power of it whose exponent depends on the model. `soup.hidden` tries terms in one operation only.
- **The check:** on the Mace4 models with 2–5 elements, search the fixed operation, its left division a\b and its
  right division b/a for a term of at most 3 symbols equal to the determined operation. Then run E (30 s) on T plus the
  four quasigroup axioms for the fixed operation.
- **19 of the 25 are proved.** In these, the fixed operation is a Latin square on every model with 2–5 elements.
  - In 18, the term is x∘y = x / (x·(x·y)), or the same with the operations swapped.
  - In `5c484051` it is x∘y = x\(x\(x/y)).
  - So on its quasigroup models each of the 19 is a one-quasigroup theory in which ∘ is defined, like a group's
    inverse. Stage a's division screen (V4) catches only ∘ = x\y or x/y under the 8 relabellings, so these passed it.
    So did `7e9c798d`: E proves its · = x/(x∘(x∘y)) as well.
- **4 hold on every model with 2–5 elements but are not proved:** `6f87fe8b`, `e4451427`, `7f55d3ca`, `68c5926e`.
  Neither E nor Vampire (casc, 300 s each) proves the term. These theories have 0–2 models per size from 2 to 6.
  `e4451427`'s other direction has no term either.
- **2 have almost no quasigroup models:**
  - **`6c18738a`** (X7): x·y = y·x, x∘y = y∘x, x·(y∘x) = y∘x, x·y = (y·y)∘x. None of its 333 models on 2–5 elements
    is Latin. Plain reading (by hand from T and the E-proved (x·x)∘x = x·x): let s(x) = x·x. Then s(x) = s(x)∘x
    lies in the ideal x∘S and is an identity element on it (s(x)∘(y∘x) = y∘x), and x·y = s(x)∘y.
    - Determination is the uniqueness of that identity. If s and s′ both qualify, each is in the other's ideal, so
      s∘s′ = s′ and s′∘s = s, and commutativity gives s = s′.
    - With ∘ associative the theory collapses: E proves x∘x = x·x and x·y = x∘y (`notes/det_6c18_assoc.py`). So
      every non-degenerate model has a non-associative ∘.
    - Model counts on 2–6 elements: 2, 7, 33, 294+, 1,007+ (+ = capped or timed out).
  - **`48c8f156`** (X12-f6): x·(y·y) = x, (x·(y·z))·(z∘y) = x, ((x·x)∘y)·(y·x) = x. 2 of its 142 models on 2–5
    elements are Latin, and in those ∘ = ·.
    - E proves (y·x)·x = y, so every right translation of · is an involution. The second law then gives
      R_{z∘y} = R_{y·z}.
    - · is determined by ∘, not the reverse. No reading of how yet.
    - Model counts on 2–6 elements: 2, 1, 138, 1, 4,997+.
- **The preregistered close look** (top 3 by family size, laws, symbols): `5c484051` is a division disguise (above),
  and `68c5926e` probably is (unproved). `48c8f156` is open. Two targeted web searches (commutative groupoids whose
  principal ideals have identities; groupoids with (yx)x = y and x(yy) = x) found no source. That is weak evidence:
  rule 4 and the coverage framing apply. Neither theory is called new.

**What it means:**
- Determination is rare among the structured theories: 0.8%, against 6.7% for random theories and 7 of 13 named ones.
  So the search's structured theories do not carry Det's mark of named theories.
- Most of the few that do are quasigroup theories with the other operation defined from the divisions. That is a gap
  in stage a's division screen, not a find.
- Two determined theories remain with no quasigroup models and no identification. They are listed in
  [`docs/open-problems.md`](docs/open-problems.md).

**Caveats:**
- S = 30 s leaves 27.6% unknown, and the preregistration counts them as not determined.
- Certificates come from n ≤ 3 only.
- The division check is post hoc. Its terms are tested on models up to 5 elements, and E adds the quasigroup axioms,
  so a proof covers the quasigroup models of T only.
- The set is the search's own sample.
- Deviation 27: another project's two containers ran for about 2 h, unmeasured (unknown 28.4% in that window against
  26.5% outside), and the Mac slept for about 1 h 41 min. The budget counts VM time.

## Closing (1 Dec 2026)

The project closed on 1 Dec 2026, by the user's decision, after Cores and the stage-c drain below. The final state:
- **The funnel** (`soup.funnel`, regenerated after the drain): 201.6M cheap evaluations, 11,908 verified theories,
  7,935 with a proved emergent law, 78 at level 7 and 2 at level 8 (`1d0a5211`, `71fd2cc6`). No theory is claimed
  new.
- **The families** (`soup.taxonomy build --confirm`, same time): 3,416 structured theories in 241 families. E confirms
  96.6% of the corpus-implied properties.
- **The patterns found:** [`docs/patterns.md`](docs/patterns.md) collects them, each with its section here.
- **Left open:** [`docs/open-problems.md`](docs/open-problems.md), with the two theories still at level 8 first.
- X13 was not run (Reach's guideline), and the conjecture step was not taken (Cores, C1).

## Cores: why synergy happens (30 Nov–1 Dec 2026; preregistered, post hoc; deviation 26)

**Question.** Which of a theory's own laws prove each of its emergent laws, and do the same mechanisms recur across
runs and families? A *core* of a theory T for a proved emergent law L is a minimal S ⊆ T with |S| ≥ 2 and S ⊢ L. It is
a theorem, not a regularity of the sample. Preregistered in PREREGISTRATION.md, "Cores" (5b1c987), and the extension
in "Night of 30 Nov to 1 Dec 2026" (5675170, time corrected in 2bda539).
- **Method** (`soup/cores.py`, `tests/test_cores.py`). For each (theory, L) pair, the subsets of T are tried by size,
  skipping supersets of cores found. The union-corpus filter refutes a subset when a corpus model satisfies S and not
  L. Otherwise E runs for 10 s and 500,000 processed clauses. Results are cached by the canonical form of (S, L) under
  the 8 relabellings.
- **Sets.** Training: the structured theories of the runs up to X10. Held out: X11, X12-f5 and X12-f6.
- **Runs** (image `soup:fn` with `soup/` mounted, 4 jobs):
  - structured theories: `python -m soup.cores run --jobs 4`, 30 Nov 20:52–22:15 UTC (4,942 s). 3,415 theories, 5,306
    pairs (training 3,665, held out 1,641), 5,609 E calls, none left unrun;
  - the extension: `python -m soup.cores run --select others --out cores_others.json --jobs 4 --wall 14400`, 22:15–01:11
    UTC (10,586 s). 4,519 theories, 13,737 pairs, 22,554 E calls, none left unrun.
- **Outcomes:** `notes/cores_summary.py` (`.out`). The second checks: `notes/cores_check.py` (`.out`).

**Result: C1 fails, C3 holds.**

| outcome | prediction | result | verdict |
| --- | --- | --- | --- |
| C1, coverage | ≥ 50% of held-out pairs contain a training core with the same law | 257 of 1,641, 15.7% (95% 13.9–17.5%); x11 22.5%, x12-f5 18.5%, x12-f6 8.9% | fails |
| C2, concentration | descriptive | the 20 commonest training cores explain 603 of 3,665 training pairs, 16.5% (15.3–17.7%) | — |
| C3, family pressure | the unexplained share is higher in X12-f6 than in X12-f5, Fisher p < 0.05 | 628 of 689 (91.1%) against 370 of 454 (81.5%), p = 2.9 × 10⁻⁶ | holds |

- Every pair but 2 has a core. 387 pairs (7.3%) have a core with an E-unknown proper subset, so their minimality is
  not certain; 1,281 subsets were unknown in all.
- 3,545 distinct cores, 2,393 of them in training. Sizes: 2 laws 1,618; 3 laws 1,427; 4 laws 437; 5 laws 60; 6 laws 3.
- Controls: the absorption pair and `1f430506` give the expected cores (`tests/test_cores.py`).

**Second checks** (preregistered; seed 3101):
- E at 60 s, no clause limit, on a random 5% of the distinct cores: 177 of 177 proved.
- Vampire at 60 s on a disjoint 5%: 176 of 177 proved. The other, x·((y∘z)·y) = z·x with (x∘y)∘(x·(y·x)) = x ⊢
  (x∘y)∘y = x, stays unknown with Vampire's casc mode at 120 s; E proves it again in 60 s.
- 200 random pairs, 189 of them with a subset the corpus filter refuted: the witness model, re-evaluated from its own
  tables with `law_vector`, satisfies S and fails L in 189 of 189.

**Post hoc** (not preregistered; same script):
- **Why C1 fails: the same laws, by new routes.** 96.9% of held-out pairs have an emergent law that some training core
  proves (up to relabelling), but only 58 of the 1,210 distinct held-out cores (4.8%) are training cores. Low reuse is
  not special to the held-out runs. Each run's coverage by the cores of all earlier runs is 0–16% up to X8, 33% in X9
  (which drained X8's queue), 31% in X10, 22–24% in X11 and X12-f5, and 11% in X12-f6.
- **Most mechanisms need the bridge.** 94.1% of distinct cores contain a bridge, and in 82.2% of pairs every core does.
  In 16.5% of pairs (876) no core has one, mostly when L itself is in one operation (750). For 407 structured theories
  (11.9%) every emergent law has a core without a bridge: their synergy sits in one operation, and the fusion adds
  nothing to it.
- **The most frequent cores are those without a bridge.** 12 of the 20 commonest training cores, and 9 of the 10 in the
  most families, have none. The top two are the laws of totally symmetric quasigroups: x·y = y·x with x·(x·y) = y
  gives x·(x·x) = y·(x·y) (137 theories, 24 families) and x·(y·x) = y (100 theories, 23 families). This is the
  Steiner corner the runs kept returning to (X5, X10). The commonest core with a bridge is x·(x·y) = y with
  x·(y∘(x∘y)) = x·x ⊢ x·(x·x) = (y∘x)∘y (24 theories, 3 families).

**The extension (descriptive, preregistered).** Core sizes count cores, of which a pair may have several.

| primary family | theories | pairs | no core | core sizes 2 / 3 / 4 / 5 / 6 | pairs with no core that has a bridge |
| --- | ---: | ---: | ---: | --- | ---: |
| known | 2,038 | 7,146 | 0 | 10,073 / 9,612 / 1,065 / 46 / 1 | 178 |
| diagonal | 1,893 | 5,566 | 1 | 6,598 / 2,569 / 184 / 5 / 0 | 153 |
| argument-ignoring | 588 | 1,025 | 6 | 681 / 656 / 112 / 6 / 0 | 101 |

- **Diagonal theories:** the commonest core is x·x = x with x∘x = x ⊢ x·x = x∘x (114 theories). The diagonal attractor
  of the early runs is two idempotences meeting, with no bridge needed.
- **Argument-ignoring theories:** the commonest is x·(y·x) = z·z with (x∘y)·x = y∘x ⊢ x·(y∘x) = x·x (19 theories).
- **Shared with structured theories:** 23 of the 3,545 structured cores (0.6%) occur in another family, in 126 of the
  5,306 structured pairs (2.4%).

**Caveats.**
- Cores are syntactic. Two cores whose laws are equivalent but written differently count as different, so a "new
  route" can be an old one rewritten. C3 may partly measure that fusion6 visits more distinct law sets, which is what
  it is built to do.
- Cores are minimal within the theory's own laws, at E's 10 s budget (387 pairs uncertain).
- The split is by run, not random, and the theories are the search's sample.
- Cores ran on the families of 30 Nov. The drain (below) moved one more theory into "structured", which is not in it.
- Deviation 26: a two-minute report ran beside the extension.

**Reading.** In the structured theories, synergy almost always runs through a bridge, and the mechanisms rarely
recur: each run reaches the same emergent laws by routes mostly its own. That is why a catalogue of early cores does
not predict later ones, and it leaves no footing for the conjecture step planned on top of it. Pressure toward rare
families finds more new routes.

## A stage-c drain of X12-f6 (1 Dec 2026; preregistered; deviation 26)

X12 ran with stage c off. This is the step it deferred, preregistered in "Night of 30 Nov to 1 Dec 2026".
- **Run:** `SOUP_DATA=/data/x12-f6 timeout 21600 python3 -m soup.sweep_c --jobs 3 --timeout 5400` (image `soup:fn`
  with `soup/` mounted), 01:11–09:00 UTC. That is 6 h of VM time: the Mac slept for 1 h 49 min (deviation 26). Table:
  `SOUP_DATA=/data/x12-f6 python3 -m soup.sweep_c --summary`; log `work/x12-f6/check/sweep_c_night.log`.
- **Reached:** 37 of the 75 results with an open claim. 36 were swept, 1 was killed at 5,400 s (`105bb919`), and 38
  were not reached. A rerun resumes.
- **The 65 claims of the 36:**
  - 3 proved by E (`39148a0f`, 55 steps; `2ebc5b76`, two claims, 101 steps);
  - 1 refuted by a 10-element Mace4 model (`44879f10`, x∘(x∘y) = y);
  - 2 with an E saturation but no certificate ("false (E saturation, uncertified)", `01c4c261`), counted apart, not
    as refuted;
  - 59 open, with Mace4 complete to sizes 4–10.

  So 4 of 65 settled for certain (X10: 0 of about 27; X11: 3 of about 28). Median time per result: 1,658 s.
- **Downstream** (`soup.taxonomy build --confirm`, 4 new E checks; `soup.funnel`): level 2 went from 7,934 to 7,935, and
  "structured" from 3,415 to 3,416 (one theory gained a proved emergent law). The family count stays at 241, and levels
  3–8 are unchanged: each run's candidate list is fixed.

## The laws the set models add (Wenlin Zhang's observations, 30 Nov 2026; post hoc)

We had asked the correspondent which laws of its set pair each theory with a set model does not imply (Review of
bd131ec, Phase 4). Her answer by email on 30 Nov is checked here, with E for the implications and Mace4 for the
non-implications; every countermodel was re-checked with `law_vector` (`notes/wenlin_setlaws.py`, `.out`). A = · and
B = ∘, as in the paper's Table 2. All three claims hold.
- **The three difference candidates** (`bc43fd42`, `d0e963d9`, `d14ced44`; on sets x∖y and y∖x).
  - They share x·(y·z) = x·(z∘y): y·z and z∘y index the same column of ·.
  - The overlap law x·(x·y) = y·(y·x), which on sets is u∖(u∖v) = v∖(v∖u), makes distinct elements index distinct
    columns, because every square is a right identity of · (E, from each theory).
  - So each theory plus the overlap law proves x∘y = y·x (E, all three).
  - Without it the transposition fails. Her 3-element model satisfies all three theories, with B(0,2) = 1 and
    A(2,0) = 2, and Mace4 finds a 2-element model too.
  - **What separates these three from a one-operation theory with ∘ the transpose of · is exactly one set law they
    lack.**
- **The reversed-difference/intersection pair** (`1f430506`, `1238c063`): neither proves that ∘ is idempotent or
  associative. The countermodels have 2 elements.
- **The selector pair** (`3818b88f`, `de0c0cf3`): neither proves that · is associative or that ∘ is commutative. The
  countermodels have 2–3 elements, and E saturates.
- **The set models** satisfy every law above (positive controls). As she says, these are differences from the set
  operations, not names for the theories.
- **Credit.** At her request, the closed-form count of the selector pair's models is now credited to "Wenlin Zhang and
  Haobo Ma (ChronoAI), by email". This changes the README, the docs, the memo `notes/de0c0cf3.md`, the intro and the
  paper.

## Reach: classical models of level 7, with long terms (30 Nov 2026; preregistered, post hoc)

**Question.** Blind12's fragments came from terms longer than R2's cap of 3 symbols, in classes R2 lacks. How many of
N2's 77 level-7 theories have such a model, and are they different from random theories? The answer decides whether
X13 (prepared) is worth running: the user chose "calibrate, then decide". Preregistered in PREREGISTRATION.md, "Reach"
(4efeb7a), with the library frozen before any target was read.
- **The library** (`soup.reach library`, hash `ab50843b…`). It has 193 subdirectly irreducible members of 23 classes:
  R2's 12, plus p-semilattices, distributive p-algebras, interior algebras, ortholattices, De Morgan and Kleene
  algebras, MV-algebras, totally symmetric and Steiner quasigroups, commutative rings with 3x = 0, and Lie rings. 33 are
  hand-built, and 160 come from Mace4 on 2–6 elements.
- **The tier of each member** (`soup.clone`), from its binary term operations closed by term depth:
  - 64 structured (S): some binary operation that preserves the subuniverses, isomorphisms and congruences is not a
    term;
  - 49 weak (P): all such operations are terms. These are the 2-element primal algebras, the finite fields, the MV and
    Heyting chains, 2²⊕1 and O6;
  - 80 unresolved (U, counted as weak): mostly capped closures of quasigroups and hoops.
- **The search** (`soup.reach run`). For each theory as written and each member, every ordered pair of essentially
  binary term operations is tried, with one-operation laws first and the bridges with early exit. Verdict A: a model in
  an S member. Verdict B: models only in weak members.

**Result: such models are nearly universal, and level 7 is no different from random theories.**

| set | n | A | B | A, 95% | A extends to the whole class (E) |
| --- | ---: | ---: | ---: | --- | ---: |
| controls | 16 | 16 | 0 | 0.79–1.00 | 10 |
| N2's level 7 minus the controls (primary) | 67 | 65 | 2 | 0.90–1.00 | 17 |
| N2's level 7, all | 77 | 75 | 2 | 0.91–1.00 | 22 |
| T3's random theories | 120 | 117 | 3 | 0.93–0.99 | (not run) |

- **Primary set against random, on A:** two-sided Fisher p = 1.
- **Every hit was re-checked** with a second evaluator (`soup.mark.holds`, `law_vector`, `is_nondeg`): 213 of 213 are
  true and non-degenerate (`notes/reach_recheck.out`).
- **The gate passed:** all 16 controls are A, against a gate of 15 in A or B.
- **The algebras are small,** with 3–8 elements.
  - On level 7 the commonest are the 3- and 5-element distributive p-algebras, the 8-element Heisenberg Lie ring over
    𝔽₂, MO2 and the 3-element p-semilattice.
  - On random theories they are the 3-element p-semilattice, the Heisenberg ring, a 3-element quandle and ℤ/3 as a Lie
    ring.
  - The median search took 0.5 s per theory and the slowest 216 s; no budget cut a verdict.
  - The B hits are on hoops and a 4-element ring, all weak.
- **Tier 2** (E, then Vampire, from the class axioms; 60 s per law). The 22 models that extend do so in p-semilattices
  (7), distributive p-algebras (9), ortholattices (3) and Kleene algebras (3). The other 53 level-7 models hold in the
  variety of their one small algebra only. Among the controls, 5 extend to p-semilattices and 5 to Lie rings.
- **The two left at level 8.** `1d0a5211` has a model on a 4-element quasigroup, with x · y = y(xx) and
  x ∘ y = (yy)(xx). `71fd2cc6` is not in N2's level 7, because the gate drops it at level 6.
- **Blind12's witnesses, by tier.**
  - S: t1 and t4 (the 3-element p-semilattice), t7 (MO2), t8 (S₃), t11 (ℤ/4) and t12 (TSQ6).
  - Weak: t3 (𝔽₃, primal) and t9 (the Heyting 3-chain).
  - U: t2 (the Sierpiński interior algebra, whose closure stopped at its wall).
  - t6 has no finite witness.
  - Reach itself found every Blind12 theory on an S member.

**What it shows.** With terms of any length, a model in a small structured classical algebra is something almost every
theory with small non-degenerate models has: 98% of the random theories and 97% of level 7. So neither "a fragment of a
named class" (Blind12's rule, ledger rows 15–24) nor "a classical model" (N1's level-7 key) is evidence about novelty.
A missing classical model looked like evidence only because our probes used short terms. What would still count as
known is an equivalence with a named variety, and none has been found for any of the twelve.

**Decision guideline** (preregistered; the user decides): **against X13 as prepared**, since Reach_A is at least 50% of
the primary set and not below the random rate. Reach cannot serve as a gate key either, because it marks nearly
everything. The "no classical model" criterion has to go, not be sharpened.

**Caveats.**
- A hit is a model of T in var(A), not a description of T.
- "Structured" depends on the invariants used. Above 6 elements fewer are used, which can only overcount A. U members
  count as weak, which can only undercount it. Only 2 of 77 and 3 of 120 theories are B, so the tier rule hardly
  matters here.
- The random theories are T3's 120, whose sizes do not match level 7's.
- **The Mac slept after the main runs.** The VM clock fell 1 h 53 min behind and then jumped. The main runs had already
  ended, every verdict within seconds. The first tier-2 run's 1-hour cap for level 7 ended normally (69 real minutes for
  both sets), and the remaining 11 theories were resumed within the 2-hour budget (87 minutes in all).
- The library file marks every Mace4 size as cut, because of a parsing bug fixed before the preregistration. The
  preregistration records this, and `work/check/reach_mace4_states.json` has the correct states.

**Commands.**
- `python -m soup.reach library --jobs 4` (`work/check/reach_library_build.log`), then
  `python -m soup.reach run --set controls|n2|null --jobs 4` (`work/check/reach_{controls,main}.log`) and
  `python -m soup.reach prove --set controls|n2 --jobs 4` (`work/check/reach_prove{,2}.log`).
- These were run in `soup:fn`, with `soup/` mounted read-only and `-e PYTHONPATH=/app`.
- Summary: `notes/reach_summary.py` (`.out`). Re-check: `notes/reach_recheck.py` (`.out`).
- Data: `work/check/reach_{library,controls,n2,null}.json`, `reach_clones/`, `reach_mace4_states.json`.

## Blind12: a blind study of the twelve (29–30 Nov 2026; preregistered, post hoc; deviations 24 and 25)

**Question.** Blind measured the close look on theories already known. Blind12 asks the direct question: given only a
disguised form, does a fresh studier identify any of the twelve theories at level 8? It was preregistered in
PREREGISTRATION.md, "Blind12" (fbffe86), before anything was built; the code is 55a7071.
- **The set:** the twelve at level 8 on 29 Nov. Each is shown as an E-proved equivalent set of its union-corpus-implied
  laws, under a relabelling that is not the identity (seed 3011), with the operations written `*` and `#`.
  - 8 of the 12 share one law with the theory as written. t2 and t12 share two of three.
  - t6 and t9 are shown with both of their laws, so for them the disguise is the relabelling alone.
- **The studier:** as in Blind. A fresh Claude Code session per theory, in its own empty folder outside the
  repository, with the brief `prompts/blind.md` and deviation 21's sentence. The tools were the image `eqprovers` and
  Lean 4.35 without Mathlib, with web access. Each had 2 hours, at most 3 ran at once, and there were four batches,
  from 29 Nov 20:04 to 30 Nov 11:45 UTC.
- **The check:**
  - `soup.blind check` re-proves every claim with E, 300 s per law. Chains count under deviation 20 (t8, t11).
  - The subdirectly irreducible witness is checked by computing its congruences (`notes/blind12_si_*.py`).
  - `soup.blind scan` covers every transcript. Every hit was read, as was every web query and every command that left
    the study's folder.

**Result: by the rule as written, 10 of the 12 are identified (95% 0.52–0.98). All ten are fragments; none is an
equivalence.** The two not identified are `71fd2cc6` and `1d0a5211`.

| Study | Theory | Answer | E here | SI witness | Minutes |
| --- | --- | --- | --- | --- | ---: |
| t1 | `1238c063` | fragment of p-semilattices: x∧y*, x∧y | 2/2 | the 3-chain | 27 |
| t2 | `d0e963d9` | fragment of interior (S4) algebras: □(¬□x∨y), ¬□x∨y | 3/3 | the Sierpiński space's algebra | 39 |
| t3 | `3818b88f` | fragment of rings of characteristic 3: x+(x−y)², −(x+y) | 4/4 | 𝔽₃ | 25 |
| t4 | `d14ced44` | fragment of p-semilattices: (y∧x*)**, y∧x* | 3/3 | the 3-chain | 36 |
| t5 | `71fd2cc6` | **not identified**: commutative g-dimonoids plus one law | (equivalence 10/10) | – | 22 |
| t6 | `55cb2c91` | fragment of Jónsson–Tarski algebras | 2/2 | by a cited result | 33 |
| t7 | `1f430506` | fragment of ortholattices: x∧y′, x∧y | 3/3 | MO2 | 16 |
| t8 | `97a7dfcf` | fragment of the group variety of S₃: (xy)²((yx)²)⁻¹, xy²x⁻¹y⁻² | 1/3; chain 3/3 | S₃ | 47 |
| t9 | `bc43fd42` | fragment of Heyting algebras: x→y, ¬¬x→y | 2/2 | the 3-chain | 20 |
| t10 | `1d0a5211` | **not identified** | (presentation 4/4) | – | 52 |
| t11 | `742cc445` | fragment of the ring ℤ/4ℤ: x+(x+y)(x+x²), x+(x+y)(y+y²) | 0/2; chain 2/2 | ℤ/4ℤ | 78 |
| t12 | `de0c0cf3` | fragment of totally symmetric quasigroups: xy, x((yy)((xy)(xy))) | 3/3 | a non-medial TSQ of order 6 | 14 |

Terms are given as (*, #). Every transcript is clean. t6, t8, t9, t11 and t12 saw this project's image tags in
`podman images` output, which shows names only.

- **What they found is a model, not a description.** Every study that identified its theory also wrote that T itself
  is not equivalent to any named variety it could find. The rule counts a fragment, so these ten leave level 8, but
  none of the twelve turned out to be a known variety.
- **The descriptions match the memos.** Each study's reading of T itself, translated through the relabelling, agrees
  with the memo's key structure in 10 cases and in part in 2 (t1, t10), with no contradictions. This is descriptive:
  a subagent of this session read each pair, and the comparisons were spot-checked on t5 and t12.
  - t5 found again what Blind's s8 and ledger row 13 found: T ⟺ commutative g-dimonoids plus one law (E both ways
    here, 10/10).
  - t10 reduced `1d0a5211` to the memo's two laws (E both ways, 4/4), but not to the Stein reading.
- **Fragments are a low bar.** In R2, beyond the Boolean cases, 16% of random theories were fragments of a catalogue
  entry under terms of at most 3 symbols. With two hours, provers and the web, a studier found one for 10 of these 12.
  Many of the terms are longer than R2's cap: group words of length 8 and 6 in S₃, polynomials of degree 3 in ℤ/4ℤ and
  2 in 𝔽₃, a 6-operation TSQ term, and Jónsson–Tarski words. Why the gate (N1, N2, Mark) did not find these models is
  not established. Likely reasons, as in C3, are term length and signatures the probes lack (pseudocomplements,
  orthocomplements, Jónsson–Tarski pairs).
- **The witness rule held, but it is weak against this kind of answer.**
  - t1 and t7's terms also make Boolean-algebra fragments, and on a Boolean algebra t4's and t9's two terms coincide.
    In each case the witness is a non-Boolean subdirectly irreducible member.
  - t8 and t11 are fragments of one finite structure each (S₃, ℤ/4ℤ) and the variety it generates.
  - t6 counts by the rule as written (the user's decision, 30 Nov). Jónsson–Tarski algebras realize every
    coordinate-selection operation, so a fragment there says little more than that T has a non-degenerate model.
    Without t6 the count is 9 of 12 (0.43–0.95).

**Two readings, both reported.**
- **By the rule as written:** 10 of 12 are identified. Under the preregistration, they enter the ledger and leave
  level 8, which then holds two theories, `71fd2cc6` and `1d0a5211`.
- **As varieties:** none of the twelve was found equivalent to a named variety, and every study said so. As
  varieties, the twelve are still unnamed. What Blind12 adds is a natural model for ten of them.

**Applied (30 Nov 2026, the user's decision: "Yes, apply them").**
- The ten are ledger rows 15–24 (`notes/rediscovery.md`), with their terms translated back to · and ∘ and checked on
  the witnesses (`notes/blind12_ledger_terms.py`; all 9 finite ones satisfy T as written). t5's re-finding is noted
  under the table.
- The funnel's level 8 is 2 (`1d0a5211`, `71fd2cc6`). Level 7 stays 78: N1 and N2 freeze their ledger sets in code, as
  preregistered, so the new rows do not change them.
- **F1 rebuilt (30 Nov, 14:18 UTC; `work/check/taxonomy_blind12.log`).** The ten are now "known" (ledger).
  - So are ten earlier ledger theories, from rows 6–12 and 14 (`a9295908`, `31d6d970`, the X5 Steiner disguises,
    `e1d5daf1` and others). The 27 Nov build never labelled them, because it did not see the ledger: most likely the
    notes folder was not mounted, and the ledger then reads as empty without a warning. The build now prints how many
    ledger keys it read (27).
  - Known 2,034 → 2,054, diagonal 1,900 → 1,893, argument-ignoring 590 → 588, structured 3,426 → 3,415.
  - Structured families are still 241 (none lost, none new), and the Chao1 index is still 305. One diagonal theory
    (`9e7810ae`) lost "flex" from its label, because the union corpus has grown to 62,966 structures.
  - E confirms 96.6% of the structured theories' 18,819 corpus-implied properties. The paper said 18,971, a number no
    build output shows; it now says 18,819.
- The README, `docs/candidates.md`, the intro and the paper follow. In the paper, Table 2 keeps the twelve and names
  each fragment's class, and Table 1's level 8 is 2. It is still 7 pages; `tex/STYLE.md` says what made room.

**Caveats.**
- **The same model family.** The studier is the model that wrote the memos, so the agreement with the memos measures
  recall without the hint, not an independent reading.
- **Web access, with public memos.** The scan found no repository page, no key and no project name. All 36 searches and
  35 fetches were mathematical, and no study used a subagent.
- **n = 12,** all of them theories the search ranked highest, so they are not a sample of anything wider.
- **Two checker bugs** (deviation 24) rejected t6 and t9 at first. They are fixed, with a test, and both claims hold.
- **Prover jobs over the budget** (deviation 25). Studies left jobs running, and one batch had six containers at once.
  No study ran out of time, and every check here ran after the containers had stopped.
- **Weak witnesses** (added after Reach, post hoc, as its preregistration asked). t3's witness 𝔽₃ is primal, and t9's
  Heyting 3-chain is weak: every binary operation that preserves its invariants is a term operation. So those two
  fragments say little more than that the theory has a small model. t2's Sierpiński algebra is unresolved. The other
  finite witnesses are structured. Reach found every Blind12 theory on a structured algebra anyway, which shows how
  weak the bar is.

**Commands.**
- `podman run --rm -v "$PWD/work:/data" -v "$PWD/notes:/notes:ro" soup python3 -m soup.blind build --set twelve`
  (`work/check/blind12_build.log`), then `soup.blind export --set twelve`, untarred into the study folders.
- The answers and transcripts were sent as tars on stdin to `soup.blind check --set twelve` and `soup.blind scan --set
  twelve`, with no container mounting a study folder. Chains: `notes/blind12_chain_t8.py` and
  `notes/blind12_chain_t11.py`. Presentations: `notes/blind12_presentation_t5.py` and `notes/blind12_presentation_t10.py`.
- SI: `notes/blind12_si_t1_t3.py` (rebuilt from its output, which it reproduces), `_t4_t6`, `_t7_t9` and `_t10_t12`,
  each with its `.out`.
- Summary: `podman run --rm -i -v "$PWD/work:/data" soup python3 - < notes/blind12_summary.py > notes/blind12_summary.out`.
- Data: `work/check/blind12_{set,checks,chain_t11,times,summary}.json` and `blind12_scan_*.json`. The studies' folders
  and transcripts stay outside the repository.

## Held: the corrected gate on held-out structures (Phase 3 of the review of bd131ec; 29–30 Nov 2026; preregistered, post hoc; deviations 22 and 23)

**Question.** C3 sent fragments of seven known structures through the gate, and 5 of 65 reached level 7. Mark then
added models of the two structures that let them through. Measuring the corrected gate on C3's own structures would
test it on what it was tuned on. So Held runs C3's pipeline on six other structures, fixed before Mark ran
(PREREGISTRATION.md, "Held's list", "Held", and "Held: details fixed before generation").
- **The structures:**
  - Jordan rings (x + y, x∘y);
  - left-symmetric (pre-Lie) rings (x + y, x∘y);
  - Novikov rings (x + y, x∘y);
  - alternative rings (x + y, xy);
  - MV-algebras (x ⊕ y, x ⊙ y);
  - groups with conjugation (xy, x⁻¹yx).

  Every one had a true bridge, so no reserve was used.
- **Per structure:**
  - 10 fragments of 2–4 laws, from C3's generator (`soup.fn.generate`);
  - 5 dense fragments of 6 laws, each law chosen to add the most corpus-implied true laws.
- **Code:**
  - `soup/held.py`, with tests in `tests/test_held.py`;
  - the whole run is `notes/held_run.sh`, logged to `notes/held_run.out`;
  - image `soup:held` = 3ebd4af89963, built from 2e04868.
- **Times (UTC):**
  - generation 20:49–23:17;
  - verifier run 23:19–01:20: V8, 2 verifiers, no searchers, no stage c. Every result was in by 00:28; the run then
    sat idle until its 2 h cap.
  - post-run pipeline and gate 01:20–02:29.

  In all, 5 h 40 min of the 12 h budget.
- **Run directory:** `work/held`, a fork of the union corpus (60,702 structures). Stage a added 1,379 structures. The
  lowest MemAvailable was 1,305 MB.

| Structure | Models (2–6) | True laws (bridges) | Draws | Pass the cheap test | Kept | Generation | Levels reached |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Jordan rings | 76 | 72 (27) | 28 + 5 | 10 + 5 | 10 + 5 | 96 s + 37 s | 1: 1, 2: 14 |
| pre-Lie rings | 101 | 46 (14) | 44 + 9 | 15 + 5 | 10 + 5 | 568 s + 766 s | 1: 2, 2: 13 |
| Novikov rings | 96 | 48 (14) | 51 + 10 | 16 + 5 | 10 + 5 | 624 s + 706 s | 1: 3, 2: 12 |
| alternative rings | 78 | 51 (14) | 68 + 18 | 16 + 5 | 10 + 5 | 618 s + 678 s | 1: 4, 2: 11 |
| MV-algebras | 19 | 147 (84) | 17 + 5 | 10 + 5 | 10 + 5 | 60 s + 48 s | 1: 4, 2: 11 |
| groups with conjugation | 15 | 217 (167) | 412 + 5 | 46 + 5 | 10 + 5 | 3,702 s + 2,736 s | 1: 5, 6: 10 |

"a + b" means random fragments plus dense ones. For dense fragments, a draw is one attempt at a 6-law set.

**Result: 0 of 90 fragments reach level 7** (Clopper–Pearson 95% 0–4.0%; bootstrap over structures 0–0).
- **By kind:** fragments 0 of 60 (0–6.0%); dense fragments 0 of 30 (0–11.6%).
- **With Mark's models:** the same. There is nothing at level 7 for them to remove.
- **Duplicates:** the 90 are 89 distinct theories. One fragment, `92cc9a00`, was drawn for both pre-Lie and
  alternative rings, and it counts once in each.
- **Where they stopped:**
  - level 1 (score 0): 19.
    - 7 have every claim refuted.
    - 7 have no claim left after the countermodels stage a added.
    - 4 were screened as split by V4.
    - 1 still has a claim open, with stage c off.
  - level 2 (a fragment of a named theory): 61.
    - The 50 from the four ring structures are fragments of both lattices and bisemilattices.
    - The 11 from MV-algebras are fragments of lattices only.
  - level 6 (a classical model): 10, all from groups with conjugation.
  - none at levels 0, 3, 4, 5 or 7.
- **Against C3:** C3 had 5 of 65 (2.5–17.0%). Past the named-theory check, Held has 10 fragments and none reaches
  level 7 (0–30.8%). C3 had 12 there, and 5 of them reached level 7 (15–72%).

**Why so few get past level 2** (post hoc, not preregistered).
- **The ring structures** (`notes/held_extra.py`, `.out`):
  - The law that ties a ring's two operations together is distributivity. It has 5 operations, so it is not in the
    law table, which stops at order 4.
  - All 69 bridges true on the four ring structures' Mace4 models (27, 14, 14 and 14) hold in every bisemilattice:
    two semilattices on one set, with no law linking them. So these bridges say nothing about how the operations
    interact.
  - The method: a bridge counts as holding in a class when it is true on the class's Mace4 models (sizes 2–6) and E
    proves it from the class's axioms, 30 s per law; 338 E jobs.
- **MV-algebras:** all 84 true bridges hold in every lattice, and 36 of them in every bisemilattice. An example that
  holds in lattices only is x·(y·(x∘y)) = x·y, with · = ⊕ and ∘ = ⊙.
- **For comparison, groups with conjugation:** of 167 true bridges, 116 hold in every lattice (107 of them in every
  bisemilattice), and 51 in neither. One of the 51 is x·(x∘y) = y·x.
- **Groups with conjugation** (`notes/held_conj.py`, `.out`): every one of the 10 level-6 fragments holds on a pair
  of group-derived operations on S₃ in the probe library, such as (yx, x⁻¹yx) or (xy, y⁻¹xy). For four of them, the
  only classical models are such pairs, plus one affine ℤ/6 pair. So the probe library already held this structure.

**What Held shows.** On these six structures the gate let nothing through. But every fragment was stopped by a filter
older than N2 and Mark: the score, the named-theory check, or the classical probes. So Held does not test the part of
the gate that was corrected. The question C3 left open is still open: how often do fragments get through when the
structure's operations are not in the probes and its linking laws fit in the table?

**Caveats.**
- **The list was not checked against the probe library.** The preregistration excluded the catalogue, R2's library
  and C3's seven structures. But the probe library's classical part already had groups with conjugation on S₃, under
  several relabellings.
- **Order 4 leaves out the laws that tie a ring together.** Nobody saw this before the run. The ring structures could
  give only fragments whose bridges need no link between the operations.
- **Containers ran beside it** (deviations 22 and 23):
  - four leftover study containers;
  - a prover job of another project, at about 7 cores and 5.8 GB by the end.

  E and Vampire run under CPU-time limits, and no wall cap cut anything short: every structure kept its 10 and 5, and
  the verifier finished in 68 of its 120 minutes.
- **6 structures and 90 fragments.** The bootstrap interval is 0–0 because no structure had a hit. It says nothing
  about structures outside the list.

## Blind: an error rate for the close look (Phase 2 of the review of bd131ec; 29 Nov 2026; preregistered, post hoc; deviations 20 and 21)

**Question.** Level 8 rests on a close look by hand: E, a plain reading, models, the literature. How often does that
look miss a theory that is in fact known? Preregistered in PREREGISTRATION.md, "Blind", with its details fixed before the
set was built (21f7ee4).
- **The set** (`soup.blind build`):
  - the 7 known theories: C3's 5 level-7 fragments (groups with the commutator, Lie rings), plus `a9295908` and `71fd2cc6`;
  - 2 of the 65 level-7 theories nobody had looked at, drawn with seed 2911: `e1d5daf1` (X6, N2 rank 35) and
    `f5fcd26b` (X9, N2 rank 58).
- **The disguise.** Each theory was shown as an E-proved equivalent set of its union-corpus-implied laws, under a
  relabelling that is not the identity, with the operations written `*` and `#`.
  - 6 of the 9 share at most half of their shown laws with the theory as written.
  - s2 keeps 2 of its 3 laws, and s6 keeps 3 of its 4.
  - s7 is shown as written, apart from the relabelling: in 5 rounds, E proved none of the corpus-implied alternatives
    from it within 60 s.
- **The studier.** A fresh Claude Code session per theory (the model of this session), in its own empty folder outside
  the repository, with the brief `prompts/blind.md`.
  - Tools: the prover image `eqprovers` (`prompts/blind.Containerfile`: the provers, no project code) and Lean 4.35
    without Mathlib. Web access.
  - Three at a time, 2 hours each. The studies used 10–58 minutes.
- **The check.** Every claim was re-checked by E here (`soup.blind check`, 300 s per law), and every transcript was
  scanned (`soup.blind scan`). Every hit was read, as were all web queries and every command that left the study's folder.

**Result: the close look identified 6 of the 7 known theories** (miss rate 1/7, 95% 0.00–0.58), with the rerun s4b in
place of the void s4. The threshold was at least 5, so it passes. Counting the void s4 as a miss gives 5 of 7 (0.04–0.71),
which still passes.

| Study | Theory | Was | Answer | E here | Transcript | Minutes |
| --- | --- | --- | --- | --- | --- | ---: |
| s1 | `3784b2fa` | C3, groups | fragment of groups (commutator, product) | 4/4 | clean | 17 |
| s2 | `c9cf1e4f` | C3, groups | fragment of groups (commutator, product) | 3/3 | clean | 20 |
| s4 | `be7706c1` | C3, Lie rings | fragment of Lie rings (bracket, sum) | 4/4 | **void** (deviation 21) | 22 |
| s4b | `be7706c1` | C3, Lie rings | fragment of Lie rings (bracket, sum) | 4/4 | clean | 34 |
| s5 | `a9295908` | known (ledger row 11) | fragment of Heyting algebras: ∧ and (y→x)→y, the ledger's own terms | 2/2 | clean | 20 |
| s6 | `639d9680` | C3, groups | fragment of groups (product, commutator) | 3/3 | clean | 10 |
| s7 | `2d6ed89f` | C3, groups | fragment of groups (product, commutator) | 4/4 | clean | 37 |
| s8 | `71fd2cc6` | known (ledger row 13) | **not identified**: commutative g-dimonoids plus one law | (equivalence 10/10) | clean | 26 |
| s3 | `e1d5daf1` | unstudied | fragment of distributive p-algebras | 2/3; with a chain 3/3 | clean | 58 |
| s9 | `f5fcd26b` | unstudied | fragment of rings with x³ = x | 6/6 | clean | 47 |

- **s8, the one miss, found exactly what the ledger has.** T is equivalent to commutative g-dimonoids plus
  (x*y)*(x*y) = x*y. E proved both directions here, and the sources are the same two papers. By Blind's rule, a named
  variety plus one law is neither an equivalence nor a fragment, so the studier answered "not identified". Ledger row 13
  counts the same finding as an identification. **So the miss is in our standard, not in the look.** By Blind's rule,
  `71fd2cc6` is studied but not identified. **The user chose Blind's rule**, so ledger row 13 is withdrawn and level 8
  is 12 (below).
- **s3 identifies an unstudied theory.**
  - `e1d5daf1` = {x·(x∘x) = x, x·(y∘(x∘y)) = x∘x, (x∘y)·(x·y) = x·x, ((x·y)·z)∘z = y∘x} holds in every distributive
    p-algebra with x·y = (x∧y*)∨(x*∧y**) and x∘y = (y·x)**. The axioms are Jipsen's definition, and the sources are Lee
    (1970) and Lakser (1971).
  - E proves laws 1 and 3 directly. Law 2 needs the studier's 17 lemmas, each proved by E (`soup.blind chain`,
    `check/blind_chain_s3.json`), plus one bridging lemma added by the checker. Chains count under deviation 20, which was
    decided after s3's check.
  - In a Boolean algebra both terms are the symmetric difference, so this goes beyond the 2-element model. On the 3-chain
    and on the 5-element p-algebra, the two operations differ and each is binary.
  - It enters the ledger as row 14. At the next regeneration, N2's level 7 becomes 76.
- **s9 holds by the letter of the rule, but its content is thin.**
  - `f5fcd26b` holds in rings with x³ = x under x * y = 2x + 2y and x # y = x + 3xy², and E proves all 6 laws.
  - Those rings are generated by ℤ/6 = ℤ/2 × ℤ/3. On ℤ/2, * is constant; on ℤ/3, # = x. So the claim amounts to one
    6-element model that is a product of two degenerate ones, and it passes our non-degeneracy test only as a product.
  - The user decided to leave it out of the ledger. It is noted under the ledger table.

**Decisions after Blind (29 Nov 2026, the user's).**
- **Level 8 is 12.**
  - Ledger row 13 (`71fd2cc6`) is marked WITHDRAWN as an identification; the finding itself stays in the row.
  - `soup.funnel` now counts a withdrawn row's key at level 8 when it has a memo. N1 still drops `71fd2cc6` at level 6,
    because the gate counts a subvariety of a catalogue entry as known, so level 8 is no longer inside level 7. The
    funnel block says so.
  - The gate's subvariety rule is looser than Blind's. How many candidates it affects has not been counted; that is a
    question for N3.
- **`f5fcd26b` is not in the ledger.**
- **Paper:**
  - Table 2 lists twelve theories, and Table 3 has `e1d5daf1` in place of `71fd2cc6`.
  - The abstract names fragments of Heyting algebras and of p-algebras, not commutative g-dimonoids.
  - Still 7 pages (room from Table 3's old row, one citation and three shorter references; `tex/STYLE.md`).

**What it shows.** Given only disguised laws, a fresh studier recognised every known theory whose identification is an
equivalence or a fragment, mostly within 40 minutes. It recognised the other one, `71fd2cc6`, as exactly what the ledger
says. The 11 at level 8 were not in the set, and they are unchanged.

**Caveats.**
- **The same model family.** The studier is the model that did the original close looks, so the test measures its
  recall without the hint, not an independent reader's.
- **The known set is easy.** 5 of the 7 are fragments of groups or Lie rings, built from them in C3. Recognising a
  commutator law is quicker than reading a theory with no classical model at all, which is what the 11 are. The rate is
  an upper bound for them.
- **n = 7.** The interval is wide (0.00–0.58).
- **The disguise was weak in three cases** (s2, s6, s7).
- **The app's shared-notes line** (deviation 21). The desktop app tells every session it starts about a notes folder
  shared with its siblings.
  - All of s1–s6 listed that folder, which held one census note of 22 Nov.
  - s4 read the note, so s4 is void, and it was rerun as s4b with a sentence telling the studier to ignore the folder.
  - None of s7–s9 or s4b touched it. No study wrote there, so no study saw another's findings.
- **Interference.** s9 once killed every running `eqprovers` container, which may have cut a prover run of s7 or s4b.
  s3, s6 and s7 left containers running after they ended.
- **A post hoc rule.** Deviation 20 (chains count) was decided after s3, and it changes only s3. None of the 7 needed a
  chain.

**Commands.**
- `podman run --rm -v "$PWD/work:/data" -v "$PWD/notes:/notes:ro" soup python3 -m soup.blind build --jobs 3`
  (`work/check/blind_build.log`), then `soup.blind export`, untarred into the study folders.
- The answers and transcripts were sent as tars on stdin to `soup.blind check`, `soup.blind chain s3` and
  `soup.blind scan`, following the offline protocol of `prompts/README.md`. No container mounted the study folders.
- Summary: `podman run --rm -i -v "$PWD/work:/data" soup python3 - < notes/blind_summary.py > notes/blind_summary.out`.
- Data: `work/check/blind_{set,checks,chain_s3,times,summary}.json` and `blind_scan_*.json`. The studies' own folders
  and transcripts stay outside the repository.

## Phase 1 of the review of bd131ec: Mark, Sep, Gap, Det, SCV (29 Nov 2026; preregistered, post hoc; deviation 19)

The approved items of the review of bd131ec are preregistered in PREREGISTRATION.md (a8b01b9, "Review of bd131ec"),
together with Held's structure list, fixed before any probe was added.
- **Code and tests:** `soup/mark.py`, `soup/sep.py`, `soup/gap.py`, `soup/det.py`, `soup/scv.py` and
  `soup/stats.py`, with tests `tests/test_{mark,sep,gap,det,scv}.py` (15 tests).
- **Runs:** image `soup:fn` (f40f661f52a5) with `soup/` mounted read-only, about 11:00–12:39 UTC (the last output file).
  Outputs:
  `notes/{mark,sep,gap_measure,gap_prove,det}.out`, and `notes/scv.out` regenerated from `check/scv.json` (the original
  stdout was deleted by mistake before it was committed); summary `notes/phase1_summary.py` (`.out`); tests
  `notes/phase1_tests.out` (all 150 pass).
- **Budget:** at most 4 prover jobs at once, nothing beside a stream run. Every item stayed within its budget (Mark 2 h,
  Sep 2 h, Gap 8 h, Det 5 h, SCV 3 h).
- **Level 8 is unchanged: 11.** No Phase 1 item identified any of the eleven, and none of them was given a new model.

| Item | Question | Result | Verdict |
| --- | --- | --- | --- |
| Mark | Do commutator and Lie-ring models change "no classical model"? | 2 of N2's 77 level-7 theories get a model, 0 of the 11; positive control 5 of 5 | descriptive; a small key |
| Sep | Can a model search separate the unknown pairs? | 1 of 4: level 5 is **260–262** (N2 recorded 257–262) | correction |
| Gap | Does distance to the 2-element models separate named from random? | Mann–Whitney p = 0.015 | **fails** (needs < 0.01): descriptive |
| Det | Does "one operation determines the other" replicate on a fresh sample? | catalogue 7/13, random 8/120, Fisher p = 6.3e-5 | **replicates**: proposed for N3 |
| SCV | Is SC a disguise class of the candidates? | N2 level 6 59/164 against catalogue 6/13 (p 0.55) | no: descriptive |

**Mark** (`soup.mark run`, `check/mark.json`). The models:
- the 7 non-abelian groups of order ≤ 12 as (xy, x⁻¹y⁻¹xy);
- 6 Lie rings (x + y, [x, y]) of 4 to 27 elements.

The sets were checked under the 8 relabellings, on non-degenerate models only, and every hit was re-checked by the
plain evaluator (and `law_vector` up to 9 elements):
- C3's 5 level-7 fragments all get a hit: the positive control holds.
- Of N2's level 7, only `3eecc7a6` (X8; N2 rank 15) and `b6c57260` (X8; rank 43) get one, both only in the Heisenberg
  Lie ring over 𝔽₂.
  - `3eecc7a6` = {x·(x∘x) = x, x·x = y∘(y∘x), x·((x∘y)∘z) = x} holds with · = +, ∘ = [ , ]: the bracket is
    alternating, x + x = 0, and every double bracket vanishes.
  - `b6c57260` holds with the operations swapped.
  - So both are fragments of class-2 nilpotent Lie rings of characteristic 2. These are leads, not identifications.
- None of the 11 gets a hit. C3's missing probes change the real ranking by 2 of 77.

**Sep** (`soup.sep run`, `check/sep.json`). The four unknown pairs that model counts do not separate were each tried in
both directions under every relabelling the corpus filter passed, with Mace4 (sizes 2–6) and then Vampire FMB, 60 s
each.
- `98c6b324` against `cf580ad5` is separated under both relabellings by an 8-element Vampire FMB model, which fails
  (x∘(y·x))∘y = x∘x of `98c6b324`. It is checked by `check_finite`.
- The other three pairs stay unknown. Mace4 found no model up to 4 or 6 elements, and FMB found none in 60 s.
- Level 5, all corrections together: **260–262** (N2 257–262; the review check 259–262). Three unknown pairs are left
  (`docs/open-problems.md`).

**Gap** (`soup.gap measure|test|prove`, `check/gap_{calib,candidates,test}.json`). gap(T) is the set of laws true in
every 2-element model of T but not in every union-corpus model of T. Each gap law is certified not implied.
- **Calibration.**
  - Theories with a non-degenerate 2-element model: catalogue 7 of 13, random 60 of 120 (Fisher p = 1.0).
  - Among them, |gap| has median 96 in the catalogue (lattices 0, doppelsemigroups 30, skew lattices 36,
    bisemilattices 96, absorption pairs 311 and 334, weakly associative lattices 740) against 754.5 at random.
  - Mann–Whitney p = 0.015: **not below 0.01, so Gap is not proposed as an N3 key.**
- **Candidates:**
  - N2's level 6 (164): 24 have a non-degenerate 2-element model, median |gap| 2,480.
  - Level 7: 5 do, median 683.
  - The 11: the 7 with a Boolean model have |gap| 523–1,477 (median 927).
- **Covers** (deviation 19: chosen on the corpus, checked by E on 50 sampled gap laws, 30 s each). The 7 need 2–4
  laws to reach the variety of their 2-element models on the corpus.
  - 1f430506 and 1238c063: (x·y)·x = x, x·(x∘y) = x∘(y·y), (x∘x)·y = (x∘y)·y and x∘(x∘(x∘x)) = x∘x.
  - bc43fd42, d0e963d9 and d14ced44: x·(y∘(z·x)) = x, ((x∘y)∘y)∘y = x∘y and x∘(x∘(x∘y)) = x∘y.
  - 3818b88f: x∘(y·(z·z)) = y∘x and x∘(x∘y) = x∘y.
  - de0c0cf3: x∘(x·(x∘(y·y))) = x and (x∘y)∘z = y∘(x∘z).
  - E proves only 33 to 44 of the 50 sampled gap laws from T + cover. **So the covers are not confirmed:** the corpus
    cannot see which of the missing laws are needed, or E needs more than 30 s.
  - With the cover, `3818b88f` and `de0c0cf3` have no 3-element models, as a variety generated by 2-element algebras
    should not.
  - For the four without a Boolean model the cover is one collapsing law (x·y = x, x∘y = x or x·x = x·y), and E
    proves all 50 sampled laws. That is the trivial case.

**Det** (`soup.det run --jobs 2`, `check/det.json`, `check/det_test.json`). Padoa's test, per direction:
1. a finite certificate on exhaustive Mace4 models with n ≤ 3;
2. otherwise E, then Vampire, 120 s each, on the doubled theory.

| Set | Determined | Not determined | Unknown |
| --- | ---: | ---: | ---: |
| R1's 13 entries | 7 | 5 | 1 (skew lattices) |
| 120 new random theories (`calib.jobs(30, 2911)`) | 8 | 93 | 19 |
| N2's level 7 | 0 | 68 | 9 |

- **Fisher, two-sided, catalogue against random:** p = 6.3e-5, and 9.3e-5 without the unknowns. **The Free finding
  replicates on a fresh sample**, and "∘ or · determined" is proposed as an N3 key (its own preregistration).
- **Which entries:**
  - determined: lattices, the four quasigroup entries, weakly associative lattices, Δ-bijective pairs;
  - not determined: dimonoids, both absorption pairs, bisemilattices, doppelsemigroups.
- **Every catalogue determination is an E proof in both directions.**
- **No level-7 candidate is determined.** That fits N2's gate, which removes theories where one operation is a term
  in the other.

**SCV** (`soup.scv run`, `check/scv.json`, `check/scv_test.json`). An SC presentation was looked for among the
corpus-implied laws of an SC kind: up to 6 laws, chosen greedily until the corpus agrees with T, then E both ways.

| Set | SC in some direction | Of them only after rewriting |
| --- | ---: | ---: |
| R1's 13 entries | 6 (the quasigroup entries and both absorption pairs) | 0 |
| T3's 120 random theories | 21 | 13 |
| N2's level 6 (164) | 59 | 13 |

- **Fisher:** N2's level 6 against the catalogue p = 0.55, against random p = 0.0008.
- **The preregistered reading:** SC is not a disguise class, since the catalogue is at least as SC as the candidates.
  It is descriptive only.
- **Next to C4:** 47 of the 164 were SC as written; the search finds 13 more after rewriting.

**Caveats:**
- **Mark's models are few:** 13 tables of at most 27 elements. A theory with no hit can still be a fragment of a larger
  group or Lie ring.
- **Sep's "unknown"** means no model up to 4–6 elements and none from FMB in 60 s; it does not mean equivalent.
- **Gap's covers are corpus-level.** Their E check is a sample, and it failed on 6–17 of 50 laws per theory. The
  calibration criterion missed narrowly (p = 0.015) and is not reinterpreted.
- **Det:**
  - A finite certificate needs two models with the same · on ≤ 3 elements. Without one, the 120 s prover runs decide,
    and they leave 19 random theories unknown.
  - The catalogue (13) is small, so the replication rests on the random side being determined rarely, as before
    (13/118 in Free).
- **SCV's greedy search** stops early on theories the corpus cannot pin down, so "neither" means none found.

## Review of bd131ec: checks and corrections (29 Nov 2026; post hoc)

A second external review (of bd131ec), user-forwarded, made 12 claims. With it came Wenlin Zhang's reply on
`de0c0cf3` and `3818b88f`. Every claim was checked before anything was planned. The user approved the plan on 29 Nov:
- Phase 0: these corrections and a front-matter refresh;
- Phases 1–3: new measurements, preregistered in PREREGISTRATION.md, "Review of bd131ec";
- Phase 4: outreach.

The full verdict table, with costs, is in `notes/review_bd131ec.md`.
- **Script:** `notes/review_bd131ec_checks.py` (`.out`), image `soup:fn` = f40f661f52a5, read-only on `work/`, about
  3 min.
- **Verdicts:** 10 of the 12 claims hold. Items 5 and 6 are half right (the design of item 5, one claim of item 6). Two
  of the review's statements were wrong in detail:
  - the paper's "catalogue of 13 … fixed in advance" in the rediscovery paragraph is R1 as preregistered and is
    right; only the Limitations line is stale;
  - the README's "Next" already named V8.

**Corrections, old against new:**

| Number | As reported | Corrected | Why |
| --- | --- | --- | --- |
| N2 level 5 (distinct varieties) | 257–262 | **259–262** | Two of the six pairs `soup.dedupe` left unknown have different model counts, which the 8 relabellings preserve. 55cb2c91 has 6 isomorphism classes on 3 elements, 1d0a5211 has 8 (`soup.profile`). 1f430506 has 3,641,632 labelled models on 4 elements, 1238c063 has 3,643,552 (`notes/1238c063.md`). The other four pairs agree on every size 2–5 |
| C3's interval | Clopper–Pearson 2.5–17.0% | 0.0–17.1% over structures | All five hits come from 2 of the 7 structures: groups with the commutator 3 of 10, Lie rings 2 of 5, the other five 0. Bootstrap over structures, 10,000 resamples, seed 0. 9.8% of resamples have rate 0 |

**New descriptive numbers:**
- **Seven of the eleven have a Boolean model.** All 256 two-element pairs were checked with `law_vector`:
  - `1f430506`, `1238c063`: (y∖x, x∩y);
  - `bc43fd42`, `d0e963d9`, `d14ced44`: (x∖y, y∖x);
  - `de0c0cf3`, `3818b88f`: (x△y, x∪y).

  Each also has its De Morgan dual. The other four have only degenerate 2-element models: `55cb2c91`, `1d0a5211`,
  `742cc445` have 1 each and `97a7dfcf` has 2. That is consistent with R2, where 7 of the 11 are fragments of an entry.
- **Would C3's level-7 fragments have been candidates?** Only two of the five reach a top-20 cut. `639d9680` scores
  0.670, at or above the 20th score of 3 of the 16 runs, and `2d6ed89f` scores 0.559, 2 of 16. The other three score
  0.16–0.28, below every run's cut, which ranges from 0.448 (x10) to 1.413 (t4-prior). C3 skipped the top-20 cut, so
  its rate is for fragments the search would mostly not have put forward.

**Sel: the count of Wenlin Zhang and Haobo Ma (ChronoAI), machine-checked.** Wenlin Zhang
([AlyciaBHZ](https://github.com/AlyciaBHZ)) wrote by email on 29 Nov. On 30 Nov she asked that the formula be credited
to "Wenlin Zhang and Haobo Ma (ChronoAI), by email". The claim:
- Fix the totally symmetric quasigroup and write `de0c0cf3`'s ∘ reversed. In each row x, the selector is constant on
  the orbits of y ↦ x·y, and the orbit of x takes the value x.
- That leaves k = n(n−1)/2 free choices on an n-element base, so a labelled base carries n^k models.
- `3818b88f`'s extra law fixes one more choice for each of the m non-idempotent elements, giving n^(k−m).
- The two coincide exactly when the base is idempotent.

What we checked:
- **Every labelled TSQ with n ≤ 6:** 2, 3, 16, 30 and 480 bases. ∘ was counted from the laws by union-find over its
  cells: y∘y = y, (x·y)∘y = x∘y, and x∘(x·x) = x for `3818b88f`. No base differs from n^k or n^(k−m).
- **The sums against the memo:** they give its 4, 81, 65,536 and 2, 29, 1,024.
- **On 5 and 6 elements:** `de0c0cf3` has 292,968,750 and 225,688,792,596,480 models, and `3818b88f` has 468,750
  and 524,846,407,680.
- **Why k does not depend on the base:** x·y = y holds exactly when x = y·y. So the rows have n fixed points in all,
  hence n(n+1)/2 orbits, n of which contain their own row index.
- **Her pointer:** Raines and Rodger (1997), on extended triple systems and TSQs, background for the base. Crossref
  confirms it. It is not about a second operation, and she knows no name for the expansion, so level 8 stays at 11.
- **Rule 6:** she says the result came from her team's system. It counts here only through the check above, and it
  never enters the search.

**Caveats:**
- Model counts separate varieties only where both counts are complete. For 1f430506 against 1238c063 the separation
  rests on the memo's labelled 4-element counts, since `soup.profile` capped them at 2,001.
- The bootstrap has only 7 clusters, so its interval is coarse.
- The run cuts come from verifier versions V1–V8, and C3 used V8, so scores across runs are not strictly comparable.

## C3: a false-novelty rate (review item C3; 28–29 Nov 2026; preregistered, post hoc; deviation 18)

The question: how often does a fragment of a known structure get through the whole funnel to level 7? Such a
fragment is a set of 2–4 laws true in the structure, under a random relabelling, that passes the search's cheap test.
Level 7 means passing N2's gate and carrying every automatic mark. See PREREGISTRATION.md, "A false-novelty rate", and
deviation 18 for how the procedure was carried out.
- **Code:** `soup/fn.py` (`generate`, `setup`, `split`, `gate`), tests `tests/test_fn.py`.
- **Generation:** `soup.fn generate`, 19:40–23:20 UTC, working tree at 7bfcf66. Output `check/fn_fragments.json`.
- **Verifier run:** `work/fn-test`, a fork of the union corpus (60,702 structures).
  - Command: `soup.stream.supervisor --searchers 0 --verifiers 2 --rebalance 1e9 --drain-c 21600 --budget 21600
    --recycle-mb 1600 --mem-stop-mb 1000`.
  - Settings: `SOUP_VERIFIER=V8`, image `soup:fn` = 25fc98664ef9.
  - Ran 23:25–23:45 UTC and was stopped once the queue was empty. The recycle limit was raised from X12's 700 MB
    because the union corpus alone takes about 0.9 GB per verifier.
- **Pipeline:** `notes/fn_pipeline.sh` (`.out`), with `work/fn-test` as the data root, 23:45–00:22 UTC.
  - The gate was rerun on image f40f661f52a5 with clearer stop reasons; the counts are unchanged. Output
    `notes/fn_gate.out`.
  - Post hoc reading: `notes/fn_extra.py` (`.out`).
- **Budget:** about 4 h 45 min of the 12 h.

| Structure | Models (2–6) | True laws (bridges) | Draws | Pass the cheap test | Kept | Generation | Levels reached |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Moufang loops | 15 | 934 (851) | 20 | 11 | 10 | 106 s | 1: 9, 6: 1 |
| left Bol loops | 15 | 934 (851) | 64 | 33 | 10 | 2,765 s | 1: 8, 6: 2 |
| commutative Moufang loops | 12 | 2,023 (1,829) | 22 | 12 | 10 | 258 s | 1: 7, 6: 3 |
| groups with the commutator | 15 | 924 (759) | 61 | 29 | 10 | 2,392 s | 1: 6, 5: 1, **7: 3** |
| cycle sets | 481 | 166 (165) | 57 | 10 | 10 | 76 s | 1: 9, 2: 1 |
| Lie rings | 15 | 1,449 (1,250) | 107 | 65 | 5 | 7,269 s (wall) | 1: 3, **7: 2** |
| idempotent semirings | 812 | 196 (27) | 27 | 10 | 10 | 230 s | 1: 2, 2: 8 |

"True laws" are the laws true on the Mace4 models. A draw is kept only after every law in it is proved from the axioms.

**The false-novelty rate:** 5 of 65 fragments reach level 7, 7.7%, Clopper–Pearson 95% interval 2.5–17.0%.
- **Where the others stopped:**
  - level 1 (score 0): 44, the bulk;
  - level 2 (a fragment of a named theory): 9;
  - level 5 (fails "works": non-degenerate models on one size only): 1;
  - level 6 (a classical model): 6, all from the loop structures;
  - none at levels 0, 3 and 4.
- **Why level 1 takes most of them.** Of the 44:
  - 18 have no claim left: the 897 countermodels stage a added erased the off-diagonal gain the cheap test had seen;
  - 16 have every claim refuted;
  - 6 have claims still open (stage c was off, and 6 stage-c tasks are left);
  - 4 were screened by V4 (3 division, 1 split).
- **Next to the 78.** Of the 12 fragments past the named-theory check, 5 reach level 7: 42%, interval 15–72%. Of the
  search's 316 candidates, 77 reach N2's level 7 (24%; N1 78). Past the score and the named theories, the gate's marks
  do not separate fragments of known structures from the search's candidates.
- **What lets them through.**
  - The five come from groups with the commutator (3) and Lie rings (2).
  - Their non-degenerate models on 3–5 elements number in the hundreds to thousands, and none is in the probe library's
    classical part. That part has S₃ and ℤ/6 with ten group-derived operations each (x⁻¹y, y⁻¹xy and others), but not
    the commutator x⁻¹y⁻¹xy, and no Lie ring with a non-zero bracket. The loop fragments were stopped by affine ℤ/n models,
    because small Moufang and Bol loops are groups.
  - The laws are mostly identities a degenerate commutator or bracket satisfies, such as x·(y·(z·z)) = z·z (with
    [z, z] = e).
- **No level-7 fragment is the same variety as a search candidate.** The union-corpus model filter separates each of
  the five from every one of the 316 candidates, under all 8 relabellings.

**Caveats.**
- **"Fragment of a known structure" is a weak sense of "known".** R2 found that 79 of 120 random theories are fragments
  of a classical entry, 19 (16%) of them without a non-degenerate 2-element model. The five level-7 fragments are true in groups with the commutator, or in
  Lie rings, but their own varieties are not identified. So the rate measures how often fragments of known structures
  pass the gate, not how often a known variety does.
- **65 fragments from 7 structures,** chosen before the run. Two structures give all five level-7 fragments, so the rate
  depends heavily on that choice. Lie rings stopped at 5 kept, at the 2 h wall.
- **Stage c was off,** as preregistered. The 6 fragments with open claims could gain a positive score with it.
- **The fragments carry no top-20 cut, and the candidates do.** Their score distributions differ: the cheap score is
  1.0 for every fragment.

## Free: how free one operation is once the other is fixed (review item B3; 28 Nov 2026; preregistered, post hoc)

The question: once · is fixed on n elements, how many ∘ complete it to a model of T (choice entropy H), and is that set
a product over cells (rectangularity ρ, 1 for a product)? See PREREGISTRATION.md, "Free (review B3)".
- **Code:** `soup/free.py`, tests `tests/test_free.py`.
- **Runs:**
  - calibration, the counts: `soup.free --set calib --parts counts`;
  - calibration, the certificates: `--set calib --parts certificate --jobs 2`, 16:49–19:36 UTC;
  - N2's level 7: `--set n2 --jobs 2`, 18:47–22:25 UTC.
- **Results:** `check/free_calib.json`, `check/free_n2.json`.
- **Tests:** `notes/free_stats.py` (`.out`) runs the preregistered tests. `notes/free_extra.py` (`.out`) holds the post
  hoc reading below, written after `free_stats.out` was read.
- **Aggregation:** each theory has up to 4 values per measure (two directions, n = 3 and 4), and the preregistration
  does not say how to combine them. The primary value is the mean over the complete cells that have reducts with
  models, and every cell is also tested alone. This choice is in `free_stats.py`'s docstring, written before its first
  run. The file was not committed before that run, so git cannot attest the order.
- **Test:** two-sided Mann–Whitney, asymptotic, with tie and continuity corrections. It is written out because the
  image has no scipy, and checked against scipy's value on a known case.

| Test | Groups (n) | Median H | p (H) | Median ρ | p (ρ) | Verdict |
| --- | --- | --- | ---: | --- | ---: | --- |
| F1, preregistered catalogue | 13 / 118 random | 0 / 0.099 | 0.0025 | 1 / 0.615 | 0.0011 | H holds; ρ fails, opposite direction |
| F1, catalogue as it is now | 15 / 118 | 0 / 0.099 | 0.0026 | 1 / 0.615 | 0.0073 | the same |
| F2 | N2 level 7, 77 / 118 | 0.083 / 0.099 | 0.27 | 0.729 / 0.615 | 0.016 | H fails (lower); ρ higher, p above 0.01 |
| F3, descriptive | 4 non-degenerate sizes, 7 / fewer, 70 | 0.112 / 0.075 | 0.15 | – | – | the predicted direction, not significant |

- **The catalogue.** The preregistration names 13 order-4 entries. `soup.catalogue` has 15 since 126c5f6 (the
  g-dimonoid and the commutative g-dimonoid, added on 27 Nov). F1 is reported on both, with the same verdict.
- **Per cell:** F1's H is lower in each of the 4 cells, at p 0.016–0.045 (13 entries). No single cell reaches 0.01;
  only the mean does.
- **Incomplete directions** (past the 600 s wall): catalogue 1 of 30, random 43 of 240, N2 level 7 1 of 154. Capped
  reducts (k(F) at 100,000, ρ estimated from 200 draws): catalogue 7 in 1 theory, random 307 in 38, N2 level 7 46 in 17.
- **Certificates** (descriptive; T proves s·(x∘y) = s·t(x, y) or the mirror, t of at most 2 symbols): catalogue 3 of 15
  (the dimonoid and both g-dimonoids), random 15 of 120, N2 level 7 16 of 77.

**What F1 measures** (post hoc, `notes/free_extra.out`).
- **Determined operations.** In 8 of the 13 entries, every reduct on 3 and 4 elements has exactly one completion
  (k(F) = 1): lattices, skew lattices, weakly associative lattices, the four one-sided quasigroups and the Δ-bijective
  pairs. Random theories: 13 of 118. Fisher p = 9.2e-5.
- **Then H = 0 and ρ = 1 by definition:** with one completion, every cell takes one value, so ρ = 1/1. The
  preregistered prediction "lower ρ" did not foresee this, and the ρ failure is this artifact.
- **Without the determined theories, nothing separates.** On the theories with H > 0, the 5 entries and 105 random ones
  have H medians 0.121 and 0.125 (p 0.94) and ρ medians 0.59 and 0.56 (p 0.58).
- **So F1's H pass is the determined case,** which a Fisher test on "H = 0" measures more simply. It remains a
  candidate N3 key, as the preregistration says. But on N2's level 7 it is never 0 (0 of 77; 23 of 303 single cells).
  That is expected: N2's gate removes theories where one operation is a term in the other, and a determined operation
  is close to a defined one.
- **N2's level 7 is more rectangular than random** once the determined random theories are left out: ρ medians 0.729
  against 0.563, p = 4.6e-5 (77 / 105). Read with C4 below: many candidates constrain ∘ cell by cell.
- **Two catalogue entries are product-shaped with H > 0:** the absorption pair and the right absorption pair (ρ = 1).
  The bisemilattice is at the other end (H 0.2, ρ about 0): its ∘ is any semilattice, whatever · is.

**C4's empirical side holds.** The claim was "an SC theory without ties has ρ = 1".
- 13 of N2's level-7 directions are SC without ties and use no swap law. All 13 have ρ = 1 exactly at n = 3 and n = 4.
- The 3 that are SC only through a proved commutativity of ∘ (`1f430506`, `1238c063`, `3186abb9`) have ρ 0.86–0.91,
  as the swap caveat in "SC" expects.

**Caveats.**
- Two sizes only, and at n = 4 the reducts are 200 draws from Mace4's models of T, not all of them.
- F2 names no test and no threshold. It is read here with F1's: two-sided, p < 0.01.
- The 120 random theories are T3's, 30 each of 2, 3, 5 and 6 laws. The candidates have 2–4.
- The determined/non-determined split and the restricted tests were chosen after `free_stats.out` was read. They are
  explanations, not tests.

## N2: N1 with the gate's gaps closed (review Part A; 28 Nov 2026; preregistered, post hoc)

An external review of commit 279157e listed six faults in how N1 and the funnel count (A1–A6). N2 is N1 with those
faults corrected (C1–C5), on the same pool of 318 candidates. See PREREGISTRATION.md, "N2" (9f04af5, written before
anything was computed), and deviation 17. N1, F1 and the funnel are unchanged, and the README still shows N1.
- **Code:** 5ab5373: `soup/novelty2.py`, `soup/dedupe.py --union`, `soup/decide.py`, `soup/reprove.py`; tests
  `tests/test_n2.py`. Comparison: `notes/n2_compare.py`, output in `.out`; N2's own output in `notes/novelty2.out` and
  `notes/candidates_table_n2.md`.
- **Runs**, in this order:
  ```bash
  podman run --rm -v "$PWD/work:/data" soup python3 -m soup.dedupe --union --out dedupe2 --jobs 4
  podman run --rm -v "$PWD/work:/data" soup python3 -m soup.novelty2 --stage pre
  podman run -d --name soup-n2-decide -v "$PWD/work:/data" soup python3 -m soup.decide --jobs 2
  podman run -d --name soup-n2-reprove -v "$PWD/work:/data" soup python3 -m soup.reprove --jobs 2
  podman run --rm -v "$PWD/work:/data" -v "$PWD/notes:/notes" soup python3 -m soup.novelty2 > notes/novelty2.out
  podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/n2_compare.py > notes/n2_compare.out
  ```
  - dedupe2 took 2,028 s.
  - decide ran 08:29–18:28 UTC on image 5c175a3ac706: 61 tasks for 26 candidates.
  - reprove used 381 s of Vampire and 2 s of Twee.
  - The final stage ran on d4dca7651f90 with `soup/` mounted, after a label fix (caveats).

**The review's claims, checked first.**

| Claim | Verdict | Check |
| --- | --- | --- |
| A1: the gate does not read `hidden_param_candidates.json` | holds | 4 N1-ranked candidates are marked definitional with a parameter (N1 ranks 90, 106, 107, 115) |
| A2: ledger identifications do not reach levels 6 and 7 | holds | `a9295908` (ledger row 11) was N1 rank 10, at level 7. `71fd2cc6` (row 13) was already out, through R1's g-dimonoids (126c5f6) |
| A3: undecided checks pass the gate | holds | 29 of N1's 170 carry 64 open flags: split None 21, split not run 3, R1 "subvariety?" 40 |
| A4: dedupe's corpus list stops at x7 | half right | The list (`soup/dedupe.py:158`) ends at x7, so N1's dedupe never loaded X8–X12's corpora. A missing model only weakens the filter, which sends more pairs to E, so no equivalence is lost that way. A loss would come only from the silent skip at `:172` (no model, never compared). It skips 0 of 318, and 0 again on the union corpus |
| A5: dedupe has only two outcomes | holds | N1 counts an E timeout as "different". N2 finds 6 such pairs unknown |
| A6: E-only claims need a second prover | holds, as a gap | 132 of 477 claims of N1-ranked theories had no second prover. N2 confirms every one (below) |

**N1 against N2** (`notes/n2_compare.out`):

| Level | N1 | N2 | Moved by |
| --- | ---: | ---: | --- |
| 5, varieties among the 318 | 262 | 257–262 | C3: 6 unknown pairs |
| 6, passes the gate | 170 | 164, 14 of them undecided (165 without deviation 17) | C1: 4; C2: 1, plus 1 through its class |
| 7, off-diagonal law, no classical model, nothing related | 78 | 77, 4 of them undecided | C2: `a9295908` |

- **C1, parameter disguises.** 4 left level 6, the 4 named before the run: `7e9c798d`, `e51eb8f1`, `811b3500` and
  `ebb197cc`. None was at level 7.
- **C2, ledger.**
  - `a9295908` left levels 6 and 7.
  - `2dc27508` (N1 rank 164, not at level 7) left as well. This is an artifact (deviation 17): ledger row 7 records that
    `69dfbd8e` is a duplicate of `2dc27508`, not that either is known, and C2's propagation to the class turned that
    into "known".
- **C3, dedupe on the union corpus.**
  - **Pairs:** the union corpus has 60,702 structures, and every candidate has a model in it (0 never compared). Of the
    pairs, 50,237 are separated by a model, 160 are equivalent and 6 are unknown.
  - **Against N1:** N1 had 158 equivalent pairs, and N2 finds 2 more. Both fall inside classes N1 already had, so the 32
    classes with more than one member are identical. Merging the 6 unknown pairs gives the lower end, 257.
  - **The unknown pairs:** `7baa92ae` against `af1aa275` and against `07aaa4d8`, then `55cb2c91`–`1d0a5211`,
    `7e9c798d`–`725830a5`, `98c6b324`–`cf580ad5` and `1f430506`–`1238c063`.
  - **One of them is settled outside the corpus.** The 1238c063 memo counts 3,641,632 models of `1f430506` and 3,643,552
    of `1238c063` on 4 elements, so the two differ as written. Both prove ∘ commutative, so rev∘, the other relabelling
    the filter passed, gives the same theories. Those models are not in the corpus.
- **C4, undecided flags.**
  - All 40 R1 relations came out "not", each by a separating model rechecked on its tables.
  - Of the 21 split flags, 7 came out false and 14 stayed undecided (no finite certificate, no proof).
  - So no flag became "known". The 14 stay in N2 marked "undecided", 4 of them at level 7: `0440c364`, `8f7c4dcf`,
    `decef51d` and `fb7e2e5b`.
- **C5, a second prover.** The 164 have 462 E-proved claims. Vampire confirms 457 and Twee the other 5, and 0 are
  unconfirmed. So "works" and the off-diagonal key change for no theory.
- **Order.** The six keys give the same order: the Spearman correlation on the 164 common theories is 1.0000. The top 10
  differs only in that `a9295908` (N1 rank 10) left; `742cc445` moves up from 11.
- **Expectations (descriptive).**
  - "Level 6 loses at least the 4 parameter disguises and `a9295908`": holds, with one more, `2dc27508` (deviation 17).
  - "Level 7 loses at least `a9295908`": holds, and it is the only one.
- **R2c, as preregistered** (`notes/r2_summary.out`).
  - Of N2's level 6 (164), 69 are fragments of an R2 entry: BR 36, BA 10, HA 41, Hp 18, and AG, R and CR 1 each.
  - Of N2's level 7 (77), 26 are: BR 12, BA 6, HA 19, Hp 6.
  - R2 shows that the test also marks two thirds of the random theories, so these counts do not mean known (REPORT,
    "R2").
- **What it means.**
  - The review's faults were real in the code, and N2 closes them, but they moved little: 6 theories at level 6 and 1
    at level 7. N1's order and its top 9 stand.
  - What N2 adds is a measured uncertainty: level 5 is a range, 257–262, and 14 theories, 4 of them at level 7, are
    still undecided on split.
- **Caveats.**
  - N2 is post hoc: the corrections were chosen after seeing N1 and a review of it.
  - Its budgets are larger than N1's (decide: up to 3,600 s per theory), so "decided" partly reflects more time.
  - An unknown pair failed E and Vampire at 120 s each on every relabelling the filter passed. As the 1f430506 pair
    shows, models outside the corpus can still separate one.
  - **Label fix:** `param_mark` printed the first match of `soup.hidden --param`. For `811b3500` that match is one E
    refuted. The verdict comes from `definitional`, which one proved match sets, so it was right. It now prints the
    proved match (`tests/test_n2.py`), and no count changes.
  - The pool is still the top 20 per run by verified score (review item C1, in the backlog).

## SC: the single-cell hypothesis, classified (review item C4; 28 Nov 2026; preregistered, post hoc)

The question: in how many candidates does each law use ∘ at a single cell u∘v (u, v free of ∘) or tie two cells, so
that for a fixed ·, the choices of ∘ form a product over cells or tie classes? See PREREGISTRATION.md, "A first
statement across families".
- **Code:** `soup/sc.py`, tests `tests/test_sc.py`. Outputs: `check/sc_n1.json`, `sc_n2.json` and
  `sc_hypothesis.json`; summaries in `notes/sc_n1.out` and `notes/sc_n2.out`. `notes/sc_swap.py` (`.out`) counts the
  verdicts that use a proved commutativity, and `notes/sc_3818.py` (`.out`) checks 3818b88f's two presentations.
- **Runs:** `podman run --rm -v "$PWD/work:/data" soup python3 -m soup.sc --set n1` (then `--set n2`).

| Set | ∘ given ·: SC / SC with ties / neither | · given ∘: SC / SC with ties / neither | SC in at least one direction | In both |
| --- | --- | --- | ---: | ---: |
| N1 level 6 (170) | 30 (3 use commutativity) / 5 / 135 | 9 (1) / 6 / 155 | 49 | 1 |
| N2 level 6 (164) | 29 (3) / 5 / 130 | 8 (0) / 5 / 151 | 47 | 0 |

- **Hypothesis: 4 of 5 hold.**
  - `1f430506` and `1238c063` are SC without ties, as predicted. Both use the proved commutativity of ∘.
  - `de0c0cf3` and `71fd2cc6` are SC with ties, as predicted.
  - `3818b88f` fails: neither, in both directions. Its law (x·x)∘(x∘x) = x puts ∘ inside a ∘ argument.
- **The failure is the presentation's.** `notes/x6_top4.md` gives an equivalent presentation of 3818b88f: a
  TS-quasigroup ·, an idempotent ∘, x∘(x·y) = x∘y and (x·x)∘x = x. That presentation is SC with ties for ∘ given ·
  (`notes/sc_3818.out`). So SC is a property of the axioms as written, not of the variety, and the lemma reaches only
  the theories that some presentation puts in SC form. The classification above checks the axioms as found.
- **The swap caveat.** A constraint that uses both (u, v) and (v, u) counts as SC only when T proves ∘ commutative. That
  commutativity is itself a tie between the cells (x, y) and (y, x). For the 3 theories that use it (4 in N1), "SC
  without ties" means a product over unordered cells. B3 should then find ρ < 1 for them, and that is not a
  counterexample to the empirical side "SC without ties gives ρ = 1". (B3 found 0.86–0.91 for them, and ρ = 1 for all
  13 other SC directions of level 7; see "Free".)
- **Lean:** the lemma's proof is exploratory, with no deadline, and has not been started.
- **Caveats.** The classification is syntactic. Commutativity comes from the axioms, the proved claims or E at 30 s. N2's
  164 are a subset of N1's 170, so the two rows overlap.

## R2: classical structures under term interpretations (review item B1; 28 Nov 2026; preregistered, post hoc)

The question: how many candidates are fragments of a classical structure under binary terms of at most 3 symbols, which
the order-4 law table cannot express? See PREREGISTRATION.md, "R2", and deviations 14–16.
- **Sources:** code `soup/interp.py`, tests `tests/test_interp.py`. Results are in `work/check/interp_r2.json` (every
  entry but HA) and `interp_r2_ha.json` (HA). Summary: `notes/r2_summary.py`, output in `.out`.
- **Runs:** `podman run -d --name soup-r2 -v "$PWD/work:/data" soup python3 -m soup.interp --entries <list> --jobs 2
  --wall <s>`, started three times (deviations 14 and 15). HA ran in its own container with `--out interp_r2_ha.json`
  (deviation 16). Images 76099b5ebaaf, d258211c735a and d4dca7651f90.

| Entry | Models, 2–6 elements | Term groups | Filter survivors | Refuted on 7–8 | Fragment theories (random / candidate) | Time |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| G, groups | 15 | 56 | 48 | 0 | 4 (4 / 0) | 596 s |
| AG, abelian groups | 12 | 15 | 28 | 0 | 16 (14 / 2) | 20 s |
| R, rings with 1 | 9 | 96 | 268 | 150 | 17 (15 / 2) | 3,844 s |
| CR, commutative rings | 9 | 96 | 80 | 0 | 17 (15 / 2) | 1,803 s |
| BR, Boolean rings | 2 | 7 | 240 | 0 | 121 (59 / 62) | 978 s |
| DL, distributive lattices | 443 | 2 | 12 | 0 | 6 (6 / 0) | 6 s |
| BA, Boolean algebras | 2 | 8 | 118 | 0 | 45 (35 / 10) | 68 s |
| HA, Heyting algebras | 71 | 28 | 996 | 0 | 97 (46 / 51) | 3,462 s |
| Hp, hoops | 366 | 92 | 4,744 | 0 | 50 (28 / 22) | 2,476 s |
| Rk, racks | 468 | 200 | 1,769 | 0 | 0, incomplete | 5,525 s |
| Qd, Qg | not run: the 8 h budget ended | | | | | |

- **R2a holds.** With no hint, `a9295908` comes out as a fragment of HA with · = x∧y and x∘y = (y→x)→y, the ledger's
  terms. It is also a fragment of hoops with · = (x→y)·x, which is the meet in a hoop, and the same ∘.
- **R2b fails.** 79 of the 120 random theories are a fragment of at least one entry, against a prediction of 0.
- **Why: three entries are generated by their 2-element algebra.**
  - BR, BA and DL are each generated, as varieties, by their 2-element member. So T is a fragment of one of them under
    (t1, t2) exactly when the two term operations on {0,1} form a model of T.
  - Terms of at most 3 symbols cover the 10 essentially binary operations on {0,1} between them. BA has 8 of them,
    and BR has xor and xnor.
  - These three entries therefore test whether T has a non-degenerate 2-element model. That holds for 60 of the 120
    random theories and 62 of the 318 candidates (· ≠ ∘, both essentially binary). The BR, BA and DL fragments are
    exactly these 60 and 62 theories, with no exception either way.
  - T3's null sample has a built-in condition. A random theory is kept only if a probe structure is a non-degenerate
    model of it (`soup/calib.py:61`; for 6 laws, the laws come from one probe model). The probes include every
    structure on 2 elements, and half of the sample has its model there.
- **Beyond 2 elements.** 19 random theories (16%) and 44 candidates (14%) are fragments with no non-degenerate 2-element
  model:
  - 13 and 42 through HA or Hp alone (Heyting algebras are not generated by a finite algebra);
  - 6 and 2 through groups or rings.

  So the prediction fails here as well, at about the same rate for random theories and candidates.
- **Hp adds nothing.** Its 50 fragment theories are all HA fragments too. Every Heyting algebra is a hoop with · = ∧,
  so this is expected.
- **Rk, Qd and Qg are open.** 28 theories had Rk survivors. 82 of their pairs ended unknown, 1,687 pairs were not
  reached before the wall, and no pair was proved. Qd and Qg did not start. Racks, quandles and quasigroups are where
  a theory with a bijective translation would be caught, so that part of B1 has no result.
- **R2c (descriptive), on what exists now.**
  - Of the 11 theories at funnel level 8, 7 are fragments:
    - `1f430506` and `1238c063`: Boolean rings with x·y = ¬x∧y = (x+1)y and x∘y = xy; Heyting algebras with
      x·y = ¬x∧y and x∘y = x∧y.
    - `bc43fd42`, `d0e963d9` and `d14ced44`: Heyting algebras with x·y = y→x and x∘y = x→y.
    - `3818b88f` and `de0c0cf3`: Boolean rings with x·y = x+y and x∘y = x∨y = xy+x+y. This is the "TSQ · with an
      idempotent ∘" that de0c0cf3's memo found.
  - Of N1's level 7 (78 theories), 27 are fragments.
  - The preregistered count, on N2's levels 6 and 7: 69 of 164 and 26 of 77, by entry in REPORT, "N2".
- **What it means.**
  - "T is a fragment of K under (t1, t2)" says that K gives models of T. It does not say that T is K, or that T is
    known. R2b shows that the test is far too weak to mark a theory as known: it marks two thirds of the random
    theories.
  - R2 was descriptive by design, so N1 and N2 are unchanged.
- **N1's "no classical model" key is weaker than its name.**
  - It looks only at the probe pairs on 3 or more elements.
  - The 27 level-7 fragments have Boolean, Boolean-ring or Heyting models under term pairs that the probes lack. The
    BR, BA and DL fragments have them on 2^k elements for every k.
  - N1 stays as preregistered.
- **Corrections.**
  - Deviation 14 says that at the first stop "18 random theories are fragments of G or AG". That figure was the sum of
    the two entries' counts (4 + 14). The union is 14, because every random G fragment is also an AG fragment.
  - The preregistration lists, for BA, "the 10 essentially binary Boolean functions, which give 90 ordered pairs". Its
    own term rule (at most 3 symbols) gives 8, because xor and xnor need more symbols in ∨, ∧ and ¬. So BA had 8
    groups. BR has the other two, so the three 2-element entries together cover all 10.
- **Caveats.**
  - Terms have at most 3 symbols. Models are Mace4's on 2–6 elements (200 per size), and each proof gets 60 s of E plus
    60 s of Vampire. A theory that is not a fragment here may be one under longer terms.
  - A theory stops at its first proved pair, and some pairs ended unknown (R 42, CR 15, BR 5, HA 40, Hp 27). The
    fragment counts are therefore lower bounds. HA proved 97 of the 108 theories with a survivor, and Hp 50 of 62.
  - The 7–8-element models refuted survivors only in R (150).

## `1238c063`, X11's second candidate: not identified (27 Nov 2026; post hoc)

T2 = {A: (x·y)·(x∘z) = z∘x, C: (x·((x∘y)·x))·y = y}, N1 rank 2, the sibling of `1f430506` (T = {A, B}).
- **Sources:** memo `notes/1238c063.md`; checks `notes/1238c063_checks.py` parts 1–7 (outputs `notes/1238c063_checks.out`
  and `_2` to `_7`) and `notes/1238c063_order4.py` (`.out`). E 30–60 s per goal.
- **Emergent:** the same as T's. x∘y = y∘x (E, 9 steps; by hand, one step) and (x·x)·y = y (E, 25 steps; by hand, 8).
  - Neither law alone implies them. A alone has 2-element Mace4 models where they fail. For C alone, E saturates on
    both goals; Mace4 finds models on 2 and 3 elements.
- **The models (theorem).** A magma plus a commutative ∘ with x∘y ∈ W₂(x,y). W₂(x,y) is the set of w such that:
  - p·w = w for every p in x·S ∪ y·S;
  - (x·(w·x))·y = y and (y·(w·y))·x = x.

  Labelled counts: 12 on 2 elements and 1,491 on 3, by the formula and by Mace4 alike (part 2), and 3,643,552 on 4 by
  the formula (part 3). The verifier's census, capped at 8 per size, had 1, 8, 8 and 1.
- **Reducts:** the same as T's. The ·-reducts are the magmas with (x·x)·y = y and a right zero (checked for n ≤ 3), so
  the ·-laws are those of Equation 31. Of ∘ alone only commutativity holds (729 of 729 checked on 3 elements).
  - 52 one-operation laws of order 4 (40 of ·, 12 of ∘) hold in every model found on 2–4 elements; E proves all of them.
- **The common supervariety V = {A, (x·x)·y = y}.**
  - T and T2 both imply V (E). V implies neither second law: there are 4-element models.
  - Labelled counts: 12, 1,491 and 3,646,048 on 2, 3 and 4 elements. T has 3,641,632 on 4, T2 3,643,552, and both
    together 3,639,136.
  - So on 4 elements every model of V satisfies B or C. On 5 that fails: Mace4 found a model of V where both fail,
    re-checked with `law_vector` (part 6).
  - With x·y = x∘y, E proves x = y from V; with · associative, x·y = y. These collapses hold in both siblings.
- **Literature:** a targeted agent found no source for A, C or the pair.
  - With the operations identified, C is ETP Equation 2533 and A is Equation 3772. Both numbers come from
    `soup.profile.etp_numbers`, and E proves that 3772 gives the constant law (part 7).
  - By the agent's reading of the ETP files, 2533 has no name and no commentary.
- **Downstream:** `soup.funnel` gives level 8 = 11 (10). N1, F1 and levels 0–7 are unchanged.
- **Caveat:** "not identified" rests on web searches, and the method samples the most-studied corners.

## `1f430506`, X11's top candidate: not identified (27 Nov 2026; post hoc)

T = {A: (x·y)·(x∘z) = z∘x, B: ((x∘y)·(z·z))·x = x}, N1 rank 1, unstudied until now.
- **Sources:** memo `notes/1f430506.md`; checks `notes/1f430506_checks.py` parts 1–7 (outputs `notes/1f430506_checks.out`
  and `_2` to `_7`) and `notes/1f430506_order4.py` (`.out`). E 30–60 s per goal.
- **Emergent:** (x·x)·y = y, so every square is a left identity of · (ETP Equation 31 with the operations identified).
  x∘y = y∘x follows.
  - Neither law alone implies either: A alone has 2-element Mace4 models where they fail; for B alone E saturates, and
    it has a 2-element model.
  - The hand proof has 6 steps, from E's 9 clauses, plus 3 for commutativity.
- **The models (theorem).** Let U be the set of squares and W(x,y) the set of w such that:
  - p·w = w for every p in x·S ∪ y·S;
  - (w·u)·x = x and (w·u)·y = y for every u in U.

  The models are exactly a magma plus a commutative ∘ with x∘y ∈ W(x,y).
  - Labelled counts: 12 on 2 elements and 1,491 on 3, by the formula and by Mace4 alike (part 2); 3,641,632 on 4, by
    the formula (part 3).
  - The verifier's census, capped at 8 per size, had 1, 8, 8 and 1.
- **Reducts:**
  - The ·-reducts are the magmas with (x·x)·y = y and a right zero. Checked on every magma with n ≤ 3.
  - Every magma with Equation 31 embeds in one, so the ·-laws T implies are those of Equation 31.
  - T implies no ∘-law beyond commutativity.
  - With x·y = x∘y, E proves x = y. An associative · forces x·y = y.
- **Literature:** a targeted agent found no source for the theory. Equation 31 is studied for semigroups (Markovski,
  Sokolova and Goracinova Ilieva 2001) and as unipotent left loops in quasigroups. Neither setting fits a ·-reduct,
  which has a right zero and is never associative in a non-degenerate model.
- **`1238c063`** (N1 rank 2) shares A and both emergent laws. It is a different variety: each theory has a 4-element
  model where the other's second law fails (part 6).
- **Downstream:** `soup.funnel` gives level 8 = 10 (9). N1, F1 and levels 0–7 are unchanged.
- **Caveat:** "not identified" rests on web searches, and the whole method samples the most-studied corners.

## g-dimonoids in the R1 catalogue (27 Nov 2026; post hoc, after `71fd2cc6`)

Two post hoc catalogue entries, `g-dimonoid` and `commutative g-dimonoid` (`soup/catalogue.py`, `126c5f6`; with ⊣ = ·,
⊢ = ∘ as in the dimonoid entry, and the 8 relabellings as for every entry). Then `soup.rediscover` over all 16 run
directories (`--jobs 8`, 10 s per E job; log `work/check/rediscover_gdim.log`), and N1, F1 and the funnel again.
Comparison: `notes/gdim_relations.py` (output `notes/gdim_relations.out`) against a copy of `rediscover.json` taken
before; the five open candidates: `notes/gdim_open.py` (output `notes/gdim_open.out`).
- **Sanity:** the 18,794 relations of the old entries are unchanged.
- **Relations:** proved subvarieties, counted per run directory: 100 of `g-dimonoid` and 20 of `commutative
  g-dimonoid`; 96 distinct theories in all. Another 42 relations are open ("subvariety?", E's 10 s ran out). No fragment
  and no equivalence. Most are in t4-prior to x3 (8, 25, 26 and 24 per run), the rest in X4 (6), X7 (4), X11 (3) and
  X12 (1 and 3).
- **Candidates:** of the 318, only `71fd2cc6` is a proved subvariety. Five passed the model filter and were left open:
  `8a73db2b` and `b8f7ebec` (X7, N1 ranks 40 and 42, level 7), `f1f50575` (X4, rank 78, level 7), `92e4a13c` (X12-f6,
  rank 97) and `d94efc4a` (X12-f5, not in N1). E again, with 120 s and 2M processed clauses per law
  (`notes/gdim_open.py`): all 40 pairs (5 candidates, 2 entries, 4 relabellings each) stay open, and none is refuted.
  - `f1f50575` has both operations commutative as axioms, and E proves both associative.
  - In the other four, E proves both operations commutative and nothing more.
  - The two bridge axioms of the g-dimonoid are unknown in every pair. So is associativity, except in `f1f50575`.
  - The 160 unknown laws took 120 s each, about 5.3 h.
  - The five stay "open" at this budget, not "not a subvariety".
- **Level 8:** none of the nine is related.
- **Downstream:**
  - N1 now records `71fd2cc6` as known: 95 known, 170 enter (171 before).
  - Funnel: level 6 is 170 and level 7 is 78 (79 before); level 8 stays at 9.
  - F1: 23 theories move to "known" (2,011 → 2,034), 11 from structured, 9 from diagonal, 3 from argument-ignoring.
    The other 73 of the 96 were already known or a disguise under F1's earlier rules. Structured families: 241 (243
    before), Chao1 index 305 (309).
- **X12's predictions** on the new labels (`notes/x12_predictions_after_gdim.out`): Y1's ratio is 2.08 (2.06), Y5 is 69
  new families against 4 (70), and fusion6 has 3 candidates at level 7 (4). No verdict changes.

## `71fd2cc6`, X12's top theory: a commutative g-dimonoid (27 Nov 2026; post hoc close look; ledger row 13)

T = {x·y = y·x, x∘(x·y) = y∘x, (x∘y)·z = y·(z·x)} (arm fusion6, N1 rank 18, score 2.924). Memo `notes/71fd2cc6.md`;
checks `notes/71fd2cc6_checks.py` parts 1–6, outputs `notes/71fd2cc6_checks{,_2,_3,_4,_5,_6}.out`.
- **Structure (E):**
  - Both operations are commutative semigroups. Both associativities are emergent: E saturates on each from every
    single law, except ∘'s from law 3, where a 2-element model by hand refutes it.
  - Each operation cannot tell the other's products from its own one level down: x·(y∘z) = x·(y·z),
    x∘(y·z) = x∘(y∘z).
- **Identified:** T is equivalent to the axioms of commutative g-dimonoids plus x∘(x∘y) = x∘y (E both ways; the axioms
  alone do not give that law, a 2-element Mace4 model).
  - g-dimonoids: Movsisyan, Davidov and Safaryan 2014. The commutative ones: Zhuchok and Zhuchok 2015. Definitions read
    in Gavrylkiv, arXiv:2607.29641 (2026).
  - Our catalogue has Loday's dimonoids, not g-dimonoids. The dropped middle axiom fails in 276 of T's 324
    non-degenerate models on 4 elements, so no check related them.
- **Its models** (a theorem, by hand from two lemmas E proves; checked on all 764 labelled models with up to 4
  elements): a commutative semigroup with x·x·y·z = x·y·z, and any choice of one element in each class of twins
  (a·z = b·z for all z) that contains a product, with x∘y the chosen twin of x·y.
  - The ·-reduct variety is var{Sℓ₂, N₃} in Araújo et al.'s survey (arXiv:1911.05817), read by the literature agent
    only.
  - No source was found for this description of the models.
- **Time to identification:** pushed 26 Nov 19:46 UTC, verified 21:22, ranked 04:20, identified about 06:00 UTC.
- **Effect:** funnel level 7 keeps it (N1's lists of identifications were fixed at its preregistration), level 8 does
  not (ledger rows are left out). Level 8 stays at 9.
- **Follow-up:** g-dimonoids and commutative g-dimonoids as post hoc catalogue entries (R1), to see how many other
  candidates they relate.

## X12: arm `fusion6` against `fusion5`, side by side (26–27 Nov 2026; preregistered; one block; deviation 13)

Preregistration: PREREGISTRATION.md, X12 (`fecc0b9`, before the start); the judging script `notes/x12_predictions.py`
was committed during the block, before any F1 label or candidate existed (`b63598f`). One deviation (13, below). Two data
directories, `x12-f5` (arm `fusion5`) and `x12-f6` (arm `fusion6`), each a fork of x11's corpus (19,531 found structures)
with the library rebuilt after X11. Verifier V7, stages a and b only (`--drain-c 28800`), 2 searchers kept alive and 2
verifiers per arm, recycling at 700 MB, memory stop at 1,000 MB, gate 0.5, image `soup:x12` = `62d4e04a6c98`.
- **x12a:** both arms 26 Nov 19:28:05 to 27 Nov 03:28 UTC, the whole budget in one block (28,804 s and 28,847 s), seeds
  1801–1802. No memory stop; the lowest MemAvailable in the VM was 3,496 MB. The VM clock matched the Mac's at the end.

Commands:
- run: the preregistered command, `--budget 28800 --drain-c 28800 --seed0 1801`, runs `x12f5a` and `x12f6a`;
- post-run (image rebuilt with both directories in the run lists, 110 tests pass): X11's steps on both directories
  (statistics `notes/{runstats,diagonal,heartbeats}_x12-f{5,6}.out`; split per candidate `notes/split_x12_candidates.out`;
  `notes/disconnected.py x12-f6 x12-f5`, `notes/disconnected_x12-f6_x12-f5.out`; push gate `notes/push_gate_x12.out`);
- predictions: `notes/x12_predictions.py` (output `notes/x12_predictions.out`);
- table: `notes/x12_table.py` (output `notes/x12_table.out`);
- the stall: `notes/x12_hang.py` and `notes/x12_cap_check.out` (deviation 13).

| | fusion5 (`x12-f5`) | fusion6 (`x12-f6`) |
| --- | --- | --- |
| theories verified | 560 | 734 |
| positive score (= F1 structured, in these arms) | 266 (47.5%) | 408 (55.6%) |
| no claim at all / screened split / parameter definition | 216 / 29 / 0 | 107 / 48 / 0 |
| **verifier-hours in finished tasks** (of 16) | **3.08** | **10.84** |
| results per hour, hours 1–8 | 328, 87, 145, 0, 0, 0, 0, 0 | 78, 100, 150, 78, 90, 82, 81, 75 |
| mean stage b per theory | 31 s | 61 s |
| claims / proved | 704 / 456 | 1,272 / 695 |
| refuted: finite model / FMB / linear / E saturation | 135 / 71 / 3 / 9 | 212 / 135 / 58 / 46 |
| unknown (left in the stage-c lane) | 30 (24 tasks) | 126 (75 tasks) |
| top score | 1.820 | 2.924 |
| cheap evaluations / per searcher-hour | 17.07M / 1.07M | 10.47M / 0.65M |
| rescores: count, seconds / parameter skip's Mace4 | 396, 2,032 s / 58 s | 94, 21,843 s / 1,024 s |
| cell wins / pushed / held / trimmed from the full lane | 145,541 / 2,020 / 4,015 / 381 | 1,860,987 / 18,847 / 91,757 / 17,274 |
| structures added to the corpus | 2,104 | 4,335 |

**Predictions** (Y1–Y8 as preregistered; six hold, two fail):
- **Y1 holds (primary).** At equal sample size, the 266 structured theories of fusion5, fusion6's span 132.2 expected
  families against fusion5's 64.0 (exact rarefaction), a ratio of 2.06 (≥ 1.5). Raw: 164 against 64.
- **Y2 holds.** The largest family's share of structured theories is 2.7% in fusion6 (`·: - | ∘: comm, flex`, 11 of
  408) and 6.8% in fusion5 (a TSQ family, 18 of 266).
- **Y3 holds, and the open question came out the other way.** fusion6's positive share is 55.6% against 47.5%, a ratio
  of 1.17 (≥ 0.8); Fisher's exact test, two-sided, p = 0.0042. The diversity did not cost quality in stage b.
- **Y4 fails.** Of each arm's 20 candidates, 3 of fusion6's are disconnected against 8 of fusion5's, and 4 reach funnel
  level 7 against 6 (fusion5 has 3 more through a dedupe class). Among fusion6's 20, 9 fail "works" (fusion5 7) and 7
  have the split check undecided (fusion5 5), which counts as "unknown", not disconnected; 6 have a classical model
  (fusion5 8).
- **Y5 holds.** fusion6 adds 70 structured families that no run up to X11 has, fusion5 4; one of them is in both.
  Post hoc, at equal size (266 structured theories) the expected count is 51.8 against 4.0.
- **Y6 fails.** fusion6's searchers made 0.65M evaluations per searcher-hour (≥ 0.5M holds), but rescores and the Mace4
  step took 39.7% of searcher time (≤ 15%): 94 rescores at about 232 s each, against 18 s in the 15-minute smoke run.
  The archive took 1.86M cell wins, 13 times fusion5's, and a rescore costs time in proportion to it. Without that
  time the two arms search at the same speed (0.65 / 0.60 ≈ 1.08M against 1.07M).
- **Y7 holds.** 99% of the block's pushes came by 1,181 s in fusion5 (4.1%) and by 1,516 s in fusion6 (5.3%).
- **Y8 holds.** No memory stop; 560 and 734 verified (≥ 300 each).

**Deviation 13: fusion5's verifiers stalled** (PREREGISTRATION.md, deviation 13). fusion5 wrote no result after 22:16
UTC. Two verifiers sat in stage a on one theory each, 7.3 and 5.2 hours, until the stop put the tasks back. Both theories
have five laws and include x·x = y·y. Reruns put the time in one z3 call, the redundancy proof of x·x = y·y from the other
four laws, which only its rlimit of 10M bounded: in 60 s it reached a count of 0.99M and 1.53M, while the other eight
redundancy proofs reached 10M in 4–40 s.
- **fusion6 lost about 4.6 verifier-hours the same way, by a different route.** Four of its verifiers died with Z3's
  `out_of_memory_error` (exit −6) at 23:55, 01:06, 02:15 and 03:24 UTC, about 70 minutes apart. Each time the
  supervisor put the claimed task back, and the restarted verifier took the head of the lane again: `ff914371` (x·x = x,
  x∘(y∘x) = y, x·((x·y)∘y) = x, (x·y)·z = y·(x·z)), still first in `work/x12-f6/queue/pending` at the end. Rerun under
  V8, its stage a took 567 s, nearly all of it in redundancy proofs that the 120 s cap stopped, and the whole task
  finished in 980 s (score 0; `notes/x12_hang_f6_4888.out`). Under V7 nothing stopped
  them before Z3's 1,500 MB memory cap aborted the process. It was not rerun under V7 for 70 minutes, so this
  attribution rests on the stack, the timing and the lane order.
- **What it does to the comparison:** fusion6 had 3.5 times fusion5's verifier time in finished tasks (10.84 h
  against 3.08 h). Y1 and Y5 hold
  at equal sample size too, and Y2 and Y3 are shares, but fusion5's 560 are the head of its queue and fusion6's 734 reach
  further down its own. Y4's top 20 are drawn from unequal pools.
- **Fix:** verifier V8 = V7 plus a wall-time cap on every z3 proof (120 s in stages a and b, 1,800 s in stage c;
  `core.prove(..., secs)`, `tests/test_z3cap.py`). With it, the stuck proofs end in 60 s in `notes/x12_cap_check.out`.

**Families (F1, `soup.taxonomy build --confirm`; 96.6% of corpus-implied properties confirmed by E).** There are now 243
structured families (X11: 170), Chao1 index 309 (descriptive). The Steiner shape is still the most common proved law in
both arms: x·(x·x) = y·(x·y) in 67 of fusion5's 266 positive theories and 80 of fusion6's 408.

**The candidates** (each arm's top 20 non-fragments, 40 in all):
- **Identification:** hidden 0, parameter definition 0, relabel 0, rediscover 0 (no E job over the 1,294 results).
- **Split:** none is split; 28 have a finite certificate and 12 are undecided (E derived no bridge law).
- **Dedupe:** 32 new varieties. `e4c8b4e1` and `a4e004d7` (fusion5) and `d3f7e4c9` (fusion6) are one variety, found by
  both arms; `ab4a1538` and `00d63fd1` (fusion6) are another. Over all runs, 318 candidates are 262 varieties.
- **N1:** 171 enter (X11: 153). fusion6's 10 take ranks 18 (`71fd2cc6`, the top score of either arm), 22 (`b171c8f9`)
  and lower; fusion5's 8 take rank 39 (`e92a33ca`) and lower. None has been studied.
- **Funnel:** level 0 is 201,630,045 (+27.6M), past the 200M milestone. Level 1 is 11,908, level 7 rises from 69 to 79
  (6 from fusion5, 4 from fusion6), level 8 stays at 9.

**Linear sweep after the run:** 30 open claims in fusion5 and 126 in fusion6, none refuted.

**Reading:**
- **The family pressure does what it was built for, and its theories hold up.** At equal size fusion6's verified
  theories span twice as many families, and 70 of them are new to every earlier run. Its positive share is higher, not
  lower, and its best score is the highest of either arm. Y3 was the open question, and the diversity did not cost
  quality.
- **It did not give better candidates by our automatic marks.** Its top 20 by score have fewer disconnected theories and
  fewer at level 7, and more of them fail "works". The candidate rule picks by score, and fusion6's highest scores are
  not where the marks are. This is one block with two searchers per arm, and Y4 is the prediction the stall bears on.
- **The rescore is the price, and it grows with the archive.** It took 38% of searcher time. Rescoring a sample of the
  archive, or less often as the archive grows, would remove most of it.
- **The push gate is unchanged, and both arms verified mainly the pushes of their first 25 minutes.** fusion6 pushed 9
  times as many theories, and its lane trimmed 17,274.
- **The stall is a verifier bug, not an arm effect,** and V8 fixes it. It hit both arms: fusion5 lost about 12.5 of its
  16 verifier-hours and fusion6 about 4.6. So the counts of verified theories are not a fair comparison of the arms.

## fusion6 against fusion5: a paired live smoke run (26 Nov 2026, after X11; not preregistered, 15 minutes)

`fam5` (arm `fusion5`) and `fam6` (arm `fusion6`, with the rescore throttle of `320b9b7`) were started together at
17:34 UTC. They ran on two copies of x11's corpus (19,531 structures), each with a known library rebuilt after X11 (129
known entries, 1,893 candidate entries, 78,175 seen-before keys). Both used the same seeds (1701+), 4 searchers and 1
verifier, V7, normal maintenance, and 900 s, not the 600 s first planned: the throttle allows fusion6's second rescore
only after 600 s, and a 600 s run would not have shown it. Image: `soup` = `d6e4dcd6ddbc`, built for X11's post-run
checks; its code is that of `3bb3818` except one docstring. The copies were deleted afterwards.

Command: `notes/fusion6_smoke.py` (output `notes/fusion6_smoke.out`). Families are labelled on x11's corpus, which the
smoke runs did not change, so both runs are labelled alike.

| | fusion5 | fusion6 |
| --- | --- | --- |
| evaluations per searcher-hour | 0.80M | 0.69M |
| archive elites at the end | 1,129 | 12,604 |
| rescores: count, seconds, share of searcher time | 29, 89 s, 2.4% | 8, 145 s, 4.0% |
| parameter skips (Mace4 calls, seconds, share) | 28 (41, 26 s, 0.7%) | 148 (186, 177 s, 4.9%) |
| cell wins / pushes | 9,589 / 3,751 | 29,637 / 16,911 |
| families among all pushes: distinct, largest share, effective number | 233, 8.4%, 82 | 438, 4.5%, 164 |
| **pending top 80** (about an hour of X11's verifiers): distinct, largest share | 13, 61% | **53, 5%** |
| pending top 80: new to F1 / mean cheap score | 6 / 16.3 | 29 / 9.5 |
| pending top 500: distinct, largest share, new to F1, mean cheap | 59, 39%, 20, 11.7 | 169, 6.2%, 96, 7.8 |
| verified (positive) | 3 (0) | 8 (2) |
| MemAvailable min / searcher PSS max | 3,096 / 520 MB | 3,230 / 539 MB |

**Reading:**
- **The diversity pressure works live, and more strongly at the head of the queue than offline.** In fusion5's top 80,
  one family holds 61%. In fusion6's top 80, no family holds more than 5%, and 29 of the 53 families are new to F1.
  Offline, the top 500 had 162–180 families against 64–76; live it is 169 against 59.
- **The throttle works.** Each fusion6 searcher rescored twice, at about 18 s each with about 3,100 elites. That is
  4.0% of searcher time. Rescoring at every corpus growth, as fusion5 does (5 to 8 times per searcher here), would cost
  about four times as much.
- **The costs are larger than offline:**
  - The searchers ran 14% slower.
  - The mean cheap score at the head of the queue is 41% lower (top 80) and 33% lower (top 500), against 15% offline.
  - The parameter skip cost 4.9% of searcher time, near the 5% bound X11 used: 11 times more elites mean many more cell
    wins to check.
- **What this does not show:**
  - Whether the more diverse theories score as well once verified. 3 and 8 verified theories are far too few.
  - How the 41% lower cheap scores meet the push gate over hours. A lower k × priority could stall fusion6's pushes
    sooner (REPORT X11, the push gate).
  - Its behaviour beyond 15 minutes, with one set of seeds. The archive was still growing, and a rescore costs time in
    proportion to the archive.
- **Next, if a run follows:** a preregistered X12 with `--arm fusion6`, whose predictions are about verified scores and
  families, with the push gate taken into account (more verifiers, or a bar that follows the queue).

## X11: arm `fusion5`, the parameter-disguise skip at scale (26 Nov 2026; preregistered; one block)

Preregistration: PREREGISTRATION.md, X11 (`695a31b`, before the start) and one amendment before the start (`2922f7b`:
the image is named by the tag `soup:x11` = `c96838c1e261`). No deviation. Data directory `x11`: x10's corpus (17,341
found structures), a known library rebuilt after X10, an empty queue and no results. Arm `fusion5`, verifier V7, 4
searchers kept alive, 4 verifiers, `--max-c 2 --cap-c 2 --drain-c 3600`, recycling at 700 MB, memory stop at 1,000 MB.
- **x11a:** 26 Nov 07:59–15:59 UTC, one block for the whole budget, to budget: 28,834 s (the budget is checked once per
  tick). The drain cut no stage-c task. The VM clock matched the Mac's at the end.

Commands:
- run: the preregistered command with `soup:x11`, `--seed0 1601 --budget 28800 --run x11a`;
- post-run: `work/check/x11_post.log` and `work/check/x11_post2.log`, the steps of X10 on `x11` (statistics
  `notes/{runstats,diagonal,heartbeats}_x11.out`; split per candidate, `notes/split_x11_candidates.out`;
  `notes/disconnected.py x11 x10`, `notes/disconnected_x11_x10.out`);
- predictions: `notes/x11_predictions.py` (output `notes/x11_predictions.out`);
- table: `notes/x11_table.py` (output `notes/x11_table.out`);
- push gate: `notes/push_gate.py x11 x10 x8` (output `notes/push_gate.out`), post hoc.

| | X11 (x11a, 8.0 h) | X10's own theories (both blocks) |
| --- | --- | --- |
| theories found and verified | 640 | 578 |
| through stage c | 16 | 13 |
| positive score | 307 | 70 |
| screened: parameter definition / split | 0 / 7 | 294 / 1 |
| stage a / b / c, hours | 0.07 / 6.72 / 13.97 | 0.67 / 14.18 / 11.09 |
| mean stage b per theory | 54 s | 255 s |
| claims / proved | 840 / 507 | 390 / 119 |
| refuted: finite model (a, c) / FMB / linear / E saturation | 158 / 82 / 9 / 26 | 33 / 18 / 58 / 41 |
| unknown / open | 33 / 25 | 97 / 24 |
| cheap evaluations | 30,570,021 | 28,328,985 |
| structures added to the corpus | 2,190 | 515 |

**Predictions** (descriptive; all seven hold):
- **W1 holds.** No theory of the 640 was marked a parameter definition by V6 (X10: 294 of 578, 50.9%). The searchers
  skipped 890 cell wins, which were 107 distinct law sets: the same few disguises came back and were answered from the
  cache.
- **W2 holds.** 0.95M evaluations per searcher-hour over 32.0 searcher-hours (≥ 0.75M). The Mace4 step made 115 calls
  in 124 s, 0.11% of searcher time (≤ 5%), and sent 23 countermodels to the corpus, where the corpus test matched but
  the theory was not a disguise. But see the push gate below: speed here is search speed, not search that reached the
  verifiers.
- **W3 holds.** F1's structured family is 48.0% of `x11` (307 of 640; X10 11.0%). No synergy is 50.9%, disguise 1.1%
  (the 7 split screens).
- **W4 holds.** 5 of the 20 candidates have a classical model among the base probes (X10 15): `83b40efa`, `ca8de08f`,
  `6b2c7c66` (𝔽₄ with an affine ∘ over ℤ/4), `45cbcc02` (the 2-element join with 𝔽₄) and `20a30709` (𝔽₄).
- **W5 holds.** 10 of 20 are disconnected (X10 4, X9 14, X8 9).
- **W6 holds.** X11 adds 16 new structured families (X10 3), the largest with 5 theories (`·: TSQ, assoc, const-sq,
  sq-right-id, sq-left-id, flex | ∘: idem`). There are 170 in all, Chao1 index 204 (descriptive).
- **W7 holds.** The block ran to budget. It came close once: MemAvailable fell to 1,050 MB at 13:32:10 UTC, 50 MB above
  the stop, and was back above 1,900 MB a minute later. At that tick the run's own processes held 5.8 GB, two verifiers
  were in stage c and one was at 1.55 GB in stage a. The rest went to prover children (outside the workers' PSS) or the
  user's other containers; which one is not established.

**The push gate (found after the run; post hoc).** A searcher pushes a cell win only if k × priority ≥ 0.5 × the 20th
best verified score of the arm (supervisor `--gate 0.5`); otherwise the win is held in the archive. X11's results
directory started empty, so the bar rose with X11's own first results: 0.11 at 570 s, 0.22 at 1,445 s, 0.70 at the end.
- 99% of X11's 3,291 pushes came in the first 805 s, 2.8% of the block. After 1,445 s the searchers pushed 8 more and
  held 7,954 cell wins.
- The verifiers worked all 8 hours on that first batch: pending fell from 1,500 to 1,016, and 1,635 tasks were trimmed
  from the full lane early on. So every theory X11 verified was pushed in its first 14 minutes. The later search, about
  29M evaluations, reached the verifiers only through the countermodels it sent to the corpus.
- Earlier runs stalled later: x10b made 99% of its pushes by 9.9% of its block, x8b by 34.7%. x10a and x8 did not stall
  (their bar was 0 or low).
- The verifiers are the bottleneck, at about 80 theories per hour, and the gate turns the extra search into archive
  churn. Nothing was changed. Two candidates for the next run: a bar that follows the queue (few competitive tasks
  pending means push more), or fewer searchers and more verifiers.

**Families (F1, `soup.taxonomy build --confirm`, 1,725 E checks over all runs; 96.9% of corpus-implied properties
confirmed).** The Steiner corner is still there in plain form. The largest structured family in `x11` is `·: TSQ,
const-sq, sq-right-id, sq-left-id, flex | ∘: const-sq, sq-right-id, sq-left-id, left-inv` (59 of 307), and
x·(x·x) = y·(x·y) is proved in 77 of the 640 theories (emerging again, as in X5–X7 and X9). Neither screen touches it,
because it is not a disguise.

**The candidates** (the top 20 of X11's non-fragments):
- **Split:** none of the 20 is split. 11 have a finite certificate on 2–3 elements. 9 are undecided: in 8, E derived no
  bridge law from the one-operation consequences, and 1 hit the 900 s cap.
- **Identification:** hidden 0, parameter definition 0, relabel 0, rediscover 0 (no E job over x11's 640 results).
- **Disconnected (10):** `d3dd46a7`, `1f430506`, `3186abb9`, `1238c063`, `5a36795a`, `86387c77`, `5614e5df`,
  `ffe8444d`, `5aef0732`, `d2488e78`. Six of them share the bridge (x∘y)·(z·y) = y∘x and prove x∘y = y∘x; dedupe keeps
  them as six varieties. `1f430506` and `1238c063` share (x·y)·(x∘z) = z∘x and both prove (x∘(x·x))·y = y.
- **Dedupe:** 16 new varieties. Two groups of three merge inside X11 (`83b40efa`, `ca8de08f`, `6b2c7c66`; `7929039e`,
  `90b1bb7f`, `9e4c2121`), and none equals an earlier candidate. Over all runs, 278 candidates are 230 varieties.
- **N1:** 153 enter (86 identified as known, 37 fail "works", 2 without a record), 14 of them from X11. X11 takes ranks
  1 and 2 (`1f430506`, `1238c063`) and 12 and 13 (`5614e5df`, `ffe8444d`). The earlier top moves down two places. None
  of X11's candidates has been studied.
- **Funnel:** level 0 is 174,032,321 (+30.6M; 87% of the way to 200M). Distinct, from X7 on: 72.4M of 112.8M raw, X11
  alone 18.8M of 30.6M (61.6%). Level 1 is 10,614, level 7 rises from 57 to 69 (12 from X11), level 8 stays at 9.

**Stage c:** 16 theories, 11 to 96 minutes each. It settled 3 of about 28 claims, all by Vampire FMB, and proved none.
Since T4 it has settled about 10 of 151. At the end, 15 tasks wait in `work/x11/queue/stage2c` and 1,016 in pending.

**Linear sweep after the run** (`soup.linear sweep --jobs 10`): 58 open claims, none refuted.

**Reading:**
- **The skip works and costs almost nothing.** No parameter disguise reached the verifier, for 0.11% of searcher time.
  The theories that took their place are richer: 307 of 640 have a positive score (X10 70 of 578), and stage b took
  54 s per theory against 255 s.
- **The candidates left the 𝔽₄ corner:** 5 of 20 have a classical model against 15, 10 are disconnected against 4,
  and two take N1 ranks 1 and 2.
- **No control arm.** The library rebuilt after X10 already skips X10's disguises and candidates, so the skip and the
  library cannot be told apart here. The 600 s smoke run is the only contrast within one library (31 of 1,548 pushes
  were disguises under fusion4, 0 of 1,550 under fusion5).
- **All of it comes from the first 14 minutes of search** (the push gate). The 8 hours were verifier time.

## Family pressure, arm `fusion6`: an offline prototype (26 Nov 2026; no run, no verification)

The attractors come from the score, not from a collapsed population. MAP-Elites already proposes random laws: 10% of
proposals are two fresh laws, and 25% replace one law of an elite. But an attractor theory beats a newcomer in every cell
it can enter, because the cells do not record what kind of structure a theory is. `fusion6` adds diversity pressure
over families.
- **Family cells:** the structured-family label (`soup.taxonomy.family_of`: which of F1's 22 property laws the corpus
  models imply, canonical under the 8 relabellings, cached) is a sixth descriptor. Each family gets cells of its own,
  and an attractor fills only its own.
- **Rarity in the queue:** the push priority is divided by sqrt(1 + n), where n is the number of theories of the same
  family the searcher has pushed. The verifiers only reach the top of the queue, so this moves their share toward rare
  families.
- **Everything else** is `fusion5`.

**Offline comparison** (`notes/family_sim.py`, output `notes/family_sim.out`): one searcher per arm and seed (1601–1603),
400,000 proposals each, all six at once on a fork of x10's corpus, deleted afterwards. The queue is a stub that records
every push, the corpus store is detached, and there is no maintenance (no refresh, no verified scores, no gate). The
"top 500" are the pushes with the highest priority under each arm's own rule, about what a run's verifiers reach
(x10b verified 555).

| | fusion5 | fusion6 |
| --- | --- | --- |
| proposals per second (6 processes at once) | 79–80 | 80–81 |
| archive elites (families) | 294–300 (66–67) | 5,516–5,731 (363–388) |
| pushes | 1,187–1,260 | 7,847–8,600 |
| top 500: distinct families | 64–76 | 162–180 |
| top 500: effective number of families, exp(entropy) | 22–38 | 112–120 |
| top 500: largest family's share | 10–18% | 3.4–4.8% |
| top 500: families absent from F1's structured families | 32–34 | 108–127 |
| top 500: mean cheap score | 8.3–8.8 | 7.0–7.6 |
| parameter disguises skipped | 4–6 | 46–70 |

**Reading:**
- **The pressure works on what the verifiers would see.** The top 500 hold 2.5 times as many families, the largest
  family's share falls from 10–18% to under 5%, and the families F1 has not seen rise 3.5 times. The largest family is
  the same in both arms, a TSQ with constant squares, so the Steiner corner is still the strongest pull. Its share falls.
- **The price** is 15% in mean cheap score at the top, and more disguises to skip, since the search explores more.
  Whether verified scores fall too is not known.
- **"Absent from F1"** compares labels from one corpus without E confirmation against F1's labels from the union corpus
  with E. The labels can differ for that reason alone. That is why fusion5 shows 32–34 "new" families too; only the
  ratio means anything.
- **Not runnable as it is.** The archive is 19 times larger. In a run, `rescore()` scores every elite again whenever the
  corpus grows (each 20-s maintenance with new structures). 5,600 elites at about 12 ms each would take longer than the
  interval, so the searchers would stop searching. Before any run: throttle or make the rescore incremental, then do a
  live smoke run with maintenance, paired with fusion5.
- **Tests:** `tests/test_taxonomy.py::test_family_of_matches_the_label_and_caches`; 108 tests pass.
- **Throttle (`320b9b7`, written during X11, tested after it):** fusion6 rescores at most once per 600 s
  (`Searcher._maybe_rescore`); other arms rescore at once, as before. `tests/test_fusion6.py`; 110 tests pass. The live
  smoke run with maintenance, paired with fusion5, is still to do.

## A search-side skip for parameter disguises, arm `fusion5` (26 Nov 2026; code, tests, measurement, smoke runs)

X10's attractor (half of its verified theories were parameter disguises) is screened only in the verifier, after the
search has spent cells and queue slots on it. `soup.paramskip` moves the test into the search.
- **The terms:** V6 proved 1,300 parameter matches in X6–X10, with 34 distinct terms, and in all of them x and y occur
  exactly once. The skip enumerates every such *linear parameter term* up to V6's size cap: x once, y once, at least one
  of z·z, z∘z, and 2 to 4 operations. That gives 2,504 terms per direction, 5,008 in all.
- **Step 1, corpus:** on every corpus model of T, one operation equals one of these terms in the other. A numba kernel
  with early exit runs it, largest models first.
- **Step 2, confirmation:** when step 1 fires, Mace4 looks for a model of T on 2 to 4 elements where the term fails
  (2 s). A model found goes into the shared corpus and step 1 runs again, at most 3 times. T is skipped only if a term
  still matches.
  - **Correction (26 Nov, after X11):** 2 to 4 elements is the bound of the measurement on X5–X10
    (`notes/paramskip_check.py`, `max_n` 4). The searcher uses `ParamSkip`'s default, 2 to 5 elements. That default ran
    in the smoke runs and in X11, and it was stated as 2 to 4 here, in CLAUDE.md and in the searcher's docstring (the
    X11 preregistration states no bound). Mace4 tries
    the sizes in order within the same 2 s, so the larger bound finds every countermodel the smaller one finds, and
    skips no more theories than measured.
- **Arm `fusion5`:** `fusion4` plus the skip. It runs only when a theory would win an archive cell, and its result is
  cached per law set. V6's screen in the verifier is unchanged.
- **Tests:** `tests/test_paramskip.py`: the term set, the kernel on a translated XOR, a disguise skipped, and a thin
  corpus corrected by Mace4. 107 tests pass.

**Against V6, on every result of X5 to X10** (`notes/paramskip_check.py`, x10's corpus, output
`notes/paramskip_check.out`):
- **Recall:** every one of the 711 theories V6 marked from X6 to X10 is skipped. So are 237 of X5's 292 (X5 ran V5,
  without the screen; its Steiner translates).
- **Step 1 alone is not enough.** It also skipped nine of X4's candidates at funnel level 7, whose term V6's census
  refutes on 2 to 4 elements: x10's corpus lacks the models X4 found. With the confirmation none of them is skipped.
- **Skipped without a V6 mark** (X6–X10): 255 theories. For 214, V6's census agrees with the term and E did not decide
  in 30 s. For 34, E refutes the definition, so their countermodels have more than 4 elements: these are false skips,
  4 of them with a positive score. For 7 the screen did not run.
- **Candidates:** 22 of 258 would be skipped. 15 are already identified as known (X5's Steiner translates), and 7 are at
  N1 ranks 63–84, all with classical models. No theory at funnel level 7 or 8 is skipped.
- **Cost on these theories:** 72 ms per check on average; step 1 fired 1,214 times, with 1,234 Mace4 calls of 0.24 s
  each, and 44 countermodels were added.

**Paired smoke runs** (`notes/paramskip_smoke.py`, output `notes/paramskip_smoke.out`): `fusion4` and `fusion5` started
together on two copies of x10's corpus, each with a known library rebuilt after X10. Same seeds (1501+), 4 searchers and
1 verifier each, 600 s; the copies were deleted afterwards.

| | fusion4 | fusion5 |
| --- | --- | --- |
| evaluations per searcher-hour | 0.91M | 0.90M |
| cell wins / pushes | 17,635 / 3,298 | 12,238 / 3,379 |
| skipped as parameter disguises | – | 31 (Mace4: 32 calls, 28 s; 9 countermodels added) |
| pushed theories that are disguises (offline check) | 31 of 1,548 | 0 of 1,550 |
| final archive elites that are disguises | 20 of 1,058 | 0 of 1,057 |
| verified / V6 parameter definition / positive score | 48 / 0 / 5 | 50 / 0 / 8 |
| searcher PSS max | 529 MB | 499 MB |

- **With the library rebuilt after X10, the attractor is weaker at the start than in X10.** Only 2% of fusion4's pushes
  are disguises, and none of its 48 verified theories was one. X10's disguises are now seen-before keys, and its
  candidates are in the library. Ten minutes cannot show whether it grows back over hours.
- **The cost is small:** 1% fewer evaluations and 1.2% of searcher time in Mace4.
- **Not tested:** a long run, and whether `fusion5` moves the candidates off the 𝔽₄ corner. That needs a preregistered
  run.

## X10: stage c under a cap, with the search beside it (25–26 Nov 2026; preregistered; two blocks)

Preregistration: PREREGISTRATION.md, X10 (commit `a142ad2`, before the start) and four amendments, each before the
block it changed (`081c308`, `6139c25`, `c615956`, `47fa414`); deviation 12. Data directory `x10`, a fork of X9's corpus
and queue. Arm `fusion4`, verifier V7, 4 verifiers, `--max-c 2 --cap-c 2 --drain-c 3600`, recycling at 700 MB, memory
stop at 1,000 MB. The user's web stack (about 1.2 GB) ran beside both blocks.
- **x10a:** 25 Nov 13:52–14:31 UTC, 6 searchers. The memory rule stopped it after 2,313 s (deviation 12).
- **x10b:** 25 Nov 18:57 – 26 Nov 02:20 UTC, 4 searchers (third amendment), one block for the rest of the budget
  (fourth amendment). It ran to its budget: 26,499 s, with MemAvailable never below 1,745 MB. The drain cut no stage-c
  task. The VM clock matched the Mac's at the end.
- **In all:** 28,812 s of the 28,800 s (the budget is checked once per tick). The kernel log shows no OOM kill.

Commands:
- run: as in the fourth amendment;
- post-run: `work/check/x10_post.log` (fragments, statistics `notes/{runstats,diagonal,heartbeats}_x10.out`, candidates,
  profile `--jobs 4`, hidden and `--param`, relabel, rank, rediscover) and `work/check/x10_post2.log` (split per
  candidate, output `notes/split_x10_candidates.out`; `notes/disconnected.py x10 x9`; `soup.dedupe --jobs 6`;
  `soup.novelty`; `soup.taxonomy build --confirm` and `report`; `soup.funnel`; `soup.linear sweep --jobs 10`);
- predictions: `notes/x10_predictions.py` (output `notes/x10_predictions.out`);
- table: `notes/x10_table.py` (output `notes/x10_table.out`).

| | x10a (6 searchers, 0.64 h) | x10b (4 searchers, 7.36 h) | copied, not reached |
| --- | --- | --- | --- |
| theories found and verified in the block | 23 | 555 | 154 |
| through stage c | 0 | 13 of them, and 2 copied tasks | 0 |
| positive score | 6 | 64 | 11 |
| screened: parameter definition / split | 16 / 0 | 278 / 1 | 0 / 0 |
| stage a / b / c, hours | 0.02 / 0.33 / 0 | 0.65 / 13.85 / 11.09 | from X9 |
| mean stage b per theory | 172 s | 258 s | from X9 |
| claims / proved | 14 / 9 | 376 / 110 | 313 / 11 |
| refuted: finite model (a, c) / FMB / linear / E saturation | 2 / 0 / 1 / 2 | 31 / 18 / 57 / 39 | 57 / 16 / 11 / 0 |
| unknown / open | 0 / 0 | 97 / 24 | 218 / 0 |
| cheap evaluations | 1,684,503 | 26,644,482 | – |
| structures added to the corpus | 38 | 477 | – |

A result counts under the block that wrote it last. The 156 copied stage-c tasks came with their stage-b results,
which ran in x8, x8b or x9: 2 went through stage c in x10b (counted in the x10b column), 154 were not reached.

**Predictions** (descriptive; on both blocks):
- **U1 fails.** The cap held: at no tick were more than 2 verifiers in stage c. But x10a did not reach its budget: its
  memory rule fired (deviation 12). x10b ran to its budget.
- **U2 fails.** 15 theories went through stage c, but only 2 of them were copied tasks, against ≥ 12. The other 13
  were X10's own: the stage-c lane is ordered by priority, and the new tasks outranked the copied ones (priorities
  12.8–25.0). The lane grew from 156 to 207 tasks. The 15 took 22 to 72 minutes each, mean 51.2, under load.
- **U3 fails.** Stage c ran on about 27 claims and settled none, against ≥ 5%. It proved none, within "at most one".
  Since T4 it has now settled 7 of about 123 claims.
- **U4 holds.** X10 made 28,328,985 cheap evaluations, against ≥ 22M: level 0 is now 143,462,300. x10b's 4 searchers made
  0.90M evaluations per searcher-hour, x10a's 6 made 0.44M (smoke run: 0.60M). Fewer searchers beside the user's
  stack ran faster each; the amendment expected 15–19M in all.
- **U5 holds.** 578 new theories got through stages a and b, against ≥ 400: 34.1 per verifier-hour outside stage c in
  x10b. Half of them were cheap (below).

**A new attractor: parameter disguises.** 294 of X10's 578 theories (50.9%) were screened as parameter definitions
(V6's screen, `soup.hidden --param`): X9 had 25 of 1,320 (1.9%), X8 + x8b 20 of 444 (4.5%; R3). All 294 match the same
term, x∘y = x·((z·z)·(y·(z∘z))): ∘ is · twisted by two constant squares. Most also make · a Steiner-type quasigroup:
x·(x·y) = y in 135, x·y = y·x in 118. This is X5's attractor (∘ a translate of a Steiner loop) in a new form.
- **The screen works:** every one scores 0, and none is a candidate.
- **The cost in verifier time is small:** 2,342 s in all, about 8 s each, against 100,301 s for X10's other theories.
  The cost is in queue slots and in where the searchers spend their evaluations.
- **The share fell during the run:** 65 of the first 99 results (in file time), 32 of the last 81. x10a, the first
  39 minutes, had 16 of 23. So the searchers did not drift into it: they started there.
- **Cause not established.** Between X8 and X10 the searchers changed in their corpus (X9 added 9,118 structures),
  their known library (X9's candidates and 62,038 seen-before keys) and the column cache (outputs byte-identical,
  `74a07ff`). A replay of X8's elites on X9's corpus would separate the first two. A search-side skip for this family,
  like IGNORE for argument-ignoring laws, is a candidate for the next run; nothing was changed.

**Families (F1, `soup.taxonomy build --confirm`, 247 new E checks; 96.7% of corpus-implied properties confirmed):**
- **Shares in `x10`** (734 results, the 154 copied ones included): no synergy 48.8%, disguise 40.2%, structured 11.0%
  (81 theories). X9 had 61.4% structured, X8 + x8b 43.2%.
- **New families:** 3, with one theory each: `·: comm, flex | ∘: left-inv, flex`, `·: comm, idem, flex | ∘: const-sq,
  sq-right-id, sq-left-id, left-inv` and `·: const-sq, sq-left-id | ∘: const-sq, sq-right-id, sq-left-id, flex`.
  154 structured families in all, Chao1 index 175 (descriptive).
- **Emerging:** `·: TSQ, flex | ∘: comm, flex` (27 of X10's 81 structured) and `·: comm, flex | ∘: comm, flex` (13),
  both first seen in X6. A TSQ is the Steiner shape again.

**The candidates** (the top 20 of X10's non-fragments):
- **Split:** none of 20 (finite certificates on 2–4 elements).
- **Identification:** hidden 0, parameter definition 0, relabel 0, rediscover 0 (no E job over X10's 734 results).
- **Classical models:** 15 of 20 have a non-degenerate model among the base probes. The example listed is affine over
  𝔽₄ in 14 (`F4[1,1,1]|F4[1,1,3]`) and over ℤ/6 in one. X5's 20 all had affine 𝔽₄ models.
- **Disconnected:** 4 of 20 (X9 14, X8 9): `23a4d276`, `ec36621c`, `18acb214`, `5013265c`.
- **Dedupe:** 14 new varieties; three groups inside X10 merge (4, 3 and 2 candidates). None equals an earlier
  candidate. Over all runs, 258 candidates are 214 varieties.
- **N1:** 139 enter (82 identified as known, 35 fail "works", 2 without a record). The top 9 are unchanged. X10's best
  are `ec36621c` at rank 10 (x·((y∘z)∘z) = x, (x∘y)·z = (y·z)∘x), `18acb214` at 11 (x·x = x, x·(y∘y) = x,
  (x∘y)·y = y∘(x∘y)) and `5013265c` at 19.
- **Funnel:** level 1 is 9,974; level 7 rises from 54 to 57; level 8 stays at 9.

**Linear sweep after the run** (`soup.linear sweep --jobs 10`, q ≤ 64, affine ≤ 16): 342 open claims in `x10`, none
refuted, in 23 minutes. As after X9, the wider range adds nothing to V7's stage-b screen.

**Reading:**
- **The cap and the drain work.** Two stage-c tasks at a time held for 7.4 hours beside 4 searchers and the user's
  stack, and the drain cut nothing at the stop.
- **Stage c is still the weak stage.** In 14.4 worker-hours it settled no claim, and a priority-ordered lane does not
  drain a backlog while the search feeds it. Stage c's yield since T4 is now about 6% (7 of about 123 claims).
- **The search went back to the Steiner corner.** Half its verified theories were parameter disguises, and 15 of its 20
  candidates have 𝔽₄ models. X10 raised level 0 by a quarter and added 3 small families.
## The stage-c drain, for runs in blocks (25 Nov 2026; code change, tests and a check run, no scaled run)

The user asked to run X10 in blocks of a few hours, not in one 8-hour block, so the Mac only has to stay awake for one
block at a time. A run continued in the same data directory keeps its corpus, queue and results (x8b did this), but a
stop cuts the stage-c tasks then running, and they start over in the next block (40-80 minutes each under load).
- **Code:** `--drain-c S` on the supervisor: in the last S seconds of the budget no verifier starts a stage-c task
  (`verifier.pick_lanes`; each verifier gets `--c-until`), and works on stages a and b instead. The journal's end entry
  now counts the stage-c tasks the stop cut. Verifiers put their own claimed task back on SIGTERM, so the supervisor
  counts them before it signals.
- **Tests:** `tests/test_stage_c_cap.py::test_drain_window_offers_no_stage_c`; 103 tests pass.
- **Check run** (300 s on a copy of the X10 fork with `--drain-c 200`, deleted afterwards; `notes/x10drain_check.out`,
  from `notes/capsmoke.py`): the drain began at 101 s with 2 stage-c tasks running, no stage-c task started after it,
  and the end entry reads "stage-c tasks cut by the stop and put back: 2". No stage-c task finished inside the window,
  so the refusal itself is covered by the test only.

## Why the searchers slowed down, and a column cache (25 Nov 2026; profiling, no run)

X10's smoke run made 0.28M evaluations per searcher-hour on X9's corpus, against about 0.72M in X8 + x8b.
- **Method** (`notes/profile_searcher.py`): one fusion4 searcher, seed 1401, 40,000 proposals on X9's corpus; the last
  3,000, with a full archive, are replayed on X8's corpus (7,708 structures) and on X9's (16,826), the same known
  library in both. Outputs: `notes/profile_searcher_{x8,x9}.out`, and `_cache.out` after the change.
- **Cause:** reading one law's column of the packed corpus matrix (`core._bits_have`) took 70% of the surrogate's time on
  X9's corpus and 61% on X8's. Rows are 8.9 KB apart, so each read touches one cache line per structure, and an
  evaluation reads about 20 columns. Most of them repeat: T's laws in `stats`, `implied` and `offdiag_gain`, an elite's
  laws in its mutations, the diagonal laws. The cost grows with the corpus: 2.97 ms per evaluation on X8's corpus,
  6.08 ms on X9's.
- **Fix:** `Corpus.has(t)` caches each column, packed, least recently used out first (8,192 laws, about 17 MB on X9's
  corpus). It is extended by the new rows when the corpus grows, so it stays exact. `Corpus.sat` uses it.
- **Result:** 1.21 ms per evaluation on X8's corpus (2.5 times faster), 1.89 ms on X9's (3.2 times). On the 3,000
  replayed proposals the outputs are byte-identical before and after, on both corpora (scores, cells, gains, skips).
  `tests/test_corpus_cache.py` checks exactness through appends and evictions; 102 tests pass.
- **Under load:** the first smoke run's 12.8 ms per evaluation had 10 processes sharing memory bandwidth, against
  6.1 ms alone. A second smoke run with X10's command (900 s, 6 searchers and 4 verifiers on a fresh copy of the fork;
  `notes/smoke_rate.py`, output `notes/x10smoke_cache.out`) made 0.60M evaluations per searcher-hour, against 0.28M
  before the cache: 2.1 times, against 3.2 times alone. X10's U4 is restated from it (PREREGISTRATION, X10 amendment).

## The stage-c cap and the drain rule (25 Nov 2026; code change, tests and a smoke run, no scaled run)

X9 showed two gaps (deviation 11): `max_c` was a floor, not a cap, so six stage-c tasks ran at once and tripped the
memory rule. And no verifier went idle while stage-c work was queued, so a run that drained its queue never started a
searcher.
- **The fix:** `--cap-c N` (supervisor, passed to every verifier; default 0, the old behaviour). Over all verifiers,
  at most N stage-c tasks are claimed at once. `FileQueue.claim(..., caps=...)` counts and claims under an O_EXCL lock
  file, so concurrent verifiers cannot overshoot. A verifier the cap turns away, with nothing pending, goes idle. The
  rebalancer's existing rule then makes it a searcher. With the cap, the verifier floor is also the stage-c tasks
  running plus one, so new pending theories do not wait behind stage c. No queue-length rule was needed beyond the
  existing one: the gap was that verifiers never went idle.
- **A second fix found on the way:** the rebalancer took "idle" from heartbeat files. Worker names restart at v0 each
  run, so a verifier still loading its corpus could be judged by an earlier run's heartbeat. Heartbeats now count only
  if written after the process started.
- **Tests** (`tests/test_stage_c_cap.py`, 101 tests pass in all):
  - the cap turns a fourth verifier away;
  - a stale lock is removed after 60 s;
  - 8 processes claiming at once win exactly 3 of 12 tasks (also run 5 times on the `/data` mount);
  - X9's end state, simulated: without the cap all 7 verifiers stay on stage c and no searcher starts. With cap 3 the
    rebalancer moves 3 verifiers to search and keeps 4.
- **Smoke run** (`work/capsmoke`, deleted afterwards; `notes/capsmoke.py`, output `notes/capsmoke.out`): six of X9's
  stage-c tasks, 5 verifiers, no searcher, `--cap-c 2`, 367 s.
  - Stage c held at 2 at every tick. After 30 s, the rebalancer moved one idle verifier to search.
  - That searcher pushed 539 pending theories in 5 minutes and made 199,726 cheap evaluations. This kept the other
    two verifiers busy, so the rebalancer moved no more, as its rule says.
  - 41 theories were verified, with no tracebacks, no lock file left behind and a peak PSS of 1.9 GB.
- **Not tested:** a long run. The 156 stage-c tasks waiting in `work/x9/queue/stage2c` are the next run, to be
  preregistered with `--cap-c`.

## X9: verifier V7 drains X8's queue (24–25 Nov 2026; preregistered; stopped by its memory rule after 2 hours)

Preregistration: PREREGISTRATION.md, X9 (commit `924bb28`, 22:27:52 UTC, before the start), and deviation 11.
Data directory `x9`, a fork of X8's corpus and queue. Arm `fusion4`, verifier V7, 7 verifiers and no searcher at the
start, recycling at 700 MB, memory stop at 1,000 MB.
- **Run:** 22:28:27–00:29:58 UTC, 7,291 s of the 28,800 s budget. The VM clock matched the Mac's at the end.
- **Why it stopped:** the copied pending lane was empty at 00:28:24 UTC. The verifiers then all turned to stage c, and
  six stage-c tasks at once brought available memory down to 362 MB (deviation 11). The kernel log shows no OOM kill
  during the run.
- **No searcher ever started.** The design expected the rebalancer to start searchers once the queue ran low. It
  starts one only in place of an idle verifier, and a verifier with nothing pending takes stage-c work instead of going
  idle. So X9 made no cheap evaluations, and level 0 is unchanged.

Commands:
- run: as in the preregistration;
- post-run: `work/check/x9_post.log` (fragments, statistics `notes/{runstats,diagonal,heartbeats}_x9.out`, candidates,
  profile, hidden and `--param`, relabel, rank, rediscover), split per candidate (`notes/split_new.py`, output
  `notes/split_x9_candidates.out`), `notes/disconnected.py x9 x8`, `soup.dedupe --jobs 6`, `soup.novelty`,
  `soup.funnel`, `soup.taxonomy build --confirm` and `report`;
- predictions: `notes/x9_predictions.py` (output `notes/x9_predictions.out`);
- linear sweep of the claims left open: `soup.linear sweep --jobs 10` (below).

| | X9 (V7, 7 verifiers, 2.02 h) | x8b (V6, 3 verifiers, 7.85 h) |
| --- | --- | --- |
| verifier-hours (time integral of live verifiers) | 14.1 | 23.6 |
| theories through stages a and b | 1,255 | 397 |
| per verifier-hour | **88.8** | 16.9 |
| stage a / stage b, hours | 3.51 / 5.53 | 3.9 / 11.3 (X8 + x8b) |
| mean stage b per theory | 16 s | 92 s (X8 + x8b) |
| theories through stage c | 7 (all copied from x8b) | 7 |
| positive score | 808 (64%) | 159 (40%) |
| screened: parameter definition / split | 25 / 2 | 16 / 0 |
| claims / proved | 2,171 / 1,193 | 682 / 214 |
| proved by E with no z3 run (V7) | 1,192 | – |
| refuted by finite models (stage a, FMB) | 554 / 154 | 317 in all |
| refuted by a linear model in stage b (V7) | 60 | – |
| refuted by E saturation | 57 | 37 |
| unknown / open | 142 / 7 | 89 / 13 |
| structures added to the corpus | 9,118 | 2,892 |

Counts are over X9's own results (1,262). The 65 results copied from x8b, whose stages a and b ran there under V6,
are counted apart: 58 are unchanged, 7 went through stage c in X9. Four claims refuted by X8's post-run linear sweep
came with the copied results and are not counted as X9's.

**Predictions** (descriptive; on the 2 hours that ran, deviation 11):
- **S1 holds.** 88.8 theories through stages a and b per verifier-hour, against ≥ 25 and x8b's 16.9. Not a randomized
  comparison: the copied queue is what X8's verifiers had not reached, the lower end by priority, and these may be easier
  theories. The paired benchmark before the run (24 theories, same inputs) gave 58% less stage-b time; here the mean
  stage b fell by 83%.
- **S2 holds as written, but not in substance.** Seven theories went through stage c, at 0, 0, 22.9, 36.6, 50.9, 53.1
  and 56.8 minutes: mean 31.5, against ≤ 35. The two zeros had no claim left open: X8's post-run linear sweep had already
  refuted their open claims in the copied results. The other five took 44.0 minutes on average. Two or three stage-c
  tasks ran at a time beside stage b, so the times are wall times under load. The stage-c linear screen (rings up to 64)
  refuted none of its 10 claims, and 7 claims are still open.
- **S3 holds.** The linear screen ran on 354 stage-b claims (those E neither proved nor saturated) and refuted 60
  (16.9%), against ≥ 5%. All are linear (no affine one), on 7, 8, 9, 11, 13 and 17 elements. It took 0.10 hours in
  all, about 1 second per claim. Each model passed `check_finite` and went into the corpus.
- **S4 holds.** 1,255 of the 1,256 copied pending theories have a result; the last one is still queued.

**Families (F1, `soup.taxonomy build --confirm`, 2,936 new E checks; 96.9% of corpus-implied properties confirmed):**
- **What F1 counts:** the 1,320 results in X9's directory. The theories were found by X8's searchers and verified in
  X9, so F1 counts them under X9, as the preregistration said. The count includes the 65 copied from x8b.
- **Shares:** structured 810 (61.4%), no synergy 483 (36.6%), disguise 27 (2.0%). None is known, diagonal or
  argument-ignoring. In X8 + x8b, structured theories were 43.2%.
- **New families:** 18 new structured families with 48 theories. The largest, `·: const-sq, sq-left-id | ∘: const-sq,
  sq-left-id`, holds 9 (0.7%).
- **The larger corpus relabels earlier theories.** The union corpus is now 52,421 structures, up from 44,042. That
  relabels 113 of the 7,920 earlier theories: X9's models refute some properties that the corpus had implied. The
  count through X8 is therefore 133, against 135 reported. There are 151 structured families in all, with a
  descriptive Chao1 index of 167.
- **Emerging flags:** many families are flagged as emerging in X9. Its 1,320 theories are X8's leftovers, so the flags
  describe X8's search more than X9.
- **Double counting:** level 1 and F1 count verifications per run directory, so the 65 copied results appear under
  both x8 and x9. Theories found again in later runs were already counted that way: the 9,240 verifications cover
  8,576 distinct theories.

**The candidates** (the top 20 of X9's non-fragments):
- **Split:** 18 of 20 not split (finite certificate on 2–4 elements). 2 undecided, `65117a47` and `25e459ad`: E derived
  no bridge law within its cap.
- **Identification:** hidden 0, parameter definition 0, relabel 0, rediscover 0. The model filter left no E job over
  X9's 1,320 results, so no X9 theory is a fragment, subvariety or equivalent of a catalogue entry.
- **Profile:** none has a convergent presentation (T5a's one calibrated feature). Five have a Mal'cev term; all five are
  quasigroup-like (x·(x·y) = y or a variant) and fail "works".
- **One pattern dominates:** 12 of 20 have a square as a one-sided identity, x·(y·y) = x or a variant, as an axiom or a
  proved law. That is the square-ignoring shape of the IGNORE2 filter, which arm `fusion4` does not apply. The top
  score, `cbc2f02d` (3.33), is one of them: x·x = x∘x, x·(y∘(z∘y)) = z∘x and x·((x·(y∘x))∘y) = x prove x·(y·y) = x.
- **Dedupe:** 20 distinct varieties, none equal to an earlier candidate. Over all runs, 238 candidates are 200 varieties.
- **Disconnected:** 14 of 20 (X8 9, X7 12).
- **N1:** 127 enter (76 identified as known, 33 fail "works", 2 without a record). The top 11 are unchanged. X9's best
  is `3b20fedd` at rank 12 (x·(x∘x) = x, x·x = y∘(x∘y), x·(((y·x)∘z)·y) = x), then `cbc2f02d` at 14, `8854c705` at 15
  and `2376df7b` at 17.
- **Funnel:** level 1 is 9,240 verified; level 7 rises from 43 to 54; level 8 stays at 9. Level 0 is unchanged at
  115,133,315.

**Linear sweep after the run** (`soup.linear sweep --jobs 10`, q ≤ 64, affine ≤ 16): 228 open claims, 149 of X9's and
79 from the copied x8b results, and **none refuted**. 15 minutes on 10 cores; the slowest claim took 69 s. The wider
range found nothing beyond V7's stage-b screen (q ≤ 32, affine ≤ 9), and the copied claims had already been swept after
X8. For a V7 run the sweep added nothing here.

**Reading:**
- **V7 does what the benchmark said, and more.** Verification ran at 5 times x8b's rate per verifier-hour. Dropping z3
  after an E proof saved 1,192 z3 runs, and the linear screen settled 60 claims in 6 minutes in all, claims that would
  otherwise have gone to FMB.
- **Stage c is still slow,** and its lane grows: 62 tasks at the start, 156 at the end. Two or three stage-c tasks at a
  time held for two hours with 7 verifiers; six at once did not. A stage-c lane needs its own run, or a cap on
  concurrent stage-c tasks that also holds when nothing is pending.
- **The rebalancer's rule has a gap:** with a stage-c backlog no verifier ever goes idle, so a drain run never turns
  back into a search. A drain-then-search run needs searchers started by queue length, not by idle verifiers.

## X8 + x8b: search-heavy, past 100M (24 Nov 2026; preregistered; x8b ran to its budget)

Preregistration: PREREGISTRATION.md, X8 (commit `041912c`, before the start), and deviation 10 for the continuation.
Arm `fusion4`, verifier V6, 8 searchers kept alive (`--min-searchers 8`), 3 verifiers, recycling at 700 MB, memory stop
at 1,000 MB.
- **X8:** 09:09:52–10:19:37 UTC, 4,183 s, stopped by its memory rule (deviation 10).
- **x8b:** started 10:31:53 UTC, ran its whole remaining budget of 28,217 s and ended normally (exit 0, no OOM
  kill). Same data directory and settings; seeds 1209–1216.
  - **The VM froze for about 2 hours**, probably while the Mac slept. Budget and journal run on the VM's clock, so x8b
    ended at 18:22:48 UTC VM time, which was 20:22 UTC real time. chrony stepped the VM clock forward by 7,137 s at
    20:30 UTC. Counts are unaffected; journal times after the freeze are about 2 hours behind real time.
  - One verifier died at x8b's start with a z3 `out_of_memory_error` and was replaced; 12 verifier processes ran in all
    (`work/x8/logs/x8b/v*.log`).

Commands:
- run: as in the preregistration and deviation 10;
- post-run: `work/check/x8_post.log` (fragments, statistics `notes/{runstats,diagonal,heartbeats}_x8.out`, candidates,
  profile, hidden and `--param`, relabel, rank, rediscover), split per candidate (`notes/split_new.py`, output
  `notes/split_x8_candidates.out`, merged into `check/split_candidates.json`), `notes/disconnected.py x8 x7`,
  `soup.dedupe --jobs 6`, `soup.novelty`, `soup.funnel`, `soup.taxonomy build --confirm` and `report`;
- predictions: `notes/x8_predictions.py` (output `notes/x8_predictions.out`);
- linear sweep: `soup.linear sweep --jobs 10`, then `--write` (below).

| | X8 (1.16 h) | x8b (7.85 h) | together | X7 (fusion4, V6; 2.65 h) |
| --- | --- | --- | --- | --- |
| cheap evaluations (searchers' final counts) | 8,453,911 | 43,016,485 | **51,470,396** | 2,403,574 |
| distinct (union of the bitmaps) | 6,147,974 (72.7%) | 28,228,101 (65.6%) | 34,072,603 (66.2%) | 1,772,881 (73.8%) |
| verified theories | 47 (+2 finished in x8b) | 397 | 444 | 737 |
| positive score | 33 | 159 | 192 (43%) | 511 (69%) |
| screened: parameter definition / split | 4 / 2 | 16 / 0 | 20 / 2 (4.5%) | 16 / 60 |
| claims / proved | 89 / 55 | 682 / 214 | 771 / 269 | 1,369 / 877 |
| refuted by finite models (stages a and c, FMB) | 32 | 317 | 349 | 370 |
| refuted by a linear model (post-run sweep) | 2 | 12 | 14 | – |
| refuted by E saturation | 0 | 37 | 37 | 47 |
| unknown / open | 0 / 0 | 89 / 13 | 89 / 13 | 68 / 7 |
| structures added to the corpus | 564 | 2,892 | 3,456 | 6,703 |

Searcher skips over both parts (heartbeats of all 16 searchers): known 5,228,449, earlier candidate 111,458, seen
before 77,760, lattice-valid 2,036,065, argument-ignoring 2,156,365. The queue still holds 1,256 theories and 65 stage-c
tasks.

**Predictions** (over X8 and x8b together, deviation 10):
- **R1 holds.** Level 0 is 115,133,315 (`soup.funnel`); X8 and x8b added 51.5M, against the 36.4M needed.
- **R2 fails.** 66.2% of the evaluations are distinct, against ≥ 70%. X8's first 70 minutes reached 72.7%; the share fell
  as the run went on, since 8 searchers in one region keep meeting the same law sets.
- **R3 holds, narrowly.** The parameter screen fired on 20 of 444 verified theories (4.5%, limit 5%): X8 4 of 47
  (8.5%), x8b 16 of 397 (4.0%). One more disguise of this kind got through: `7e9c798d`, third by score, has
  x∘y = (x·y)·((z·z)·(z∘z)) by `soup.hidden --param` (E), which V6's 10-second screen missed.
- **R4 fails.** F1, recomputed (`soup.taxonomy build --confirm`, 723 new E checks; 96.5% of corpus-implied properties
  confirmed), gives X8 + x8b 11 new structured families with 16 theories in all. The largest holds 4 of the 444 verified
  theories (0.9%), against the predicted ≥ 2%. All 11 come from x8b. Structured theories are 43.2% of the run (X7 69%
  of scored); the structured families now number 135, against 124 before, with the descriptive Chao1 index at 152.
  Six families first seen in X4–X6 are flagged as emerging in X8, the largest being `·: - | ∘: comm, flex` (38 of
  X8's theories). Accumulation: X7 added 26 families with 737 verified theories, X8 + x8b 11 with 444
  (`docs/families.md`).

**The candidates:**
- **Split:** 17 of 20 not split (finite certificate, 2–4 elements); 3 undecided (E derived no bridge law within its cap).
- **Identification:** hidden 0, relabel 0, rediscover 0. No X8 theory is a fragment, subvariety or equivalent of a
  catalogue entry, and the model filter left no E job.
- **Dedupe:** the two top scores, `ce221fcd` (2.38) and `7b194f15` (2.07), are one variety. Over all runs, 218
  candidates are 180 varieties.
- **Disconnected:** 9 of 20 (X7 12, X6 7). The top two are not, because all their census models have 4 elements and
  the mark asks for two sizes.
- **N1:** 116 enter (76 identified as known, 24 fail "works", 2 without a record). X8's best is `3eecc7a6` at rank 10,
  with x·(x∘x) = x, x·x = y∘(y∘x) and x·((x∘y)∘z) = x, models on 3, 4 and 5 elements. `1b421500` and `b651ba2f` enter
  at ranks 11 and 13. The top 9 are unchanged.
- **Funnel:** level 7 rises from 36 to 43; level 8 stays at 9.

**Where the verifier time went** (444 theories, 23.4 verifier-hours):
- stage a 3.9 h, stage b 11.3 h, stage c 8.2 h. Stage c covered 7 theories.
- In stage b, z3 runs after E has already proved a claim, only to keep the z3 difficulty measure comparable with old
  runs; the score has used E's proof length since V2. z3 hit its cap on 113 of the 269 E-proved claims. The 86 theories
  with such a claim took 4.2 h of stage b (median 106 s, against 0.1 s for the rest), one of them 75 minutes. That is an
  upper bound, since their stage b also holds E and FMB runs on other claims.
- The cheap search ran at 700–2,400 evaluations per second on 8 searchers (`logs/stats.jsonl`, 17-minute windows). In
  x8b the rate was about 2,100 for the first 3 hours, about 1,500 until 4.6 hours, about 800 until 6.3 hours, then about
  1,250 to the end. The corpus grew steadily throughout (4,816 to 7,708 models), so the dip does not follow corpus size;
  verifier load is the likely cause, not established.

**Linear and affine models (post-run sweep, new step; `soup/linear.py`).** x·y = ax + by + c and x∘y = dx + ey + f over
ℤ/n and GF(q), q ≤ 64 (affine part up to 16); a law's truth is decided exactly from the coefficients.
- X8 + x8b: 116 open claims, **14 refuted** in 8 theories, all linear, on rings of 8, 9, 11 and 17 elements, each one
  re-checked on all assignments of its tables and again by `soup.check_offline.check_finite` (14 of 14 pass;
  `notes/linear_x8_check.py`, output `notes/linear_x8_check.out`). One of the 14 models is degenerate, which does not
  matter for a refutation. Written to the result files with `--write`, as `false (size q, linear model over R)`.
- The 17 open claims of the first session (`work/results`), S12's x·x = x∘x among them: no linear or affine model up to
  64 elements.
- 9 minutes on 10 cores for the 116; the slowest claim took 7 s. As a stage-c screen it would have settled 12% of the
  claims left open after stage b.

**Reading:**
- **The search part worked as planned:** 8 searchers stayed alive for 9 hours and level 0 passed 100M.
- **With 3 verifiers, verification was the bottleneck:** 49 per hour, against 278 in X7, and 1,256 pushed theories are
  still waiting. The waiting theories are below the trimmed queue's top, so the verified ones are the searchers' best.
- **The new ground is thin:** 43% positive scores (X7 69%), no new theory at N1's top 9, and the run's best two scores are
  one variety. The attractor x·(x·x) = y·(x·y) and its variants still top the proved laws (`notes/diagonal_x8.out`).
- **A V7 verifier is suggested by the numbers, not yet preregistered:** skip z3 after an E proof (about 4 h of 23 here),
  and run the linear screen before stage c (12% of the claims left open, in seconds).

## Literature: is this a new (meta)field? (24 Nov 2026)

Memo [`notes/metafield.md`](notes/metafield.md); the source tables are in `notes/metafield_sources/`.

- **Method:**
  - Three web-research agents, one per strand: automated theory formation, catalogues and equational varieties, and
    open-ended search and estimators. About 105 rows in all, each marked opened or snippet.
  - Six primary pages were checked first-hand, and two more were checked for existence only. All are listed in the memo.
  - Weak evidence in the usual sense: three web searches, partly from snippets.
- **Verdict: not a new field.** The ground is held by four traditions:
  - automated theory formation (AM 1976; HR 1999–2014, with our prover plus model-finder loop on finite algebras;
    theory exploration since 2000);
  - Wolfram's ruliology, which he calls a new science that starts like natural history (NKS 2002, ch. 12;
    Metamathematics 2022, section 17; essay of Jan 2026);
  - computational universal algebra and exhaustive catalogues of varieties, very active right now:
    - Le Floch, 456 semigroup varieties (arXiv:2609.39872, Sep 2026);
    - SemiBase, 505 semigroup varieties (arXiv:2610.02500, Oct 2026);
    - the ETP's order-≤3 conjunction lattice, reported as nearly done;
  - the catalogue → pattern → conjecture → theorem arc: BSD, Graffiti, murmurations and Zubrilina's proof, and Lenia's
    natural history of search-found "species".
- **Not found:**
  - an open-ended quality-diversity search over sets of laws in two operations, with synergy as the objective (nearest:
    Charnley and Colton 2008, who ranked 100 specialisations of one algebra by proof length);
  - a taxonomy of theories counted with richness estimators;
  - conjectures across families of varieties;
  - any exhaustive two-operation catalogue.

  This combination is the defensible claim.
- **Consequence for F1:** Chao1 assumes unbiased sampling, and the fusion arms skip what they have seen. The 138 is
  therefore a descriptive index, not an estimate of the total. STADS (Böhme 2018) raises the same problem for fuzzers.
  The wording is fixed in `soup.taxonomy`, the README, `docs/families.md`, this report and the paper. The numbers are
  unchanged.

## X8: stopped by its memory rule after 70 minutes (24 Nov 2026, 10:19 UTC; deviation 10)

- **When and why:**
  - X8 started at 09:09:52 UTC with a 9-hour budget, and ended at 10:19:37 UTC after 4,183 s.
  - The cause was a `podman build` started beside it at 10:13 UTC. An earlier cleanup had removed the build cache with
    the old images, so the build compiled the provers from source, and the VM's free memory fell to 754 MB.
- **What it did:**
  - 8,453,911 cheap evaluations, about 7.3M per hour on 8 searchers; recent runs made about 0.8M per hour on 1.
  - 49 verified, 33 with a positive score. The queue is kept (1,500 pending).
- **Source:** `work/x8/journal/journal.md`, last record of `work/x8/logs/stats.jsonl`.
- **Status:** continued as x8b (user's decision, deviation 10). R1–R4 are judged over both parts in the section
  "X8 + x8b" above.

## F1: families of verified theories, and emerging patterns (24 Nov 2026, 07:51 UTC; preregistered, post hoc)

Command:
- `soup.taxonomy build --confirm --jobs 8` (341 s), then `soup.taxonomy report --readme … --docs docs/families.md`.
- Output: `work/check/families.json`, the E cache `families_e.json`, and the full tables in `docs/families.md`.
- Coverage: 7,476 verified theories over 10 run directories, against a union corpus of 41,115 found structures.

**Primary families, share of each run's verified theories:**

| | root | t4-prior | t4-noprior | x1 | x2 | x3 | x4 | x5 | x6 | x7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| known | 79.7% | 48.0% | 21.8% | 43.4% | 47.3% | 42.8% | 0.8% | 3.1% | 0.2% | 0.0% |
| diagonal | 16.9% | 45.5% | 65.5% | 46.1% | 43.2% | 41.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| argument-ignoring | 0.0% | 1.7% | 1.4% | 1.5% | 2.8% | 1.9% | 81.0% | 0.0% | 0.0% | 0.0% |
| structured | 0.0% | 0.0% | 0.5% | 0.4% | 0.4% | 0.2% | 7.2% | 54.1% | 44.2% | 69.3% |

Disguise and no synergy make up the rest, as in `docs/families.md`.

- **Predictions:**
  - **F1a holds:** structured is X7's largest family (69.3%), and in T4 it is under 10% (0.0% and 0.5%).
  - **F1b holds:** X7 has 26 of the 124 structured families seen up to X7 (21%) for the first time.
- **The accumulation curve:**
  - families after each run: 0, 0, 1, 3, 5, 6 (after X3), 18, 41, 98, 124;
  - Chao1 at the end: 138. This is a descriptive index only: the sampling is adaptive and skips what it has seen, so
    it is not an estimate of the total (literature check above).
  - Level 0 at the same points: 51.0M after X3, 63.5M after X7.
  - So the prior-arm runs made most of the volume and found 6 families; the fusion arms made 12.5M and found 118.
    Direction mattered more than volume. This is descriptive: the arms differ in their filters too.
- **Emerging laws**, taken up to relabelling:
  - x·(y·x) = y, a semisymmetric-type law: 15, 50 and 68 theories in X5, X6 and X7, flagged "emerging" in each;
  - x·(x·x) = y·(x·y), the Steiner signature: emerging in X5–X7;
  - commutativity: emerging in X5 and X7.
  - The early runs' laws (x·x = x∘x, x·x = x and so on) vanish from X4 on, which is the diagonal attractor screened
    out.
- **The largest structured families:**
  - `·: - | ∘: comm, flex`: 138 theories, new in X6, emerging in X7;
  - two commutative families with constant squares that are identities: 86 and 73 theories;
  - the Steiner-loop pair (TSQ with an identity square on both sides): 69 theories, mostly X5.
- **Evidence:**
  - structured theories carry 8,053 corpus-implied properties, of which 1,631 are axioms;
  - E proves 6,163 more, finds 93 false and leaves 166 unknown within 10 s;
  - so 96.8% are confirmed.
- **Change before the entry was written** (disclosed in it): a planned "square-ignoring" rule was dropped. Every
  totally symmetric quasigroup satisfies x·(x·x) = y·(x·y), so the rule would have filed classical structure as an
  attractor.
- **Caveats:**
  - eleven properties name only what they list;
  - "known" is our catalogue and ledger;
  - shares across runs compare strategies as much as regions.

## Level 0 corrected (24 Nov 2026)

`soup.funnel` took the largest `evals_total` per run from `logs/stats.jsonl`. That total sums only the searchers the
supervisor still holds, so searchers the rebalancer had retired dropped out. Since X5 the rebalancer has cut 4
searchers to 1 within 30 minutes.
- Level 0 now sums every searcher's final count from `runs/<run>/archive_s*.json`, falling back to `stats.jsonl`.
- It also counts x4a, the aborted run (deviation 6), for its evaluations only.
- **Result: 59,496,998 → 63,662,919.** The largest change is t4-noprior: +2.67M, from a restarted searcher.
- Distinct evaluations, from the union of X7's bitmaps: 1,772,881 of 2,403,574 (73.8%).
- The README funnel shows the milestones 50M (passed), 100M (64% of the way) and 200M (32%).

## `de0c0cf3` (X7, N1 rank 2): a close look (24 Nov 2026)

`notes/de0c0cf3_checks.py` (E, 30–60 s per goal), output `notes/de0c0cf3_checks.out`; memo `notes/de0c0cf3.md`.
- **Plain reading** (E both ways): T ⟺ {x·y = y·x, x·(x·y) = y, x∘x = x, (x·y)∘y = x∘y}. So · is a TS-quasigroup,
  and for each y, ∘(−, y) is constant on the orbits {x, x·y}.
- **Against `3818b88f`**, with ∘ reversed: `3818b88f` implies T, but not the reverse.
  - E saturates on x∘(x·x) = x.
  - A 3-element and a 4-element model of T violate it, checked by `law_vector`.
- **Models** on TS-quasigroups, n = 2, 3, 4:
  - T has 4, 81 and 65,536 of them;
  - the ones that also satisfy the extra law number 2, 29 and 1,024, which are `3818b88f`'s counts.
- **Shadow:** with · = ∘, only one-element models remain (E).
- **Verdict:** not identified, and weak: a triple system plus a nearly free choice. It is not a ledger row, because
  neither theory is identified. Funnel level 8 is now 9.

## Memory: what ended X6 and X7 early, and the fix (24 Nov 2026, recorded 05:12 UTC)

Both runs hit the memory rule early: X6 at 5.8 of 8 h, X7 at 2.65 of 8 h. The suspected cause was each process's own
copy of the growing corpus. The workers' heartbeats (`logs/stats.jsonl`, field `mem`) say otherwise:
- **Searchers** stay flat: about 300 → 380 MB PSS each over a run, corpus copy included.
- **Verifiers** grow: their private memory went from about 250 MB to 750–1,450 MB each, in X6 and in X7.
- **Prover child processes** (E, Vampire, Mace4; each capped at 2,000 MB) are not in these figures. They account for
  the rest of the gap between the workers' 7.3 GB PSS and the X6 container's 11 GB.

**Fix: verifier recycling** (`soup/stream/verifier.py`, `soup/stream/supervisor.py`).
- With `--recycle-mb N` (passed on as `SOUP_VERIFIER_RECYCLE_MB`), a verifier checks its private memory after each
  finished task. Above N it exits with code 75.
- The supervisor logs "recycled (memory)" and starts a fresh verifier with the same preference.
- Tasks are never interrupted, because the check runs only between them.
- The default is off, so earlier runs are unchanged.

**Smoke test** (5 min, arm `fusion4`, `--recycle-mb 350`, deleted afterwards): one verifier recycled at 354 MB, a
fresh one took over, no claimed task was left, and 29 theories were verified. One verifier log shows a traceback at
shutdown: the end-of-budget SIGTERM interrupted a z3 call. Its task had been released, so this is harmless. 80 tests
pass.

**For the next long run:** `--recycle-mb 700` (a fresh verifier sits near 300 MB) together with `--mem-stop-mb 1000`
as the safety net.

## X7: skip what is already known (23 Nov 2026, 19:47–22:27 UTC; preregistered; stopped by its memory rule)

Preregistration: PREREGISTRATION.md, X7 (commit `f67296f`, before the start). Arm `fusion4` = X6's `fusion2` plus three
changes:
- a known-library skip (`soup/known.py`);
- a seen-before skip;
- a distinct level-0 bitmap.

The verifier is V6, as in X6. The supervisor applied the memory rule by itself (`--mem-stop-mb 1000`): 963 MB were
available after 9,539 s (33% of the 8-hour budget), and it stopped the run cleanly. This is the preregistered rule,
not a deviation.

Commands:
- run: as in the preregistration;
- post-run: `work/check/x7_post.log` (fragments, statistics, candidates, profile, hidden and `--param`, relabel, rank,
  rediscover), split per candidate (`notes/split_x7_candidates.out`, merged into `check/split_candidates.json`),
  `notes/disconnected.py x7 x6`, `soup.dedupe`, and `notes/x7_predictions.py` (output `notes/x7_predictions.out`).

| | X7 (fusion4, V6; 2.65 h) | X6 (fusion2, V6; 5.8 h) |
| --- | --- | --- |
| verified theories | 737 (278 per hour) | 1,460 (253 per hour) |
| positive score | 511 (69%) | 645 (44%) |
| fragments of a named theory | **0 of 511** | 0 of 645 |
| screened: parameter definition / split / division | **16** / 60 / 0 | 356 / 75 / 2 |
| skipped in the searcher: known / earlier candidate / seen before | 237,413 / 4,932 / 1,395 | – |
| skipped: lattice-valid / argument-ignoring | 107,502 / 91,112 | 145,478 / 147,658 |
| claims / proved | 1,369 / 877 | 1,756 / 868 |
| refuted by finite models (stages a and c, and FMB) | 370 (27%) | 572 (33%) |
| refuted by E saturation | 47 (33 uncertified) | 118 (58 uncertified) |
| unknown / open | 68 / 7 | 184 / 14 |
| structures added to the corpus | 6,703 | 8,055 |
| cheap evaluations (stats / searcher heartbeats) | 2,188,667 / 2,403,574 | 4,004,695 / 4,228,908 |
| distinct evaluations (union of the bitmaps) | 1,772,881 (73.8% of heartbeats) | not measured |

**Predictions:**
- **Q1 holds.** Among X7's top 20, `soup.relabel` and `soup.rediscover` find no fragment, subvariety or equivalent of
  a named or catalogue theory: R1 had no theory to check, 0 E jobs. `soup.dedupe` finds none equivalent to an earlier
  candidate.
- **Q2 fails.** 73.8% of evaluations are distinct, against the predicted ≥ 80%. A quarter of the cheap evaluations
  still repeat a law set.
- **Q3 holds.** The top 20 are 19 varieties, and **12 of 20 are "disconnected"** (X6 7, X5 0, X4 14).
- **Q4 holds.** The parameter screen fired on 2.2% of verified theories (X6 24%).

**Other checks:**
- Split: 20 of 20 not split (finite certificate).
- Hidden, with and without a parameter: 0.
- 13 of the top 20 have no classical model.
- Over all runs, 198 candidates are 161 varieties.
- In N1, X7's `de0c0cf3` enters at rank 2; it has not been studied.
- Funnel: 59.5 M evaluations, 7,476 verified, 106 not known, 36 at level 7.

**Reading:**
- **Skipping the known moved the verifier's time to new ground.** Disguises went from 24% to 2%, scored theories from
  44% to 69%, and disconnected candidates from 7 to 12.
- **The attractor x·(x·x) = y·(x·y) and its variants still top the proved laws.**
- **The memory rule ended both X6 and X7 early.** Every searcher and verifier holds its own copy of the corpus, which
  grew by 6,703 structures here. A night-long run needs a memory fix: one shared corpus, or a cap on what each
  searcher loads.

## X6's N1 ranks 1–4: close looks (23 Nov 2026, recorded 14:29 UTC; post hoc)

Commands: `notes/dig_light.py <key>` and `notes/x6_top4_checks.py` parts 1–2 (E, 20–60 s per goal). Memo:
`notes/x6_top4.md`. Literature: one web-only agent; its ETP numbers were checked by `law_index`.

| Check | family `bc43fd42`, `d0e963d9`, `d14ced44` | `3818b88f` |
| --- | --- | --- |
| structure | each implies the core K = {x·(y·y) = x, x·(y∘y) = x, x·(y·z) = x·(z∘y)}; K implies none; no implications between them (E, 60 s) | equivalent to: · commutative with x·(x·y) = y (a totally symmetric quasigroup), x∘x = x, (x·x)∘x = x, x∘(x·y) = x∘y (E both ways) |
| reading | squares are right identities for ·; left multiplication cannot tell y·z from z∘y | a triple system with a selector: x∘y depends only on x and the block {x, y, x·y} |
| shadow (· = ∘) | left-zero band | one-element models only |
| ETP | x = x◇(y◇y) is 11; x◇(y◇z) = x◇(z◇y) is 4358; neither named | Equations 16, 26 and 43 (commutativity) |
| literature | x(yz) ≈ x(zy) only in one-operation AC-spectra work (arXiv:2401.15786) | TS-quasigroups, squags and sloops, cubic curves; nothing with a second operation like ∘ |

**Models of `3818b88f`** (`notes/3818b88f_models.py`, labelled tables, output `notes/3818b88f_models.out`). Every
TS-quasigroup on n ≤ 4 elements carries ∘ operations satisfying the reading: 2, 29 and 1,024 of them for n = 2, 3, 4,
of which 2, 28 and 432 are selectors (x∘y in {x, y, x·y}). On 4 elements every choice of one value per (point, block)
works, so ∘ is nearly free. Sampled models pass the five original laws.

**Verdict:** none identified. Funnel level 8 now holds 8: the four above plus `55cb2c91`, `1d0a5211`, `742cc445` and
`97a7dfcf`. The funnel also counts a memo whose title names several candidates (`soup/funnel.py`).

## X6: X5 with the parameter-definition screen (23 Nov 2026, 06:40–12:26 UTC; preregistered; stopped by its memory rule)

Preregistration: PREREGISTRATION.md, X6 (commit `cc1dc25`, before the start). Single change from X5: verifier V6
(parameter-definition screen). It stopped at 72% of its 8-hour budget by the memory rule (deviation 9). Commands:
- run: `podman run -d --name soup-x6 -v "$PWD/work:/data" -e SOUP_DATA=/data/x6 -e SOUP_VERIFIER=V6 soup python3 -m
  soup.stream.supervisor --arm fusion2 --searchers 4 --verifiers 4 --seed0 1001 --budget 28800 --run x6`;
- post-run pipeline: fragments, statistics (`notes/*_x6.out`), candidates (`--sources ...,x5,x6`), profile,
  `soup.hidden` (plain and `--param`), `soup.relabel`, rank, `soup.rediscover --sources x6`; log
  `work/check/x6_post.log`;
- split per candidate (`notes/split_x6_candidates.out`), `notes/disconnected.py x6 x5`, `soup.dedupe --jobs 4`.

| | X6 (fusion2, V6; 5.8 h) | X5 (fusion2, V5; 2.5 h) |
| --- | --- | --- |
| verified theories | 1,460 (253 per hour) | 292 (117 per hour) |
| positive score | 645 | 164 |
| fragments of a named theory | **0 of 645** | 0 of 164 |
| screened: parameter definition / split / division | **356** / 75 / 2 | – / 13 / 0 |
| skipped: lattice-valid / argument-ignoring | 145,478 / 147,658 of 4,228,908 searcher evaluations (3.4% / 3.5%) | 2.9% / 3.1% |
| claims / proved | 1,756 / 868 | 477 / 274 |
| refuted by finite models (stages a and c, and FMB) | 572 (33% of claims) | 114 (24%) |
| refuted by Vampire FMB | 143 (sizes 5–12; FMB ran on 341 claims) | 79 |
| refuted by E saturation | 118 (58 uncertified) | 9 (8 uncertified) |
| unknown / open | 184 / 14 | 76 / 4 |
| emergent associativity / commutativity proved | 0 / 53 | 0 / 92 |
| structures added to the corpus | 8,055 | 437 |
| cheap evaluations (stats) | 4,004,695 | 2,384,983 |

**Predictions:**
- **Q1 holds.** `soup.hidden --param` catches 0 of X6's top 20.
- **Q2 holds.** X6's 20 are 17 varieties (`soup.dedupe`; X5: 5). Over all runs, 178 candidates are 142 varieties.
- **Q3 holds.** x·(x·x) = y·(x·y) is again the most frequent proved emergent law (121 of 645).
- **Q4 fails, in the good direction.** 9 of the top 20 have a classical model, against the predicted ≥ 15 (X5: 20 of
  20).

**Post-run checks:**
- **Candidates:** 178 in the pool.
- **Hidden and relabel:** 0 definitional, 0 relations to a named theory.
- **Split:** 0 split, 9 not split (finite certificate), 10 undecided, 1 timed out. The per-candidate results of X5
  and X6 were merged into `work/check/split_candidates.json`, where the other checks read them.
- **R1:** 2,018 E jobs, 1,328 unknown, a high share that weakens the automatic identification.
  - No theory is a fragment of, or equivalent to, a catalogue entry.
  - Subvarieties: 54 of doppelsemigroups, 5 each of left and right quasigroups, and 1 of Δ-bijective pairs.
  - The top 20: 0 identified automatically.
- **"Disconnected" marks** (`notes/disconnected_x6_x5.out`): **X6 7 of 20**, X5 0 of 20, X4 14 of 20. The seven are
  `e1d5daf1`, `6f1f0350`, `3818b88f`, `d14ced44`, `a35cf10e`, `bc43fd42` and `d0e963d9`.

**Reading:**
- **The screen worked during the run.** It fired on 356 theories (24%), and none of the top 20 is a translate
  disguise.
- **The search moved.** After the screen took the Steiner-loop translates away, the top candidates left the affine
  region: 11 of 20 have no classical model, against 0 of 20 in X5. Seven have every automatic mark. They are
  candidates for close looks, not results.
- **The old attractor stays.** `fusion2` does not filter x·(x·x) = y·(x·y).
- **Caveat:** the high share of unknown R1 jobs makes "0 identified automatically" weaker for X6 than for X5.

## `742cc445` and `97a7dfcf` (N1 ranks 4 and 5): close looks (23 Nov 2026, during X6, recorded 07:17 UTC; post hoc)

Commands: `podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - <part> < notes/742cc445_checks.py` (parts 1–3)
and `notes/97a7dfcf_checks.py` (parts 1–2). Single-threaded E, 20–60 s per goal, run beside X6. Memos:
`notes/742cc445.md`, `notes/97a7dfcf.md`.

| Check | `742cc445` | `97a7dfcf` |
| --- | --- | --- |
| laws | x·(y∘(x∘z)) = x (McKenzie's L1); x∘((x∘y)·(z∘x)) = x | x·x = y·y; x·(y∘x) = x∘y; (x·y)·z = y∘(z·y) |
| plain reading | not found; C (4 short consequences) does not give back either law | equivalent to 0 = x·x, (x·y)·z = 0, x∘(y·z) = 0, x·(y∘x) = x∘y (E both ways) |
| emergent | 8 short laws, incl. x·(x∘y) = x and idempotence, each needing both axioms | all depth-2 products but x·(y·z) and x·(y∘z) vanish |
| key structural fact | ∘ associative ⇒ · = ∘ = left projection (E), so no band-based model | – |
| lattice? | law 1 holds in the 2-element lattice, law 2 fails under both readings | – |
| shadow (· = ∘) | left-zero band; ETP 54 and 828 (checked by `law_index`) | null semigroup (E) |
| literature | web-only agent: no source for T or for subsets of McKenzie's basis; Leech's families are band-based, Padmanabhan's and Fried's commutative | zeropotent algebras only (earlier search) |

**Verdict:** both not identified. `742cc445` is the more interesting of the two. It is near lattices and bands without
being either, and its synergy needs both laws. The funnel's level 8 is now 4. Still to read for `742cc445`:
McCune–Padmanabhan, LNCS 1095, pp. 137–150.

## The two filters X5 called for (23 Nov 2026, recorded 06:28 UTC; built and measured post hoc, nothing re-ranked)

Code: `soup/hidden.py` (`hidden_param`, `--param`), `soup/offdiag.py` (`IGNORE2`), arm `fusion3`
(`soup/stream/searcher.py`), verifier V6 (`soup/verify.py`). Tests: `tests/test_x6_filters.py` (4 tests; whole suite 75,
all pass).

**1. Definitions with a parameter** (`hidden_param`, the V6 screen). It searches terms in one operation over x, y and
the constant squares z·z and z∘z (size ≤ 4) for one that agrees with the other operation on the models (Mace4 sizes
2–4, at most 300 per size; in V6, the census). E proves the definition (30 s; 10 s in V6), and only a proof counts.
Terms that agree on every model are merged, but up to 6 alternatives are kept: the first version tried only one, and
missed 2 of the 16 known cases.
- On all 158 candidates (`soup.hidden --param --set candidates`, 3 min, `work/check/hidden_param.log`): **18 of
  X5's 20, and 0 of the other 138.** That covers the 16 found by hand (ledger row 12) and 2 more.
- Controls: `55cb2c91` and the absorption pair are not caught (test).

**2. Ignored variables that occur more than once** (`IGNORE2`, arm `fusion3`). A law L = R in which R is L with every
occurrence of one variable replaced by another variable, new or already in L. Then L does not depend on that variable.
- 187 laws, against IGNORE's 53. It contains IGNORE, X5's attractor x·(x·x) = y·(x·y), and constant squares x·x = y·y.
- **On the candidates, 151 of 158 imply an IGNORE2 law** on their run's corpus. Every run is affected (X5 all 20; X3 16
  of 19), and so are `55cb2c91` (x·(y·z) = x·y) and the absorption-type theories.
- The 7 that pass are Latin-square-like: `f8d1f554` and `3e068fa6` (half of the Δ-bijective core), `e430cc74`,
  `154e991a`, `fab766d9`, `57f39f2c`, `1f92a593`.
- So `fusion3` is a strong restriction: to "fully rigid" theories, the quasigroup and Yang–Baxter corner.

**Smoke run** (4 min, arm `fusion3`, V6, seeds 991–994, data deleted afterwards): 15 theories verified, 7 with a
positive score, and 2 caught by the parameter screen (no screen errors). Skips: 4.3% lattice-valid and about 7%
IGNORE2.

**Reading:** the first filter is exact on what it was built for, with no collateral. The second redefines the
search region. Whether X6 should use it is a design choice for its preregistration, not a fix.

## T6: S12 ⇒ x·x = x∘x, long prover runs (23 Nov 2026, 00:28–02:30 UTC)

Command: `podman run -d --name soup-s12 -v "$PWD/work:/data" -v "$PWD/notes:/notes:ro" -e PYTHONPATH=/app soup python3
/notes/s12_long.py`. Four jobs in parallel, 7,200 s each, which is four times round 2's 1,800 s. Every prover ran under
2,000 MB. Full outputs are in `work/check/s12_long/`, not tracked: Twee's is 6 MB. `summary.json` and the FMB log are
tracked.

| Job | Result |
| --- | --- |
| Vampire FMB (`-sa fmb`) | no model on sizes 1–6; size 7 still in SAT solving at 7,200 s |
| Vampire portfolio `casc_sat` | Timeout |
| Vampire `casc` | Timeout (no proof) |
| Twee 2.7.1 | killed at 7,320 s, no proof; 1.6 M critical pairs queued |

**Verdict:** still open, with these budgets. No finite countermodel exists on ≤ 6 elements; that is now both Mace4's
(round 2) and Vampire FMB's result, and size 7 is unsearched. No prover found a proof in 2 h. Caveats:
- The run overlapped X5's post-run checks (split, dedupe, digs), so the machine was not idle.
- S12 ⇒ x·x = x and ⇒ x∘x = x are refuted by the 10-element model of round 2. That model satisfies x·x = x∘x.

## X5: the fusion arm restricted to rigid theories (22 Nov 2026, 21:39 UTC – 23 Nov, 00:10 UTC; preregistered)

Preregistration: PREREGISTRATION.md, X5 (commit `5a04726`, before the start; timestamp corrected in `e6690f2`). The
single change from X4: arm `fusion2` skips every theory whose corpus-implied laws contain an argument-ignoring law
(`soup.offdiag.IGNORE`, 53 laws). Commands:
- run: `podman run -d --name soup-x5 -v "$PWD/work:/data" -e SOUP_DATA=/data/x5 -e SOUP_VERIFIER=V5 soup python3 -m
  soup.stream.supervisor --arm fusion2 --searchers 4 --verifiers 4 --seed0 801 --budget 9000 --run x5`;
- fragments: `-e SOUP_DATA=/data/x5 -e FRAG_JOBS=6 soup python3 -m soup.fragments`;
- statistics: `notes/runstats.py x5`, `notes/diagonal.py x5`, `notes/heartbeats.py x5`, `notes/x5_predictions.py`
  (written during the run, committed before any result was read; outputs `notes/*_x5.out`, `notes/x5_predictions.out`).

| | X5 (fusion2, V5) | X4 (fusion, V5) |
| --- | --- | --- |
| verified theories | 292 (117 per hour) | 636 (254 per hour) |
| positive score | 164 | 565 |
| fragments of a named theory | **0 of 164** | 0 of 565 |
| screened by V4 | 13 split, 0 division | 3 split, 0 division |
| skipped: lattice-valid / argument-ignoring | 75,334 / 80,166 of 2,588,072 evaluations (2.9% / 3.1%) | 70,453 (2.2%) / not applicable |
| claims / proved | 477 / 274 | 1,309 / 955 |
| refuted by finite models (stages a and c, and FMB) | 114 (24% of claims) | 276 (21%) |
| refuted by Vampire FMB | 79 (sizes 6 ×5, 7 ×10, 8 ×27, 10 ×37; FMB ran on 159 claims) | 22 |
| refuted by E saturation | 9 (8 uncertified) | 40 (15 uncertified) |
| unknown / open | 76 / 4 | 13 / 3 |
| proving emergent associativity / commutativity | 0 / 92 | 0 / 7 |
| structures added to the corpus | 437 | 3,844 |

**Predictions** (`notes/x5_predictions.out`):
- **P1 holds.** 0 of 164 scored theories imply an argument-ignoring law on X5's final corpus (X4: 519 of 565).
- **P2 holds.** X5's ten most frequent proved emergent laws share none with X4's.
- **P3 holds.** 120 of 164 (73%) have a proved claim with a square subterm, against 483 of 565 (85%).
- **P4 holds, in the direction the caveat feared.** All 20 top non-fragments have the same 9 classical models, affine
  structures over 𝔽₄ (`notes/disconnected_x5_x4.out`). "Disconnected" marks: **X5 0 of 20**, X4 14 of 20.

**A new attractor.** The most frequent proved law is x·(x·x) = y·(x·y) (88 of 164). A term ignores a variable that
occurs twice, which the IGNORE definition misses: it renames only variables that occur once. Commutativity of each
operation is proved in 92.

**Post-run checks** (23 Nov, 00:14–01:20 UTC; log `work/check/x5_post.log`):
- **Candidates.** X5's top 20 joined the pool: 158 candidates (`dossier candidates --sources
  t4-prior,t4-noprior,.,x1,x2,x3,x4,x5`). T5a ranks of X5's 20: 69, then 121–156 of 158.
- **Equivalence checks** (`notes/cand_checks.py x5`, output `notes/cand_checks_x5.out`): `soup.hidden` 0
  definitional; `soup.relabel` 0 relations.
- **Split.** `soup.split --set candidates` (capped at 1,800 s) stalled on one of X4's three unchecked candidates and
  checked none of X5's. It was rerun per candidate (`soup.split --laws`, 300 s each, 4 in parallel; output
  `notes/split_x5_candidates.out`): 0 split, 1 not split (finite certificate), 19 undecided.
- **R1** (`soup.rediscover --sources x5 --jobs 6`, 90 E jobs, 47 unknown): no theory is a fragment of, or equivalent
  to, a catalogue entry; 6 are subvarieties of doppelsemigroups; top 20: 0 identified by the automatic checks.
- **Dedupe** (`soup.dedupe --jobs 4`, x5 added to the corpora): 158 candidates are **125 varieties**. X5's 20 are
  5 varieties, one of them holding 15 candidates.

**What X5's candidates are (post hoc, by hand; ledger row 12).** Script: `notes/x5_top3_probe.py`, parts 1–3, E
20–30 s per law, output `notes/x5_top3_probe.out`.
- In 19 of 20, · is a **Steiner loop**: E proves x·y = y·x, x·(x·y) = y and x·x = y·y, and the constant square is then
  an identity.
- In 16 of 20, E proves x∘y = (x·y)·(z∘z) and x·y = (x∘y)∘(z·z). So ∘ is the same loop translated by ∘'s identity:
  a one-operation structure with a parameter. `soup.hidden` misses this disguise because its terms have no constants.
- The other 4 are undecided in that budget (one has no Steiner-loop proof).

**Reading.** Restricting to rigid theories took the search out of the lattice-and-band region and away from X4's
attractor, as intended. It landed on a classical one-operation structure in a new disguise. The run found no
disconnected candidate. Two filters follow from it, neither applied post hoc to the ranking:
1. extend `soup.hidden` to terms with a constant (z·z, z∘z);
2. extend IGNORE to variables that occur more than once.

The live table (N1) lists the X5 entries with this identification in its literature column. Its five X5 varieties enter at
ranks 23–27 of 82 (a classical model each); the top 10 is unchanged. Following N1's
preregistered gate, the gate itself is not changed.

## `1d0a5211` (N1 rank 2): what the theory is (22 Nov 2026, evening, recorded 21:45 UTC; post hoc)

Command: `podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - <part> < notes/1d0a5211_checks.py`, parts 1–3
(output `notes/1d0a5211_checks.out`). Memo: `notes/1d0a5211.md`. T = {(A) x·(x∘y) = y∘x, (B) (x∘(y·z))∘z = z}.

| Check | Result |
| --- | --- |
| short consequences (order ≤ 3, suggested by the corpus) | 22 proved by E (20 s each), 4 of them emergent, all from x·(x∘(y·x)) = x |
| where they come from | B alone gives (x·y)∘y = y, in one superposition of B into itself (E proof object). A turns x·(x∘(y·x)) into (y·x)∘x, and that is x |
| A + (x·y)∘y = y ⟹ B? | no proof (E, 120 s) |
| not implied (E, 30 s each) | x·x = x, x∘x = x, (x∘y)∘y = y, x∘(x·y) = y, (x·y)·y = x·y, x·(y·x) = x, (x∘y)·y = x, x·(y∘x) = x |
| with x·y = x∘y | x·y = x and x·y = y (E): only one-element models; no shadow model with x·y ≠ x on 2–6 elements (Mace4) |
| non-degenerate models, sizes 2 / 3 / 4 / 5 | 0 / 7 / ≥ 669 / ≥ 2,971 (`soup.profile`, dossier) |
| literature (targeted web-only agent; key claims rechecked) | with · = ∘, A is ETP 335 = Stein's first law x(xy) = yx, and B is ETP 238 (both mappings checked by `law_index`); no source for B or for T |

**Verdict:** not identified; related in pieces. T splits Stein's law across two operations. Its synergy is real but
shallow, two rewriting steps, and its one-operation shadow is trivial, as for `55cb2c91`. Not run for this
candidate: Lean (no general statement emerged) and a proof that A + K does not imply B (E only failed to prove it).

## `55cb2c91` (N1 rank 1): what the theory is (22 Nov 2026, 20:00–20:50 UTC; post hoc)

Command: `podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - <part> < notes/55cb2c91_checks.py`, parts 1–4
(output `notes/55cb2c91_checks.out`). Lean: `lean/Duet/T55cb2c91.lean`. Memo: `notes/55cb2c91.md`.
T = {x·(x∘y) = x, x·y = ((y·z)·x)∘x}.

| Check | Result |
| --- | --- |
| short consequences (order ≤ 3, suggested by the corpus) | 30 proved by E (20 s each), 13 of them emergent, e.g. (x·y)·y = x·y and x·y = (y·x)∘x |
| T ⟺ C: x·(y·z) = x·y, x·(x∘y) = x, x·y = (y·x)∘x | E both ways, 60 s per law; (x·y)·y = x·y is redundant in C; Lean `C_implies_T` |
| which · occur | exactly those with x·(y·z) = x·y, (x·y)·y = x·y, every x a value of x·−, and y·x = y'·x ⇒ x·y = x·y' (Lean `reduct_iff`, for every type); the prediction matches brute force on all 63 tables on 3 elements; the first version, without (x·y)·y = x·y, failed on 6 |
| what ∘ is | forced on pairs (y·x, x), where it is the swap y·x ↦ x·y; free elsewhere, inside {w : u·w = u} |
| with x·y = x∘y | ETP 4174 alone gives a constant operation; with ETP 9, only one-element models (E) |
| non-degenerate models, sizes 2 / 3 / 4 / 5 | 0 / 5 / ≥ 365 / ≥ 2,099 (`soup.profile`; 4 and 5 capped) |
| literature (targeted web-only agent; the collapse rechecked by E) | x(yz) = xy is ETP 327 and (xy)y = xy is ETP 378; with idempotence they are a basis of Waldhauser's minimal-clone varieties (arXiv:1102.2127, excerpts); no source for the theory, the conditions on ·, or the swap |

**Verdict:** not identified; related in pieces. A two-operation theory whose one-operation shadow is trivial. Its ·
has named laws (ETP 327, 378), and its ∘ is a partial swap. Lean: `lean/check.sh` passes 27 modules, and the axiom
audit passes on 290 declarations.

## `a9295908` (N1 rank 3): what the theory is (22 Nov 2026, 19:05–19:54 UTC; post hoc)

Command: `podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - <part> < notes/a9295908_checks.py`, parts 1–6
(output `notes/a9295908_checks.out`). Lean: `lean/Duet/A9295908.lean`. Memo: `notes/a9295908.md`.
T = {x·(x∘x) = x, (x∘y)·y = y, x·y = x∘(y·x)}.

| Check | Result |
| --- | --- |
| T ⟺ C: · commutative and idempotent, x∘(x·y) = x·y, (x∘y)·y = y | E both ways; Lean `T_iff_C`, a hand proof; T also gives x∘x = x |
| · associative? | no: E and Vampire saturate, and Mace4 finds a 3-element model with ∘ the right projection (Lean `not_assoc`, `decide`) |
| ·-reducts of the models | exactly the commutative idempotent groupoids (∘ = right projection gives every one) |
| when · is a semilattice meet | T ⟺ (y ≤ x ⇒ x∘y = y) ∧ (y ≤ x∘y) (Lean `inf_iff`) |
| models from order theory | x∘y = (y if y ≤ x, else ⊤) on every meet-semilattice with a top (Lean `threshold_model`); **every Heyting algebra, with x∘y = (y→x)→y** (Lean `heyting_model`; also (x→y)∧((y→x)→x); both checked on 7 finite Heyting algebras) |
| models up to isomorphism, sizes 2 / 3 / 4 / 5 | 1 / 14 / ≥ 2,107 / ≥ 11,794 (4 and 5 capped); on 3 elements, 3 with · associative and 7 with ∘ the right projection, which matches the 7 commutative idempotent groupoids on 3 elements (counted independently) |
| literature (targeted web-only agent; key claims rechecked) | on chains, ∘ is the strict-order connective of Gödel logic, (A⊃B)∧((B⊃A)⊃A) (Baaz, Ciabattoni and Zach, LPAR 2000, §2); no source for T itself |

**Identification (ledger row 11).** T is valid in every Heyting algebra under a term interpretation, so it is a
fragment of Heyting-algebra theory written in ∧ and the strict-order connective, without associativity. The
synergy left is that three bridge laws force · to be commutative and idempotent. Open: whether T plus associativity
of · is exactly that fragment. Lean: `lean/check.sh` passes 26 modules (with `A9295908`), and the axiom audit passes on 284
declarations, `heyting_model` included.

## N1: a novelty ranking next to T5a, and the candidates up to equivalence (22 Nov 2026, 18:09–18:24 UTC; post hoc)

**Dedupe** (`soup.dedupe --set candidates --jobs 6`, 25 s for the proofs; `work/check/dedupe_candidates.json`). Since
the afternoon the model filter uses the corpora of all runs (26,708 found structures), not the main one only.
- 58 (pair, relabelling) pass the model filter, and E proves 51 of them both ways.
- **138 candidates are 120 varieties**: 14 classes have more than one member. Many members are the same theory written
  in dual form by different runs.
- **One variety was reached three times:** `2dc27508` (the early runs), `69dfbd8e` (X2) and `31d6d970` (X3).
  - The equivalence was rechecked by hand: E both ways under rev∘ and under rev·, and 8 models on 3 elements and
    325+ on 4 for both.
  - The non-degenerate counts differ (6 against 4 on 3 elements) because the non-degeneracy test (· ≠ ∘) is not
    invariant under relabelling.
  - So the identification of `31d6d970` covers this variety: with associativity it is the rectangular skew
    lattices.
- Other classes:
  - `3e068fa6` with `f8d1f554` (X1);
  - T5a's rank 7, `c8e6ca60`, with `b302a8c7`;
  - X3's `5c6da20c` with X2's `2e73bcd0`;
  - X3's `154abc19` with `c1760e50` (t4-noprior).

**N1** (PREREGISTRATION.md, N1, written before computing, with one clarification before computing: a partial
identification applies to the whole dedupe class). Command: `podman run --rm -v "$PWD/work:/data" -v "$PWD/notes:/notes"
-v "$PWD/README.md:/repo/README.md" soup python3 -m soup.novelty --readme /repo/README.md`. Outputs:
`work/check/novelty_ranking.json`, `notes/candidates_table.md`, and the README's live section.

| gate | candidates |
| --- | ---: |
| pool | 138 |
| no verification record (T1, T2) | 2 |
| identified (known): related to a named or catalogued structure 35, split 14, same variety as another candidate 6, ledger 1 | 56 |
| fail "works" | 3 |
| **enter N1** | **77** |

- **The top 10 shares no member with T5a's top 10.**
- **Runs in the top 10:** N1 has X4 7, the early runs 2 and t4-prior 1. T5a has x1 3, x2 2, the early runs 2,
  t4-prior 2 and x3 1. The preregistered expectation (X4's share larger in N1) holds: 7 against 0.
- **All of N1's top 20 have an off-diagonal proved emergent law and no classical model.** In all, 22 of the 77 have an
  off-diagonal law. The classical-model mark hardly separates anything: 6 of the 77 and 6 of the 56 known candidates
  have a structured model on 3 or more elements.
- **N1's top 3 come from runs that did not select for off-diagonal laws:**
  - `55cb2c91` (early runs);
  - `1d0a5211` (early runs);
  - `a9295908` (t4-prior), whose emergent laws include the commutativity of ·.
- **Follow-up:** dossiers `work/dossiers/n1-01…10-*.md` (`dossier write --top 10 --order n1`), and Lean
  certificates Cand14–23 for the smallest models. `lean/check.sh` passes 25 modules, and the axiom audit passes on 272
  declarations.
- **Structure of the top 10** (`notes/n1_structure.py`, E 10 s per goal; output `notes/n1_structure.out`):
  - four are idempotent with an absorption law, near the absorption family (`742cc445`, `f79a5097`, `7c476118`,
    `a8963027`);
  - three have almost constant smallest models, nilpotent-like (`97a7dfcf`, `7ec7f8f5`, `3b3b1176`);
  - `a9295908` has a commutative idempotent · whose 3-element model is a chain semilattice;
  - `55cb2c91` and `1d0a5211` have no standard law among those tested.
- **Literature checks** of the top 10, by two web-only agents. Their key claims were rechecked by machine:
  2-element-lattice failures, model checks and E proofs. The verdicts are in `work/check/literature.json`, the N1
  dossiers and the tables.
  - **No source for any of the 10.** Two are related only: `742cc445` contains McKenzie's lattice law L1, and
    `f79a5097` shares two absorption identities with Leech's skew lattices, which are associative where it is not.
  - **Collapses with x·y = x∘y** (E): `7ec7f8f5` becomes a constant operation; `7c476118` becomes the left
    projection; `a8963027` becomes exactly ETP Equations 9 ∧ 10, proved both ways; `f79a5097` implies Equations 9
    and 10.
  - **`a9295908`: a lead at first, then identified** (dug into the same evening; see below). Its 3-element model is
    the meet of a chain with Gödel implication changed on the diagonal (x∘x = x). The same construction gives a model
    on every chain of 3 to 6 elements.
  - Searched: the web, zbMATH, the McCune–Padmanabhan monograph's contents, Veroff's lattice-basis page, the ETP
    equation list, and Leech 2020 (pp. 31–32). Several sources were not read in full; each note says which.

Caveats:
- N1 is post hoc and descriptive. Its gate sees only our checks, our catalogue and the ledger.
- Its first key favours X4 by construction.
- "Not known" in the table means not identified by those; it is not "new".

## X4: fusion arm, away from the diagonal (22 Nov 2026, 13:01–15:31 UTC; descriptive)

Preregistered as exploratory (PREREGISTRATION.md, X4; deviation 6). Arm `fusion` with verifier V5, seeds 701–704,
4 searchers and 4 verifiers, budget 9,000 s, its own data directory (starting corpus 4,252 found structures).
- **Ran to budget**, exit code 0. The minimum available memory was 1,627 MB.
- **First attempt `x4a`** (12:55–12:58 UTC), stopped after 3 minutes: 10 of its 18 positive results proved
  `x·x = y·y` (`notes/diagonal_x4a.out`). The diagonal was then widened to laws in which each side has at most one
  variable, and the run restarted (deviation 6).

Commands:
- run: `podman run -d --name soup-x4 -v "$PWD/work:/data" -e SOUP_DATA=/data/x4 -e SOUP_VERIFIER=V5 soup python3 -m
  soup.stream.supervisor --arm fusion --searchers 4 --verifiers 4 --seed0 701 --budget 9000 --run x4`;
- fragments: `-e SOUP_DATA=/data/x4 -e FRAG_JOBS=3 soup python3 -m soup.fragments`;
- statistics: `notes/runstats.py x4`, `notes/diagonal.py x4` and `notes/heartbeats.py x4` (outputs `notes/*_x4.out`).

| | X4 (fusion, V5) | X3 (prior, V4) |
| --- | --- | --- |
| verified theories | 636 (254 per hour) | 970 (375 per hour) |
| positive score | 565 (each with a proved off-diagonal emergent law, by construction) | 833 |
| fragments of a named theory | **0 of 565** | 263 of 833 (31.6%) |
| screened by V4 | 3 split, 0 division | 47 split, 36 division |
| skipped as lattice-valid | 70,453 of 3,267,852 evaluations (2.2%) | not applicable |
| claims / proved | 1,309 / 955 | 3,002 / 2,664 |
| refuted by finite models (stages a and c) | 276 (21% of claims) | 89 (3%) |
| refuted by Vampire FMB | 22 (sizes 6 ×5, 7 ×9, 8 ×3, 9 ×1, 10 ×4; FMB ran on 46 claims) | 15 |
| refuted by E saturation | 40 (15 uncertified) | 175 (58 uncertified) |
| unknown / open | 13 / 3 | 56 / 3 |
| proving a one-variable emergent law | 0 (by construction) | 810 of 833 (97%) |
| proving emergent associativity / commutativity | 0 / 7 | 0 / 9 |
| structures added to the corpus | 3,844 | — |

**Preliminary reading:**
- **The run left the named corner.** No theory is a fragment of a named theory.
- **It works on less charted ground.** Finite models refute 21% of its claims, against 3% in X3. The corpus guesses
  for off-diagonal laws are weaker, and the corpus grew by 3,844 structures.
- **The attractor moved, it did not disappear.** The most frequent proved laws are x·(x·x) = x·(x·y) (104),
  x·(x·x) = x·(x∘y) (86), x·(x∘y) = x·x (61) and x·(x·y) = x·x (61). A left translation sends a family of elements
  to x·x. These are two-variable laws that still pivot on the square.

**Post-run checks** (17:54–18:23 UTC):
- **Candidates.** X4's top 20 non-fragments joined the pool, which now holds 138 candidates (`dossier candidates
  --sources t4-prior,t4-noprior,.,x1,x2,x3,x4`).
- **Equivalence checks** (`notes/cand_checks.py x4`):
  - `soup.hidden`: 0 definitional.
  - `soup.relabel`: 0 relations to a named theory under the 8 relabellings.
  - `soup.split`: 14 not split (finite certificate) and 3 undecided. It was stopped before the last 3 (deviation 7),
    which passed V4's split screen during the run.
- **T5a ranking** (`work/check/ranking.txt`). X4's candidates land at ranks 34, 35, 36, 110, 116, … 136 of 138, so the
  top 10 is unchanged and needs no new Lean certificates or dossiers. T5a prefers a convergent presentation and a
  duality; X4's theories have no duality by design.
- **R1 on X4** (`soup.rediscover --sources x4 --jobs 6`, 534 s, 437 E jobs, 106 unknown; summary in
  `work/check/rediscover_summary.txt`):
  - none of the 636 theories is a fragment of, or equivalent to, a catalogue entry;
  - 3 are subvarieties of dimonoids and 5 of doppelsemigroups;
  - the top 20 candidates: **0 identified** (X3: 5 of 19, 26%; X2: 9 of 18, 50%).
- **"Disconnected" marks** (preregistered, `notes/disconnected.py x4 x3`, output `notes/disconnected_x4_x3.out`): works,
  unconnected to every check, and no classical model. **X4: 14 of 20; X3: 10 of 19.** The measure sees only our checks
  and catalogue. One of X3's ten, `31d6d970`, is partly identified through the literature.
- **Off-diagonal baseline** (preregistered, `notes/offdiag_baseline.py x3`, output `notes/offdiag_baseline_x3.out`, on
  X3's final corpus). Without selection for it, 226 of X3's 833 positive theories (27.1%) prove an off-diagonal
  emergent law, and 673 (80.8%) have a non-empty off-diagonal gain on the corpus. X4: 565 of 565, by construction.
- **Split scan of X4's 565 non-fragments** (`-e SOUP_DATA=/data/x4 soup python3 -m soup.split --fragments 1 --jobs 4`,
  run last, 18:24–19:02 UTC): **0 split**, 408 not split (finite certificate), 157 unknown, 0 errors. X3: 0 of 570;
  X2, unfiltered: 33 of 654.

## X3: exploratory run with verifier V4 (22 Nov 2026, 08:33–11:08 UTC; descriptive)

Preregistered as exploratory (PREREGISTRATION.md, X3). It is X2 with verifier V4: split theories and divisions in
disguise score 0 in stage a. Seeds 601–604, arm `prior`, 4 searchers and 4 verifiers, its own data directory
(starting corpus 4,252 found structures). **Stopped by its memory rule after 9,304 of 10,200 s** (deviation 5): 975 MB
available at 11:08:32, with the supervisor's PSS total up from 7.1 to 8.3 GB in the last 22 minutes.

Commands:
- run: `podman run -d --name soup-x3 -v "$PWD/work:/data" -e SOUP_DATA=/data/x3 -e SOUP_VERIFIER=V4 soup python3 -m
  soup.stream.supervisor --arm prior --searchers 4 --verifiers 4 --seed0 601 --budget 10200 --run x3`;
- fragments: `-e SOUP_DATA=/data/x3 -e FRAG_JOBS=3 soup python3 -m soup.fragments`;
- statistics: `podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - x3 < notes/runstats.py` (output
  `notes/runstats_x2_x3.out`), and `notes/diagonal.py x3`.

| | X3 (V4) | X2 (V3) |
| --- | --- | --- |
| verified theories | 970 (375 per hour) | 1,015 (357 per hour) |
| screened by V4 (score 0) | 83: split 47, division 36 | not screened |
| with an emergent law | 833 | 948 |
| fragments of a named theory | 263 (31.6%): lattice 262, skew lattice 17, absorption pair 6, idempotent left quasigroup 1 | 294 (31.0%) |
| non-fragments | 570 | 654 |
| claims / proved | 3,002 / 2,664 | 3,425 / 3,022 |
| refuted by E saturation | 175 (58 uncertified) | 239 (80 uncertified) |
| refuted by finite models (stages a and c) | 89 | 86 |
| refuted by Vampire FMB | 15 (sizes 6 ×2, 7 ×9, 8 ×4; FMB ran on 75 claims) | 17 |
| unknown / open | 56 / 3 | 55 / 6 |
| scored theories proving a one-variable emergent law | 810 of 833 (97%) | (97% over T4–X3, `notes/diagonal_pre_x4.out`) |

The V4 screen took a median of 0.0 s; the slowest took 434 s.

**Preregistered descriptive outcomes:**
- **Throughput:** 375 against 357 verified per hour. The early lead (about 840 per hour in the first 22 minutes,
  when the screens removed many theories cheaply) did not last.
- **Fragment share:** unchanged, 31.6% against 31.0%. The screens remove disguises, not lattice fragments.
- **V4 marks:** 47 split and 36 division (8.6%). Consistency check: R1 on X3 finds exactly 36 theories that imply a
  one-sided quasigroup pair, the 36 that V4 marked as divisions.
- **Split scan of X3's non-fragments** (`-e SOUP_DATA=/data/x3 soup python3 -m soup.split --fragments 1 --jobs 4`, run
  last): 570 non-fragments, **0 split**, 440 not split (finite certificate), 130 unknown. X2 had 33 split of 654.
- **Identified share of the top-20 non-fragments** (`rediscover --summary --candidates`,
  `work/check/rediscover_summary.txt`): **X3 5 of 19 (26%)**, all absorption-type subvarieties (`soup.relabel`). X2 had
  9 of 18 (50%), and X1 11 of 19 (58%). With the split theories and divisions screened out, fewer of the top
  candidates are things the automatic checks recognise.
- **The top 20 in the ranking.** X3's top 20 non-fragments add 19 candidates (118 in all; one was already listed up to
  duality). In the T5a ranking they land at ranks 3, 12, 31, 38, 41, … 118 (`notes/cand_checks.py x3`, output
  `notes/cand_checks_x3.out`).
  - `soup.split`: 0 split (16 certificates of non-split, 3 unknown).
  - `soup.hidden`: 0 definitional.
  - `soup.relabel`: 5 imply an absorption pair, none implies a quasigroup pair, and none is a fragment of or
    equivalent to a named theory.

**R1 on X3** (`soup.rediscover --sources x3 --jobs 6`, 6 min, 2,259 E jobs, 51 unknown). The catalogue score is
unchanged: 7 of 13 entries rediscovered (7 of 12 without the post hoc entry).
- Exact equivalents to the absorption pair: 9, more than any earlier run (X2 5, T4 prior 7).
- Lattice: 262 fragments, no basis. Weakly associative lattices: 122 fragments.

**Rank 3, `31d6d970` = {x·(x∘y) = x, (x∘y)·y = y, (x·x)·(y·x) = x, (x·y)·(x·x) = x}** (`notes/31d6d970_checks.py`,
output `.out`; literature check by a web-only agent, key claims rechecked here; `work/check/literature.json`).
- **Structure (E).** Both operations are idempotent, and x·(y·x) = x = (x·y)·x holds. Associativity of either
  operation, commutativity and the rectangular-band law all fail in the 3-element model.
- **The associative case is known.** With (x·y)·z = x·(y·z) added, E proves that · is a rectangular band and ∘ its
  transpose, and the converse holds. Rectangular bands are term-equivalent to the rectangular skew lattices (Leech
  2020, Prop. 1.3.14), and laws 1–2 are Leech's absorption identities.
- **Without associativity,** ∘ is a connector: x·(x∘y) = x, (x∘y)·y = y. Zelinka's anticommutative conservative
  groupoids (1994), with ∘ their transpose, are models. So is the 3-element model, where ∘ is not the transpose.
- **No source was found for the full theory.** Two sources were not read. Candidate only. Lean: `Cand13`
  (3-element model, 6 non-implications); `lean/check.sh` passes 15 modules, audit 162 declarations.

Caveats:
- X3 is exploratory, and the comparisons with X2 are descriptive.
- X3 stopped at 91% of its budget.
- V4 changes which theories reach the top, so the identified share is not a measure of the search alone: the
  screened theories are identified too, at score 0.

## Coverage: how much of the space the searches touched (22 Nov 2026, 10:14 UTC; X3 still running)

`podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/coverage.py` (output: `notes/coverage.out`).

| data directory | verified | queued (seen) | cheap evaluations |
| --- | ---: | ---: | ---: |
| `.` (three test runs) | 354 | 7,714 | 2,832,376 |
| `t4-prior` | 1,050 | 2,440 | 5,842,907 |
| `t4-noprior` | 441 | 2,503 | 5,405,530 |
| `x1` | 521 | 5,551 | 9,744,990 |
| `x2` | 1,015 | 5,699 | 14,878,548 |
| `x3` (running) | 841 | 6,394 | 6,446,939 |
| **total** | **4,222** | **30,301** | **45,151,290** |

The search can form law sets of 1 to 6 laws out of 71,369: 2.5 × 10⁹ pairs, 1.1 × 10¹⁸ sets of four,
1.8 × 10²⁶ in all. Verified theories are 1.7 × 10⁻⁶ of the pairs alone; cheap evaluations are 2.5 × 10⁻¹⁹ of all
law sets.

Caveats:
- Law sets overcount varieties: many are equivalent or trivial, and how many distinct varieties there are is not
  known. Evaluations count repeats of one theory again. Both ratios are rough. On any count the explored part is
  tiny.
- The explored part is not a random sample. The duality prior (T4) steers toward symmetric, absorption-type,
  lattice-like theories, which is where human work on two binary operations is densest. Every top candidate
  identified so far was known (`notes/rediscovery.md`).

What this means for the claims:
- **"No source found" is weak evidence.** Human knowledge of this region is large, and our literature checks are web
  and zbMATH searches, not a survey. They already missed one prior source (the Δ-bijective core of `10c98c4b`, on the
  first pass). A theory counts as unnamed only after a check by someone who knows the field, not after our searches
  alone.
- **The rediscovery rate (R1) measures the search in a well-mapped corner.** It says nothing about how often the
  search would find something new elsewhere.
- **A tiny explored part is not a negative result.** Finding nothing new here does not show there is nothing new
  to find. Runs that leave the well-mapped corner (no prior, asymmetric theories, order 5) are a different
  experiment, still to be preregistered.

## R1: rediscovery against a fixed catalogue (22 Nov 2026, 07:56–08:31 UTC; post hoc, preregistered plan)

Plan and catalogue committed before computing (`534c1af`; PREREGISTRATION.md, R1). The catalogue is 13 known
two-operation structures: the 10 named theories of T3, doppelsemigroups, weakly associative lattices, and
Δ-bijective pairs (marked post hoc).

Commands: `podman run --rm -v "$PWD/work:/data" soup python3 -m soup.rediscover --sources . --jobs 6`, then
`--sources t4-prior,t4-noprior,x1,x2 --jobs 6 --wall 7200`, then `--summary --candidates`. Output:
`work/check/rediscover.json`.

Run:
- 3,381 verified theories, all with a non-degenerate model.
- 51 relabelled catalogue variants, with 6,860 Mace4 models of them on 2–4 elements used as the model filter.
- 11,748 E jobs, 371 of them unknown.
- 39 min wall clock; no theory was left out at the wall cap.

**Primary outcome: 7 of the 13 entries were rediscovered (a fragment or an equivalent at least once), and 7 of the
12 that are not post hoc.**
- Rediscovered: lattice, skew lattice, absorption pair, bisemilattice, idempotent left quasigroup, idempotent right
  quasigroup, weakly associative lattice.
- Not rediscovered: dimonoid, left quasigroup, right quasigroup, right absorption pair, doppelsemigroup, and
  Δ-bijective pair (post hoc). Each of these occurs only as something implied (a subvariety), never as a fragment.

| entry | . | t4-prior | t4-noprior | x1 | x2 |
| --- | --- | --- | --- | --- | --- |
| theories | 354 | 1,050 | 441 | 521 | 1,015 |
| lattice | 247 / 1 / 1 | 329 / 4 / 4 | 30 / 0 / 0 | 118 / 1 / 1 | 293 / 6 / 6 |
| skew lattice | 44 / 1 / 0 | 51 / 4 / 0 | 1 / 0 / 0 | 19 / 1 / 0 | 38 / 6 / 0 |
| absorption pair | 8 / 187 / 2 | 23 / 323 / 7 | 1 / 80 / 1 | 4 / 175 / 2 | 11 / 341 / 5 |
| bisemilattice | 4 / 1 / 0 | 17 / 4 / 0 | 0 / 0 / 0 | 3 / 1 / 0 | 11 / 6 / 0 |
| idempotent left / right quasigroup | 3 / 0 / 0 | 13 / 60 / 0 | 2 / 1 / 0 | 2 / 12 / 0 | 6 / 25 / 0 |
| weakly associative lattice | 138 / 1 / 0 | 129 / 4 / 0 | 12 / 0 / 0 | 58 / 4 / **3** | 159 / 6 / 0 |
| left / right quasigroup | 0 / 0 / 0 | 0 / 60 / 0 | 0 / 1 / 0 | 0 / 13 / 0 | 0 / 25 / 0 |
| right absorption pair | 0 / 202 / 0 | 0 / 254 / 0 | 0 / 39 / 0 | 0 / 160 / 0 | 0 / 305 / 0 |
| dimonoid | 0 / 0 / 0 | 0 / 6 / 0 | 0 / 0 / 0 | 0 / 24 / 0 | 0 / 24 / 0 |
| doppelsemigroup | 0 / 0 / 0 | 0 / 6 / 0 | 0 / 0 / 0 | 0 / 25 / 0 | 0 / 24 / 0 |
| Δ-bijective pair (post hoc) | 0 / 0 / 0 | 0 / 85 / 0 | 0 / 1 / 0 | 0 / 41 / 0 | 0 / 68 / 0 |

Cells are fragment / subvariety / equivalent counts of distinct theories, over all 8 relabellings.

**Exact rediscoveries (equivalent):**
- **Lattices**: 12 theories (1 + 4 + 1 + 6), each a different basis for lattices. X2 alone has six, for example
  {x·x = x, x∘x = x, x·(y·(x∘z)) = y·x, x∘(y∘(x·z)) = y∘x, ((x∘y)·z)·y = y·z, ((x·y)∘z)∘y = y∘z}.
- **Absorption pairs**: 17 theories.
- **Weakly associative lattices** (Fried and Grätzer 1973): 3 theories in X1, all commutative and all containing
  x·((x∘y)·(z∘x)) = x with its dual. A structure whose name we did not have in T3's list was found exactly.

**Positive controls pass.**
- R1's lattice fragments (as written) equal those of `fragments.json` in all five directories: 247, 329, 30, 118,
  293, with identical key sets.
- `10c98c4b` is a subvariety of the Δ-bijective entry.

**Top candidates identified by any route** (`--summary --candidates`; split, division, or any catalogue relation,
including "implies"): `.` 11/20, t4-prior 9/20, t4-noprior 4/20, X1 11/19, X2 9/18 (and pilot 0/2). That is 44/99
in all. "Identified" here is weak: implying an absorption pair counts. Equivalence is the strong form.

Caveats:
- Post hoc on existing data, with a catalogue we wrote after seeing the results (the Δ-bijective entry is marked
  as such).
- Only order-4 axiomatizations can be found at all.
- A fragment of a weak entry (weakly associative lattice, absorption pair) is weak evidence; most of them are also
  lattice fragments.
- "Not rediscovered" includes entries that no reachable theory could match. The search has no laws of order 5 or
  more, and its prior favours dualities.

## X2: second exploratory run with verifier V3 (22 Nov 2026, 04:21–07:12 UTC; descriptive)

Preregistered as exploratory (PREREGISTRATION.md, X2): as X1, seeds 501+, its own data directory, 10,200 s. It ran
to budget (exit 0). Nothing heavy ran alongside. No worker crashed; X1 had 5 SIGSEGV restarts. The VM's available
memory reached a minimum of 1,026 MB, 2 MB above the stop rule, with nothing else running. X3's budget was set
to match (PREREGISTRATION.md, X3).

Commands:
- run: `podman run -d --name soup-x2 -v "$PWD/work:/data" -e SOUP_DATA=/data/x2 -e SOUP_VERIFIER=V3 soup python3 -m
  soup.stream.supervisor --arm prior --searchers 4 --verifiers 4 --seed0 501 --budget 10200 --run x2`;
- fragments: `-e SOUP_DATA=/data/x2 -e FRAG_JOBS=3 soup python3 -m soup.fragments`;
- statistics: a read-only script over `work/x2/results`.

| | X2 | X1 (for reference, 1.5 h) |
| --- | --- | --- |
| verified theories | 1,015 (357 per hour) | 521 (347 per hour) |
| with an emergent law | 948 | 474 |
| fragments of a named theory | 294 (31.0%): lattice 293, skew lattice 20, bisemilattice 11, absorption pair 7, idempotent left/right quasigroup 6/5 | 118 (24.9%) |
| non-fragments | 654 | 356 |
| claims | 3,425 | 1,781 |
| proved | 3,022 | 1,522 |
| refuted by E saturation | 239 (80 uncertified) | 132 (39 uncertified) |
| refuted by finite models (stages a and c) | 86 | 68 |
| refuted by Vampire FMB | 17 (sizes 6 ×6, 7 ×3, 8 ×8; FMB ran on 80 claims) | 10 |
| unknown / open | 55 / 6 | 47 / 2 |

**Candidates.** X2's top 20 non-fragments add 18 new candidates; the other 2 were already listed up to duality. That
makes 99 in all.
- `soup.split`: 1 split (`5358ef8f`), and 17 with a certificate of non-split (on 2 / 3 / 4 elements: 4 / 12 / 1).
- `soup.hidden`: 0 definitional.
- `soup.relabel`: 8 imply an absorption pair (6 the absorption pair, 4 the right one, under some relabelling). None
  implies a quasigroup pair, so there is no division in disguise, and none is a fragment of or equivalent to a
  named theory.

So X2's candidates have fewer known disguises than T4's (7 split of 62) and X1's (6 of 19).

**T5a ranking of the 99** (`dossier rank`, 4 min 44 s; `work/check/ranking.txt`). X2's candidates land at ranks 3, 4,
11, 22, 23, 28, 34, … 83. Dossiers were written for the top 13 (`dossier write --top 13`), and Lean certificates
added for the two new top-10 entries (Cand11, Cand12). `lean/check.sh`: 14 modules, including the general proofs
in `Delta.lean`; the axiom audit passes on 151 declarations.
- **Rank 3, `69dfbd8e`, is the variety of rank 10, `2dc27508`**, found again from different laws. E proves both
  directions (as written, and under rev· rev∘). Both have the same 10-rule convergent presentation. The candidate
  list deduplicates up to the three dualities, not up to logical equivalence, so this variety is counted twice. It
  is a rediscovery inside the search: two runs with different seeds and corpora reached one variety.
- **Rank 4, `d1e1c31f`**: an absorption-type algebra (it implies the absorption pair with ∘ reversed), not related
  by implication to the others of that family under any relabelling (E). No source found.
- **Rank 11, `3e068fa6`**: E's convergent presentation has 3 rules, (x∘y)·(y∘x) = y, x·x = x and x∘x = x. That is
  half of the Δ-bijective core with both operations idempotent.
  - Every finite model satisfies the other half too, since an injective self-map of a finite set is bijective.
  - The equational theory does not: E's presentation is convergent and does not join the two sides, so some
    infinite model fails it.
  - `10c98c4b`, relabelled, implies it.

Notes: `work/check/literature.json`.

**Split scan of all 654 X2 non-fragments** (`-e SOUP_DATA=/data/x2 soup python3 -m soup.split --fragments 1 --jobs 4`,
run last, about 8 min): 33 split, 477 not split (finite certificate), 144 unknown, 0 errors. Among the decided ones
that is 6.5% split, close to T4's prior arm (6.2%). So the search keeps producing split theories at the same rate
when nothing filters them; X3's verifier V4 does.

Caveats: X2 is exploratory, and the comparisons with X1 are descriptive. X2's starting corpus did not include X1's
finds.

## `10c98c4b`: structure and literature memo (22 Nov 2026, morning; post hoc)

Command: `podman run -i --rm soup python3 - < notes/10c98c4b_checks.py` (output `notes/10c98c4b_checks.out`; E, Mace4
and a complete enumeration; under a minute). Memo: `notes/10c98c4b.md`.

| Check | Result |
| --- | --- |
| B = {(x·y)∘(y·x) = x, (x∘y)·(y∘x) = x} ⟺ · orthogonal to its transpose, ∘ its decoder | hand proof; on 3 elements, 288 of the 3⁹ tables are orthogonal to their transpose, giving 62 B-models up to isomorphism (38 non-degenerate), the same as Mace4 |
| under B, (x∘y)·x = x ⟺ x·(x·y) = x·y, and the same for the other three absorptions | E, both ways, each of the 4 |
| found laws ⟺ B + {x·(x·y) = x·y, (x·y)·y = x·y, x∘(x∘y) = x∘y, (x∘y)∘y = x∘y} | E, both ways; idempotence follows; none of the 4 follows from B and the other 3 (E saturates) |
| with ∘ = ·: rectangular bands are models; the laws do not imply (xy)z = xz or x(yz) = xz | E |
| non-degenerate models on 4 / 5 elements | 2 / 14 (Mace4, complete); no law of a short list (associativity, rectangular-band laws, absorptions, Schröder) holds in all of them |

So `10c98c4b` says: · is orthogonal to its transpose, and every translation of · and of its decoder is idempotent.
This is the opposite of a self-orthogonal Latin square, where every translation is bijective.

Literature. Sources: web search, zbMATH reviews, a delegated lookup, and two papers read by us (Shcherbacov,
arXiv:2206.12844; Bonatto, Kinyon, Stanovský and Vojtěchovský, arXiv:1910.02148, §2.5).
- **B is prior art.** A binary algebra is *Δ-bijective* when (x,y) ↦ (xy, yx) is bijective. That the inverse is Δ
  of a second, "dual" operation, which is exactly B, is stated for arbitrary operations in several places:
  - Dehornoy, Adv. Math. 282 (2015), arXiv:1403.3019, §1, the "involutivity laws" (read by us via ar5iv);
  - Foundations of Garside Theory, Lemma XIII.1.28 (read by a delegated lookup);
  - Bonatto et al., Lemma 2.10.

  The idea comes from Rump (Adv. Math. 193, 2005). All of these work with the right-cyclic law or bijective left
  translations.
- **Not a Yang–Baxter solution.** None of `10c98c4b`'s 16 non-degenerate models on 4 and 5 elements makes r(x,y) =
  (x·y, y·x) satisfy the braid relation. The 2×2 rectangular band and the flip, used as controls, do (part 7 of the
  script).
- With ∘ = ·, B is Schröder's second law. Schröder quasigroups are well studied; the idempotent ones exist exactly
  for n ≡ 0, 1 (mod 4), n ≠ 5, 9 (Bennett, Wei and Zhu 1996).
- Belousov (1983, English 2005) classifies the identities that force a quasigroup to be orthogonal to a parastrophe.
- Orthogonality of arbitrary binary operations is studied too (Mullen and Shcherbacov 2005), as are "self-orthogonal
  n-ary groupoids" (Syrbu 1994).

The search rediscovered B. We found no source for the full theory: Δ-bijective groupoids whose translations, and
those of the dual, are idempotent. The Δ-bijective papers we saw are about left quasigroups, and no non-degenerate
model here is one. **Still a candidate:** Rump 2005, Dehornoy et al. 2015 (Ch. XIII), Evans, and Bennett and Zhu
1992 were not read.

Caveat: post hoc, on one candidate chosen after the ranking.

## Process notes and corrections (22 Nov 2026, night)

- **Model count of B (corrected 22 Nov, morning).** The `10c98c4b` literature note and dossier said that B alone has
  40 non-degenerate models on 3 elements. It has 38 (Mace4, and an enumeration of all 3⁹ tables). The wrong number
  was in commit `2255b8e`, which is pushed.
- **Paper abstract (corrected 22 Nov, morning).** It said that the duality prior "triples" the fragment share. 33%
  against 8% is a factor of 4.2; the abstract now gives the two numbers.
- **`10c98c4b` "no source found" (corrected 22 Nov, morning).** The night's note said that no source was found for
  B. B is prior art (Δ-bijective algebras, Rump 2005; Bonatto et al.). The night's searches had looked only in the
  Latin-square literature. The first draft of the memo also gave the wrong author (Belyavskaya) for the Mullen and
  Shcherbacov 2005 survey.

- **Rule 1 (host commands).** Three times a `python3` ran on the Mac instead of in the container. Twice it was
  an empty `python3 -`, which did nothing (21 Nov evening, 22 Nov about 01:33 UTC). Once it was a read-only
  `python3 -c` that loaded `work/check/literature.json` to check that it parses (22 Nov about 04:15 UTC). Nothing
  was installed or changed on the host.
- **T5a launch.** The first start of the T5a profile stopped on a `KeyError` for the 2 T3 theories whose
  verification had crashed: they have no `laws` field. It was fixed (`9dd1b79`, laws taken from the law indices)
  before any profile was computed.
- **T4 crashes.** A first version of the T4 section said no worker crashed. Four did, and all were restarted (T4
  section).
- **Split count.** A status message gave 6 split theories among the 62 candidates. There are 7: rank 6,
  `b302a8c7`, had been missed.
- **X1** was stopped by its memory rule (deviation 4). The most likely cause is the two split scans I started next
  to it.

## X1: exploratory run with verifier V3 (22 Nov 2026, 02:20–03:50 UTC; descriptive)

Preregistered as exploratory (PREREGISTRATION.md, X1): duality-prior arm, 4 searchers and 4 verifiers, seeds 401+,
its own data directory, verifier V3 (V2 plus Vampire finite model building on the claims that stage a leaves open).
**It ran 1 h 30 min of the planned 4 h.** The preregistered memory rule stopped it at 03:50 UTC, when the VM had
170 MB available (deviation 4). The most likely cause is the two post hoc split scans I had started two minutes
earlier. It was not restarted. 5 verifiers exited on SIGSEGV (02:26, 03:07, 03:25, 03:34, 03:39); the supervisor
restarted each and put its claimed task back.

Commands: `podman run -d --name soup-x1 -v "$PWD/work:/data" -e SOUP_DATA=/data/x1 -e SOUP_VERIFIER=V3 soup python
-m soup.stream.supervisor --arm prior --searchers 4 --verifiers 4 --seed0 401 --budget 14400 --run x1`; fragment check
`... -e SOUP_DATA=/data/x1 -e FRAG_JOBS=3 soup python -m soup.fragments`. Journal: `work/x1/journal/`.

| X1 | |
| --- | --- |
| theories verified (all V3) | 521 |
| with a proved emergent law | 474 |
| fragments of a named theory | 118 (24.9%), all of them lattice fragments (also skew lattice 11, absorption pair 3, bisemilattice 3, idempotent one-sided quasigroups 2 + 2) |
| not fragments | 356 |
| emergent claims | 1,781: 1,522 proved, 132 refuted by E saturation (39 of them without a confluence certificate), 68 by stage a's finite models (sizes 3–6), 10 by Vampire FMB, 47 unknown, 2 open |
| Vampire FMB | ran on 59 claims; refuted 10, on 5, 6 (2), 7 (6) and 8 elements |

Not compared with T4, as preregistered: the corpus was larger at the start, the verifier differs, and the run is
shorter. Vampire FMB settles claims that stage a cannot reach. Its 10 refutations in 1.5 h are on sizes 5–8. Stage a stops at size 6, and
it did not finish sizes 5 or 6 for those claims (`cm_unknown_sizes`).

The top 20 non-fragments by score went into the candidate list (81 candidates in all, 19 of them new; `b302a8c7`
was already in). Their profiles, equivalence checks and ranking are below.

## Candidates after the ranking: equivalence checks, literature, Lean (22 Nov 2026, early morning; post hoc)

These checks were written after the T5a ranking had been seen and are **not part of the preregistered rubric**.
They follow rule 4: no theory is called new without an equivalence check and a literature check. The standard list
of `soup.equiv`, the 10 named theories as written and the three dualities miss three ways a theory can be old:
- **hidden definition** (`soup.hidden`): one operation is a short term in the other. Terms of size ≤ 5 are
  evaluated on all models of sizes 2–4, then E proves any match;
- **split** (`soup.split`): the theory is a ·-theory plus a ∘-theory, and its bridges only look like bridges.
  - Certificate for *not split*: the · table of one model and the ∘ table of another fail a law. If the theory were
    V(·) ∪ W(∘), every such pair would be a model.
  - Proof of *split*: E derives every law from one-operation consequences of order ≤ 3;
- **relabelling** (`soup.relabel`): the named theories under all 8 relabellings (swap the operations, reverse ·,
  reverse ∘). Implications in either direction count only with an E proof (30 s each).

Commands: `podman run -d -v "$PWD/work:/data" soup python -m soup.{hidden,split,relabel} --set candidates`
(output `work/check/{hidden,split,relabel}_candidates.json`). Tests: `tests/test_hidden.py`, `tests/test_split.py`.

| check | 62 candidates (T4 and earlier runs) | 19 X1 candidates | all 81 |
| --- | --- | --- | --- |
| hidden definition: definitional | 0 | 0 | 0 (6 have a term that agrees on all models; E proves none) |
| **split** (E proof) | **7** | **6** | **13** |
| not split (finite certificate on 2 / 3 / 4 elements) | 55 | 13 | 68 (7 / 53 / 8) |
| relabelled named theory implied | 17 | 5 | 22: absorption pair 17, right absorption pair 10, one-sided quasigroups 4 |
| fragment of, or equivalent to, a relabelled named theory | 0 | 0 | 0 |

Split theories:
- from the earlier runs: `4dc33674`, `b302a8c7`, `adefe707`, `79bea529`;
- from T4 prior: `bbaf0199`, its top non-fragment by score;
- from T4 noprior: `2e6502d8`, `09184a57`;
- from X1: `c8e6ca60`, `695c2c2b`, `f5a5150b`, `0e846588`, `f85b2386`, `3c197ddc`.

An earlier status message gave 6 for the 62; the file gives 7. The syntactic bridge filter does not keep these
theories out, and both rankings put one of them first. `c8e6ca60` is the clearest case: E's convergent presentation
of it has no bridge at all.

**The top 10 of the preregistered ranking (81 candidates), after these checks.** Ranking:
`python -m soup.dossier rank` (`work/check/ranking.txt`). Dossiers: `python -m soup.dossier write --top 10`
(`work/dossiers/`), with details and sources. The E runs in the table are one-off checks: a scratch script, `fof`
axioms against a goal, 30 s, E 3.2.5. A saturation is CounterSatisfiable.

| rank | key | source | what it is |
| --- | --- | --- | --- |
| 1 | `4dc33674` | earlier | **Split**: equivalent (E, both ways) to {x·(x·y) = y, (x·y)·y = y} on · plus the mirror on ∘. Not a fusion. Its laws resemble those of bikei (Nelson–Rosenfield, arXiv:1603.02719), but it is not a bikei fragment. |
| 2 | `8a512957` | T4 prior | **An idempotent left quasigroup in disguise**: equivalent (E, both ways) to y∘x = x\y with x·x = x, x·(y·x) = y·x and (x·y)·y = y. Not a rack, not a twisted Ward left quasigroup, not a cycle set (E saturates on each). Its 3-element model and the affine model x·y = 2x + 3y on ℤ/4 (checked by evaluation) are quandles. No source for these identities in left quasigroups. Rank 19, `977c3603`, is the same without (x·y)·y = y. |
| 3 | `1ca933c1` | T4 prior | A subvariety of the named absorption pairs (both sides), and a proper subvariety of rank 7: E proves rank 7's laws from it and saturates the other way. Neither operation is associative or commutative (E saturates). |
| 4 | `c8e6ca60` | X1 | **Split**. |
| 5 | `87137d88` | X1 | In the same absorption family: a proper subvariety of rank 7, and incomparable with rank 3 (E). |
| 6 | `695c2c2b` | X1 | **Split**. |
| 7 | `3078949b` | earlier | A subvariety of the right absorption pair. E's convergent presentation (12 rules): both operations idempotent; x·(x·y) = x and (x·y)·y = x·y in each; the right absorptions; (x·y)∘x = x·y and (x∘y)·x = x∘y. |
| 8 | `2dc27508` | earlier | No relabelled named theory implied. · satisfies x·(y·x) = x and (x·y)·x = x (ETP 10, 25); ∘ alone satisfies only x∘x = x. Not split (2-element certificate). |
| 9 | `f5a5150b` | X1 | **Split**. |
| 10 | `10c98c4b` | X1 | **Transpose orthogonality with a decoder, plus absorption.** Equivalent (E, both ways) to B ∪ {(x∘y)·x = x, x·(y∘x) = x, (x·y)∘x = x, x∘(y·x) = x}, with B = {(x·y)∘(y·x) = x, (x∘y)·(y∘x) = x}. B says that (x,y) ↦ (x·y, y·x) is a bijection of A² with inverse (u,v) ↦ (u∘v, v∘u): · is orthogonal to its transpose, and ∘ decodes. With ∘ = ·, B becomes Schröder's second law (xy)(yx) = x. The four absorptions are (x∘y)·x = x and its three dual images, and none of them follows from B and the other three (E saturates). · is not Latin in any non-degenerate model. Non-degenerate models: 0, 0, 2, 14, ≥ 214 on 2–6 elements (Mace4, `soup.profile.all_models`; size 6 capped). |

Leaving the split theories out (post hoc), the top 6 are `8a512957`, `1ca933c1`, `87137d88`, `3078949b`,
`2dc27508` and `10c98c4b`. Two kinds recur:
- one-operation varieties written with a division: `8a512957` is a left quasigroup with extra identities, so it lies
  inside a named variety;
- absorption-type algebras without associativity: `1ca933c1`, `87137d88`, `3078949b`, plus `2dc27508` with a nearly
  free ∘.

`10c98c4b` is different, and it is the one we would show an algebraist. Its core B is a natural two-operation
condition (a groupoid orthogonal to its transpose, with the decoder as a second operation), and the search's
absorptions sit on top of it. Web searches (22 Nov 2026) found no source for B as a variety, nor for any of the six
law sets; the nearest named relatives are in the table. That is a literature check by web search, not a survey, so
`10c98c4b` stays a candidate. *Correction (22 Nov, morning):* B is prior art, the Δ-bijective algebras with their
dual operation (see the `10c98c4b` section above). The night's searches had looked only in the Latin-square
literature.

**Lean.** `lean/Duet/Cand1.lean` … `Cand10.lean` hold the smallest non-degenerate model of 10 candidates, with
proofs by `decide` that it satisfies the laws and refutes x·y = x, x·y = y, x∘y = x, x∘y = y, x·y = x∘y and
x·y = y∘x where they fail. The numbers follow the order in which certificates were made, not the rank: Cand1–5 are
the top 5 of the 62-candidate ranking, and Cand6–10 the new entries of the top 10. Each dossier names its file.
- Model JSON: `work/check/cand<i>_model.json`, written by `python -m soup.dossier lean-json --top 10` and checked by
  both evaluators.
- Generated with `python -m soup.lean_cert model --json ... --name Cand<i>`.
- `lean/check.sh` checks all 11 modules (with S10), and the axiom audit passes on 116 declarations: only `propext`,
  `Classical.choice` and `Quot.sound` appear.

The certificates are about finite models only. They show the theories are consistent and non-degenerate. They say
nothing about novelty.

Caveats:
- "Split" is proved by E, and "not split" has a finite certificate. "Not definitional" means no term of size ≤ 5
  matched on the models, or no matching term was proved in 30 s.
- The relabelling check uses the 10 named theories only. A theory can still be a known variety outside that list:
  rank 2 is one (left quasigroups with extra identities). The literature checks are web searches by the session,
  not a systematic survey.
- The 19 X1 candidates come from a run cut to 1.5 h (deviation 4). The ranking is the preregistered rubric applied
  to all 81. The first ranking, of the 62 (T5a section), is kept there as it was.
- Split theories and disguised one-operation varieties are a gap in the search's filters, not only in the ranking.
  The post hoc split scan over all T4 non-fragments shows the size of the gap (next table).

**Split scan of all T4 non-fragments (post hoc).** Command: `podman run -d -v "$PWD/work:/data" -e
SOUP_DATA=/data/t4-<arm> soup python -m soup.split --fragments 1 --jobs 1` (output
`work/t4-<arm>/split_nonfragments.json`). A first start crashed on laws with five variables, before any result was
written. Fixed, with a test, and rerun.

| T4 non-fragments | prior | noprior |
| --- | --- | --- |
| checked | 668 | 362 |
| split (E proof) | 35 | 4 |
| not split (certificate on 2 / 3 / 4 elements) | 532 (122 / 368 / 42) | 334 (32 / 233 / 69) |
| unknown (no certificate on 2–4 elements, and E derived no bridge from one-operation laws) | 101 | 24 |
| split share among the decided | 6.2% | 1.2% |
| split share, bounds with unknowns counted either way | 5.2–20.4% | 1.1–7.7% |

Among the decided, the prior arm has more split theories: 35/567 against 4/338, one-sided Fisher p = 1.2e-4. That
test is post hoc, not part of H1. 22 of the 35 split theories of the prior arm have a duality, and none of the 4 of
noprior does. A plausible reading: V(·) together with its mirror on ∘ is self-dual, so the duality prior rewards
it. Among the top 20 non-fragments by score, 1 is split in prior and 2 in noprior. T4's H1 counts fragments, so this
does not change it. It does mean that some of T4's non-fragments are not fusions at all.

## T5a: does an algebraist's profile separate named from random theories? (22 Nov 2026, night)

Preregistered (PREREGISTRATION.md, T5a). There are two analyses, because of deviation 3: the VM's OOM killer ended
3 profile children and 3 E runs during the first run, and the profile code counted a killed E run as "not
proved".

Commands:
- as run: `podman run -d -v "$PWD/work:/data" soup python -m soup.profile --set t3 --jobs 8`;
- rerun, fixed code, 4 jobs: `... python -m soup.profile --set t3 --name t3_rerun --jobs 4`;
- analysis: `python -m soup.profile --t5a` and `python -m soup.profile --t5a t3_rerun` (raw data
  `work/check/profile_t3*.json`, `work/check/t5a_report*.json`).

| feature | named (as run) | random (as run) | Holm p (as run) | named (rerun) | random (rerun) | Holm p (rerun) |
| --- | --- | --- | --- | --- | --- | --- |
| F1 Mal'cev-type term (primary, uncorrected) | 1/10 | 21/117 | 0.86 | 1/10 | 22/120 | 0.87 |
| F2 finite free algebra on 2 generators | 2/10 | 17/117 | 0.48 | 2/10 | 17/120 | 0.52 |
| **F3 convergent presentation** | **6/10** | **13/117** | **0.0022** | **6/10** | **13/120** | **0.0020** |
| F4 non-degenerate models on ≥ 3 sizes | 8/10 | 74/117 | 0.48 | 8/10 | 77/120 | 0.52 |

The rerun had no crashes and no prover errors, and there were no OOM kills during it (kernel log). Of the
127 × 4 feature values computed in both runs, one changed: a random theory's F4, from no to yes. The 3 theories that
crashed in the first run (random k = 2, 5 and 6) completed in the rerun.

- **H1 (primary, F1) is not supported.** Only the lattice has a Mal'cev-type term among the named theories: a
  majority term of size 4. 22 of the 120 random theories have one: 21 Mal'cev terms, 11 minority terms, and a few
  majority and Pixley terms. Several of these come from strong laws with very few models, such as
  group-like or affine structure over ℤ/2. Our named list has no congruence-permutable theory: the quasigroups in it
  are one-sided, and full quasigroups need three operations.
- **H3 (F3) is supported.** The named theories with a convergent presentation are the absorption pairs and the four
  one-sided quasigroups. Lattices, skew lattices and bisemilattices have none from E in 30 s. For lattices this is
  expected, since lattice theory has no finite convergent rewrite system (Freese, Ježek and Nation 1993).
  13 random theories have one.
- **H2 and H4 (F2, F4) are not supported.**
- Calibrated feature for the ranking (both analyses): **F3 only.**

Caveats:
- 10 named theories is a small sample. Several of them were picked for symmetry (T3), and F3 picks out exactly
  the absorption and quasigroup families.
- F3 depends on E's ordering and 30 s budget. "Not convergent" means none was found in that budget.
- The rerun was decided after the first result had been seen (deviation 3). The two agree on every test.

**Ranking (PREREGISTRATION.md, T5a "Use in ranking").** 62 candidates: the top 20 non-fragments by score from
each T4 arm and from the earlier runs, plus T1 and T2. No candidate is equivalent to a standard theory. 14 have F3;
they are ranked first, with ties broken by duality, then by the number of sizes with non-degenerate models, then
by score. Commands: `python -m soup.dossier candidates --sources t4-prior,t4-noprior,.`,
`python -m soup.profile --set candidates --jobs 2` (rerun from scratch after deviation 3),
`python -m soup.dossier rank` (table in `work/check/ranking.txt`).

| rank | source | key | laws | duality | non-degenerate models on 2/3/4/5 |
| --- | --- | --- | --- | --- | --- |
| 1 | earlier runs | `4dc33674` | x·(x·y) = y; (x∘y)∘y = x; x∘(x∘(x·y)) = x; ((x∘y)·y)·y = y | swap+opposite | 0 / 2 / 107 / ≥ 375 |
| 2 | T4 prior | `8a512957` | x·(y∘x) = y∘y; x·x = (y·x)∘y; x∘(x∘((y·z)∘x)) = x; ((x·(y∘z))·x)·x = x | swap+opposite | see dossier |
| 3 | T4 prior | `1ca933c1` | x·(y∘(x∘y)) = x; x∘(y·(x·y)) = x; x·((y∘x)∘y) = x; x∘((y·x)·y) = x; x·(((x·x)·y)∘z) = x; x∘(((x∘x)∘y)·z) = x | swap | see dossier |
| 4 | earlier runs | `3078949b` | x·(x·(y∘y)) = x; x·(y∘(x∘x)) = x; x∘(y·(x·x)) = x; x∘(x∘(y·y)) = x | yes | see dossier |
| 5 | earlier runs | `2dc27508` | x·(y·(x·x)) = x; ((x·x)·y)·x = x; (x∘y)·x = x·(z∘x) | yes | see dossier |

Dossiers: `work/dossiers/0N-<key>.md` (`python -m soup.dossier write --top 5`). They are candidates, not results.
The equivalence checks, the literature check and the Lean certificates are in the section above (post hoc). That
section also has the ranking after the 19 X1 candidates were added.

## T4: duality-prior search against a matched control (21–22 Nov 2026, night)

Preregistered (PREREGISTRATION.md, T4) and run unchanged at tag `t4-prereg` (`a5c60aa`):
- arms `prior` and `noprior`, each with its own data directory, under verifier V2, 2 searchers and 3 verifiers per
  arm;
- 14,400 s per arm, 21:20–01:20 UTC;
- seeds 201+ (prior) and 301+ (noprior);
- 4 workers crashed and were restarted by their supervisor, as preregistered. In prior, verifiers v1 (22:58) and
  v0 (00:09) exited on SIGABRT. In noprior, searcher s302 was killed by the VM's OOM killer at 00:00 (kernel log),
  and verifier v3 exited on SIGABRT at 00:11. Each verifier crash put its one claimed task back in the queue. No
  supervisor died. (A first version of this section said there were no crashes. The journals say otherwise.)

Commands:
- runs: `podman run -d --name soup-t4-<arm> -v "$PWD/work:/data" -e SOUP_DATA=/data/t4-<arm> -e SOUP_VERIFIER=V2
  soup python -m soup.stream.supervisor --arm <arm> --searchers 2 --verifiers 3 --seed0 <201|301> --budget 14400
  --run t4-<arm>`;
- fragment check: `podman run -d -v "$PWD/work:/data" -e SOUP_DATA=/data/t4-<arm> -e FRAG_JOBS=2 soup python -m
  soup.fragments`;
- analysis: `podman run --rm -v "$PWD/work:/data" soup python -m soup.t4_report` (raw output `work/t4_report.txt`,
  `work/t4_report.json`). The journals are in `work/t4-<arm>/journal/`.

| | prior | noprior |
| --- | --- | --- |
| theories verified | 1,050 | 441 |
| with positive score (H1 population) | 998 | 393 |
| fragments of a named theory | **330 (33.1%)** | **31 (7.9%)** |
| not fragments | 668 | 362 |
| undecided | 0 | 0 |
| fragments of lattices / skew lattices / bisemilattices | 329 / 27 / 17 | 30 / 1 / 0 |
| fragments of absorption pairs / idempotent left / right quasigroups | 16 / 11 / 10 | 1 / 1 / 0 |
| verified theories with a duality | 522 | 23 |
| claims still open at the end | 79 | 57 |
| structures added to the arm's corpus | 6,874 | 3,637 |

**H1 is supported.** Among verified theories with positive score, the share of fragments of a named theory is
higher with the prior: 330/998 against 31/393, one-sided Fisher p = 2.0e-25. No theory is undecided, so both bounds
equal the point estimate. The pilot (first session, different verifier, a control without the definitional filter)
had 64/97 against 6/59. The fragments are almost all lattice fragments: in the prior arm 295 of the 330 are
fragments of lattices only.

**Secondary: the top 10 non-fragment theories per arm, by V2 score.** None of the 20 is equivalent to another,
either up to the three dualities or by E proofs both ways. Every one is a candidate, not a result (rule 4).
The first run of `t4_report` ran 10 E processes at once, and the OOM killer ended 3 of them (deviation 3). It was
rerun with `T4R_JOBS=3`: E compared 34 pairs (those with equal model counts), none of the checks crashed, and the
table is unchanged. The first output is kept in `work/t4_report_asrun.txt`.

| # | arm | score | laws |
| --- | --- | --- | --- |
| 0 | prior | 2.167 | x·(y∘x) = y∘y; x·x = (y·x)∘y; x∘(x∘((y·z)∘x)) = x; ((x·(y∘z))·x)·x = x |
| 1 | prior | 1.773 | x·(x∘x) = x; x∘(x∘x) = x∘x; (x·y)·z = y·z; (x∘y)∘z = y∘z |
| 2 | prior | 1.722 | x·(x∘x) = x; (x·x)∘x = x; x∘((x·y)·z) = y∘y; (x∘(y∘z))·z = y·y |
| 3 | prior | 1.668 | x·(y∘(x∘y)) = x; x∘(y·(x·y)) = x; x·((y∘x)∘y) = x; x∘((y·x)·y) = x; x·(((x·x)·y)∘z) = x |
| 4 | prior | 1.659 | x·(x·x) = x; x·(y∘x) = y∘y; x·x = (y·x)∘y; x∘(x∘((y·z)∘x)) = x |
| 5 | prior | 1.599 | x·(y∘(x∘y)) = x; x∘((y·x)·z) = x; x∘(((x∘x)∘y)·z) = x |
| 6 | prior | 1.585 | x·(y∘x) = x·x; x∘(y·x) = x∘x; (x∘y)·x = x·x; (x·y)∘x = x∘x; x·(y·z) = y∘(x∘z); (x·y)·z = (x∘z)∘y |
| 7 | prior | 1.584 | the 5 laws of #3 and x∘(((x∘x)∘y)·z) = x (the swap closure of #3) |
| 8 | prior | 1.584 | x·(y∘(x∘y)) = x; x∘(y·(x·y)) = x; x·((y∘x)∘z) = x; x∘((y·x)·z) = x; x·(((x·x)·y)∘z) = x; x∘(((x∘x)∘y)·z) = x |
| 9 | prior | 1.555 | x·(x·x) = x; (x·x)·y = y·x; ((x∘(y·y))·z)∘y = y |
| 10 | noprior | 1.743 | x·(y∘(z·x)) = x; (x∘x)·(x·y) = x |
| 11 | noprior | 1.680 | (x∘x)·(y∘y) = y·x; (x·x)∘((y∘x)∘z) = x |
| 12 | noprior | 1.653 | x·y = y·x; x∘(y∘x) = x; (x·x)∘(x·y) = x |
| 13 | noprior | 1.575 | x·(x·x) = x; x∘(y·(z·x)) = x; (x∘x)∘(x·y) = y∘x |
| 14 | noprior | 1.521 | x·y = y·x; x·y = y∘(x·y); x·(y∘(z∘x)) = x |
| 15 | noprior | 1.519 | x·(x∘y) = x; (x·y)·x = (z∘y)·z |
| 16 | noprior | 1.513 | x·x = x∘x; x·(x∘x) = x; x∘(y·x) = x; (x·y)∘(y∘x) = y |
| 17 | noprior | 1.476 | x·x = x; (x∘x)·((y·x)·z) = x |
| 18 | noprior | 1.453 | x·x = x; x·(y∘x) = x; (x·y)·x = (z·x)∘x |
| 19 | noprior | 1.401 | x·y = y·x; x∘(y·(z∘x)) = x; (x·x)∘(x∘y) = x |

Caveats:
- **Throughput.** The prior arm verified 2.4 times as many theories in the same time. Its theories are often
  lattice-like, and E proves their claims quickly. The fragment share is per verified theory, so it inherits
  this, as it inherits the queue-top selection (preregistered limit).
- **Length.** The prior arm's theories are longer: 399 of its 998 have 5 or 6 laws, against 1 of 393. The duality
  closure adds the dual laws. **Post hoc**, not preregistered: the difference holds within each law count. Fragment
  shares are 30/121 against 4/111 at 2 laws (one-sided Fisher p = 2.1e-6), 77/250 against 12/194 at 3 laws
  (p = 1.5e-11) and 59/228 against 14/87 at 4 laws (p = 0.043).
- **What H1 shows.** The duality prior steers the search toward self-dual, lattice-type theories, i.e. toward
  structure people have already named. It does not show that the prior finds *unnamed* structure. The 668
  non-fragments of the prior arm, 353 of them with a duality, are where that question goes next (T5a profile,
  ranking and dossiers above).
- **Not every non-fragment is a fusion** (post hoc, section "Candidates after the ranking"). 35 of the prior arm's
  668 non-fragments and 4 of noprior's 362 are split into a ·-theory and a ∘-theory (E proof); 101 and 24 are
  undecided.
- Scores are V2 scores. The E proof length is an upper bound on proof length (preregistered limit).

## Stage-c sweep and second survivor round, clean track (21 Nov 2026, night)

Neither run uses any LLM input. The sweep finished all 32 results, with no crashes. Round 2 was stopped once its
remaining jobs were moot.

**Stage-c sweep.**
- Run: `podman run -d --name soup-sweepc -v "$PWD/work:/data" soup python -m soup.sweep_c --jobs 5`.
- Table: `podman run --rm -v "$PWD/work:/data:ro" soup python -m soup.sweep_c --summary` (raw data in
  `work/check/sweep_c.json`).
- What it does: `verify.stage_c` with `DEFAULTS` on every result that has an `unknown` or `open` claim (32
  results). E gets 2M processed clauses, and saturations are certified. Mace4 starts at the smallest size that stage
  a left unsearched and goes up to size 10. z3 gets a long run.
- Process: each result runs in its own child process. The first attempt used a shared process pool, and one dying
  worker took the pool down after 8 results (see Corrections).
- Done: 32 of 32 results (20 s to 5,095 s each, median 673 s; finished 21 Nov, about 20:55 UTC).

Survivor theories, compared with the offline LLM's refutations (table "Found offline with an LLM, machine-checked"
below):

| Theory | Claims | Our stage c | LLM's refutation | Reproduced? |
|---|---|---|---|---|
| S2 `45b1f0fb` | 1 | refuted, 7-element model | 7-element model | yes |
| S3 `4ec6760a` | 3 | refuted, 7 | 7 | yes |
| S4 `513de1ad` | 3 | refuted, 5 | 7 and 5 | yes |
| S8 `d25065b6` | 3 | refuted, 7 | 7 | yes |
| S5 `5e0dc923`, S6 `bbdd0d1c` | 3 + 3 | open; Mace4 complete to size 7 (S5 x∘x = x: 8), budget out | model on ℤ/13 | no: size 13 is beyond Mace4's 10 |
| S1 `00f017a6` | 3 | open; Mace4 complete to 9 | piecewise-linear model on ℤ | no, as expected: no finite model is known |
| S7 `cdf702b5` | 1 | open; Mace4 did not finish size 7 | infinite term model (hand proof) | no, as expected |
| S9 `e6403d7a`, S11 `f5321de4` | 3 + 3 | open; Mace4 complete to 7–8 (S9) and 10 (S11) | models on ℤ | no, as expected |
| S10 `f096b282`, S12 `f5e53602` | 3 + 3 | open; Mace4 complete to 5–6 only | none (left open) | — (round 2 below refutes 5 of the 6) |

Our stage c alone reproduces 10 of the LLM's 16 finite refutations. The other 6 (S5, S6) need 13 elements. The
models on ℤ and S7's term model are out of reach of finite search, which is what we expected. Every model found
here went into the shared corpus. On S10 and S12, Mace4 did not get past size 5–6 in its stage-c budget.

The other 20 results are not among the 12 survivor theories. Stage b's budget had left their claims undecided. Of
their 27 claims, E proves 25, each in 9–23 steps. The other 2, in `8fae253a`, are refuted by certified E
saturations.

**Second survivor round, clean track.**
- Run: `podman run -d --name soup-round2 -v "$PWD/work:/data" soup python -m soup.round2 clean --jobs 5 --secs
  1800`.
- Table: `podman run --rm -v "$PWD/work:/data:ro" soup python -m soup.round2 summary` (raw data in
  `work/check/round2_clean.json`).
- Budgets: 1,800 s per prover run; the first claim (S12 x·x = x) gets 3,600 s.
- Stopped after 22 of 32 jobs (`podman stop soup-round2`, 21 Nov, 19:58 UTC). The 10 unfinished jobs were all
  on S10 claims, which the model below settles.

| Claim | Provers (Twee, E `--auto-schedule`, Vampire casc, Vampire casc_sat) | Prover9, no weight limit | Mace4 | ℤ/n translation-invariant | Piecewise-linear on ℤ, window 3 |
|---|---|---|---|---|---|
| S12 x·x = x | nothing in 3,600 s each | stopped at 189 s: no proof, no saturation, 0 deletions | sizes 6–9: **size 6 complete, no model**; size 7 not finished in 7,200 s | none for n ≤ 8; n = 9–38 undecided (120 s per n) | none in 3,600 s |
| S12 x·x = x∘x | nothing in 1,800 s each | stopped at 134 s, same | size 6 complete, no model; size 7 not finished in 3,600 s | none for n ≤ 8; 9–23 undecided | none in 1,800 s |
| S10 x·x = x | Twee, E, Vampire casc: nothing; **Vampire casc_sat: CounterSatisfiable after 602 s (a finite model)** | stopped at 104 s, same | not run (stopped) | none for n ≤ 8; 9–23 undecided | not run (stopped) |
| S10 x·(x·x) = x | not run (stopped) | | | | |

**S10 and two S12 claims are refuted by a 10-element model.**
- Search: Vampire's casc_sat schedule (strategy `fmb+10_1_…`, finite model building at size 10). The round-2
  driver kept only the status line. A rerun with the full output (`work/check/s10_vampire_casc_sat.out`, 113 s in
  the successful strategy) printed the model.
- Check: `podman run --rm -v "$PWD/work:/data" soup python -m soup.round2 model --out
  /data/check/s10_vampire_casc_sat.out --key f096b282 --name s10`. It checks the tables with both of our evaluators
  (`core.law_vector` and the direct evaluation in `check_offline.check_finite`). Result: all five S10 axioms hold,
  x·x = x, x∘x = x and x·(x·x) = x fail, and the model is non-degenerate. The model is now in the corpus;
  tables in `work/check/s10_model.json` and in `tests/test_round2.py`.
- **Lean 4 certificate.** `lean/Duet/S10.lean` states the three non-implications over all types and proves them
  with `decide` on the tables. It checks with `-DwarningAsError=true`, and the axiom audit passes (8 declarations;
  propext, Classical.choice, Quot.sound only). Command: `podman run --rm -v "$PWD/lean:/src" -v "<compiled Mathlib
  v4.35.0 project>:/reuse:ro" soup-lean sh /src/check.sh`, 107 s.
- x·x = x fails at exactly one element: 0·0 = 0∘0 = 1.
- A model of S10 is a model of S12, so S12 ⇒ x·x = x and S12 ⇒ x∘x = x are refuted too. In this model x·x = x∘x
  holds by construction, so it says nothing about S12's third claim.
- **5 of the 6 claims the offline LLM left open are now refuted, by our own tools and without LLM input.** One
  claim is left: S12 ⇒ x·x = x∘x.
- Mace4 would not have found the model. It did not finish size 7 in 2 h, and round 2 gave it sizes 6–9 only. The
  ℤ/n family timed out at n = 9 and above. Vampire's FMB, which encodes each size as SAT, is the tool that worked.
  Stage c has no Vampire FMB; it is added after T4 as a new verifier config (V2 is preregistered).

**Follow-up runs (Block 1, 21 Nov, 20:02–21:21 UTC; outputs in `work/check/b1/`, jobs in `jobs.txt`).**
- *Do ETP Equations 437 and 3115 together imply x = x◇x?* Still open.
  - Vampire FMB from size 4 searched sizes 4–8 completely and found no model. Size 9 did not finish in 3,600 s.
    With ETP's own result for sizes 2–3, no magma with x ≠ x◇x on 8 or fewer elements satisfies both laws.
  - Vampire's casc_sat portfolio, whose FMB strategies went up to size 15, timed out at 3,600 s. Twee found no proof
    in 3,600 s.
  - E `--auto-schedule` was stopped by hand after 78 min with no result, so that T4 would run alone.
  - If the pair does imply x = x◇x, it is an order-4 one-operation synergy pair like E55 + E100, and it would
    settle S12's last claim only for x·y = x∘y.
- *Smallest S10 / S12 model with x·x ≠ x:* Vampire FMB from size 7 did not finish size 7 in 3,600 s, on either
  theory. The smallest such model still has 7–10 elements.

Caveats:
- Why Prover9 stopped early is not known, because its output was not kept. The likeliest cause is the 2,000 MB
  `max_megs` cap. None of those runs is a saturation.
- New since the LLM's round: S12 has no countermodel on 6 elements. Before, the complete search covered only sizes
  2–5. The smallest countermodel therefore has 7–10 elements; a Vampire FMB run from size 7 is going.

## T3: calibration, named vs random theories (21 Nov 2026)

Preregistered (PREREGISTRATION.md, T3, deviations 1 and 2). Run: `podman run -d --name soup-calib -v
"$PWD/work:/data" -e CALIB_JOBS=6 soup python -m soup.calib`, resumed after the crash: 69 results from the first
run, 61 from the resumed one, 130 in all. Analysis: `podman run --rm -v "$PWD/work:/data:ro" soup python -m
soup.calib_report` (raw output `work/check/calib_report_t3.txt`). Verifier V1 (z3 5.4.1, E 3.2.5).

**H1 (primary).** Named theories have a duality more often than random ones.

| | with a duality | without | one-sided Fisher p |
|---|---|---|---|
| named | 8 | 2 | |
| random, all 120 | 0 | 120 | 2.8 × 10⁻¹¹ |
| random, uniform-sampled 90 (k = 2, 3, 5) | 0 | 90 | 2.4 × 10⁻¹⁰ |

The two named theories without a duality are the idempotent left and right quasigroups: adding x·x = x
without x∘x = x breaks the swap symmetry of the one-sided quasigroup axioms. Two random theories crashed (one
at k = 5, one at k = 6), both at the 1-hour limit per theory. They count for H1, which is syntactic, and are
left out of H2. As preregistered, H1 is a sanity check of the duality prior: several named theories were
chosen because they are symmetric.

**H2 (descriptive).** Percentile of each named theory among random theories of the same size (ties count
half). The k = 6 null is model-first (deviation 1).

| theory | k | gain | max difficulty (z3) | max E steps | richness | score | dualities |
|---|---|---|---|---|---|---|---|
| lattice | 6 | 37.9 | 24.1 | 39.7 | 12.1 | 37.9 | swap |
| bisemilattice | 6 | 24.1 | 17.2 | 15.5 | 75.9 | 37.9 | all three |
| skew lattice | 6 | 37.9 | 24.1 | 39.7 | 34.5 | 41.4 | all three |
| dimonoid | 5 | 10.3 | 10.3 | 10.3 | 81.0 | 10.3 | swap+opposite |
| idempotent left quasigroup | 3 | 36.7 | 43.3 | 38.3 | 28.3 | 36.7 | – |
| idempotent right quasigroup | 3 | 40.0 | 26.7 | 38.3 | 28.3 | 36.7 | – |
| absorption pair | 2 | 50.0 | 50.0 | 61.7 | 70.0 | 50.0 | swap |
| right absorption pair | 2 | 50.0 | 50.0 | 50.0 | 70.0 | 50.0 | swap |
| left quasigroup | 2 | 25.0 | 25.0 | 25.0 | 46.7 | 25.0 | swap |
| right quasigroup | 2 | 25.0 | 25.0 | 25.0 | 46.7 | 25.0 | swap |

Every named theory sits between the 10th and 82nd percentile on every measure. On gain, difficulty and score
all ten are at or below the median of the random theories of their size. So the synergy score does not
prefer the theories people named, and if anything ranks them low; symmetry separates them, synergy does not.
That fits the first-session expectation (9th–91st percentile) and the design of T4, which tests the duality
prior, not the score, as the route to interesting theories. Random theories with positive score: 15/30 (k = 2),
24/30 (k = 3), 26/30 (k = 5), 27/30 (k = 6).

Caveats: the shared corpus grew during the run (stream runs before it, the calibration's own models during
it), so later theories saw more structures. The first 69 theories ran without memory caps. The scores are V1,
with the z3 budget-cap artifact (see Corrections); the percentile ranks of difficulty and score could move
under V2.

## Literature check (21 Nov 2026, evening)

Web and arXiv search for 2024–2026 work, done by a subagent. Each arXiv entry below was confirmed through the arXiv API
(title, authors, date); entries marked *[not verified]* rest on the subagent's reading only.

| Work | What it means here |
|---|---|
| Bolan et al., *The Equational Theories Project*, arXiv:2512.07087 (Dec 2025) | The one-operation census we build on; its countermodel methods (linear, translation-invariant, greedy) are ours for the hard cases. No two-operation census found. |
| Janota, Rawson, Schulz, *Saturations as Explicit Models in Equational Theories*, arXiv:2602.16324 (Feb 2026) | **Our A–D certificate method is published**: a saturated unit-equality clause set read as a convergent rewrite system, i.e. an explicit, possibly infinite model, emitted from Vampire and E and checkable by certified tools. `soup.confluence` is an independent implementation. Cite it; cross-checking with certified tools is open. |
| Le Floch, *Implication semilattice of 990 quadratic quasigroup equational laws*, arXiv:2603.29909 (Mar 2026) | All implications between *conjunctions* of 990 laws in three operations: the closest published analogue of a census of theories. |
| Kondylidou, Blanchette, Heule, *Tao's Equational Proof Challenge Accepted*, arXiv:2605.21200 (May 2026) | Proof minimisation (Krympa) cuts ETP proofs from 62 to 20 and 151 to 10 steps. Raw proof length (V2 difficulty) is an upper bound; noted in the T4 preregistration before the run. |
| Zhao, Wu, Yang, Miao, *Trace-Tree Magmas*, arXiv:2609.05690 (Sep 2026) | 28 order-5 Austin laws with Lean-certified infinite models; relevant to T7 (order 5). |
| Berlioz, Melliès, *The Latent Space of Equational Theories*, arXiv:2601.20759 (Jan 2026) | Laws represented by their behaviour on finite magmas, as in our law × structure matrix. |
| quadratula, https://github.com/carlok/quadratula (Sep–Oct 2026; same author as this repository; added 24 Nov 2026) | How much a complete floor of small models misses, measured on Le Floch's 990 quasigroup laws. All quasigroups of order ≤ 6 leave 94 of 1,958 class non-implications (4.8%) without a witness; those need order up to 9. It is a measured analogue of our surrogate's main limitation (structures of at most 6 elements). |
| parsimagma, https://github.com/carlok/parsimagma, doi:10.5281/zenodo.22237100 (2026; same author; added 24 Nov 2026) | On the ETP's laws, at least 411 non-implications Vampire left open have finite counterexamples on 9–32 elements, which Vampire's FMB, Mace4 and grounded Z3 miss from 11 elements up. A structured algebraic sweep (linear magmas over finite rings) finds them. This bears on our countermodel search for open claims. |
| Lean Zulip, ETP stream, topic "Search space for (EqX ∧ EqY) → EqZ" (Oct 2024 – Sep 2025; archive at https://leanprover-community.github.io/archive/stream/458659-Equational/, read 21 Nov 2026, night) | **Conjunctions of two ETP laws, the question of our census.** Tsyrklevich estimates about 785M (X, Y, Z) cases left after transitivity. In Sep 2025 Le Floch lists all conjunctions of low-order laws: 59 classes, closed under conjunction (his pairs use Equations 2–43; Equations 1–46 have order ≤ 2). Tao asks for the data in the ETP repository. No order-3 pair appears, so E55 + E100 (order 3) is not covered there. A forum thread, not a publication. |
| SAIR EQT2 solvers (arXiv:2609.00706, 2610.26467), ALPS (arXiv:2608.15979), *Learning to Disprove* (arXiv:2603.19514) | LLM-assisted work on equational implication; all keep the LLM out of verification, as our rule 6 does. |
| Leech, *Noncommutative Lattices* (2020), Thm 1.3.4, citing Laslo–Cozac 1998 *[not verified]* | Which order-2 absorption pairs force idempotence is classified; our absorption calibration is a special case: reproduced, not found. |
| CASC-J13 (2026) rules and TPTP v10.0.0 *[not verified]* | Unit-equality division takes provable problems only; infinite-only non-implications (A–D, S1, S9, S11) fit the FNT division, which accepts saturations. Submission is by contacting the TPTP developers. |

Checked by us against the ETP data (`data/equations.txt`, `2024-11-10-outcomes.json`) and our evaluator:

- With x·y = x∘y, S12 collapses to E437 and E3115. Each has non-idempotent models (2 on 2 elements, 48 on
  3), but no 2- or 3-element non-idempotent magma satisfies both. ETP: neither implies E3 (x = x◇x), and
  neither implies the other.
- S5/S6 collapses to E43 ∧ E48, and E48 alone implies E3. So any countermodel needs · ≠ ∘, as the 13-element
  one has. T1's second law collapses to E2927, which alone implies E3.
- **T2 collapses to E55 ∧ E100.** ETP: neither alone implies E3. Together they do: E proves it in 10 steps,
  Twee in 3. E100 alone saturates; for E55 alone E gives up, and ETP records the non-implication. This is a
  one-operation pair with synergy, which ETP does not test because it does not consider conjunctions. Not
  found in the literature; the search was by formula strings, which is weak evidence, so this is not a claim
  of novelty.

No prior appearance was found for S12, S5/S6, T1 or T2 (formula-string search; weak evidence).
Prover versions: E 3.2.5 is the latest official release, but development tags reach E 3.5.11, and CASC-J13
ran E 3.5.1; Vampire 5.1.0, Twee 2.7.1 and LADR-2026-8A are current.

## Found offline with an LLM, machine-checked (21 Nov 2026, evening)

An external LLM got `prompts/survivors.md` (the 32 survivor claims) outside the repository. Its bundle lives in
`$OFFLINE/survivors-external01-2026-11-21/` (a scratch directory outside the repository). Nothing from it entered `work/results`, the corpus or the
archive. Check: `tar -C <bundle> -cf - S*.md | podman run -i --rm -v "$PWD/work:/data:ro" soup python -m
soup.check_offline > <bundle>/check.jsonl`. Axioms and claims come from our `work/results`; only the
tables, the hand-transcribed ℤ formulas and the lemma statements come from the bundle.

| Theory (key) | Claims | Evidence | Our check |
|---|---|---|---|
| S2 `45b1f0fb` | 1 refuted | finite model, 7 elements | `law_vector` + direct evaluation: axioms hold, claim fails, non-degenerate |
| S3 `4ec6760a` | 3 refuted | finite model, 7 | same |
| S4 `513de1ad` | 3 refuted | finite models, 7 and 5 | same (our stage a had left sizes 5–6 unsearched) |
| S5 `5e0dc923`, S6 `bbdd0d1c` | 3 + 3 refuted | finite model on ℤ/13, translation-invariant, commutative | same |
| S8 `d25065b6` | 3 refuted | finite model, 7 | same |
| S1 `00f017a6`, S9 `e6403d7a` | 3 + 3 refuted | piecewise-linear model on ℤ | every axiom proved for all integers by z3 (linear integer arithmetic); claims fail at 0 |
| S11 `f5321de4` | 3 refuted | max/min off the diagonal, x·x = x+1, x∘x = x−1, on ℤ | same |
| S7 `cdf702b5` | 1 refuted | infinite term model with an "anchor" map | **not certified**: hand proof (read, checked step by step), reimplemented from the prose and sampled (≈ 900 elements, 200k axiom triples, 0 failures) |
| S10 `f096b282`, S12 `f5e53602` | 6 open | lemma chains only | E proves all 39 lemmas of the bundle from the axioms |

So 25 of the 32 survivor claims are refuted with a machine check (16 by finite models, 9 by models on ℤ
proved over ℤ). One more (S7) is refuted by a hand proof that has been sampled but not certified. Six remain
open. *Update (21 Nov, night):* our own round 2, with no LLM input, refutes five of the six with a 10-element
model of S10 found by Vampire's finite model builder (section above). The only claim still open is S12 ⇒ x·x = x∘x.
Counting both sources: 30 of 32 refuted with a machine check, S7 by a sampled hand proof, 1 open. Caveat: the 32 come from the three short test runs above (`test10`, `fix5`, `e10`: about 25 minutes of
streaming, 354 verified theories) and only from queue-top theories, a small, selected sample. The share of
false claims describes this sample, not the search. The finite-model share says something about our pipeline: 16 survivors had countermodels of size 5, 7
or 13 that our search never reached (see the corrections below).

## Corrections and fixes (21 Nov 2026, evening)

Found while reviewing the code and the offline results; each fix has a test (`tests/test_fixes.py`,
`tests/test_check_offline.py`, `tests/test_families.py`; 40 + 1 tests pass in the container).

- **Survivor coverage was overstated.** z3 ran out of budget at size 6 (or 5 and 6) in stage a for 9 of the
  12 survivor theories, and none reached stage c, so Mace4 never ran on them. Stage c also started Mace4 at 7
  regardless. Now it starts at the smallest size stage a left unsearched.
- **OOM kills.** The kernel log of the Podman VM shows 4 Vampire processes of the open-claim sweep killed at
  2–4.4 GB, and the T3 worker killed at 5.9 GB. E, Vampire, Twee, Prover9 and Mace4 now run under a 2 GB cap
  (`SOUP_PROVER_MEMORY_MB`). Prover9's and Mace4's own defaults (200 / 500 MB) had silently limited earlier runs.
- **Prover9 "saturation" was unsound.** `prove_prover9` reported every empty set of support as
  countersatisfiable, but Prover9 deletes clauses over its default `max_weight`. On S12 it deleted 8,216 of
  8,561 generated clauses. An empty sos now counts only with zero deletions. A–D re-checked: zero deletions,
  so the "Prover9 agrees on A–D" line below stands.
- **Stage b took E saturations without a certificate**, although the paper says every refutation carries one.
  DEFAULTS now runs `soup.confluence` on each saturation (`certificate` field; status
  `false (E saturation, uncertified)` when the check fails). T3 keeps the frozen verifier `V1`, without it.
- **Score artifact.** A claim that E proved but z3 did not got difficulty = log of z3's budget. 14 of 983
  proved claims; the top two leaderboard theories (`d5584040`, `17b2a537`) score entirely from it. T4 uses
  the preregistered V2 (difficulty = E proof steps / 10). Post-hoc comparison: `python -m soup.rescore`
  (641 older proved claims have no E steps and get the floor, so it is only indicative).
- **The first stage-c sweep repeated a pitfall already on record.** It used one `ProcessPoolExecutor`. One
  worker died (the kernel log shows no OOM kill), and the broken pool turned the other 24 jobs into errors after 8
  results. `sweep_c` now runs one child process per result, records a crash without touching the result file, and
  skips results already swept on a rerun (commit `6372256`). The 8 finished records are kept.
- **Mutation bug.** The remove-a-law mutation removed a random number of laws, not one.
- **Fragment check was biased toward "not a fragment"** (z3 giving up counted as invalid). It is now
  three-valued (valid / invalid / undecided) over all 10 named theories of T3.
- **ETP lookup** (data/2024-11-10-outcomes.json of the Equational Theories Project). The one-operation
  specialisation of S12 (x·y = x∘y) has the laws Equation 437, `x = x◇(y◇(y◇(x◇y)))`, and Equation 3115,
  `x = (((y◇x)◇y)◇y)◇x`. ETP: neither implies x = x◇x, and neither implies the other. ETP says nothing about
  the pair, so the one-operation route to an S12 countermodel stays open.

## Open-claim sweep (21 Nov 2026)

All 59 claims open in `work/results/` (52 of them verified before E was in the pipeline), re-checked with
`python -m soup.sweep_open` (E 2M processed clauses / 300 s; saturations certified by `soup.confluence`;
Vampire cross-check), then Vampire 300 s with `-sa discount` and with the default strategy on the rest.

| Outcome | Claims |
| --- | --- |
| proved (E and Vampire) | 25 |
| refuted, certified convergent system (infinite countermodel), Vampire agrees | 2 |
| open after E and Vampire | 32 (12 theories), listed in `work/journal/survivors.md` |

Two E runs were labelled "error": E's CPU limit (exit 8) under load, now reported as unknown.
Every one of the 32 open claims is one of x·x = x, x∘x = x, x·x = x∘x, x·(x·x) = x, x·(x∘y) = x, x·(y·x) = x.

## T2: E 3.2.5 (21 Nov 2026)

E 3.2.5 built from the sha256-pinned source tarball (3.5.x tags were 1–12 days old: not pinned).
Command: `podman run --rm -v "$PWD/work:/data" soup python -m soup.t2_smoke --jobs 10 --cpu 300 --limit 2000000`
(output `work/check/t2_smoke_e.json`). E options: `--auto`, processed-clause budget, proof object.

| Case | E result | proof steps | processed clauses | z3 (earlier) |
| --- | --- | --- | --- | --- |
| absorption ⇒ x·x = x | proved | 9 | 7 | effort 494 |
| T1 ⇒ x·x = x / x·x = x∘x | proved | 10 / 11 | 5 / 8 | 134,513 |
| T2 ⇒ x·x = x / x·x = x∘x | proved | 11 / 11 | 6 / 8 | 11,827 |
| McKenzie basis ⇒ x·y = y·x | proved | 21 | 83 | 8.5M (328 s) |
| A, B, C, D ⇒ x·x = x | CounterSatisfiable | – | 6, 6, 10, 4 | unknown |

- Soundness control: 22 claims refuted earlier by finite countermodels: E proves 0, saturates 5.
- Cross-check on 641 claims z3 proved: E proves 640 (misses one `x · x = x ∘ x` at 50k clauses).
  Spearman z3 effort vs E proof steps 0.365, vs E processed clauses 0.338; E steps median 11, max 27.
- **A–D refuted.** Same verdict under `--auto`, `-tLPO4 -Garity -Ginvfreq`, `-tLPO4 -Gunary_first`.
  Independent certificate (`python -m soup.confluence`, output `work/check/confluence_AD.txt`): E's saturated
  sets give convergent systems of 5, 5, 5, 3 rules (10, 10, 11, 5 critical pairs, all joinable), axioms
  joinable, x·x and x with different normal forms. Countermodels are infinite (term algebra modulo the
  rules). Caveat: one prover found the rule sets; correctness rests on the checker (tested in
  `tests/test_confluence.py`).
- **Second prover agrees.** Vampire 5.1.0 (source build, commit 7b2f410e, without z3): A–D CounterSatisfiable
  under the default strategy and under `-sa discount`; absorption, T1, T2 and McKenzie proved
  (`tests/test_named.py::test_vampire_agrees_with_e_on_reference_and_A_to_D`).
- **Third prover agrees.** Prover9 2026-8A: A–D end with an empty set of support (saturation) in ≈ 0.01 s each
  (`work/check/mace4_AD.txt`).
- Mace4 2026-8A on A–D, goal x·x = x, 900 s each, 4 in parallel: no countermodel; sizes fully searched
  7 (A), 8 (B), 6 (C), 8 (D) (`work/check/mace4_AD_sizes.txt`). Not better than the earlier z3 grounding
  (8 for A, 7 for C). Consistent with the countermodels being infinite. Stage c now runs Mace4 on sizes 7–10
  for 300 s; in practice expect it to finish size 7 only on 3-law theories like these.
- Correction: Prover9/Mace4 is maintained (github.com/AlgorithmicTruth/Prover9, release LADR-2026-8A,
  August 2026, GPL-2.0). My earlier note that LADR was unmaintained since 2009 was wrong.
- E is now in the verifier: stage b runs E first (saturation ⇒ claim false), stage c runs E before the
  size-7/8 model search. Difficulty is still z3 effort; E steps are recorded as `e_steps`.

## T1 follow-up runs (21 Nov 2026)

| Run | Change | Verified | Notes |
| --- | --- | --- | --- |
| `fix5` (300 s) | push gate, z3 memory cap 1.5 GB, grounding cap 60k, interruptible stop | 6 | every verifier took a stage-c task (5+ min each): fixed by capping stage c to verifiers/4 |
| `e10` (600 s) | + E in stages b/c, stage-c cap, retire only idle verifiers | 119 (115 positive) | 8 claims refuted by E saturation in stage b; shutdown 10 s after budget (was 135 s); peak total PSS 9.0 GB, max one process 1.7 GB |

Commands: `podman run --rm -v "$PWD/work:/data" soup bash run.sh stream --budget 300 --run fix5 --rebalance 60`,
`... --budget 600 --run e10`. Top scores are all theories forcing x·x = x, x∘x = x, x·x = x∘x: the score
saturates on idempotence.

## T1: 10-minute streaming test run (21 Nov 2026, run `test10`)

Command: `podman run --rm -v "$PWD/work:/data" soup bash run.sh stream --budget 600 --run test10`
(3 searchers seeds 101–103, arm prior, 8 verifiers, 11 cores, z3 5.4.1). Sources: `work/journal/journal.md`,
`work/logs/stats.jsonl` (37 lines for this run), `work/check/leaderboard_test10.md`.

| Quantity | Value |
| --- | --- |
| Wall time | 735 s (budget 600 s + 135 s waiting for verifiers stuck inside z3 calls, then SIGKILL) |
| Theories verified (stages a+b) | 231 (218 positive score); 1 finished stage c, 26 waiting in the stage-c lane |
| Claims still open after b | 50 (in 28 theories) |
| Surrogate evaluations | 851,670 (≈ 800/s per searcher) |
| Structures added to the corpus | 1,897 |
| Pushed to the queue / dropped by the 1,500 cap | 6,400 seen / 4,898 dropped |
| Rebalancing | one move (searcher → verifier at 2:11); then 0 competitive items, but the stage-c backlog blocked the move back |
| Top score | 2.448: x·(y∘y) = y·x & (x∘(y∘z))·y = y (forces x·x = x, x∘x = x, x·x = x∘x); not yet checked against named theories |

Memory per process (stats line at 308 s, from `/proc/<pid>/smaps_rollup` and `/proc/<pid>/smaps`):

| Process | RSS MB | PSS MB | private MB | matrix RSS / PSS MB |
| --- | --- | --- | --- | --- |
| searcher | 529–533 | 291–295 | 261–265 | 213 / 25 |
| verifier (typical) | 600–980 | 330–710 | 290–680 | 211 / 24 |
| verifier v6 (stage b) | 2,341 | 2,069 | 2,035 | 212 / 25 |

The mmapped matrices (213 MB) are shared: each process is charged ≈ 25 MB of them. A searcher now costs
≈ 290 MB PSS against ≈ 750 MB per process before T0. Total PSS peaked at ≈ 7.2 GB of the 12 GB VM.

Caveats and problems found:
- Searchers produce candidates ~30× faster than verifiers consume them; priority order plus the cap means
  low-cheap-score theories are never verified (a selection effect to state in T4).
- Groundings at size 6 for laws with 5–6 variables can take > 2 GB in one verifier. Needs a memory guard
  before an 11-process multi-hour run.
- One stage-c verifier is not enough (1 done in 10 min).
- Difficulty is still z3 effort; prover proof length comes with T2.

## T0: repo hygiene (21 Nov 2026)

| Check | Result | Command |
| --- | --- | --- |
| pytest in the container | 17 passed in 4.6 s | `podman run --rm -v "$PWD/work:/data" soup bash run.sh test -v` (output: `work/check/pytest.txt`) |
| Matrix rebuild with the refactored code vs the original code | byte-identical: meta.pkl `b86e9c11…0261`, M_law_major `e5b0ae54…8d52`, M_probe_major `72b1057d…b3a` | `bash run.sh matrix`, then `cd work && shasum -a 256 -c ../tests/matrix.sha256` |
| Law order vs the cloud results | all verified theories in `loopdual_31.pkl` and `loop_3.pkl` render the same law strings | `tests/test_matrix.py` |
| z3 on aarch64 | z3-solver 5.4.1.0 wheel exists; absorption effort = 494, same as the cloud | `tests/test_named.py` |
| Matrix build time | 155 s on 11 cores (was 8.5 min on 2) | `bash run.sh matrix` |

Caveat: the reference hashes come from the original code run on this Mac (`work/check/orig`), because no
`meta.pkl` was kept from the cloud. Agreement with the cloud is checked through law order only.
