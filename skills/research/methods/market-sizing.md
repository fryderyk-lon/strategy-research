# Market sizing by more than one route

## What question it answers
- How large a market is, as a range with the assumptions that drive it, and how far the routes agree.
- Routes in the source: top-down (adjust a parent-market estimate by geography, product definition and customer segment, recording each source), bottom-up (buyers times average spend, with a table of assumption, value and source), and a revenue proxy from comparable firms (revenue divided by share). A route is only an estimate when its inputs have sources or are stated assumptions; two unsourced assumptions multiplied are not an estimate.
- Do not take one analyst report as the end point: record its method (geography, product definition, base year, growth assumptions) first.
- Settle the definition before the number: definition, year, currency and unit, revenue or volume. Give a parent market, the target sub-market, and the reason for the cut.
- Check the plausibility: implied share, implied growth against the target's own and comparable firms, spend per buyer against known prices, and whether the market definition is too wide or too narrow for the question.
- Quick order of magnitude: fix the scope first, split the quantity (population down, share of an aggregate, physical flow, or analogy with a known market), estimate from anchors with a source, then cross-check with a second, different split. It is a plausibility check, not a figure of record.
- A new product that lowers the price or changes the experience: the old market is not the ceiling. Add new demand at the lower price, new uses, and the part of a larger spending it can replace, each with a range. Example: a valuation expert took $100 billion of taxi and limousine revenue for Uber; the investor Bill Gurley, with car ownership partly replaced, came to $450 billion to $1.3 trillion. He had an interest in the result. Never count the whole replaced spending as reachable.
- Attention products: also measure the share of the user's time, not only of similar products.
- Use experts to test the most uncertain assumptions, not to estimate the market from zero.
- Say where the routes diverge; do not pick the convenient one.

## When not to use it
- When the decision does not depend on the size.
- When the routes share the same definition of the market: the three routes in the source's worked example used one share definition, so their independence is in doubt (our inference).

## Common misuse
- A single figure without a range; a stack of layers where errors compound; fixed tolerance rules: the source file's tolerance bands, day-by-day schedule and minimum market size have no source and are not used.
- Mixing revenue with volume, or the parent market with the sub-market.
- Quoting a market definition chosen for flattering rank: see `market-report-disclosure.md`.

## What data it needs
- Buyer counts and spend with sources and dates; parent-market reports with their method notes; comparable firms' revenue and share.
- A table of assumption, value, source, kept in the project folder; the arithmetic done by script and checked twice, since the source file contained at least five arithmetic errors.

## Source strength
First-hand: two files of the open-source skill claude-skill-management-consultant-B1 by DogInfantry (no outside test; some of its example arithmetic was wrong and some numbers have no source). The disclosure and definition points come from published prospectus texts and a government release.
