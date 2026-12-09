# Check of the 25 "true fault" first-pass verdicts (A3 v1 and v2 samples)

**Decisions (student, 2026-12-08):** post_312 items → unclear; csn_82 prefix items stay true fault; the
fault-hit result is reported, labelled post hoc. Applied in `v1/items.csv` and `v2/items.csv` (verdict
column; new column `fault_hit_post_hoc`, which `analyze_a3.py` ignores). The 35 erroneous-rejection
verdicts and the 143 validity verdicts are still the AI first pass and not yet adopted.

Checked 2026-12-08, before the verdicts are adopted. Each item was compared with the skeleton docstring
(the specification under decisions 10.6). The verdict is about the program, as 10.6 requires. One extra
question was asked per item: **does any failing A3 test fail because of the fault itself?** To answer it,
the failing tests were run again on a copy of the completion with only the fault repaired:

* post_219: the `token_usage` keys `input`/`output`/`total` were changed to the documented `*_tokens` keys;
* post_312: a `score > 0` filter was added;
* csn_82: the tests were run on a minimal version that returns the correct subword as a string.

A test that passes after the repair hits the fault. A test that still fails rejects the program for another
reason (an undocumented key name or return shape). Scripts and raw output: `checks/` (`dump_tf.py`,
`fixcheck.py`, `csn82check.py`, `fixcheck_out.txt`).

The first-pass statement that the 12 programs shared between the samples are identical was checked: true
(V1-3/V2-3, 6/4, 7/5, 10/7, 14/9, 15/10, 16/6, 19/13, 23/27, 24/26, 26/25, 27/18).

## Results

| id | task | fault in the program | docstring basis | test hits the fault? | first pass | proposed |
|---|---|---|---|---|---|---|
| V1-5 | post_312 | returns every note, non-matches last | not stated (see A) | yes (test_h_6) | true fault | **unclear** |
| V1-12 | post_312 | same | not stated | yes (test_h_6) | true fault | **unclear** |
| V1-20 | post_312 | same | not stated | yes (test_h_6) | true fault | **unclear** |
| V1-28 | post_312 | same | not stated | yes (test_h_6) | true fault | **unclear** |
| V2-1 | post_312 | same | not stated | yes (test_h_5, test_h_6) | true fault | **unclear** |
| V2-19 | post_312 | same | not stated | yes (test_h_5, test_h_6) | true fault | **unclear** |
| V1-10 | post_219 | reads `input`/`output`/`total` → token averages 0 | `update`: "dict with input_tokens, output_tokens, total_tokens" | no (key names) | true fault | true fault |
| V1-15 | post_219 | same | same | yes (test_h_6) | true fault | true fault |
| V1-23 | post_219 | same | same | no | true fault | true fault |
| V1-24 | post_219 | same | same | no | true fault | true fault |
| V2-2 | post_219 | stores caller keys, `get_stats` reads `input`/... | same | no | true fault | true fault |
| V2-7 | post_219 | reads `input`/`output`/`total` | same | no | true fault | true fault |
| V2-10 | post_219 | same | same | no | true fault | true fault |
| V2-12 | post_219 | same | same | no | true fault | true fault |
| V2-15 | post_219 | same | same | no | true fault | true fault |
| V2-23 | post_219 | same | same | no | true fault | true fault |
| V2-26 | post_219 | same | same | no | true fault | true fault |
| V2-27 | post_219 | same | same | no | true fault | true fault |
| V2-30 | post_219 | same | same | no | true fault | true fault |
| V1-6 | csn_82 | returns the text from the subword start to `pos` ("wo") | "the subword ... that `pos` is in" | no (4-tuple) | true fault | true fault (see B) |
| V1-14 | csn_82 | same (prefix before the cursor) | same | no | true fault | true fault (see B) |
| V1-27 | csn_82 | returns the text after `pos` ("rld") | same | yes (test_h_7, test_h_13) | true fault | true fault |
| V2-4 | csn_82 | as V1-6 | same | no | true fault | true fault (see B) |
| V2-9 | csn_82 | as V1-14 | same | no | true fault | true fault (see B) |
| V2-18 | csn_82 | as V1-27 | same | no | true fault | true fault |

**A. post_312.** The docstring says "Search notes using token-based matching with relevance ranking.
Returns notes sorted by relevance score." It does not say that notes without a match are left out. The
first-pass reasons file claims this is "in a docstring"; it is not. Returning all notes ranked, with zero
scores last, is one possible reading of "relevance ranking". This is the "unclear" case of the rule.

**B. csn_82 prefix programs.** In a completer, the text before the cursor is a common choice, and the
method name `relevant_part` leaves room for it. But the docstring says "the subword ... that `pos` is in",
which is the whole word, so these stay true faults. Borderline.

## Effect on the counts

| | first pass | proposed |
|---|---|---|
| v1 | 19 erroneous / 11 true fault / 0 unclear | 19 / 7 / 4 |
| v2 | 16 erroneous / 14 true fault / 0 unclear | 16 / 12 / 2 |
| v1 lower–upper share (unclear = fault / = erroneous) | 19/30 – 19/30 | 19/30 – 23/30 |
| v2 lower–upper share | 16/30 – 16/30 | 16/30 – 18/30 |

## Rejected for the right reason? (descriptive, post hoc, not pre-registered)

Of the true-fault programs, a failing test hits the fault itself in **2 of 7 in v1** (V1-15, V1-27) and
**0 of 12 in v2**. All other true-fault programs fail only because of undocumented details: key names
(`avg_turns`, `total_execution_time`, `avg_input_tokens`) or the reference's 4-tuple return. So they would
also be rejected if the fault were fixed. On the unclear post_312 items, the tests do hit the behaviour
(6 of 6).

So the true faults in the sample are real, but A3 mostly catches them by accident. This should be reported
next to the primary share, because "A3 rejects programs that have a real fault" is not the same as "A3
finds real faults".

## v2 prompt and reference identifiers

`first_prompt_v2` (agent.py) leaves out the reference implementation, but it still contains the `-U0` diff.
The diff's `-` lines are reference lines, so any identifier on a changed line (a dict key name, a return
tuple) reaches the v2 agent. Admission also still requires a pass on the reference. Both explain why v2
tests on post_219 assert reference key names. To be stated in 10.11 as a limitation of the "no reference"
condition.
