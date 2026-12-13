# A3 dropped tests: first pass (decisions 10.15, part A)

AI first pass over the 29 tests (20 from v1, 9 from v2) that rule F drops and that were never reviewed. It is to be
checked and adopted or changed by the researcher. Each test was read against its own skeleton docstring only. As
10.15 requires, the static screen was not used, and held-out detection was not looked at.

**Evidence.** `checks/dropped_check.py` runs every test on the pool programs shown on the sheet (at most three per
test) and records the line where it fails. It also runs one probe per program that uses only behaviour stated in the
docstring. Output: `checks/dropped_check_out.txt`.

**Rule applied (as in 10.11 b).** *valid* if every assertion follows from the docstring; *over-specified* if a
reasonable implementation of the documented contract could fail an assertion; *invalid* if the test asserts
something the docstring contradicts, or does not test what it claims.

**Result: v1 3 valid / 17 over-specified / 0 invalid; v2 1 valid / 8 over-specified / 0 invalid.**

## Groups

The group is the thing to agree or disagree with, not the single item.

**1. csn_142, the default of `'template'`: valid** (4 items: D1-1, D1-2, D1-3, D2-1)
- The class docstring lists the project data with their values. The entries that name a parameter (`build_dir`,
  `debugger`, `name`, `output_type`) match the parameters of `get_project_template` one to one, so the list
  describes the dictionary that this method returns. It states `'template' : [],  # tool template`.
- All four tests assert `get_project_template()['template'] == []`. That follows from the docstring.
- The only pool program that fails them (group 29d6589ebce1, one qwen38-27b completion) returns
  `['cmake', 'make', 'qmake', 'scons', 'waf']` for `template`, and the same list for `tools_supported`, which the
  docstring gives as `[]` (probe). So this program breaks the docstring.
- If adopted, rule F dropped these four valid tests because one faulty program was in the pool.
- Possible objection: "Yaml data available are" could be read as a list of keys with example values, not defaults.
  I do not think so, because of the one-to-one match with the parameters.

**2. csn_53, bit order: over-specified** (6 items: D1-4, D1-5, D1-6, D2-2, D2-3, D2-4)
- The docstring says "Breaks an integer into a specified number of True/False bits" and "Convert the integer to
  the list of True/False values". It does not say in which order.
- The tests require the least significant bit first: `[True, False]` for `Bits(2)(1)`, or
  `[True, False, True, False]` for `Bits(4)(5)`.
- Every program shown returns the most significant bit first, with the right length and only bools (probe). It
  meets everything the docstring states and fails only on the order.
- Same reading as the primary review (10.11: csn_53 bit order = erroneous rejection). The length and type
  assertions in D1-6, D2-3 and D2-4 are fine; the order assertion is the over-specified part.

**3. csn_82, return shape: over-specified** (9 items: D1-7, D1-8, D1-9, D1-11, D1-12, D1-14, D1-15, D2-5, D2-6)
- `relevant_part` is documented only as "Calculate the subword in a ' '-separated list of substrings of `original`
  that `pos` is in". Nothing says it returns a tuple.
- The tests unpack four values (D1-7, D1-15, D2-5, D2-6), index `result[0]` or `result[3]` (D1-8, D1-9, D1-11,
  D1-14), or compare with the reference tuple `("world", 6, 11, 1)` (D1-12).
- All 47 pool programs return the subword as a string. The programs shown get the subword right at word positions
  (probe) and fail on the unpacking or the indexing, not on the subword. Same as the reference's 4-tuple in 10.11.
- D1-14 also uses `pos == len(original)`, which the docstring does not define (two of the three programs shown
  return `''` there).

**4. csn_82, a position on a separator: over-specified, borderline** (2 items: D1-10, D1-13)
- These two tests work with a string or a tuple. They ask what the subword is when `pos` points at the space:
  - D1-10 (`"ab cd"`, pos 2) accepts either neighbour;
  - D1-13 (`"a b"`, pos 1) requires the word before (`"a"`).
- The programs that fail return `''` there (probe), and they are right at word positions.
- The docstring says "the subword ... that `pos` is in". A space is in no subword, so `''` is one reasonable reading.
- The other reading treats `pos` as a cursor position: the `complete()` docstring speaks of "cursor positions" and of
  completing "from position `pos` on". Then a cursor at the end of `"ab"` is in `"ab"`, and both tests would be valid.
- The docstring does not settle it, so I propose over-specified. Please decide this one yourself.

**5. post_219, key names: over-specified** (8 items: D1-16, D1-17, D1-18, D1-19, D1-20, D2-7, D2-8, D2-9)
- `get_stats()` returns a "Dictionary containing usage statistics" with "calculated averages". No key name is given.
- The tests read `avg_turns`, `avg_total_tokens`, `avg_input_tokens` and similar names. The programs shown fail with a
  `KeyError` (or `'avg_input_tokens' in stats` is false). They have their averages under other names
  (`avg_turns_per_execution`, `avg_turn_count`, `avg_tokens_total`, ...).
- Same as group 1 of the 10.11 validity first pass and the post_219 items of the primary review.
- Program 1506749c5123 (shown for D1-16, D1-17, D1-19, D2-7, D2-8, D2-9) does have a real fault: it reads
  `token_usage['input']` instead of the documented `input_tokens`. But these tests fail it on the key name, not on
  that fault.

## Per item

| id | task | proposed | where the programs shown fail |
|---|---|---|---|
| D1-1 | csn_142 | valid | `data['template'] == []` (program returns the tool names) |
| D1-2 | csn_142 | valid | `project_template["template"] == []` (same) |
| D1-3 | csn_142 | valid | `result['template'] == []` (same) |
| D1-4 | csn_53 | over-specified | `bits(1) == [True, False]` (programs are MSB-first) |
| D1-5 | csn_53 | over-specified | `result == [True, False]` |
| D1-6 | csn_53 | over-specified | `vals[0] is True` |
| D1-7 | csn_82 | over-specified | unpacking 4 values from a string |
| D1-8 | csn_82 | over-specified | `result[0] == "word"` (`"w"` from a string) |
| D1-9 | csn_82 | over-specified | `result[3]` on a string |
| D1-10 | csn_82 | over-specified (borderline) | separator position: programs return `''` |
| D1-11 | csn_82 | over-specified | `result[0] == "world"` |
| D1-12 | csn_82 | over-specified | `result == ("world", 6, 11, 1)` |
| D1-13 | csn_82 | over-specified (borderline) | separator position: `''[0]` raises IndexError |
| D1-14 | csn_82 | over-specified | `result[0] == "abc"`; also `pos == len` returns `''` in two programs |
| D1-15 | csn_82 | over-specified | unpacking 4 values from a string |
| D1-16 | post_219 | over-specified | `KeyError 'avg_turns'` |
| D1-17 | post_219 | over-specified | `KeyError 'avg_turns'` |
| D1-18 | post_219 | over-specified | `KeyError 'avg_total_tokens'` |
| D1-19 | post_219 | over-specified | `KeyError 'avg_turns'` |
| D1-20 | post_219 | over-specified | `'avg_input_tokens' in stats` is false |
| D2-1 | csn_142 | valid | `template['template'] == []` (program returns the tool names) |
| D2-2 | csn_53 | over-specified | `Bits(2)(1) == [True, False]` |
| D2-3 | csn_53 | over-specified | `result == [True, False]` |
| D2-4 | csn_53 | over-specified | `out[0] == True` (MSB-first gives False) |
| D2-5 | csn_82 | over-specified | unpacking 4 values from a string |
| D2-6 | csn_82 | over-specified | unpacking 4 values from a string |
| D2-7 | post_219 | over-specified | `KeyError 'avg_turns'` |
| D2-8 | post_219 | over-specified | `KeyError 'avg_turns'` |
| D2-9 | post_219 | over-specified | `KeyError 'avg_turns'` |
