# Weekly log

Newest first. Each entry says what was run, on what hardware, and what it showed. Weeks with nothing new are skipped.

## 2026-12-31

- No new model run. Every saved test 1 solution was graded again, and all five scores match the published ones.
- Results are now one file per run, with `regrade.py` to check them and a guide for adding your own.

## 2026-12-19

- First release: five models on test 1, one on test 2.

## Steps for each update

1. Pick one: a new model that fits the hardware, a model asked for in an issue, or a new task.
2. Set `GATE_HARDWARE`, run the gate once, and keep the result whether it passes or fails.
3. Read the model's code. The hidden tests can miss things.
4. `python regrade.py --write`, add an entry above, then open a pull request.
