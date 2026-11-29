# The review of bd131ec and a correspondent's reply: verdicts, drafts and one plan (29 Nov 2026)

**Status, 29 Nov 2026, 11:00 UTC.** The user approved the plan below (phases 0–4, X13 deferred).
- **Phase 0** is done: REPORT, "Review of bd131ec", and the front matter.
- **The drafts** are in PREREGISTRATION.md, "Review of bd131ec", with three changes listed there:
  - no quandles on Held's list (R2 has them);
  - dense 6-law fragments instead of bases;
  - R1's 13 entries as the calibration set.
- **The correspondent** is Wenlin Zhang (AlyciaBHZ), named with the user's OK.

Everything is post hoc and stays out of the search (rule 6). Nothing runs beside a stream run, and none is planned.

**Inputs:**
- an external review of bd131ec (12 items), user-forwarded;
- a correspondent's reply on `de0c0cf3` and `3818b88f`, which says the result came from their own system;
- the follow-up offered after C3: re-mark the level-7 candidates against commutator and Lie-ring models.

**Checks:** `notes/review_bd131ec_checks.py` (`.out`), read-only on `work/`, image `soup:fn`, about 3 min. The
other verdicts come from reading code and files, with paths given in each row.

**Labels:** Sel, Sep, Mark, Held, Gap, Det, SCV and Blind. None of them appears in PREREGISTRATION.md, REPORT.md or
`notes/prereg_draft_BC.md`. Letter-and-number labels (K3, G2, D1–D5, M3, J13) are already in use.

## Verdicts on the review

| # | Claim | Verdict | Evidence | Cost | Proposal |
|---|---|---|---|---|---|
| 1 | Front matter is behind the results | **holds**, with two corrections | Paper, README and intro were last edited 27 Nov (279157e), `docs/motivation.md` on 25 Nov, `lean/README.md` on 21 Nov. Correction 1: paper l. 192's "catalogue of 13 … fixed in advance" is R1 as preregistered and is right; only Limitations (l. 262) is stale, since there are now 15 entries (`catalogue.py`; 2 post hoc g-dimonoid entries) plus R2's 12. Correction 2: the README's "Next" already names V8 (l. 132); it predates fusion7 and the review. The rest holds: `novelty.py:129` (`SIZES >= 3`), `tab:nine` and STYLE's "the nine", intro dated 26 Nov, README l. 121 (79/9) beside the funnel (78/11), motivation's 7,476 against 11,908 with its table ending at X7, lean/README listing S10 only (lean/Duet has 23 Cand modules plus A9295908, T55cb2c91 and Delta), `\pending` defined (l. 12) and never used | 2–3 h, docs | Phase 0 |
| 2 | Put C3, R2 and Boolean models beside the eleven | **holds** | Recomputed on all 256 two-element pairs: 1f430506 and 1238c063 (~x&y, x&y); bc43fd42, d0e963d9 and d14ced44 (x&~y, ~x&y); de0c0cf3 and 3818b88f (x^y, x\|y); each also has its De Morgan dual. 55cb2c91, 1d0a5211, 742cc445 and 97a7dfcf have only degenerate 2-element models (1, 1, 1, 2). So 7 + 4, in 7 groups. REPORT "N2" confirms all 462 E-proved claims (Vampire 457, Twee 5) | 1 h; within the page budget | Phase 0 |
| 3 | Dedupe calls a pair unknown without a model search | **holds** | Isomorphism counts (`profile_candidates.json`) are invariant under the 8 relabellings. 55cb2c91 against 1d0a5211: 6 against 8 on 3 elements. 1f430506 against 1238c063: equal on 2–3, capped on 4, but the memo's labelled 4-element counts differ (3,641,632 against 3,643,552). Level 5's lower end, recomputed with `dedupe.classes_of`: **257 → 259**. The other four unknown pairs agree on every size 2–5 (complete counts). The review's labelled 31 and 43 were not rechecked; the isomorphism counts are enough | about 30 min with 3 jobs | Sep |
| 4 | C3's interval ignores clustering | **holds** | Hits per structure: commutator 3/10, Lie 2/5, the other five 0/10, so 2 of 7 structures leak. Bootstrap over structures (10,000 resamples, seed 0): **0.000–0.171**; 9.8% of resamples have rate 0 | 15 min, text | Phase 0; more structures go into Held |
| 5 | Blind test of level 8 | premise **holds**, design **half right** | Level 7 does not separate (C3), and level 8 has no measured error rate. But the close look is done by an AI agent with web access, and the repository is public: `notes/fn_gate.out` lists the five fragments' laws. The test therefore needs equivalent bases found by E, not the laws as written, plus renamed symbols and a check of the transcript afterwards | 9 theories × 1–2 h of agent time | Blind |
| 6 | A graded gap instead of R2's fragment mark | premise **holds**, one claim **half right** | R2: 79 of 120 random theories are fragments. L2(T) is exact, since all 256 two-element pairs are base probes. Every gap law is certified non-implied by a corpus model. But an empty gap only means that the corpus has no model separating T from the variety its 2-element models generate (to order 4). It is an identification only once E proves each L2 law from T. The 1f430506 example (342 / 87 / 3 of 1,491) was not rechecked | 6–8 h (calibration plus 316 candidates, E in the closure step) | Gap |
| 7 | C3 on varieties, with a held-out list | **holds** | C3's own caveat says it measures fragments. The held-out list matters most for Mark below: adding commutator and Lie models because of C3 and then measuring on C3's structures would tune the gate on its test set | about 12 h, as C3 | Held; the score comparison goes in Phase 0 |
| 8 | Promote B2; settle what SC means | numbers **hold**; promotion agreed | REPORT "Free": 8 of 13 catalogue entries, 13 of 118 random theories (p 9.2e-5), and N2's level 7 never has H = 0. The determined/non-determined split was chosen after reading (REPORT l. 135), so it needs a fresh sample. SC belongs to a presentation (REPORT "SC", 3818b88f) | Det about 5 h, SCV about 3 h | Det, SCV |
| 9 | No scaled run before the gate is calibrated | premises **hold** | X11: the push gate stalls the verifiers. X12: Y4 fails. C3: level-7 marks do not separate. fusion7 is fusion6 with a rolling rescore. X13 measures cost and diversity, not identification | 0 | X13 deferred (your call) |
| 10 | Aim a run at "∘ determined by · but not a short term" | idea; **not now** | The catalogue has the determined property (8 of 13), and so do quasigroup divisions, which V4 already screens. A descriptor that looks for what named theories look like is what the duality prior did (T4: rediscovery) | a run of 8 h or more, plus a verifier change | backlog, only if Det replicates |
| 11 | A sharper question for specialists | **holds** | Item 2's models give exact set readings: (y∖x, ∩) for 1f430506 and 1238c063; (x∖y, y∖x) for bc43fd42, d0e963d9 and d14ced44; (△, ∪) for de0c0cf3 and 3818b88f. Leads to check: subtraction algebras (Schein), implication algebras (Abbott), generalized Boolean algebras. "Weakening by these laws" needs Gap's laws | 1 h of literature, plus drafts outside the repo | Phase 4 |
| 12 | The data needed to recompute is missing | **holds** | `git ls-files work/check`: 9 files; `.gitignore:14` ignores `work/check/*`. Paper l. 272: "code, data, preregistrations and every number … are at" the repository. Sizes: the check JSONs without the old `orig/` and `smoke/` dirs are about 20 MB, `work/*/results` 47 MB (11,671 files), the corpora 2.9 GB (which the model filters need) | 1 h | your decision: a release with checksums, or change the sentence |

## The correspondent's reply (label Sel)

**Claim.** Fix the TS-quasigroup and write de0c0cf3's ∘ reversed. In each row, the selector is constant on the orbits
of y ↦ x·y, and the orbit containing x takes the value x. That leaves k = n(n−1)/2 free choices on an n-element
base. 3818b88f's extra law fixes one more choice for each of the m non-idempotent elements. So the counts on a fixed
labelled base are n^k and n^(k−m), and they coincide exactly when the base is idempotent.

**Verdict: holds.**
- Counted from the laws (union-find over the cells of ∘), on every labelled TSQ with n ≤ 6 (2, 3, 16, 30 and 480
  bases): no base differs from n^k or n^(k−m).
- The sums reproduce the memo's counts: 4, 81, 65,536 and 2, 29, 1,024.
- On 5 and 6 elements, de0c0cf3 has 292,968,750 and 225,688,792,596,480 operations; 3818b88f has 468,750 and
  524,846,407,680.
- Why k does not depend on the base: in a TSQ, x·y = y holds exactly when x = y·y, so the rows have n fixed points in
  all and n(n+1)/2 orbits, and n of those orbits contain their row's index.

**Scope.**
- The memo already had the reading ("for each y, an arbitrary function on the pairs {x, x·y}"). The reply adds the
  closed formula and the m correction.
- It is not an identification: the reply says there is no standard name for the expansion. Level 8 stays at 11.

**Reference.**
- Raines and Rodger, "Embedding partial extended triple systems and totally symmetric quasigroups", Discrete Math.
  176 (1997) 211–222, doi:10.1016/S0012-365X(96)00297-X.
- Crossref confirms the title, volume and pages.
- It covers background on the TS-quasigroup, not the second operation. Cite it in the memo.

**Rule 6.** The reply says the result came from the correspondent's system. It is treated like an offline bundle: it
counts only after the machine check above, and REPORT credits it as correspondence, machine-checked. The
correspondent's name goes into this public repository only with the user's OK. The service the reply advertises was
not opened, and nothing was submitted to it.

## Drafts (preregistration text, not approved)

### Sep: a model search before "unknown" (review item 3)
- **Procedure.** For each pair soup.dedupe leaves unknown, in each direction and for each relabelling the corpus
  filter passed: Mace4 with sizes 2–6, then Vampire FMB, on A ∪ {¬ℓ} for each law ℓ of B. Each run gets 60 s.
- **Outcome.** A model separates the pair, and the model is re-checked with `law_vector`. Otherwise the pair stays
  unknown.
- **Use.** A step of N3's level 5. N2 stays as computed. REPORT shows N2's 257–262 beside the corrected range.
- **Budget:** 2 h.

### Mark: commutator and Lie-ring models (the C3 follow-up)
- **Models.** Fixed in advance:
  - the non-abelian groups of order ≤ 12 (S₃, D₄, Q₈, D₅, A₄, D₆, Dic₃), as (xy, x⁻¹y⁻¹xy);
  - the Lie rings (x + y, [x, y]):
    - the non-abelian 2-dimensional algebra over 𝔽₂, 𝔽₃ and 𝔽₅;
    - the Heisenberg algebra over 𝔽₂ and 𝔽₃;
    - sl₂ over 𝔽₃.
- **Procedure.** Each of N2's 77 level-7 theories and the 11 level-8 theories is evaluated on every model under the 8
  relabellings, counting only non-degenerate models. The evaluator handles T's own laws only (≤ 6), so 27 elements
  are within reach. Every hit is re-checked with `law_vector`.
- **Outcome.** How many keep "no classical model". A hit is a lead to a fragment, not an identification (R2's lesson).
- **Use.** A candidate key for N3, which is preregistered on its own. Held's list is fixed before Mark runs.
- **Budget:** 2 h.

### Held: a held-out list, then C3 on varieties (review item 7)
- **The list,** fixed and committed before Mark or Gap runs. These are structures in no catalogue, not in R2's
  library and not among C3's seven: Jordan rings (x + y, xy + yx) over 𝔽₃ and 𝔽₅; left-symmetric (pre-Lie) rings;
  Novikov rings; MV-algebras (⊕, ⊙); quandles with the inverse operation; groups with conjugation (xy, x⁻¹yx).
  Whether a structure goes into the run is decided only by whether its axioms are equational in the term pair.
- **Procedure.** As C3 (deviation 18), with two changes:
  - **Varieties as well as fragments.** Per structure, the order-4 laws true in it (E then Vampire, as in C3). Then up
    to 10 bases of at most 6 laws that imply the rest; E proves each consequence, 30 s per law. A structure with no
    such base gets the 10 six-law subsets with the largest corpus-implied closure.
  - **The gate is the one in force after Mark,** so the rate measures the corrected gate on structures it was not
    tuned on.
- **Outcome.** Level-7 rate per structure and over structures (bootstrap over structures, as in item 4), with
  fragments and varieties counted separately.
- **Budget:** 12 h, nothing beside.

### Gap: distance to the variety of the 2-element models (review item 6)
- **Definition.** L2(T) = the order-≤4 laws true in every 2-element model of T. gap(T) = L2(T) minus the laws true in
  every union-corpus model of T. Reported per theory:
  - |gap|;
  - a greedy cover: the fewest gap laws that, added to T, make E prove the rest, 30 s per law;
  - the 3-element model-count ratio T : T + cover.
- **Calibration first.** The 15 catalogue entries against T3's 120 random theories. Separation criterion: Mann–Whitney
  on |gap|, p < 0.01. Only if it separates does Gap become an N3 key, preregistered on its own.
- **Empty gap.** Reported as "no corpus model separates T from HSP(2-element models)", never as an identification,
  until E proves each L2 law from T.
- **Budget:** 8 h, 3 jobs.

### Det: B2's Padoa test on a fresh random sample (review item 8)
- **Test.** B2 as drafted in `notes/prereg_draft_BC.md`: an exhaustive-model filter on n ≤ 3, then E 120 s and
  Vampire 120 s on the doubled theory.
- **Samples:**
  - the catalogue's 15 entries;
  - 120 new random theories, made by T3's generator with seed 2911 (not T3's), with the same sizes;
  - N2's 77 at level 7.
- **Hypothesis,** stated before computing: the catalogue has the determined property more often than random
  (two-sided Fisher test, p < 0.01). If it holds, the "Free" finding is replicated, and "determined" becomes an N3
  key preregistered on its own.
- **Budget:** 5 h.

### SCV: SC as a property of the variety (review item 8)
- **Procedure.** For each theory, look for an SC presentation among its corpus-implied laws of order ≤ 4, at most 6
  laws, then E both ways. Classify the catalogue, T3's 120 random theories and N2's level 6.
- **The reading, fixed now.** Suppose catalogue entries are mostly determined and rarely SC, while N2's candidates
  are often SC. Then "∘ is a free cell-wise choice over ·" is reported as a candidate disguise class, like split, and
  not as a family of finds. Otherwise SC is reported as descriptive only.
- **Budget:** 3 h.

### Blind: an error rate for level 8 (review item 5)
- **The set,** built by a script, so that the studier sees only laws:
  - C3's five level-7 fragments (3 from groups with the commutator, 2 from Lie rings);
  - `a9295908` and `71fd2cc6`;
  - two unstudied level-7 theories, drawn by seed from N2's order.

  Each is given as an E-proved equivalent basis, never as written, relabelled by seed, with the symbols renamed.
- **The studier.** A fresh agent, given the close-look template of CLAUDE.md (E for structure, a plain reading,
  models, a literature search, Lean if needed). It has web access and is told to stay off this repository, and every
  transcript is searched afterwards for the repository's address. It uses the offline protocol of
  `prompts/README.md`, outside the repository and outside `work/`.
- **Threshold,** fixed now: an identification counts only if E proves the stated equivalence or fragment relation.
  - The procedure passes if it identifies at least 5 of the 7 known theories.
  - Any "identified" among the two unstudied ones is checked the same way.
- **Budget:** 9 studies, at most 2 h each. Token-heavy.

## The merged plan

**Phase 0: corrections and docs** (no new computation beyond the checks above; about half a day).
- **REPORT section "Review of bd131ec"** with:
  - the verdict table;
  - level 5 at 259–262 beside N2's 257–262;
  - C3 per structure, with the bootstrap 0–17%;
  - the 7 + 4 Boolean split;
  - Sel, checked;
  - and, for item 7, a few minutes of reading: where the five level-7 fragments' scores fall against each run's
    top-20 cut.
- **Memo update.** `notes/de0c0cf3.md` gets the count formula and the Raines–Rodger reference.
- **Front matter** (items 1 and 2):
  - paper: Table 2's Boolean column, "eleven in seven groups", N2 beside N1, the C3/R2 sentence (what it displaces is
    stated, STYLE rule 4), Limitations with 15 + R2, and the label renamed;
  - STYLE, intro, README, motivation, lean/README and tex/README;
  - the page count stays at 7 or fewer.
- **Data** (item 12): your choice of route (below).

**Phase 1: preregister, then the cheap measurements** (about one day of CPU at ≤ 3–4 prover jobs).
1. Commit Held's list.
2. Run Mark, then Sep.
3. Run Gap (calibration first), then Det and SCV.

Each outcome goes into REPORT, and N3 is preregistered from whichever keys separate.

**Phase 2: Blind.** It is the measurement the abstract rests on. It needs only E for the bases, so it can run
alongside Phase 1, as long as it stays inside the job budget.

**Phase 3: Held** (12 h): the corrected gate's rate on structures it was not tuned on.

**Phase 4: outreach.**
- Item 11's question, phrased with Gap's laws.
- A reply to the correspondent with Sel's check.

Both are drafts outside the repository; nothing is sent.

**Deferred:**
- X13 (item 9);
- the determined descriptor (item 10, only if Det replicates);
- C2, B4–B6 and C1 as before. Item 9 puts B6 ahead of any run.
