# Designing metrics and evaluation systems

## What question it answers
Which metrics show whether a goal is reached, and whether they still do when people are judged by them.

## Steps
1. Goal, then signal, then metric. The signal is what people do or say when the goal is reached or missed. Do not begin with the data at hand.
2. Use ratios or averages per user; a raw count grows with the user base.
3. Separate the result metric (slow) from input metrics (under the team's control). Watch whether the input moves the result; if not, change it.
4. Rehearse the abuse of each metric before it counts:
   - choosing the best score also chooses noise;
   - outside the usual range the relation breaks;
   - the metric is moved without moving its cause;
   - the judged party has other aims.
   Write a concrete trick, who gains, and what would reveal it.
5. Pair metrics that pull against each other, such as speed and quality.
6. One total score only when a decision needs it. Metrics that move together count double. A sum lets strength in one hide weakness in another; compare with a geometric mean, or show the parts.

## Exhibit
Goal, signal, formula, source, trick, detection, paired metric. For an existing metric: its versions and the fault of each.

## Example
Amazon first counted new product pages. Pages rose, sales did not. The metric became page views, then views of items in stock, then views of items in stock and ready for two-day delivery.

## When not to use it
- A single look without consequences for anyone: steps 3 and 4 can be short.

## Source strength
First-hand: Rodden and others (Google), 2010, steps 1 and 2; Manheim and Garrabrant, 2019, step 4; OECD handbook on composite indicators, 2008, step 6. Second-hand: Amazon, from Working Backwards through Commoncog.
