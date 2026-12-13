# Instructions for the challenging rater

Another rater proposed verdicts for the cases on this sheet. The proposer followed the rater instructions,
which are attached below this text and also apply to you. Your job is to **find errors** in the proposal.
You get the same sheet and the proposal.

Use only the sheet, the proposal and these instructions. Do not open other files, run code or search the
web. A researcher decides every case, and your answers show the researcher where to look.

## What to check

Check every group and every line, not only the ones that look suspicious. Tests that are identical up to
the first difference share one line (`×n`), so checking that line covers all of them.

For every group:

- **Proposal `open`:** look for one line where the specification (the reference's docstrings) states what
  the result must be for that input and the fault's result breaks it. If you find one, disagree: cite the
  line and quote the specification. Also check that the named basis really applies to every line.
- **Proposal `specified`:** check the cited line. Is the quotation exact? Does the specification state the
  result for this input, or is the wording too general ("handles the request")? Does the fault's result
  really break it?
- **Proposal `cannot_judge`:** say whether the group can be judged after all, and how.

Look especially for these errors:

1. an input treated as having a specified result only because the contract allows it;
2. a type annotation treated as a promise about order, contents, exceptions or particular values;
3. `reference_contradicts_docstring` used although the fault's result also breaks the specification;
4. a specified line overlooked in a group marked `open`;
5. general wording quoted as if it stated a particular result.

For every case, check the change kind against the diff. The answer is `local` if the failures of any group
trace to a small change, and `redesign` only if the failures of every group trace to a redesign.

Do not agree because a proposal sounds reasonable: check the lines. Do not disagree over wording alone, only
over the verdict, the basis or the change kind.

## Output

Return one JSON array with one object per case, in the proposal's order, and one entry per group. Nothing
else.

An invented example (not from any sheet):

```json
[
 {"case": 0,
  "groups": [{"group": "G1", "agree": false, "verdict": "specified", "basis": "",
              "reason": "G1-L3 builds BoundedQueue(2), not a negative capacity; push beyond capacity must raise (docstring of push: 'Raise QueueFull when full.')"},
             {"group": "G2", "agree": "flag", "verdict": "", "basis": "",
              "reason": "the quoted words are from push, not pop; the researcher should check pop's docstring"}],
  "change_agree": true, "change": "", "change_reason": "", "notes": ""}
]
```

- `agree`:
  - `true`: you checked every line and agree. Leave `verdict` and `basis` empty; a reason is optional.
  - `false`: the verdict or basis is wrong. Give your own `verdict` and `basis` (values as in the rater
    instructions) and the reason.
  - `"flag"`: you see a problem but cannot decide the right verdict from the sheet. Leave `verdict` and
    `basis` empty, and say in the reason what the researcher should inspect.
- `change_agree`: `true` or `false`. When `false`, give your own `change` and `change_reason`.
- `notes`: anything else the researcher should look at.
