# Project files

The user and the agent read the same files. The files decide, not the memory of the conversation.

## Folder
`<project>/research-projects/<YYYY-MM-DD>-<slug>/`
| File | Holds | Template |
|---|---|---|
| `problem-statement.html` | question, reader, use, scope | yes |
| `issue-tree.html` | structure, what each branch must bring back, state, answer so far | yes |
| `research-notes.html` | facts per branch with the original words and source; the log of new information | yes |
| `conclusions.html` | judgments, evidence, counter-evidence, the user's verdicts | yes |
| `outline.html` | what each section says and how it is shown | yes |
| `sample/` | one finished section | no |
| `final/` | the full text; written only after the sample is confirmed or skipped | no |
| `interviews/` | guides (the file name contains `guide`) and minutes | yes |
| `calculations/` | scripts, inputs, outputs | no |
| `sources/` | stored source texts | no |
| `archive/` | replaced versions, name with date | no |
| `progress.md` | position and confirmations only | yes |

Templates are in `<root>/templates/`. Copy the file, replace every `[[...]]`, delete the parts marked "decision only" for an exploratory project; the other headings keep their numbers. In a first version also delete "Changes in this version" with its heading. Make a subfolder when its first file is written. Write the content in the language of the user. Keep file names, section order, headings, column heads, state words and tags in English: the programs read them.

## Rules
- One current copy per file. Before a large change copy the old one to `archive/`; then edit in place and fill "Changes in this version".
- The branch numbers of the issue tree are used in every file. Keep numbers stable; when one changes, list old and new.
- The conversation and a file disagree: ask the user, then correct the file.
- Before each step read its skill and the files it needs again, however recent they seem.
- A version the user edited is the newest version. Never revert the user's edits.
- Files that wait for an update are marked "needs update" at the top. Nothing is built on them until they are updated.

## progress.md
The programs read this file. Keep the field names and the table exactly. `check_project.py` checks this file, the numbering, the state words and leftover `[[ ]]` in all files.
```
# Progress
Plugin: strategy-research
Status: in progress
Type: exploratory
Current step: Issue tree
Waiting for: Issue tree

| Step | State | Date | User's words |
|---|---|---|---|
| Framing | confirmed | 2027-01-05 | "Yes, that is the question" |
| Issue tree | awaiting confirmation | | |
| Judgments | not started | | |
| Outline | not started | | |
| Sample | not started | | |
| Full text | not started | | |
```
- `Status`: in progress, paused, done. `Type`: exploratory, decision. `Waiting for`: none when nothing waits; name every step that waits, separated by commas; an interview guide is named beside them, it has no row.
- State of a step: not started, awaiting confirmation, confirmed, skipped, needs update.
- `confirmed` and `skipped` need the user's own words, in any language. Never write them from an inference.
- At every stop set `Current step`, `Waiting for` and the row to `awaiting confirmation`, in the same edit. When the user decides, set the row, the words and `Waiting for` at once. A returned step goes back to `awaiting confirmation`, and the later steps it affects to `needs update`.
