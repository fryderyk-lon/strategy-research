---
name: interview
description: "Use when an answer has to come from people: finding and comparing experts, writing an interview guide or a questionnaire, or turning a transcript or notes into minutes and findings. Typical requests: 'write an interview guide', 'what kind of expert do we need', 'which of these experts', 'write the recruiting note', 'write up this interview', 'here is the transcript', 'the expert contradicts the published figures', 'make a questionnaire'."
---
`<root>` below is the folder of this package, two levels above this file. The files and state words stay in English because the programs read them; everything written for the user is in the language of the user.

Scope: what published sources cannot give. Products in `interviews/`: recruiting note, comparison of candidates, guide, minutes.

## Start
In a project read the issue tree and the research notes. Take the branches marked “needs interview”, “not found” or “partly found”. Settled and published: do not ask. Uncertain: confirm. Not published: obtain.

## Choosing people
1. Recruiting note: who is wanted, what the person must have done personally, what is to be learned in broad terms, one test question whose answer shows real experience.
2. Compare candidates in one table: company, role and period, closeness to the facts, price, answer to the test question, doubts. Mark an answer that is generic or looks machine-written. Recommend with a reason.
3. No fixed number of people. Stop when another person adds nothing new.

## Interview guide
Copy `<root>/templates/interview-guide.md`.
- 60 minutes hold 10 to 13 questions. The 5 to 7 that must be answered are marked ★ and come first.
- One short, direct question about real practice: "The last time you closed a store, which number did you look at?" Below it only what to listen for. No follow-ups, no explanations.
- A published figure: note “show only after the answer”.
- Customers about their own choices: ask about the last time; card `<root>/skills/research/methods/interview-guide.md`.
Stop: the user confirms the guide before it is used; until then `progress.md` names it under `Waiting for`. The user or the agency contacts the person.

## Minutes
Copy `<root>/templates/interview-minutes.md`. The transcript goes to `sources/`. A long one is read in full as `<root>/skills/research/sources.md` says.
1. Keep apart what the person did or saw, heard, and concluded. Unclear words and figures: list them for the user with the time in the recording.
2. Differences from published sources: first ask whether stage, version, definition and range are the same. On what the person did or saw, the interview goes first and the published version is noted. A published figure that covers more cases than the person saw is not replaced: show both and list the point as open. An inner contradiction: show the arithmetic.
3. Word only when the user asks for it; made from this file.
4. After the user settled the unclear places: write the facts into the research notes, log the interview under “Log of new information”, and handle it by "When something changes" of `research`.

From three interviews on: card `qualitative-coding-and-counts`. Questionnaire: only to measure what is already understood; cards `questionnaire-design` and, for prices, `pricing`. The cards are in `<root>/skills/research/methods/`.
