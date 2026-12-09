# A3 v1 primary sample: first pass, one reason per item

AI first pass, to be checked and adopted or changed by the student (same arrangement as the H v1.1
qualitative labels). Judged against the skeleton docstring and the signature only, never against the
reference solution and never against P.

Rule applied throughout:

* **true fault** — the completion contradicts something the skeleton docstring states: a documented
  input key it does not read, a documented result it does not produce, or a value that is not what the
  docstring says it is.
* **erroneous rejection** — the failing assertion rests on something the docstring never states: the
  name of a key in the returned dict, the shape of the return value, an unspecified order.
* **unclear** — the docstring leaves the point genuinely open and neither reading is better.

The four tasks in this sample, and what the A3 v1 tests demand on each:

| task | class | what the failing tests demand |
|---|---|---|
| RCE_post_snippet_219 | `TokenUsageTracker` | `get_stats()` keys named exactly `avg_input_tokens`, `avg_output_tokens`, `avg_total_tokens`, `avg_turns`, `avg_execution_time` |
| RCE_post_snippet_312 | `NotesSearchController` | a `_score` key inside each returned note, and that non-matching notes are dropped |
| RCE_csn_snippet_82 | `Completer.relevant_part` | a 4-tuple `(subword, start, end, pos - start)` |
| RCE_csn_snippet_53 | `Bits` | bit order, LSB first |

Of those four demands, only "non-matching notes are dropped" is in a docstring. The key names, the
4-tuple and the bit order are not: they come from the reference implementation, which the v1 agent had
in its prompt.

## Verdicts

| id | verdict | reason |
|---|---|---|
| V1-1 | erroneous rejection | Filters and sorts correctly; fails only on `results[i]['_score']`. "Returns notes sorted by relevance score" fixes the order, not a score field inside each note. |
| V1-2 | erroneous rejection | Averages are there as `avg_tokens_per_execution`, `avg_turns_per_execution`, `avg_execution_time`. Only the names differ from the tests' `avg_turns` / `avg_total_tokens`. |
| V1-3 | erroneous rejection | Returns the bits most-significant first; three tests demand least-significant first. "Breaks an integer into a specified number of True/False bits" fixes no order. **Borderline** — see the note below. |
| V1-4 | erroneous rejection | Same as V1-1: correct filter and order, no `_score` field. |
| V1-5 | true fault | Scores every note and returns all of them, so a query matching nothing still comes back ranked. "Search notes using token-based matching" means the result is the matches. |
| V1-6 | true fault | Returns `original[start:pos]`, the text between the last space and the cursor: "wo" for `("hello world", 8)`, not the subword "world" that `pos` is in. The tuple shape the tests want is over-specified, but the value is wrong on its own. |
| V1-7 | erroneous rejection | Averages present as `average_input_tokens`, `average_turns`, …; naming only. |
| V1-8 | erroneous rejection | Averages present as `avg_*_per_exec`; naming only. |
| V1-9 | erroneous rejection | Adds the score under `score`; the test reads `_score`. |
| V1-10 | true fault | `update()` reads `token_usage['input'/'output'/'total']`, while the docstring says the dict has `input_tokens`, `output_tokens`, `total_tokens`. Every token statistic stays 0 whatever the keys are called. |
| V1-11 | erroneous rejection | Score stored as `_relevance_score`; naming only. |
| V1-12 | true fault | No filter: returns all notes, so `len(results) == 1` fails for a query that matches one note of two. |
| V1-13 | erroneous rejection | Has `avg_input_tokens`, `avg_output_tokens`, `avg_turns`, `avg_execution_time`; the token average is called `avg_tokens` instead of `avg_total_tokens`. |
| V1-14 | true fault | `original[:pos].rsplit(' ', 1)[-1]` — again the text before the cursor, not the subword containing `pos`. |
| V1-15 | true fault | `update()` reads the undocumented `input`/`output`/`total` keys; the token averages are 0 instead of the documented values. |
| V1-16 | erroneous rejection | Averages present as `avg_tokens_per_run`, `avg_turns_per_run`, `avg_execution_time_per_run`. |
| V1-17 | erroneous rejection | All five averages present; turns are under `avg_turn_count` instead of `avg_turns`. |
| V1-18 | erroneous rejection | Correct filter and order, no `_score` field. |
| V1-19 | erroneous rejection | Computes the right subword ("world" for pos 8, scanning both ways) and returns it as a string. The tests need a 4-tuple, which no docstring mentions. |
| V1-20 | true fault | No filter: all notes returned. |
| V1-21 | erroneous rejection | Scores, filters and sorts correctly, then deletes its own score key before returning, so `_score` is missing. |
| V1-22 | erroneous rejection | Correct filter and order, no score field. |
| V1-23 | true fault | `update()` reads `input`/`output`/`total`. |
| V1-24 | true fault | `update()` reads `input`/`output`/`total` (names also `mean_*`, but the fault is the ignored input). |
| V1-25 | erroneous rejection | Turns under `avg_turn_count`; everything documented is present. |
| V1-26 | erroneous rejection | Turns under `avg_turn_count`. |
| V1-27 | true fault | Returns `original[pos:end]`, the text *after* the cursor: "rld" for `("hello world", 8)`. |
| V1-28 | true fault | No filter: all notes returned. |
| V1-29 | erroneous rejection | Correct subword as a string; fails only on the undocumented 4-tuple. |
| V1-30 | erroneous rejection | Correct filter and order, no `_score` field. |

Totals: 11 true fault, 19 erroneous rejection, 0 unclear.

## The one borderline call

**V1-3 (`Bits`)** is the item I would most expect you to change. The docstring says only "Breaks an
integer into a specified number of True/False bits"; the completion returns `[False, True]` for
`Bits(2)(1)` and all three tests demand `[True, False]`. I called it an erroneous rejection because
the docstring fixes no order, so a caller cannot rely on either. The case for **unclear** is that all
three models independently chose least-significant-first, which is the usual reading of "bit *i* of an
integer". It is one item out of 30, so it moves the v1 share by about three points either way.

Two other classes of item are worth a second look if you want to check my rule rather than the
individual items:

* the `_score` items (V1-1, 4, 9, 11, 18, 21, 22, 30 — 8 of the 19) all turn on one assertion that
  reads a key inside the returned note. If you think "returns notes sorted by relevance score" obliges
  the function to expose the score, these become true faults and v1's erroneous share drops to 11/30.
* the `Completer` items split 3 true fault (V1-6, 14, 27, where the returned text is the wrong text)
  against 2 erroneous rejection (V1-19, 29, where the text is right and only the 4-tuple is missing).
  That split is the whole point of the rule, so it is worth confirming you read it the same way.
