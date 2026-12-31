# Causal claims and statistical traps in business data

## What question it answers
- Whether a pattern supports a causal claim, and which statistical traps may be at work.
- With observational data write "associated with". A causal statement needs a mechanism, the confounders ruled out, and an experiment or natural experiment; list the confounders that were not measured. If the confounders cannot be named, make no causal claim.
- Without an experiment: compare the same users before and after a change, and also when the change is undone. Example: Google users who set it as home page searched 15% more; those who removed it, 27% less. Users chose to change, so it is strong evidence, not an experiment; the length of the window must be stated.
- Two groups differ in price or efficiency: compare only the items both have, then list what else could explain the rest, with the answer of the other side.
- Traps and checks: small noisy samples exaggerate significant effects and can have the wrong sign (look at the standard error and at how large an effect would have to be to be significant); near-collinear predictors (look for large standard errors and sign flips); overfitting (use held-out data or out-of-time data); regression to the mean (compare with a similar group that had no intervention); many comparisons (write the comparisons and the analysis path beforehand); Simpson's paradox (check by strata and use the causal structure to decide whether the total or the group is the right view).

## When not to use it
- As proof that a cause exists: these are checks that make claims weaker or flag them, not tests that confirm.
- "p below 0.05 means not random" and "R-squared above a set line is strong": often repeated, but both are inaccurate or domain-blind and are not used.

## Common misuse
- Writing that promotion drove sales when only a correlation was shown.
- Trend wording stronger than the sample allows ("five interviews showed a pattern worth testing on a larger sample", not "customer research shows").

## What data it needs
- The data with definitions, sample size, the candidate confounders and which were measured.

## Source strength
Google: internal study, exhibit UPX0123 in the US antitrust case, first-hand. First-hand: Regression and Other Stories (open PDF, chapters), Gelman and Loken (abstract only), an encyclopedia entry on Simpson's paradox (summary paragraph only). Survivorship bias (the aircraft armour story): no first-hand source obtained, not used.
