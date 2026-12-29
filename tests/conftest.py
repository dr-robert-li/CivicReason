"""Makes each scenario once per test run and shares it between the tests and between the workers of pytest-xdist.

One seed of the whole benchmark takes about seven minutes on one core, and many tests need the same scenarios. The store is a new temporary folder of
this run, so a change of the code never meets an old scenario. `make.__wrapped__` is the generator itself, for the tests of whether it repeats itself."""
import fcntl
import functools
import os
import pickle

import pytest

from civicreason import score

LAST = ("test_baselines", "test_mirrored_pairs", "test_whole_benchmark", "test_end_to_end", "test_subset_run", "test_baseline_bounds", "test_words", "test_opening", "test_no_real")


def shared(name, make, folder):
    @functools.wraps(make)
    def get(seed, level, **options):
        if options:
            return make(seed, level, **options)
        path = folder / f"{name}-{level}-{seed}"
        if not path.exists():
            with open(f"{path}.lock", "w") as lock:  # another worker may be making it: wait for that one
                fcntl.flock(lock, fcntl.LOCK_EX)
                if not path.exists():
                    part = folder / f"{path.name}.part"
                    part.write_bytes(pickle.dumps(make(seed, level)))
                    part.replace(path)
        return pickle.loads(path.read_bytes())
    return get


@pytest.fixture(scope="session", autouse=True)
def scenarios(tmp_path_factory):
    base = tmp_path_factory.getbasetemp()
    folder = (base.parent if "PYTEST_XDIST_WORKER" in os.environ else base) / "scenarios"
    folder.mkdir(exist_ok=True)
    with pytest.MonkeyPatch.context() as patch:
        for _, name, mod in score.modules():
            patch.setattr(mod, "make", shared(name, mod.make, folder))
        yield


def pytest_collection_modifyitems(items):
    """The highest levels first, as they take longest, and the tests that read scenarios of all types last, when most are made."""
    items.sort(key=lambda i: (i.name.startswith(LAST), -(getattr(i, "callspec", None) and i.callspec.params.get("level") or 0)))
