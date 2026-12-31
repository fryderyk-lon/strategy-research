# Evaluating models and agents

## What question it answers
How a model or product is to be evaluated, and whether a published score or a lead can be trusted.

## Building an evaluation
1. Read real outputs first, about a hundred if there are that many. Note what fails, group the notes, count the groups. The dimensions come from the failures, not from a list of qualities.
2. Start with 20 to 50 tasks from real failures. Include cases where the behaviour should not occur.
3. Prefer pass or fail with a written condition to a scale of one to five.
4. A model as judge: compare it with human labels; report how many failures it catches and how many good outputs it lets through.
5. Read transcripts of failed tasks. A strange score is often the fault of the grader.

## Judging a score or a lead
1. Compare two models on the same questions, by the difference per question with an interval. Questions that share a text are one group.
2. Repeated success: 75% per try is about 42% for three in a row when the tries are independent. Failures often have one fixed cause, so repeat each task and count.
3. Before quoting a benchmark ask: can an agent that does nothing score; do the tests pass wrong solutions; was the setup the same for all; was the task in the training data.

## Exhibit
Failure types by frequency; difference between models with interval; list of faults of the benchmark.

## Examples
- An agent returning empty answers scored 38% on τ-bench, because some tasks were meant to be impossible.
- Opus 4.5 first scored 42% on CORE-Bench; faults in grading and setup explained much of it.

## When not to use it
- No output exists yet: write trial tasks, and replace them when real ones come.

## Source strength
First-hand: Anthropic, 2024 and 2026; Husain and others, evals FAQ, 2026; Zhu and others, 2025. The question on training data is inferred.
