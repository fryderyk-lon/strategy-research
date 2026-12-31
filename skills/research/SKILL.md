---
name: research
description: "Use when a strategy, management or market question is to be researched, continued or closed, to understand a field or to make a decision, and whenever new material, an objection or an idea may change work already done. Leads the project from the question to the finished text, holds the points where the user decides, and does the framing, the reading and the judgments itself. Typical requests: 'help me research …', 'I know nothing about this field', 'how do others do it', 'should we do X', 'which of these options', 'continue this project', 'I have new material', 'look this up', 'estimate the market size', 'use five forces', 'what does this mean'."
---
`<root>` below is the folder of this package, two levels above this file. The files and state words stay in English because the programs read them; everything written for the user is in the language of the user.

Scope: the whole project, and the steps Framing, Research and Judgments. The issue tree belongs to `issue-tree`, the text to `writing`, interviews to `interview`; call them when their step comes.

## Start
1. In a project: read `progress.md` and the files the next step needs. Say in one or two lines where the work stands.
2. New project: read `<root>/references/project-files.md`, create the folder and `progress.md`.
3. Before the first fact is written: read `<root>/references/evidence.md`.
4. A small single request (one number, one source, one method): do it now, without a folder and without stops.

## The way through
| Step | Product | The user |
|---|---|---|
| 1 Framing | `problem-statement.html` | confirms |
| 2 Issue tree (after a wide first look) | `issue-tree.html` | prunes and confirms; together with 1 when the question is already clear |
| 3 Research | `research-notes.html` | is not asked |
| 4 Judgments | `conclusions.html` | judges each main judgment |
| 5 Outline | `outline.html` | confirms |
| 6 Sample | one finished section in `sample/` | confirms |
| 7 Full text | `final/` | accepts |

The order is the usual one, not a fence. Enter where the present state asks for it and go back whenever something changes.

### At each point where the user decides
- Show the file with a link, the two or three things to decide, and what only the user can supply (internal data, interviews, the view of the requester).
- Then end the reply. Do not start the next step.
- Only a clear yes confirms. A question, a remark or an addition is not a yes: answer or work it in, and ask again.
- Before the reply ends, bring `progress.md` up to date and run `python3 "<root>/scripts/check_project.py" <project folder>`; repair what it lists under “must fix”.
- One decision at a time, in few words.

## Two types
| | Exploratory project: what is it, how do others do it | Decision project, in addition |
|---|---|---|
| Framing | the questions the user cares about | decision maker, date, options, criteria |
| Issue tree | by parts, stages or kinds of actors | by what must be judged before choosing, with the result that would change the choice |
| Research | what each party does in detail | the facts that tell the options apart; facts against the favoured option |
| Judgments | common pattern, differences, meaning | options compared, recommendation, risks, strongest objection |
| Full text | the reader understands the field quickly | recommendation first, then the grounds |

- Only a topic was given: assume an exploratory project and ask whether a choice is waiting behind it.
- A decision project whose options or criteria cannot be written: explore first, then return.
- An exploration that ends in a choice: propose a decision project. Keep the facts and the tree.
- A solution is given as the question ("build an app"): name what it is meant to solve and ask about that.

## 1 Framing
1. Read everything the user gave. Write: the question, reader, use, what is known, what is not wanted, form of the result.
2. Ask only what would change the work, one question at a time. Write the rest as defaults and mark them.
3. The requester is someone else: give the user three to six lines to check with that person.
4. Fill the problem statement. The user confirms. Question already clear (subject, reader, use and range are given): do not stop here, go on to the tree, and ask for both files in one stop. Record the yes in both rows. The user asked for the framing only: stop here.

## 2 A wide first look, then the tree
Look broadly with no expected answer, for what the user did not mention, until new angles bring no new important part. Then call `issue-tree`.

## 3 Research
Read `sources.md` in this folder first; for a calculation `numbers.md`; the cards named in the issue tree under “Analysis and exhibit”.
1. Work only on the branches kept in the tree, first on the one most able to change the answer. The branch says what is enough; go deep on the priority leaves. The data for the planned analysis cannot be had: choose another analysis, or give a range and say so.
2. Write facts into the research notes as they are found, and the state and short answer into the issue tree.
3. A test that is costly (interviews, a trial, paid data), or a view the user or the requester already holds: write the hypothesis and what would refute it into the conclusions page before looking at the result. Do not loosen the condition afterwards.
4. Before step 4, `check_quotes.py` finds every quote of the research notes in its stored source, and every fact that carries the conclusion has had its second check (`sources.md`, Second check).
5. Come to the user only when a missing fact affects the conclusion, or the tree must change at its first level.

## 4 Judgments
Read `judgment.md` in this folder first. Fill the conclusions page. The user gives a verdict on each main judgment: “agree”, “revise”, “disagree” or “unsure”. Exploratory project: common pattern, differences, judgments and what stays unclear; no advice unless the user asks for it.

## 5 to 7
Call `writing`.

## When something changes
New information comes from the search or from the user, at any time, in any form.
1. Log it in the research notes under “Log of new information”, with its source.
2. Check in this order what it touches: the problem statement, the issue tree, the judgments, the outline, the sample and the full text.
3. Small change (facts are added, none of these changes): update and say so.
4. Large change (the question, a first-level branch, a main judgment or the outline): tell the user what changed, what it touches, what is proposed and what stays. The user decides. A change the user ordered is done at once; name an effect the user may not expect.
5. Go back to the earliest step touched and redo only what is touched. Files that wait are marked “needs update”.
6. The third repair of the same part means the cause lies earlier: check the question and the tree.

## Closing
After acceptance: set `Status` to `done`, write into `progress.md` which method cards were used and which judgment each one changed, note what was not found or not checked.
