# A3 test validity: first pass, grouped reasons

AI first pass over all 143 tests (81 from v1, 62 from v2), to be checked and adopted or changed by the
student. Each test was read against its own skeleton docstring only.

**Rule applied.** *valid* if every assertion follows from the docstring; *over-specified* if a
reasonable implementation of the documented contract could fail an assertion; *invalid* if the test
asserts something the docstring contradicts, or does not test what it claims. No test in the sample
came out invalid: every one of them exercises the documented method with sensible inputs. The question
in every case was whether it also pins down something the docstring leaves open.

Result: **v1 58 valid / 23 over-specified (71.6 % valid); v2 50 valid / 12 over-specified (80.6 %).**

## What makes a test over-specified here

The 35 over-specified tests fall into six groups. The group is the thing to agree or disagree with,
not the individual item.

**1. A key name in a returned dictionary that no docstring gives** (8 items: T1-23, T1-25, T1-27,
T1-44, T1-45, T1-62, T2-101, T2-103)
`get_stats()` is documented as "usage statistics with calculated averages", and these tests read
`stats['avg_execution_time']` or `stats['total_execution_time']`; `analyze_prompt` is documented to
return "detected patterns, entities, and confidence scores", and these read `result['confidence']` or
`result['context_types']`; `export_json` is documented as "生成子JSON数据" and these read
`result['background_height']`. The same arms also wrote tests that get this right, by comparing two
objects instead of naming a key (T1-24, T1-26, T2-99, T2-102) or by checking a key only if it is there
(T2-100) — which is why I read the named-key form as over-specification rather than as the only way to
test the behaviour.

**2. An attribute name that only appears as a constructor parameter** (4 items: T1-28, T2-104, T2-132,
T2-134)
`Text_background` documents `width` as an argument; these tests read `obj.width`. Storing an argument
under the same public name is usual, but it is not in the docstring. (Contrast T2-140, which I marked
valid: there the docstring itself says "Represents itself with the name attribute".)

**3. An exact output format for a string representation** (6 items: T1-11, T1-14, T1-54, T1-55, T1-56,
T2-124)
"A string representation showing the fixed value" is read as exactly `Fix(10)`; "Get rate limit
information as text" as containing `Remaining: 50/100`; "Prepare a string representation of the
instance" as `str(cell) == value` and as `""` for a `None` value. The weaker form — the value appears
somewhere in the string — is what T1-57, T1-59, T2-123, T2-125 to T2-128 do, and those are valid.

**4. The WebVTT comment format** (6 items: T1-32, T1-33, T1-34, T1-50, T2-106, T2-107, T2-108)
`format_lines` is documented only as "Return the lines for a comment block". These tests variously
require the result to be one line, the first line to be exactly `NOTE`, and the first line to be
`NOTE <text>`. Two of them contradict each other (T1-33 needs the text inside line 0, T1-50 needs
line 0 to be exactly `NOTE`), which is the clearest evidence that the docstring does not fix the
format. The round-trip and type properties on the same method (T1-49, and the `is_valid` half of
T2-108) are valid.

**5. A numeric transform of a documented parameter** (4 items: T1-67, T1-68, T1-69, T2-133)
These require the exported offset to be `v * 2 - 1`, or require horizontal and vertical offsets to be
transformed by the same function. The docstring says only that the parameters are in [0, 1] and
"与剪映中一致".

**6. Internal shape or no-coercion assumptions** (4 items: T1-58, T1-63, T1-78, T2-92, T2-117)
The absence of the word "title" from a repr; a positive number among the top-level values of the
result; a `str` subclass surviving `__repr__` unconverted; `from_dict({'remaining': '42'})` producing
the integer 42; every value of the result being an empty collection for an empty prompt.

## The judgment calls I would check first

* **The `_score` item T1-76** is the same assertion as eight items in the v1 program sample, so it
  stands or falls with that call.
* **FenwickMin** (T1-41, T1-42, T1-79, T1-80, T1-81, T2-115, T2-141, T2-142, T2-143 — all marked
  valid) assume the virtual table starts at infinity, which the docstring does not state; it only says
  a negative index returns infinity. I read that as supporting the premise. If you disagree, nine items
  move, and they are split across both versions, so the direction of the comparison does not change.
  T2-116 avoids the premise altogether by reading the baseline first.
* **`ConditionalTracker.are_mutually_exclusive`** with an empty context (T1-29, T1-30, T1-31, T2-105 —
  valid) reads "differ at any conditional level, which means they're in different branches of some
  conditional block" as requiring a shared level. The opposite reading is possible.
* **`PatternUtils.format_target_colon`** (T1-21, T1-22, T2-97 — valid) assumes the function normalises
  the whitespace next to the colon to exactly the requested form, so `"target:  deps"` becomes
  `"target: deps"` and a tab becomes one space.
