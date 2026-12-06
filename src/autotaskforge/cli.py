from pathlib import Path
import json
import typer
from rich import print
from .repository import acquire, run_baseline
from .llm import generate_tasks
from .package import write_packages, inspect_packages
from .validation import run_harbor

app = typer.Typer(help="AI-powered automated coding task factory")

@app.command()
def baseline(repo_url: str = "https://github.com/pallets/click",
             commit: str = typer.Option(..., help="Stable commit/tag or full hash"),
             workdir: Path = Path("./work")):
    repo, full_hash = acquire(repo_url, commit, workdir)
    log = run_baseline(repo)
    (workdir / "baseline.log").write_text(log, encoding="utf-8")
    print(f"[green]Baseline passed[/green] — {full_hash}")
    print(f"Log: {workdir / 'baseline.log'}")

@app.command()
def generate(repo_dir: Path = Path("./work/click"),
             output: Path = Path("./submission/tasks"),
             count: int = 5):
    from .repository import run
    commit = run(["git", "rev-parse", "HEAD"], repo_dir).strip()
    tasks = generate_tasks("pallets/click", commit, count)
    folders = write_packages(tasks, output, "https://github.com/pallets/click", commit)
    print(f"[green]Created {len(folders)} task package(s)[/green] in {output}")

@app.command()
def inspect(tasks: Path = Path("./submission/tasks")):
    errors = inspect_packages(tasks)
    if errors:
        for error in errors: print(f"[red]{error}[/red]")
        raise typer.Exit(1)
    print("[green]All task folders contain the required core files.[/green]")

@app.command()
def harbor(tasks: Path = Path("./submission/tasks"),
           output: Path = Path("./submission/harbor-results")):
    results = run_harbor(tasks, output)
    print(json.dumps(results, indent=2))
