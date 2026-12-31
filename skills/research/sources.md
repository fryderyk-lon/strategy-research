# Finding and reading sources

- The kept branch says what to look for; its Analysis and exhibit says which figures the analysis needs. Look for those first.
- Store each source that is used in `sources/`. A blocked page: try the publisher's PDF, an archive copy or another outlet, and say which copy was read.
- Not found after a second, different angle: mark “not found” or “needs interview” and say where the search looked.
- What a company says is set against its traces: prices, release notes, job ads, user complaints, filings.

## Full reading by a subagent
A text of more than a few pages is read in full by a subagent; one reader per long text. Short texts are read in full by the main agent.
The reader gets the path of the stored text, the branches concerned and what is enough for each; no expected answer. It reads from the first line to the last, in consecutive parts.
It returns:
| Part | Content |
|---|---|
| Coverage | total length, the parts read with line or page numbers, the parts not read and why |
| Facts by branch | the fact, the original sentence, its place |
| Not asked but important | content that fits no branch or contradicts one |
| Not in the text | which requirement the text does not answer |

A summary alone is not accepted. Coverage has a gap: send the reader back. The main agent runs `python3 "<root>/scripts/check_quotes.py" research-notes.html --sources-dir <project folder>` and repairs what it reports; a quote listed as not checked gets its own row or block with one `source:`. It then opens the passages the conclusion rests on and reads them with their context.

## Second check
A fact that carries the conclusion, from a long or a short text or from the user's material, is checked before step 4 by a subagent that did not find it. It gets the claim and the stored source, not the conclusion, and answers: supported, partly, or not.

Doubtful or conflicting sources: cards `source-evaluation` and `triangulation-and-source-motive`. Chinese official figures: `china-official-data-definitions`.
