import json
import os
import requests

def generate_tasks(repository: str, commit: str, count: int = 5) -> list[dict]:
    base = os.getenv("MODEL_API_BASE", "https://api.openai.com/v1").rstrip("/")
    key = os.getenv("MODEL_API_KEY")
    model = os.getenv("MODEL_NAME")
    if not key or not model:
        raise RuntimeError("Set MODEL_API_KEY and MODEL_NAME before generation.")
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "..", "prompts", "task_generation.md")
    try:
        with open(prompt_path, encoding="utf-8") as f:
            prompt = f.read()
    except OSError:
        prompt = "Generate five distinct feature tasks as JSON."
    user_prompt = (
        f"Repository: {repository}\nBase commit: {commit}\n"
        f"Generate exactly {count} distinct task packages. Return JSON only, "
        "with top-level key tasks. Each task must contain title, summary, "
        "instruction_md, solution_patch, feature_test_py, fail_to_pass, "
        "pass_to_pass, dockerfile, task_toml."
    )
    response = requests.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": model, "temperature": 0.2,
              "messages": [{"role": "system", "content": prompt},
                           {"role": "user", "content": user_prompt}],
              "response_format": {"type": "json_object"}},
        timeout=180,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    data = json.loads(content)
    tasks = data.get("tasks")
    if not isinstance(tasks, list) or len(tasks) != count:
        raise ValueError(f"Expected exactly {count} tasks; model returned {len(tasks) if isinstance(tasks, list) else 'invalid data'}.")
    return tasks
