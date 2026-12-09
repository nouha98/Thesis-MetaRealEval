# Check of the 143 A3 validity first-pass verdicts (secondary measure b)

Checked 2026-12-08, before adoption. 30 targets on 20 tasks (seed 20261127); 81 v1 tests, 62 v2 tests.
First pass (AI, `validity/first_pass_reasons.md`): v1 58 valid / 23 over-specified, v2 50 / 12, 0 invalid.
Rule: *valid* if every assertion follows from the skeleton; *over-specified* if a reasonable implementation
of the documented contract could fail an assertion; *invalid* if the test asserts something the skeleton
contradicts.

**Decision (student, 2026-12-08):** 10 tests changed from valid to over-specified (groups A–C below);
post_153 stays valid after a second look; everything else adopted unchanged.
**Final: v1 53 valid / 28 over-specified (valid 0.654 [0.540, 0.757]); v2 45 / 17 (0.726 [0.598, 0.831]);
0 invalid.** Clopper–Pearson 95%. The intervals overlap.

## Checks

1. **Execution screen** (`checks/validity_exec.py`, output `checks/validity_exec.json` and `.log`). Every
   test was run on every distinct RQ2 program of its task (the frozen baseline `full_v4/combined`, the one
   Stage 5 grades; local and ungated, so not authoritative). All tests of a task run in one process per
   program; every failure was re-run alone. All 143 tests pass on the reference. A valid test should not
   reject a program that meets the docstring, so every rejection of a P-passing program was inspected.
   Only 76 tests are on tasks with at least one P-passing program (P zero-pass, decisions 10.3). For the
   other tasks, programs were grouped by the set of tests they fail (`checks/validity_patterns.txt`). A
   valid test that fails on programs which pass every other test of the task was inspected too.
2. **Static screen** (`checks/validity_static.py`, `validity_static_out.txt`): string keys and attribute
   names a test reads that its skeleton never mentions. Among valid tests, only T2-100 was flagged. It
   checks `total_execution_time` or `avg_execution_time` only if the key exists, so it stays valid. (The
   post_194 `next` hits are a parsing artefact: the skeleton has a code fence in its docstring.)
3. The first pass's grouped reasons were read against the skeletons. Two group counts in that file are
   wrong (group 4 lists 7 items, not 6; group 6 lists 5, not 4); the total of 35 is right.

## Changes (valid → over-specified)

* **A. post_312 filter tests: T1-77, T2-138, T2-139.** They assert that non-matching notes are left out.
  They reject exactly 28 P-passing programs, which include all 6 programs judged *unclear* in the primary
  review and none of the 8 judged erroneous. Changed for consistency with that decision: the docstring
  leaves filtering open.
* **B. post_155 trailing space: T1-60, T1-61.** `format_target_colon("all:", space_after=True)` must not add
  a trailing space when nothing follows the colon. This is the reference's edge case; 86 of 144 programs
  add the space.
* **C. post_155 colon normalisation: T1-21, T1-22, T2-96, T2-97, T2-98.** They require that "Whether to add
  space after colon" also turns double spaces or a tab into one space, and that `False` removes an
  existing space. About 14 programs read it as "add a missing space only" and fail all five.

## Kept valid after a closer look

* **post_153 empty context: T1-29, T1-30, T1-31, T2-105.** 34 of 148 programs return True for
  `are_mutually_exclusive((), (0,))` and pass every other test on the task. But the docstring explains
  itself: "differ at any conditional level, which means they're in different branches of some
  conditional block". A line outside every block is in no branch. T2-105 also has the nested case `(0,)`
  vs `(0, 1)`: both lines lie in branch 0, so they can both run, and calling them exclusive contradicts the
  "which means" clause directly. The 34 programs have a real fault (none of them passes P).
* **csn_125 FenwickMin (11 tests).** They assume the virtual table starts at infinity, which follows from
  "negative a will return infinity". No program contradicts it: 83 of 85 pass all 11, and the other 2 also
  fail T2-116, which avoids the assumption.
* **csn_160 SBV (T1-70, T1-71, T1-72).** 116 of 150 programs fail. They use the SRT/WebVTT timing syntax
  `-->`, while the class is named `SBVCueBlock`, and SBV writes `0:00:01.000,0:00:02.000`. The tests rest on
  the format the class name fixes, not on docstring text; noted, kept valid.
* **csn_162 T1-49.** The programs that fail return `["NOTE first\nsecond"]`, one "line" with a newline in
  it, which is not a "list of lines".

## Over-specified verdicts cross-checked

The over-specified tests that are on tasks with P-passing programs reject P-passing programs as expected
(T1-14, T2-92 on csn_220; T1-23, T1-25, T2-101 on post_219; T1-76 on post_312). Three (T1-11, T1-58, T1-78)
reject no real program; their over-specification follows from the rule, not from an observed program.
