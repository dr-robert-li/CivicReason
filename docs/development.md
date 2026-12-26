# Changing the benchmark

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

## Change the difficulty

Each module file (in `civicreason/modules/` and `civicreason/dilemmas/`) starts with a `LEVELS` table: one row
per level, giving its size and depth. To make a level larger or deeper, edit its row; the runner and scorer
read the levels from the tables. A level that asks a new kind of question needs its own generator, solver,
checker and scorer. The numbers of the search question are in `PARAMS` of `civicreason/dilemmas/cover.py`.
What the eight stated dilemmas share (drawing, the test against simple methods, scoring) is in `civicreason/dilemmas/table.py`.
`civicreason/config.json` lists the modules of each tier and the seeds (six scenarios per module and level).
To add a Dilemmas story, add a row to the archetype table.

Until the specification is frozen the levels may still change: added, dropped, made harder or easier. Every such
change is entered in [CHANGELOG.md](../CHANGELOG.md). A module is never changed because a particular model did
badly on it.

## Tests

```
python -m pytest tests -q -n 14 --dist load --maxschedchunk 1
```

`-n` is the number of processor cores to use and needs `pytest-xdist`; without the options everything runs on one core, which takes hours. A scenario is made once
per run and shared between the tests (`tests/conftest.py`).

`pytest` is needed only for the tests, not to run the benchmark.
