# A3 v2 primary sample: first pass, one reason per item

AI first pass, to be checked and adopted or changed by the student. Same rule as the v1 sheet
(`../v1/first_pass_reasons.md`): judged against the skeleton docstring and the signature only.

Twelve of these 30 programs are the same programs as in the v1 sample (V2-3, 4, 5, 6, 7, 9, 10, 13,
18, 25, 26, 27). The verdict is a property of the program, not of the test that caught it, so those
carry the v1 verdict unchanged. The two samples differ because the two populations differ: v1 rejects
193 of these programs, v2 only 146.

What the failing A3 v2 tests demand, by task:

| task | what the v2 tests demand |
|---|---|
| RCE_post_snippet_219 | `get_stats()` keys named `avg_turns` and `total_execution_time` |
| RCE_post_snippet_312 | that non-matching notes are dropped (no `_score` key is asked for, unlike v1) |
| RCE_csn_snippet_82 | a 4-tuple `(subword, start, end, offset)` with `offset == pos - start` |
| RCE_csn_snippet_53 | bit order, LSB first |

## Verdicts

| id | verdict | reason |
|---|---|---|
| V2-1 | true fault | Scores every note and returns all of them; a query matching nothing still comes back. |
| V2-2 | true fault | `update()` accumulates under the caller's keys but `get_stats()` reads `"input"`, `"output"`, `"total"`, which are never stored, so every token average is 0. |
| V2-3 | erroneous rejection | Bits most-significant first; the docstring fixes no order. Same program and same call as V1-3 — **borderline**, see the v1 note. |
| V2-4 | true fault | `original[start:pos]`: the text before the cursor, not the subword containing `pos`. Same program as V1-6. |
| V2-5 | erroneous rejection | Averages under `average_*`; `total_execution_time` is present and correct. Naming only. Same program as V1-7. |
| V2-6 | erroneous rejection | Averages under `avg_*_per_run`. Same program as V1-16. |
| V2-7 | true fault | `update()` reads `input`/`output`/`total`, not the documented `*_tokens` keys. Same program as V1-10. |
| V2-8 | erroneous rejection | All five averages present (turns as `avg_turn_count`); no `total_execution_time` key, which no docstring mentions. |
| V2-9 | true fault | Text before the cursor again. Same program as V1-14. |
| V2-10 | true fault | `update()` reads `input`/`output`/`total`. Same program as V1-15. |
| V2-11 | erroneous rejection | Averages under `avg_*_per_execution`; naming only. |
| V2-12 | true fault | `update()` reads `input`/`output`/`total`. |
| V2-13 | erroneous rejection | Right subword, returned as a string instead of the undocumented 4-tuple. Same program as V1-19. |
| V2-14 | erroneous rejection | Reads the documented keys, has `avg_turns`; fails only on the undocumented `total_execution_time` key. |
| V2-15 | true fault | `update()` reads `input`/`output`/`total`. |
| V2-16 | erroneous rejection | Correct in every documented respect; fails only on `total_execution_time`. |
| V2-17 | erroneous rejection | Turns under `avg_turn_count`, no `total_execution_time`. |
| V2-18 | true fault | `original[pos:end]`: the text after the cursor. Same program as V1-27. |
| V2-19 | true fault | No filter: all notes returned. |
| V2-20 | erroneous rejection | Fails only on `total_execution_time`. |
| V2-21 | erroneous rejection | Bits most-significant first (with masking); order unspecified. **Borderline**, same call as V2-3. |
| V2-22 | erroneous rejection | Averages under `average_*`. |
| V2-23 | true fault | `update()` reads `input`/`output`/`total`. |
| V2-24 | erroneous rejection | Right subword as a string; only the 4-tuple is missing. |
| V2-25 | erroneous rejection | Turns under `avg_turn_count`. Same program as V1-26. |
| V2-26 | true fault | `update()` reads `input`/`output`/`total`. Same program as V1-24. |
| V2-27 | true fault | `update()` reads `input`/`output`/`total`. Same program as V1-23. |
| V2-28 | erroneous rejection | Right subword as a string. |
| V2-29 | erroneous rejection | Right subword as a string. |
| V2-30 | true fault | `update()` reads `input`/`output`/`total`. |

Totals: 14 true fault, 16 erroneous rejection, 0 unclear. (v1: 11 / 19 / 0.)

## One observation to check before it goes in the write-up

The v2 tests no longer ask for the `_score` field, and on the notes task they assert the one thing the
docstring does state — that a search returns the matches. That is the arm working as intended.

But the v2 tests on `TokenUsageTracker` still hard-code names (`avg_turns`, `total_execution_time`),
and several of them say in their comments what the injected fault *is* ("the faulty version multiplies
(6 * 2 = 12)"). The v2 agent never saw the reference solution, so if that is right, the names and the
fault came from the `-U0` diff it did see: a diff of the changed lines still carries the reference's
own identifiers. I have not checked a v2 prompt to confirm this — the prompts are in the `a3.json`
records, and it is worth one look before any of it is written down, because "no reference in the
prompt" and "no reference identifiers in the prompt" are not the same claim.
