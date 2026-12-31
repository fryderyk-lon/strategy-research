# AI capability: cost to run, cost to build, time to wait

## What question it answers
What a task costs to serve, what it takes to reach a rival's level, and whether to build now, use an open model, buy or wait.

## Cost to run
1. Fix the load: input and output tokens, share of cached input, delay the user accepts, calls per task.
2. Cost per million tokens = hourly cost of a chip × 1,000,000 ÷ (3,600 × tokens per second per chip). Take the throughput at the same delay.
3. Cost per task = tokens of all its calls ÷ 1,000,000 × cost per million, ÷ utilisation. Leave out the last division when the throughput is already an average over idle hours. Input and output have different throughput: calculate them apart. Check: $2 an hour, 1,000 tokens per second, 2,000 tokens per task, full use: about $0.0011. Compare with revenue per task. The list price of an API is not the cost.

## Cost to build
List final training, experiments and failed runs, data, people, serving. Say what a published figure leaves out. DeepSeek-V3: $5.576 million for 2.788 million GPU hours at $2; earlier research and experiments are excluded. Epoch AI put the final run at 9.6% of research compute at OpenAI, 22.6% at MiniMax and 12.3% at Z.ai.

## Time to wait
1. Write the need as a test with a pass mark.
2. Find which models pass, since when and at what price; separate closed and open ones.
3. Estimate when an open model passes and what it will cost then. Read the licence of the model for limits on size and use.
4. For the longer view name the resource that runs out first (power, chips, data, delay), each limit in the same unit.

## Exhibit
Timeline of models that pass, with price on a log scale; a table of cost items with low, middle, high and source.

## Examples
Price for the level of GPT-4 on PhD-level science questions fell 40 times a year; other levels 9 to 900 times. Open models are about four months behind on a general index. Both change fast: look up the current figure.

## When not to use it
- The product only calls an API and the cost does not change the choice.
- Misuse: a general index applied to a narrow task; offline throughput for a live product; the ratios of three companies as constants.

## Source strength
First-hand: SemiAnalysis for the formula; DeepSeek-V3 report; Epoch AI, 2024 to 2026. Reading these together for a decision is inferred.
