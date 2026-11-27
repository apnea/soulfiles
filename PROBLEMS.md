# Problems for Phase C sessions

You (the user) supply the problems. Add one problem per session below,
using this format:

```
## P1: <short name>
<problem statement, as you would post it to the board>
```

Run a session against one:

```
python3 harness/trio.py --problem-file PROBLEMS.md ...   # no - use a single problem
python3 harness/trio.py --problem "<paste one statement here>"
```

Tip: mix problem types so the triad's coverage gets tested
(technical/decision, creative/ideation, analysis/research).

## Smoke test

The first run uses a built-in trivial problem (`--dry-run` needs no key):

```
python3 harness/trio.py --problem "test" --batch --dry-run
```
