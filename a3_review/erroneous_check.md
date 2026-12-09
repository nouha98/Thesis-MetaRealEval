# Check of the 35 "erroneous rejection" first-pass verdicts (A3 v1 and v2 samples)

**Decision (student, 2026-12-08):** both borderline groups stay erroneous rejection; all 35 first-pass
verdicts are adopted unchanged. With `true_fault_check.md`, the primary verdicts are final:
v1 19 erroneous / 7 true fault / 4 unclear, v2 16 / 12 / 2 (k = 30 each).

Checked 2026-12-08, before adoption. Script and raw output: `checks/erroneous_check.py`,
`checks/erroneous_check_out.txt` (run with the project venv: `python a3_review/checks/erroneous_check.py a3_review`).

Two questions per item:

1. **Does the program break anything the docstring states?** Each program was run on a probe that uses only
   what the skeleton docstring says:
   * post_219 `TokenUsageTracker`: two `update()` calls with the documented keys `input_tokens`,
     `output_tokens`, `total_tokens`; the averages (15 / 30 / 45 tokens, 3 turns, 2.0 s) must appear among
     the `get_stats()` values under any key name; `reset()` must clear them;
   * post_312 `NotesSearchController`: a note that matches both query tokens must rank before a note that
     matches one; whether a note with no match is returned is recorded;
   * csn_82 `Completer.relevant_part`: the subword that `pos` is in, for three inputs;
   * csn_53 `Bits`: `Bits(4)(5)` must give 4 booleans; the bit order is recorded.
2. **Why does each failing A3 test fail?** The failing line or exception of every failing test was recorded.

## Results

| task | items | probe | failing tests fail on |
|---|---|---|---|
| post_219 | 18 (v1 8, v2 10) | 14 pass in full. 4 (V1-2, V1-16, V2-6, V2-11) read the documented keys correctly and report token totals and the average of the total, but no separate input/output averages; the docstring says only "calculated averages", not which ones | key names: `avg_turns` (42 test runs), `total_execution_time` (8), `avg_total_tokens` (6), `avg_input_tokens` (4), `avg_execution_time` (6; 3 of them through `.get(..., 0.0)` on programs that use `average_execution_time`) |
| post_312 | 8 (v1 only) | all 8 drop non-matches and rank the two-token note first | `_score` key inside each returned note (8) |
| csn_82 | 6 (v1 2, v2 4) | all 6 return the correct subword (`world`, `bar`, `abc`) as a string | the reference's return shape: unpacking into 4 values (12), `result[0]` on a string (6), tuple equality (2), index error (2) |
| csn_53 | 3 (V1-3, V2-3, V2-21) | 4 booleans, most-significant bit first | bit order: `[True, False]` for `Bits(2)(1)` (9) |

No program in this group breaks a stated property, and every failing test fails on a detail the docstring
does not state. The first-pass verdicts hold, apart from the two groups below that need a decision.

## Borderline groups

* **csn_53 `Bits` (3 items).** The docstring fixes no bit order. The programs follow one valid reading
  (MSB first, as binary numbers are written); the tests demand the other (LSB first, the reference's
  choice). Proposed: erroneous rejection. This matches the rule used for post_312: "unclear" is kept for
  cases where the docstring plausibly requires something the program does not do; here neither order is
  required.
* **post_312 `_score` (8 items).** "Returns notes sorted by relevance score" names the score as the sort key.
  It does not say the score is returned inside each note. The programs sort correctly. Proposed: erroneous
  rejection.
