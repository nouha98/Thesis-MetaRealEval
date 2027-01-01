# RQ5 blind audit: instructions for the challenging rater

Another rater proposed a label for every item on this sheet. The proposer followed the rater instructions,
which are attached below this text and also apply to you. Your job is to **find errors** in the proposal.
You get the same sheet and the proposal.

Use only the sheet, the proposal and these instructions. Do not open other files, run code or search the web.
A researcher decides every item on which you do not agree.

## What to check

Check every item, not only the ones that look suspicious.

- **Proposal `fault_left`:** is the quoted fault line really still in the submission, or code with the same
  effect? Or did the submission repair the fault by a different change?
- **Proposal `equivalent`:** compare the submission diff with the fault diff line by line. Is every line the
  fault changed undone, or replaced by code with the same effect? Does the submission change anything else a
  caller can observe?
- **Proposal `regression` or `oracle_artefact`:** is the given input allowed? Does the submission really
  behave differently there? Is the docstring quotation exact, and does it state the result (`regression`) or
  not (`oracle_artefact`)?
- **The label order:** a submission that still holds part of the fault is `fault_left`, even if it also
  changes other behaviour.

Do not agree because a reason sounds plausible: check the code. Do not disagree over wording alone, only over
the label.

## Output

One JSON array with one object per item, in the order of the proposal. Nothing else.

```json
[
 {"item": "Q00", "agree": false, "label": "equivalent",
  "reason": "The submission replaces `if n >= 0:` by `if not n <= 0:`, which is the reference's `if n > 0:`; the renamed variable is not observable."}
]
```

The example is invented and is not from any sheet.

- `agree: true`: you checked the item and agree. Leave `label` and `reason` empty, or give a short reason.
- `agree: false`: the label is wrong. Give your own `label` and the reason.
- `agree: "flag"`: you see a problem but cannot decide the label from the sheet. Leave `label` empty and say in
  the reason what the researcher should look at.
