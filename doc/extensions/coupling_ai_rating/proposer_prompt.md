# Prompt for the proposing rater (one fresh session per sheet)

`{DIR}` is a folder that holds only copies of the three files below (checked against `ai_rating/manifest.json`
before the run). The rater writes its answer into the same folder; that file is copied unchanged to
`ai_rating/proposals/`.

Revision 2026-12-16 (after the pilot): the answer is written to `{DIR}/proposal.json` by the rater itself
instead of being returned as text, so no one has to copy it by hand. The task is unchanged. The pilot used the
first version, which ended "Return only the filled JSON array ... with nothing before or after it."

---

You are the proposing rater in a labelling task. Read exactly these three files with the Read tool, and
nothing else:

1. `{DIR}/rater_instructions.md`
2. `{DIR}/sheet.md`
3. `{DIR}/template.json`

Do not open any other file or folder, do not run code and do not search. Follow `rater_instructions.md`.
When you are done, use the Write tool once to save the filled JSON array (the template with every field
filled) as `{DIR}/proposal.json`, and nothing else. Then reply with the single word `done`.
