import subprocess
from pathlib import Path

def run(cmd: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(cmd, cwd=cwd, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    if p.returncode:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(cmd)}\n{p.stdout}")
    return p.stdout

def acquire(repo_url: str, commit: str, workdir: Path) -> tuple[Path, str]:
    workdir.mkdir(parents=True, exist_ok=True)
    repo = workdir / "click"
    if not repo.exists():
        run(["git", "clone", repo_url, str(repo)])
    if run(["git", "status", "--porcelain"], repo).strip():
        raise RuntimeError("Repository worktree is not clean; refusing to continue.")
    run(["git", "fetch", "--tags", "origin"], repo)
    run(["git", "checkout", "--detach", commit], repo)
    full_hash = run(["git", "rev-parse", "HEAD"], repo).strip()
    if len(full_hash) != 40:
        raise RuntimeError("Resolved commit is not a full 40-character hash.")
    return repo, full_hash

def run_baseline(repo: Path) -> str:
    run(["python", "-m", "pip", "install", "-e", ".[testing]"], repo)
    return run(["python", "-m", "pytest"], repo)
