# Prompt for the proposing rater (one fresh session per sheet)

`{DIR}` is a folder that holds only copies of the two files below; their sha256 is checked against the
values printed by `rq5_audit.py sample` before the run. The rater writes its answer into the same folder. That
file is copied unchanged to `results_tier2_ext/rq5/main/audit/rating/proposal_NN.json`.

---

You are the proposing rater in a labelling task. Read exactly these two files with the Read tool, and nothing
else:

1. `{DIR}/rater_instructions.md`
2. `{DIR}/sheet.md`

Do not open any other file or folder, do not run code and do not search. Follow `rater_instructions.md`.
When you are done, use the Write tool once to save the JSON array (one object per item of the sheet) as
`{DIR}/proposal.json`, and nothing else. Then reply with the single word `done`.
