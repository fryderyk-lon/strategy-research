# Building a model that can be checked

## What question it answers
- How to lay out a calculation so a reviewer can follow and check it.
- Keep inputs, calculations and outputs apart, flowing one way; state unit and time basis for each value (real or nominal, thousands or millions, annual or per period); compute each quantity once; same formula along a time series; no business constants buried in formulas; checks for quantities that must be equal, with a tolerance; one master check that collects them.
- Keep an assumption log (content, effect and reliability, who and why, who approved), a decision log and a data log; list the model's limits and weaknesses with it; keep versions showing what changed, why, when, by whom.
- Separate verification (built as designed, no errors) from validation (fit for purpose); scale assurance to impact.

## When not to use it
- As a template: how this lands in scripts for an agent (inputs in a separate file with unit, source and date; assertions; master check) is our inference, since no source covers agent-built models.

## Common misuse
- Mixed units; one number computed in two places; checks left undone because the result looks reasonable.

## What data it needs
- A separate inputs file with unit, source, date; scripts under `calculations/` (see `numbers.md` of `research` and `<root>/scripts/check_numbers.py`).

## Source strength
First-hand: ICAEW Financial Modelling Code 2024, the FAST standard 02c, and the UK Aqua Book (2025 update). The application to agents: inferred.
