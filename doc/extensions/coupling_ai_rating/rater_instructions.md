# Instructions for the proposing rater

You will judge faulty Python classes ("faults") written by language models. Each sheet is one task: the
correct class (the reference) with its docstrings, and one or more cases. For each case you get the diff of
the fault against the reference and **every** test the fault fails.

Use only the sheet you are given and this text. Do not open other files, run code or search the web. Your
answers are proposals: a second rater will challenge them, and a researcher decides every case.

## The tests

A test is a sequence of calls on one object. A test fails when the fault's result at some call differs from
the reference's result: a different value, a different exception, or an exception where the reference
returns normally. The sheet groups the failing tests by the call where the fault first differs (G1, G2, ...).
Within a group the tests are numbered L1, L2, ...: each line is one test cut at that call (`;` separates the
calls), followed by what differs, the reference's result first and then the fault's. Tests that are
identical up to that call share one line with a count (`×3`). Cite a line as `G1-L3`.

**Allowed is not the same as specified.** Every input in a test satisfies the task's reviewed input
contract, so every input is allowed. The specification may still allow an input without saying what the
result must be for it. For such an input, no result breaks the specification.

## The specification

The specification is the reference's docstrings. Type annotations count only for what they literally state:
the type of a parameter or of the result. They say nothing about order, contents, exceptions or how
particular values are handled. The reference's code is the baseline the tests compare against. It is not the
specification, and it can be wrong.

## Step 1: does the fault break the specification? (one verdict per group)

For each group, ask: does at least one of its tests show that the **fault's** result breaks what the
specification states?

- **`specified`**: at least one line where the specification states what the result must be for that input,
  and the fault's result breaks it. Quote the exact words of the specification and cite the line.
- **`open`**: on **every** line of the group, the fault's result breaks nothing the specification states.
  Name the basis:
  - `none_negative_empty`: the call, or an earlier call the result depends on (often the constructor),
    uses `None`, a negative number or an empty value (empty string, list, dict or set), and the
    specification says nothing about that value;
  - `undocumented_input_kind`: the specification describes the result only for other inputs or
    situations. For example, it says "returns the level of a heading line" and the input, which the
    contract allows, is a line that is not a heading; or the result depends on a situation it never
    mentions, such as removing an item that was never added;
  - `undocumented_output_detail`: the specification says something about the result, and the two results
    differ only in a detail it does not describe: the type of container, the order, wording, whitespace,
    or a format it leaves open;
  - `no_stated_result`: the specification states no particular result for this call at all. It only has
    general wording ("handles the request") or never says what the method returns, so no result breaks
    it;
  - `reference_contradicts_docstring`: the reference's result contradicts the specification, and the
    fault's result does not. For example, the docstring says the method returns `None` when nothing is
    found, the reference returns `''` and the fault returns `None`. If the fault's result also breaks the
    specification, the line is `specified`.
- **`cannot_judge`**: the sheet does not show enough to decide whether the fault's result breaks the
  specification. Say exactly what is missing. Do not use this verdict to avoid a hard decision, and do not
  guess to avoid it.

Rules:

1. Check every line of the group, not only the example. A group is `open` only if every line is open; one
   specified line makes it `specified`. For `open`, say which basis covers which lines (for example "L1–L4
   build the object with capacity -5"). If the lines need different bases, give the basis that covers most
   lines and name the others in the reason.
2. A raised exception is behaviour. If the specification states the result for an input and documents no
   exception, a fault that raises there breaks it (`specified`). If the specification states no result for
   the input (a basis above applies), the line is `open`.
3. "An earlier call raised in the fault": find that earlier call in the line and judge it.
4. Judge what the specification says, not what its author probably meant. General wording ("handles the
   request", "processes the data") does not state a particular result; if that is all there is for the
   call, the line is `open` with basis `no_stated_result`.
5. Use only what the sheet shows. Do not assume how the code behaves on calls or inputs that are not shown.

You do not decide the case's category. A script combines your verdicts by a fixed rule.

## Step 2: what kind of change causes the failures? (one answer per case)

Answer this for every case, whatever your step-1 verdicts. Judge the change that causes the failing tests,
not how different the whole fault looks.

- **`local`**: the failures trace to a small, identifiable change, even if the rest of the method was
  rewritten. For example, a different constant or keyword, a changed condition or comparison, a missing or
  extra branch, an off-by-one, or a missing step.
- **`redesign`**: the failures trace to a substantially different approach for the behaviour the tests
  exercise, and not to one small change. For example, the data is stored in another structure, the method
  returns a different kind of result overall, a method takes different parameters, or the method works by a
  different algorithm.
- **`cannot_tell`**: the diff does not show which change causes the failures.

If the groups have different causes, answer `local` if the failures of any group trace to a small change,
and `redesign` only if the failures of every group trace to a redesign. Name the diff lines in the reason.

## Output

Return the filled template of your sheet as one JSON array: the same cases and groups, in the same order,
and nothing else.

An invented example (not from any sheet):

```json
[
 {"case": 0,
  "groups": [{"group": "G1", "n_tests": 4, "verdict": "open", "basis": "none_negative_empty",
              "reason": "G1-L1 to G1-L3 all build BoundedQueue(-5); the docstring says nothing about a negative capacity"},
             {"group": "G2", "n_tests": 2, "verdict": "specified", "basis": "",
              "reason": "G2-L1: BoundedQueue(3); push(1); pop() returns None in the fault; docstring of pop: 'Return the oldest item.'"}],
  "change": "local", "change_reason": "pop reads self.items[-1] instead of self.items[0]",
  "confidence": "high", "notes": ""}
]
```

- `verdict`: `specified`, `open` or `cannot_judge`. `basis`: one of the five bases when `open`, else `""`.
- `reason`: one or two sentences. Cite the lines; quote the specification exactly for `specified`.
- `change`: `local`, `redesign` or `cannot_tell`.
- `confidence`: `low` if any group is `cannot_judge` or a verdict rests on ambiguous wording, `medium` if a
  verdict was a close call, `high` otherwise.
- `notes`: anything uncertain or worth a second look; empty otherwise.
