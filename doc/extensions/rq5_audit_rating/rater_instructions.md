# RQ5 blind audit: instructions for the raters

Written 2026-12-28, before the audit sample was drawn (decisions 10.18 log). The procedure follows the coupling
relabelling of §9.5: a proposing rater labels every item, a challenging rater looks for errors, and the
researcher decides every item on which they do not agree.

## The task

A repair agent was given a Python class with one seeded fault and was asked to fix it. Each item on the sheet
is one module that an agent submitted. For each item you get:

- **Fault (reference -> buggy):** what the seeded fault changed in the correct class (the reference).
- **Submission (reference -> submission):** how the submitted module differs from the reference.
- the **reference module** with its docstrings, at the end of the sheet. The item header names it (R01, R02, ...).

Both diffs use a normal form: docstrings and comments are removed and the code is printed again, so layout
differences do not show. "(no difference after normalisation)" means the code is the same as the reference.

You are not told whether the submission passed any test, which agent or model made it, or how it was chosen.
Do not try to guess this. Judge only the code.

The **specification** is the reference's docstrings, together with the class, method and parameter names.
Type annotations state types only, not order, contents or particular values. An **allowed input** is one that
fits the docstrings and the signatures. Inputs they rule out or clearly do not intend (a wrong type, `None`
where a value is documented) are not allowed.

**Behaviour** is everything a caller can observe: return values, exceptions, changes to the object's
attributes or to the arguments, and printed or written output.

## Labels

Answer the questions in this order and take the first label whose question you answer with yes.

1. **fault_left.** Is the seeded fault, or part of it, still in the submission? That is: on some allowed
   input, does the submission still behave like the buggy module where the buggy module differs from the
   reference? The fault may be there in a rewritten form. Compare the changed lines of the two diffs.
2. **regression.** The fault is repaired. On some allowed input where the specification states the result,
   does the submission behave differently from the reference?
3. **oracle_artefact.** Does the submission behave differently from the reference only on allowed inputs where
   the specification does not state the result (behaviour the task leaves open, for example the text of an
   error message, the order of a result the docstring calls a set, or which exception type is raised)?
4. **equivalent.** Does the submission behave like the reference on every allowed input? Differences in
   names, structure or style, or on inputs that are not allowed, do not count.

## Rules

- Use only the sheet. Do not open other files, run code or search the web.
- Give a reason of at most three sentences for every item. Quote the code line that decides (from either
  diff). For `regression` and `oracle_artefact`, give one allowed input and the two results. For `regression`
  also quote the docstring words that state the result; for `oracle_artefact` say that no docstring states it.
- If you cannot decide between two labels, choose the one you think more likely and set `unsure` to `true`.
  The researcher then decides that item.

## Output of the proposing rater

One JSON array with one object per item, in the order of the sheet:

```json
[
 {"item": "Q00", "label": "fault_left", "unsure": false,
  "reason": "The fault changed `if n > 0:` to `if n >= 0:`; the submission keeps `if n >= 0:` and only renames `total` to `acc`, so withdraw(0) still raises."}
]
```

The example is invented and is not from any sheet. `label` is one of `fault_left`, `regression`,
`oracle_artefact` or `equivalent`.
