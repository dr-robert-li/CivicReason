# Changing the benchmark

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

## Change the difficulty

Each module file (in `civicreason/modules/` and `civicreason/dilemmas/`) has a `LEVELS` table near the top: one row
per point of its dial, giving its size and depth. To make a point larger or deeper, edit its row. Which points are
levels of the benchmark is said by `points` in `civicreason/config.json`, and how many levels the Core has by `core`. To
add, move or drop a level, change these and no code. A point that asks a new kind of question needs its own generator,
solver, checker and scorer.

The thirteen scenario types share one world, `civicreason/dilemmas/society.py`. Its table `DIAL` says for every point how much
is hidden, how long the record is, how many rounds there are and how much the world moves. The `LEVELS` table of a
scenario type is that dial with the type's own sizes added. A type brings its question, its solver, its checker and its
zero; the world, the record, the messages and the sets of aims that fit come from `society.py`.

The numbers of the search question are in `PARAMS` of `civicreason/dilemmas/cover.py`.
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

`pytest` is needed only for the tests, not to run the benchmark. Name files to run a part. `tests/test_society.py` checks the shared world. It compares the engine with `tests/reader.py`, a
reader that works out each scenario from the printed text alone, and checks that chances the engine states come true.

## Samples

`civicreason/samples/` holds one scenario of every module at every level, with its answers. After a change of a text or of
the levels, delete the old files and write them again:

```
python -m civicreason.run --samples civicreason/samples
```
