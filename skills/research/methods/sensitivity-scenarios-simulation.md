# Sensitivity, scenarios and simulation

## What question it answers
- Which inputs the result is most sensitive to, what the result is across a limited set of scenarios, and when a simulation is justified.
- One-at-a-time sensitivity answers which input matters, not how likely combinations are; inputs that move together are changed together in a scenario.
- Scenario analysis carries more information than a best/worst pair but is only as good as its inputs: scenarios must be realistic and cover the range of what can happen.
- A forecast: build it from two independent views (buyers and sellers) and keep the difference; take the country or segment furthest ahead as the worst case; then vary the two largest parts together in a grid of three by three and say what each corner needs to happen. Example: BCG on US mail, all nine cells below the volume of 2009.
- Simulation is justified when the input distributions are supported by data and the correlations can be estimated, or the tails matter. Otherwise use a limited set of scenarios with stated assumptions. This test is our synthesis of two sources, not a statement by either.

## When not to use it
- Simulation where the distributions are guesses: it gives good-looking output even from random inputs.
- Averages in place of distributions where tail risk matters: the source's example is a county that planned on the average rate and ignored a small chance of a very large loss.

## Common misuse
- Using risk-free discounting because a distribution was used: simulated cash flows are still expected values.
- Treating tornado charts or the "how many variables are worth measuring" figure as sourced: not read, search summary only.

## What data it needs
- Inputs with ranges and their basis; for simulation, data behind each distribution and the correlation between inputs.
- The arithmetic by script with checks (see `financial-model-discipline.md`).

## Source strength
Grid: BCG 2010, page 20, first-hand; the real volume of 2020 fell outside the grid, so the width needs a reason. First-hand: Damodaran's paper on probabilistic approaches, Savage's 2002 HBR article (a course-site copy used only to check). The choice test is inferred. Hubbard's book was not read.
