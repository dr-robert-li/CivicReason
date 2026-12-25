"""The command line of the three CivicReason commands: version and help. Nothing is generated and no request is made."""
import json
from pathlib import Path

import pytest

import civicreason
from civicreason import run, score, trace

SPEC = json.loads((Path(civicreason.__file__).parent / "config.json").read_text())["spec_version"]
LINE = f"civicreason {civicreason.__version__} (specification draft {SPEC})\n"
OPTIONS = {run: "--url --model --out --concurrency --max-cost --timeout --batch --points --seeds-file --stop-early --version",  # long options the help must name
           score: "--out --tier-weights --points --baselines --version",
           trace: "--node --item --version"}
commands = pytest.mark.parametrize("command", list(OPTIONS), ids=lambda m: m.__name__.split(".")[-1])


def _printed(command, flag, capsys):
    """-> what `command` printed for `flag`; it must exit with code 0 and write nothing to stderr."""
    with pytest.raises(SystemExit) as stop:
        command.main([flag])
    io = capsys.readouterr()
    assert stop.value.code == 0 and io.err == ""
    return io.out


def test_package_version_starts_with_the_spec_version():
    assert civicreason.__version__.startswith(SPEC + "."), "the package version and spec_version in config.json have drifted apart"


@commands
def test_version(command, capsys):
    assert _printed(command, "--version", capsys) == LINE and _printed(command, "-v", capsys) == LINE


@commands
def test_help(command, capsys):
    text = _printed(command, "--help", capsys)
    assert _printed(command, "-h", capsys) == text
    assert any(line.strip().startswith("python -m civicreason.") for line in text.splitlines()), "no usage example"
    assert [o for o in OPTIONS[command].split() if o not in text] == []
