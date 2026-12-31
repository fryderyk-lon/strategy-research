---
name: writing
description: "Use when findings or judgments are to become a text for a reader, or when a finished text is to be checked before it is sent. Settles the detailed structure first, then one finished section, then the full text, and checks facts and readability before delivery. Typical requests: 'turn this into a report', 'give me a structure first', 'write an outline', 'write one section as a sample', 'write the full text now', 'write a summary', 'revise this paragraph', 'check this report', 'look it over before it goes out', 'can this be trusted'."
---
`<root>` below is the folder of this package, two levels above this file. The files and state words stay in English because the programs read them; everything written for the user is in the language of the user.

Scope: the outline, the sample and the full text. The reader finds the answer at once, understands it at first reading and can use it.

## Start
- In a project read `progress.md`, the problem statement, the issue tree, the conclusions page and the parts of the research notes that are used. A judgment without the user's verdict, or a file marked “needs update”: settle that first.
- Read `<root>/references/evidence.md`. At each stop update `progress.md` and run `check_project.py`, as `research` says.
- A request outside a project (a paragraph, a summary, a check): do it now from what was given; mark claims without a source.
- A company style is asked for: that company's skill decides headings, length, layout and words, from the outline on.

## 1 Outline
Copy `<root>/templates/outline.html`.
1. Write the main conclusions first; Decision project: the recommendation. Read `<root>/skills/research/examples.md` for the depth expected.
2. Order the sections by the reader's questions, not by the course of the research. Whole before parts: common pattern, differences, then single cases.
3. For each section write: heading, the question it answers, the content point by point, how it is shown, the branch numbers it uses. Fine enough that the user can see the page before it exists. Not "how each company does it", but which companies, on which points, in which table with which columns.
4. The charts planned in the issue tree carry the main sections. Options for format: card `report-format`.
5. Say what goes to the appendix, what is left out, and which section becomes the sample.
Stop: the user confirms.

## 2 Sample
Write one section completely in its final form: real content, format, tables and figures. Exploratory project: take the section that shows the most of the later text, usually one with a judgment and a comparison. Decision project: take the section with the greatest effect on the choice. Save it in `sample/`.
Stop: the user confirms. Turn each remark into a rule for the rest and write it under “Writing requirements” in the outline. A sample was rejected: find out whether question, structure or writing is at fault, and go back there.
After the yes, look once more at the priority leaves of the issue tree: does the sample show that another branch matters more or needs more depth? If so, research it before the full text; a changed main judgment goes to the user.

## 3 Full text
Write nothing to `final/` until `progress.md` shows the sample as `confirmed` or `skipped`. In Claude Code a hook enforces this; do not work around it. The user says to skip the sample: record `skipped` with the user's words.
1. Read the outline, the conclusions page and, unless it was skipped, the confirmed sample again, then write by them. Three layers: conclusion, key content, details in the appendix. One thing is said in one place.
2. Descriptions of others follow their real course (where it starts, what is looked at, who does it, by what standard, what results).
3. A limit that changes the reader's judgment stands once, beside the conclusion it limits. Judgments are marked as judgments.
4. The strongest objection to a recommendation is answered in the text. Sources stand beside the facts or in the appendix, with their date.
5. Check it as `check.md` in this folder says. Repair what is wrong.
Stop: the user accepts.

## After delivery
The user's edited version is the newest. Keep the edits; bring the conclusions page and the research notes into line when facts or judgments changed. A remark on content is handled by "When something changes" of `research`.
