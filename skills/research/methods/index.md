# Method cards: index

A card says what question a method answers, when not to use it, how it is misused, what data it needs, and how strong its source is. Cards are `<name>.md` in this folder.

## Using a card
1. Write the question first: the branch of the issue tree or the judgment it serves. Choose the card by the question, not by the method's name.
2. Open only the card that fits. Read "When not to use it" first. Most branches need no card.
3. The result is a finding and what it changes in the answer, not a filled-in framework.
4. The user names a method: read its card, apply it to the facts at hand, mark the assumptions, and say where it does not fit.
5. Figures in a card belong to its source and are no threshold for this project. Name the source strength where a judgment rests on the method. Do not call a method the rule of a named firm.
6. The card shows that the question is wrong or the method cannot answer it: change the branch in the issue tree and handle it as a change (SKILL.md, When something changes).

## Which analysis for which question
Find the kind of question. Usually two or three analyses are enough. The list is a start, not a limit. The last three rows serve any kind of question.

| Kind of question | Do first | Shown as | Cards |
|---|---|---|---|
| a rival or a product | the same task done with several products; the layer the lead comes from; what the rival earns on and what it gives away; what it hires for | task steps by layer | `product-teardown`, `competitor-reaction` |
| a technology, build or not | cost of one task; cost to reach the level; when prices fall and open models catch up; what runs out first | timeline of models that pass, with price; cost range | `build-cost-and-timing`, `uncertainty-levels` |
| an evaluation system, metrics, a benchmark | goal to signal to metric; how it would be abused; dimensions from real failures; whether a lead is larger than the error | metric, trick, detection | `metric-design`, `model-evaluation` |
| how leaders do something | levels in observable terms; those who did the same and failed; statements against traces | company by practice, with examples | `multi-object-comparison`, `triangulation-and-source-motive` |
| an industry, growth | growth taken apart; where the profit is; for platforms where the effect of size stops | waterfall; profit pool | `driver-and-gap`, `profit-pool`, `platform-and-network-effects`, `growth`, `five-forces` |
| a new business or market | four questions; demand added by a lower price; the first small market; build, contract, ally or buy | options side by side; order of entry with thresholds | `market-entry`, `market-sizing`, `unit-by-unit-test`, `unit-economics` |
| an investment or acquisition | key assumptions of the plan; what buyers choose by; retention and payback by cohort | importance against performance; assumptions with result | `commercial-due-diligence`, `purchase-criteria`, `unit-economics`, `npv-irr` |
| price or cost | price really received; what uses the resource | waterfall; bridge of savings | `pricing`, `cost-reduction` |
| choosing between options | what must be true for each; gap to the no-action line; for which units it works | options by condition | `strategy-tests`, `driver-and-gap`, `unit-by-unit-test`, `scenario-planning` |
| whether a judgment holds | premises; other explanations | none | `challenge`, `causal-claims-and-statistical-traps` |

## Source strength
First-hand: the source text was read. Second-hand: a summary or a secondary article. inferred: inferred. "Not obtained" and "not read" mean that no first-hand text was found.

## Frameworks and challenge
| Card | Read when the question is | Source strength |
|---|---|---|
| `challenge` | whether a judgment holds; which way of challenging fits | first-hand; use in consulting is inference |
| `framework-choice` | whether a named framework helps with this question, and how to use it so the output is an implication | first-hand (one open-source skill) |
| `five-forces` | how industry structure shapes profit potential and which pressure binds | second-hand; original read as abstract only |
| `uncertainty-levels` | how much uncertainty remains after the best analysis, and which analysis and stance fit | first-hand |
| `scenario-planning` | how a decision fares across coherent futures and what signals would switch the plan | first-hand; eight-step version second-hand |
| `strategy-tests` | whether a proposal is a strategy or a list of goals; what must be true for a choice to hold | first-hand; Martin second-hand |
| `competitor-reaction` | how rivals will react and whether their reaction changes our result | first-hand; game-theory list second-hand |
| `storyline-structures` | whether the synthesis has one governing thought and supports it level by level | second-hand; Minto original not read |

## Research methods
| Card | Read when the question is | Source strength |
|---|---|---|
| `purchase-criteria` | what buyers choose by and who does it well | first-hand |
| `product-teardown` | where a product is better and which layer it comes from | parts first-hand; the rest inference |
| `unit-by-unit-test` | where something works, where only after a change, where not | first-hand (one report) |
| `multi-object-comparison` | how several companies, products or options compare on the same questions | inferred and project experience |
| `source-evaluation` | how to judge who is behind a source and how strong the evidence is | first-hand; use on agents is inference |
| `triangulation-and-source-motive` | how to weigh conflicting statements; what a source's closeness and motive mean | first-hand plus inferred |
| `interview-guide` | how to build an interview guide that gets accounts instead of opinions | first-hand (UX sources); book second-hand |
| `saturation-and-sample` | how to decide when interviews are enough and how to state the sample | first-hand |
| `questionnaire-design` | how to write and field a questionnaire and report its error honestly | first-hand (general-population polling) |
| `qualitative-coding-and-counts` | how to find patterns in interview text and report who said what | first-hand; two originals not read |
| `switch-interviews` | why customers switched, told as an event story | second-hand |
| `segmentation-tests` | whether a customer segmentation can be measured, reached, sized, told apart and acted on | second-hand |

## Numbers and estimates
| Card | Read when the question is | Source strength |
|---|---|---|
| `driver-and-gap` | why a total changes; how far own actions reach towards a target | first-hand (three reports) |
| `build-cost-and-timing` | cost to serve, cost to build and time to wait for an AI capability | first-hand; combination is inference |
| `metric-design` | which metrics show a goal and survive being used | first-hand; Amazon case second-hand |
| `model-evaluation` | how to evaluate a model; whether a score or a lead can be trusted | first-hand |
| `market-sizing` | how big a market is, with a range and a cross-check, and what the market definition is; also a fast estimate from a breakdown | first-hand (one open-source skill, errors found in its examples) |
| `unit-economics` | what a customer costs to get, what they earn, and how long they stay | second-hand blog; cohort paper first-hand |
| `breakeven-operating-leverage` | how far sales can fall before a loss, and how fixed cost amplifies profit swings | second-hand (textbook) |
| `npv-irr` | whether a project earns more than its cost of capital, and how to rank projects | first-hand; payback, WACC not obtained |
| `value-drivers-terminal-value` | where value comes from, and whether a terminal value is believable | first-hand; firm's own research |
| `sensitivity-scenarios-simulation` | which input matters most, and when a simulation is justified | first-hand; choice test is inference |
| `reference-class-base-rates` | what similar past cases say about a forecast, and whether a growth claim is unusual | first-hand; firm's own research |
| `bass-diffusion` | a first-purchase forecast for a new product with no close precedent | first-hand (one note) |
| `causal-claims-and-statistical-traps` | whether a pattern in data supports a cause, and which traps apply | first-hand |
| `financial-model-discipline` | how to lay out a calculation so a reviewer can follow it and a mismatch is caught | first-hand; agent use is inference |

## Kinds of question
| Card | Read when the question is | Source strength |
|---|---|---|
| `profit-pool` | which part of the value chain earns the money | first-hand in part |
| `platform-and-network-effects` | whether more users make it better, which side is short, where to start | first-hand; company figures from former staff |
| `market-entry` | whether and how to enter a market or region; which questions usually decide it | first-hand (firm articles); no public step list |
| `growth` | where growth can come from and how far from the core to go | first-hand / second-hand; Ansoff not read |
| `pricing` | what price to set or change; which questions usually decide it | first-hand / second-hand; elasticity not obtained |
| `commercial-due-diligence` | whether a target is worth the price and where the risks are | first-hand (one guideline); thresholds not public |
| `cost-reduction` | where cost can fall and whether the saving reaches profit | mixed; experience curve not obtained |

## Chinese context
| Card | Read when the question is | Source strength |
|---|---|---|
| `china-official-data-definitions` | what an official figure covers before using it | first-hand; ministry and association scopes not obtained |
| `market-report-disclosure` | what a market-size or ranking claim must say, and what is missing in a published report | first-hand (prospectus drafts) |
| `blm-and-huawei-methods` | what can and cannot be said about locally popular strategy methods; ask which version is meant | BLM first-hand; Huawei side no official text |
| `regulator-statements` | how to quote a rule or a guidance reported in the media without overstating it | second-hand |

## Presentation
| Card | Read when the question is | Source strength |
|---|---|---|
| `report-format` | options for format, titles, tables, notes and sources | first-hand; options, not rules |

## Likelihood words
| Card | Read when the question is | Source strength |
|---|---|---|
| `likelihood-word-tables` | two published word tables for likelihood; the user chooses one or none | first-hand; ranges not re-checked |
