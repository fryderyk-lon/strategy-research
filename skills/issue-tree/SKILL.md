---
name: issue-tree
description: "Use whenever the structure of a question is to be seen, built, pruned, checked or updated, at any time and as often as needed. Shows the user what the question consists of, so that the user decides what is looked into and what is not, and keeps the state and the answer so far of every branch. Typical requests: 'break this question down', 'build an issue tree', 'drop this branch', 'add a part', 'only look at these cases', 'update the tree with the new material', 'is this split right', 'how far are we'. Also when new content fits nowhere in the tree."
---
`<root>` below is the folder of this package, two levels above this file. The files and state words stay in English because the programs read them; everything written for the user is in the language of the user.

Scope: `issue-tree.html`. The tree carries the project: it says what to look into, and new findings change it.

## Start: what is there
| State | Do |
|---|---|
| no tree | Build |
| a tree, and new material, an idea or a change of scope | Update |
| a tree the user supplies | Check it against its question, name the flaws, propose a correction; do not start another |

In a project read `progress.md`, the problem statement, the issue tree and the research notes first, and `<root>/references/project-files.md`. Too little is known about the field to see gaps: take the wide first look of `research`. The user wants the tree at once: build it now and mark uncertain branches “assumed”.

## Build
1. Write the root: one question, the same as in the problem statement.
2. Draw two or three splits on different dimensions. Take the one that answers the root most directly. Show only that one, and say by what it divides.
   - Exploratory project: by parts, stages or kinds of actors.
   - Decision project: by what must be judged before choosing. The options stand above the tree, not in it.
3. Go down until each leaf is a question that facts can answer. Test the tree with the rules below.
4. Write for each leaf what must be found and how fine. Decision project: also the result that would change the choice.
5. Mark the priority leaves. Propose what to prune, each with a reason.
6. For each priority leaf choose the analysis: read `<root>/skills/research/methods/index.md`, find the kind of question, open the card that fits. Write under “Analysis and exhibit” the analysis, the judgment it can change, and the chart or table it ends in. It changes no judgment: leave it out. No card fits: design an own analysis, with the reason. A plain fact needs none.

## Update
1. Judge each new item:

| Effect | Do |
|---|---|
| fits a branch | add it, update state and answer, tell the user |
| a first-level branch would be added, merged, split, moved or removed | say why and what it touches; the user decides |
| belongs to a pruned branch and would change the conclusion | propose to restore it; the user decides |
| several items fit nowhere, or one fits in several places | the split is wrong: propose another |
| the root itself changes | back to Framing in `research` |

2. A change the user orders is done at once. If it leaves a gap or an overlap, say so in the same reply.
3. Fill “Changes in this version”. Bring the other files into line, or mark them “needs update”.

## Rules for a split
- One dimension per level, written beside the parent. Not: site selection, store building, franchisees side by side; the first two are stages, the third is an actor.
- Branches do not overlap and together answer the question above them.
- What is asked of every branch (definition, standard, who does it) is a common item to look up, not a branch.
- Several companies or products compared: the tree holds the questions, the subjects are named beside them. Kinds of subjects that work differently may be the first level. Many subjects: card `<root>/skills/research/methods/multi-object-comparison.md`.
- No branch "Other", no solutions and no report chapters as branches.
- Test with six or more real facts or cases, chosen because they are hard to place. One that fits nowhere or twice shows a fault: mend the split, do not explain it away.

## Show
- Copy `<root>/templates/issue-tree.html`. Everyday words; the user has not seen the method.
- Look at the page once in a browser before it is handed over. No browser: run `python3 "<root>/scripts/check_render.py" <page>`, and tell the user that the layout was not looked at.

## Stop
New tree, or a change at the first level: record `awaiting confirmation` in `progress.md`, show the page, end the reply. The problem statement not yet confirmed because the question was clear: show both files and ask for both in this one stop. After the yes, the branches kept are the range of the reading. Only details changed: go on. A single request outside a project: deliver the tree in the same reply; no project files are needed.
