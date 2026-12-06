import json
from pathlib import Path
from autotaskforge.package import inspect_packages, slugify

def test_slugify():
    assert slugify("Add Friendly CLI Option!") == "add-friendly-cli-option"

def test_inspect_flags_missing_files(tmp_path: Path):
    task = tmp_path / "task-one"
    task.mkdir()
    errors = inspect_packages(tmp_path)
    assert any("instruction.md" in error for error in errors)
