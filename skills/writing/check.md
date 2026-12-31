# Checking a text

1. `python3 "<root>/scripts/check_project.py" <project folder>` checks quotes with a stored source, numbers, page structure and the project files. Repair what stands under “must fix”. Look at each item under “please judge”; a number without a basis is traced or taken out. A text outside a project: run the `check_*.py` scripts that fit.
2. Open the page or the exported PDF and look at every part. No browser or viewer: run `python3 "<root>/scripts/check_render.py" <file>` for an HTML or Markdown file, and ask the user to look at layout, charts and page breaks; list them as not checked.
3. A subagent that did not write compares each claim with the research notes and the stored source. It reports, it does not edit.
4. A subagent that has seen no material gets only the text and answers: what question does it answer; what is the conclusion; what does it rest on; what would the reader do next; which passages are unclear; which only list facts and explain nothing. It also reads the headings alone and says what they tell. Compare with the conclusions page. A wrong or missing answer shows the place to rewrite.

## What counts as serious
- The question of the problem statement is not answered, or the answer is hard to find.
- A fact, number or quote does not match its source. A judgment or an unknown reads like a fact.
- The text contradicts what the user confirmed.
- Decision project: the recommendation does not follow from the findings, or an obvious option is missing.

## Report
Say whether the text can go out, can go out after named repairs, or cannot. List serious findings with place and proposed repair, then what was not checked. A text written by someone else is not changed until the user decides. Costly or irreversible decision: propose card `challenge`.
