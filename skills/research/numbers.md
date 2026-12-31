# Calculating

1. Name the judgment the number can change. A number that changes nothing is left out, however good the method.
2. Fix the definition: what is counted, place, period, unit, currency.
3. No data: split the quantity, give each input a value with a source or a reason, and check by a second route.
4. Compute by script in `calculations/`, with inputs, calculation and output apart. Convert to one unit before calculating; the parts add up to the whole.
5. Recompute each key number another way. A figure that decides the choice is derived again by a subagent that does not see the first result.
6. Report the result with its range, the inputs that move it most, and what is an assumption. The user asks for one number: central value first, range in the same line.

Record the key numbers in `calculations/numbers.json`, each with the words that stand before it in the text; `check_project.py` compares them:
`{"numbers": [{"id": "payback", "value": 12, "unit": "months", "labels": ["payback period"]}]}`; `formula` and `inputs` when it is computed.
