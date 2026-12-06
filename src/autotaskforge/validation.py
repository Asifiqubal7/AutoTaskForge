import subprocess
from pathlib import Path

def run_harbor(tasks: Path, output: Path) -> list[dict]:
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for task in sorted(p for p in tasks.iterdir() if p.is_dir()):
        for agent, expected in [("nop", "0.0"), ("oracle", "1.0")]:
            out = output / f"{task.name}-{agent}"
            cmd = ["harbor", "run", "-p", str(task), "-a", agent,
                   "-k", "1", "-o", str(out), "--no-delete", "-y"]
            p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT)
            log = p.stdout
            (output / f"{task.name}-{agent}.log").write_text(log, encoding="utf-8")
            results.append({"task": task.name, "agent": agent,
                            "exit_code": p.returncode, "expected_reward": expected,
                            "log": str(output / f"{task.name}-{agent}.log")})
            if p.returncode:
                raise RuntimeError(f"Harbor {agent} failed for {task.name}; inspect log.")
    return results
