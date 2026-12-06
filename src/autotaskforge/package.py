import json
import re
from pathlib import Path

REQUIRED = ["title", "summary", "instruction_md", "solution_patch",
            "feature_test_py", "fail_to_pass", "pass_to_pass",
            "dockerfile", "task_toml"]

def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:60] or "task"

def write_packages(tasks: list[dict], output: Path, repo: str, commit: str) -> list[Path]:
    output.mkdir(parents=True, exist_ok=True)
    titles = [str(t.get("title", "")).strip().lower() for t in tasks]
    summaries = [str(t.get("summary", "")).strip().lower() for t in tasks]
    if len(set(titles)) != len(titles):
        raise ValueError("Duplicate task titles detected.")
    if len(set(summaries)) != len(summaries):
        raise ValueError("Duplicate task summaries detected.")
    created = []
    for i, task in enumerate(tasks, 1):
        missing = [k for k in REQUIRED if k not in task or task[k] in (None, "")]
        if missing:
            raise ValueError(f"Task {i} missing fields: {', '.join(missing)}")
        folder = output / f"{i:02d}-{slugify(task['title'])}"
        (folder / "solution").mkdir(parents=True, exist_ok=True)
        (folder / "tests").mkdir(exist_ok=True)
        (folder / "environment").mkdir(exist_ok=True)
        (folder / "instruction.md").write_text(task["instruction_md"], encoding="utf-8")
        (folder / "solution" / "solution.patch").write_text(task["solution_patch"], encoding="utf-8")
        (folder / "tests" / "test_feature.py").write_text(task["feature_test_py"], encoding="utf-8")
        (folder / "tests" / "fail_to_pass.json").write_text(json.dumps(task["fail_to_pass"], indent=2), encoding="utf-8")
        (folder / "tests" / "pass_to_pass.json").write_text(json.dumps(task["pass_to_pass"], indent=2), encoding="utf-8")
        (folder / "environment" / "Dockerfile").write_text(task["dockerfile"], encoding="utf-8")
        toml = str(task["task_toml"])
        if re.search(r'(?m)^base_commit\s*=', toml):
            toml = re.sub(r'(?m)^base_commit\s*=\s*".*?"', f'base_commit = "{commit}"', toml)
        else:
            toml = toml.rstrip() + f'\nbase_commit = "{commit}"\n'
        (folder / "task.toml").write_text(toml, encoding="utf-8")
        created.append(folder)
    manifest = {"repository": repo, "base_commit": commit,
                "task_count": len(created), "task_titles": [t["title"] for t in tasks]}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return created

def inspect_packages(root: Path) -> list[str]:
    errors = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        for rel in ["instruction.md", "solution/solution.patch", "tests/test_feature.py",
                    "tests/fail_to_pass.json", "tests/pass_to_pass.json",
                    "environment/Dockerfile", "task.toml"]:
            if not (folder / rel).is_file():
                errors.append(f"{folder.name}: missing {rel}")
    return errors
