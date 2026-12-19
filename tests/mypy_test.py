from glob import glob
import operator
import os.path
from pathlib import Path
import subprocess
import sys

from inline_snapshot import external_file
import pytest as pt

TEST_FILES = list(filter(Path.exists, map(Path, glob("test_samples/**/*.py", recursive=True))))


def run_mypy(filepath: Path) -> tuple[str, str, int]:
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "mypy",
            str(filepath),
            "--cache-dir",
            os.devnull,
            "--show-traceback",
            "--no-warn-redundant-casts",
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=os.getcwd(),
    )
    return process.stdout, process.stderr, process.returncode


@pt.mark.parametrize("filepath", TEST_FILES, ids=map(operator.attrgetter("stem"), TEST_FILES))
def test_check_files(filepath: Path) -> None:
    stdout, stderr, _exit_code = run_mypy(filepath)
    stdout = stdout.replace(os.getcwd(), "[CWD]")
    assert stderr == "", stderr
    stdout_snapshot_file = "snapshots" / filepath.with_suffix(".txt")
    assert stdout == external_file(stdout_snapshot_file)
