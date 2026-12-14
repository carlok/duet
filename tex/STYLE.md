# The paper: page budget, narrative and style

The paper (`paper.tex`) stays at **7 pages or fewer**, bibliography included, so that each new result displaces
something rather than adding a page. **The type stays standard:** 11pt body, 1in margins; tables and the bibliography
keep the `\small` they have always had. Room comes from less prose, not smaller type. Written 27 Nov 2026, after X12.

## Where the space goes (27 Nov 2026, after the restructure)

| part | form | grows with |
|---|---|---|
| abstract | prose, no per-run numbers; points to Table 1 | should not grow |
| question, related work | prose | rarely |
| setting and method | six numbered pipeline steps | a new stage or screen: one step |
| funnel and the twelve | Tables 1 and 2, two paragraphs | a new level-8 theory: one row, one clause |
| calibration | prose | no |
| claims finite search cannot refute | one paragraph and the open claim | no |
| rediscovery | one paragraph and Table 3 (identifications) | a new identification: one row |
| what each change taught | five lines and Table 4 (runs) | a new run: one row |
| families | one paragraph | no (new families go in Table 4) |
| limitations, status | four bullets, one paragraph | rarely |
| bibliography | 28 cited entries; notes only "Not read" or an identifier | a new source |

(After Blind, 29 Nov 2026: `71fd2cc6` moved from Table 3 to Table 2, `e1d5daf1` took its row in Table 3, and Lee 1970
came in. Room came from Table 3's old four-line row, the Gavrylkiv citation (the two 2014–2015 sources define the
structure) and three shorter bibliography entries: the ETP access date, ESARM's long title and the Wolfram URL.)

(After Blind12, 30 Nov 2026: Table 2's last column now names the class each theory is a fragment of, in place of the
set-operation models; level 8 in Table 1 is 2; the abstract has one sentence on the restudy; a paragraph on it
replaced the paragraph on the automatic marks. Room came from the column itself (no law cell wraps now), the abstract's
rediscovery sentence (Section 4.4 has it), the shadows sentence and the model-count formula's second half (both in
`docs/candidates.md`), Table 1's 10⁻¹⁸ sentence (the limitations give the ratio), the stops in Table 4's caption
(`docs/search.md`) and the C3 details (REPORT). Table 3 does not list the ten: Table 2 and the ledger do.)

(After Reach, 30 Nov 2026: the restudy paragraph gives Reach's base rate, 75 of 77 at level 7 and 117 of 120 random
theories with a model in a structured classical algebra. It replaces R2's 79 of 120 and C3's 5 of 65, which are in
REPORT, at the same length. A clause in the abstract would have cost a page and was dropped.)

(At the close, 1 Dec 2026: the families paragraph has two sentences on Cores (82% of pairs need a bridge in every
minimal proving subset; 5% of later subsets reused, C1 15.7% against 50%), and the status paragraph says the project
closed, with stage c's tally at 14 of 216. Room came from the question's "conjectures would come next" clause (now
"no conjecture is stated"), the families paragraph's sentence on structured shares (Table 4 and `docs/families.md`
have them) and the limitations' Spearman sentence on prover effort (REPORT has it).)

(After Settling, 12 Dec 2026: Table 2's last two cells name a class, Table 1's level 8 is 0, and the abstract and the
restudy paragraph have a clause each on the later look. Table 2 says "vector lattices" for `1d0a5211`: the ledger's
class is abelian lattice-ordered groups with halves, and every vector lattice is one. Room came from the sentence on
Stein's law and the clause on the blind rule, both in `docs/candidates.md`.)

(After Pairs, 14 Dec 2026: a subsection "Every pair of laws" (Section 4.7, seven lines), one abstract sentence, a
clause in the last limitation and the census release in the status paragraph. Room came from: the related-work
sentence on Janota, Rawson and Schulz (step 5 of the method cites them); the T5a sentence on convergent presentations
(REPORT "T5a"); the prior arm's size sentence (REPORT "T4"); the Chao1 sentence and its STADS citation
(`docs/families.md`); the stage-c tally in the status paragraph (`docs/patterns.md` section 7); the abstract's three
example classes (Table 2 has them); a shorter account of the offline refutations; the clauses on `742cc445`'s
associative ∘ and `71fd2cc6`'s topological reading (`docs/candidates.md`); and shorter bibliography entries (LNCS,
short venue names, no publisher for proceedings, no ETP data URL). 27 cited entries; page 7 is full.)

Reserve after the restructure: about a quarter of page 7 (roughly 12 lines). **Reserve on 29 Nov 2026: none.** The
review of bd131ec added a Boolean column to Table 2, an N2 column to Table 1, the count formula for the first two
theories and a paragraph on what the automatic marks are worth. To make room, these were shortened: Table 4's cells,
the first limitation (the 4.8% and 411 figures; they are in the cited repositories), the families' per-run shares
(in `docs/families.md`) and Table 2's caption. From now on rule 4 applies to every addition.

## Narrative

The paper is a method and its standing results, not a diary of runs.
- **Lessons, not runs.** Table 4 says what each change taught; the five lines above it state the lessons. The
  chronology lives in `docs/search.md` and `REPORT.md`.
- **The twelve are the subject.** Results open with the funnel and the unidentified theories. Everything else supports
  how much to trust them: calibration, refutations, rediscovery, the arms.
- **Identifications are a table, not a story.** What was found, what it turned out to be, the source. The route is in
  the ledger (`notes/rediscovery.md`).
- **Say what is open.** Limitations and status stay, short.

## Style

- **Lists, steps and tables before prose.** A procedure is numbered steps; a comparison or a sequence of runs is a
  table; prose only for the argument and the lessons.
- **Each number once.** It goes in a table, or in the abstract, or in the prose, not in all three. The prose points to
  the table.
- **No internal names in prose.** Not `x10a`, `fusion6` or `V8`: say "the first block of X10", "an arm that lowers the
  priority of common families", "a time limit on Z3". Run names (X4, X12) are fine where the table uses them.
- **No per-run lists in the abstract.** Say what holds now (241 families, still rising).
- **Terse table cells:** one or two lines each; a cell that wraps to four lines needs fewer words.
- **One example per claim**, the one that carries it.
- **Bibliography notes:** "Not read", or an identifier `abbrv` would not print (an arXiv number). Reading status goes
  in the ledger or the REPORT.
- Crisp register (unslop `crisp`): concrete facts and plain verbs, no previews or recaps. "Synergy" is the defined term,
  not jargon.

## Rules for adding a result

1. A new run adds one row to Table 4, and prose only if it changes a lesson (two lines at most).
2. A new identification adds one row to Table 3.
3. A new level-8 theory adds one row to Table 2 and one clause to its paragraph.
4. When the reserve is gone, every addition names what it displaces, in the commit message.
5. Rebuild with `podman run --rm -v "$PWD/tex:/tex" soup-tex make -B` (plain `make` can skip a rebuild when the source
   changed within the same second) and check the page count, overfull boxes and undefined citations before every
   commit.

## What the restructure moved out (27 Nov 2026)

These are in `REPORT.md`, `docs/search.md` or the ledger, not in the paper any more: the count 3,478 of 3,596 behind
the 97%; X4's lattice skip detail of one proposal in four; the shape of X10's parameter disguise and its 15 of 20 models
over 𝔽₄ or ℤ/6; X11's 5 of 20 classical candidates; the example implication with an infinite countermodel; "found
after the Latin-square literature" (the limitations keep the missed Yang–Baxter source); the status sentence on
which candidates were studied; the reading notes on five references.
