# Lean certificates

Lean 4 proofs of results that the pipeline reports. The layout follows `curve-symmetry-lean`: compiled Mathlib is
reused from an existing Lake project, Lake is never run, and nothing is fetched at check time.

| Module | Statement | Proof |
|---|---|---|
| `Duet/S10.lean` | The theory S10 (five laws) has a 10-element model; S10 implies none of `x·x = x`, `x∘x = x`, `x·(x·x) = x`, stated over all types | `decide` on the tables |
| `Duet/Cand1.lean` … `Duet/Cand23.lean` | For each of 23 candidates: its smallest non-degenerate model (3 or 4 elements, from `work/check/profile_candidates.json`) satisfies the theory, and the theory implies none of the six degenerate laws `x·y = x`, `x·y = y`, `x∘y = x`, `x∘y = y`, `x·y = x∘y`, `x·y = y∘x` (Cand1 and Cand2: five) | `decide` on the tables (packed `Nat` literals from 24 Nov) |
| `Duet/A9295908.lean` | Candidate `a9295908`: T is equivalent to its form C (`T_iff_C`); with · = ∧ and x∘y = (y→x)→y every generalized Heyting algebra is a model (`heyting_model`); a 3-element model where · is not associative (`not_assoc`) | general proofs; `decide` only for the 3-element model |
| `Duet/T55cb2c91.lean` | Candidate `55cb2c91`: its form C implies T (`C_implies_T`), and the ·-reducts of C are exactly the operations of `Reduct` (`reduct_iff`) | general proofs, for every type, written by hand |
| `Duet/Delta.lean` | The core of `10c98c4b`: Δ-bijective pairs (prior art: Rump; Bonatto, Kinyon, Stanovský, Vojtěchovský; Dehornoy), the absorption laws under it, squares injective, commutativity only on the diagonal | general proofs, no `decide` |
| `Duet/FiniteOnly.lean` | Three pairs of laws from the census whose goals hold in every finite model and fail in an infinite one: the tree models of Wenlin Zhang and Haobo Ma (ChronoAI; by email, Dec 2026), and two models on ℕ with x + y and \|x − y\| | general proofs, no `decide` on tables |
| `Duet/Rotation.lean` | When some law s = y with a given path from the root to y can imply a law with another path (`path_decides`); a decidable test for "no rotation follows" (`criterion`, `simple_iff`); rotations hold in every finite model (`rotation_fin`); six laws with one-element finite models only, where rotations do not explain it (`finite_trivial`, `zop_rotation`) | general proofs, found offline with an LLM (REPORT, "Rotations and Settle") |
| `Duet/RotationSets.lean` | The same for a set of laws: `paths_decide`, `criterion`; and `simple_with_others`: one algebra that satisfies A, satisfies any law B passing a simple test, and refutes every proper rotation of A | general proofs, found offline with an LLM |
| `Duet/Austin.lean` | Five laws of order 3 with two operations whose finite models have one element (`finite_k`) and which have an infinite model (`infinite_k`); the exact finite test for path laws (`path_finite_iff`) and why one operation is not enough (`one_operation`); `hard_infinite`; L1, L2 and L5 as laws with a constant or a unary operation, two of them known since Dudek (`law1_iff`, `law2_iff`, `law5_iff`) | general proofs, no `decide` on tables |
| `Duet/Loop20911.lean` | E20911 and E13102 as loops: a quasigroup with E20911 is a loop with x·(x·(z·(e/x))) = z, and back (`A1`–`A5`); a left quasigroup with E13102 is a loop with that law that is left alternative, and back (`B1`–`B7`); 22 loop classes in which the law leaves one element (`C_*`). Generated from Twee's proofs by `soup.twee_lean` (`notes/open24_lean.py`) | general proofs, one `calc` step per rewrite |

`Duet.lean` imports all 32 modules.

Check (Lean 4.35.0 in the `soup-lean` image; Mathlib v4.35.0 from a compiled Lake project, mounted read-only):

    podman build -t soup-lean lean/
    podman run --rm -v "$PWD/lean:/src" -v "<Lake project with compiled Mathlib v4.35.0>:/reuse:ro" soup-lean sh /src/check.sh

`FiniteOnly`, `Rotation`, `RotationSets`, `Austin` and `Loop20911` import no Mathlib. They can be checked alone, with the same audit (23 Dec 2026: passed, 796 declarations):

    podman run --rm -v "$PWD/lean:/src:ro" soup-lean sh /src/check_core.sh

`Settled/` holds 60 theorems on open items of the census (REPORT, "Rotations and Settle"): `Infinite<pair>.lean` has an infinite model
of the two laws where the goal fails, `Finite<pair>.lean` a proof that the goal holds in every finite model. LLM agents wrote the proofs; the
model in `Infinite713501167.lean` is by Haobo Ma and Wenlin Zhang (ChronoAI), by email. The
`CensusCheck` statements at the end of each file are generated from the census's law trees by `notes/settle_lean.py`. No Mathlib.
They are not imported by `Duet.lean`. To recompile all and check their axioms (about 25 s):

    podman run --rm --network none -v "$PWD/lean:/src:ro" soup-lean sh /src/check_settled.sh

`check.sh` compiles every module with `-DwarningAsError=true`, then `verification/Audit.lean` checks that every
declaration in the namespace `Duet` uses only the axioms `propext`, `Classical.choice` and `Quot.sound`. That
excludes `sorry` and `native_decide`. This is a local audit, not a Palomar dry run.

Modules are generated by `python -m soup.lean_cert` from checked results (`work/check/*_model.json`). Generated
files are committed. Regenerate a module only from a result that `soup.check_offline.check_finite` accepted.
