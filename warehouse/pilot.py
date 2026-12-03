"""Run one warehouse task against the local Ollama model."""

import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

from warehouse.environment import reset, verify


def grade(task, reply):
    try:
        answer = json.loads(reply)
    except json.JSONDecodeError:
        return {"pass": False, "reason": "invalid_json"}
    if not isinstance(answer, dict) or set(answer) != {"actions"}:
        return {"pass": False, "reason": "expected_actions_object"}
    return verify(task, answer["actions"])


def run(seed, model_seed, size=5, coordinates=False, think=False):
    task = reset(seed, size=size).task
    prompt = (
        "Plan moves on this grid, shown top row first. Start at S, visit P to "
        "pick up the package, then finish at G. You may cross G before pickup. "
        "Avoid # and stay inside. Each move is UP, DOWN, LEFT or RIGHT. "
        f"Use at most {task.max_steps} moves. Stop on delivery. "
        'Return only JSON of the form {"actions":[...]}.' + "\n" + "\n".join(task.grid)
    )
    if coordinates:
        prompt += "\nCoordinates (row, column), counting from zero: " + ", ".join(
            f"{symbol}={task.locate(symbol)}" for symbol in "SPG")
        prompt += ". UP decreases row, DOWN increases row, LEFT decreases column, RIGHT increases column."
    payload = {"model": "qwen3:4b", "prompt": prompt, "stream": False,
               "format": "json", "think": think,
               "options": {"seed": model_seed, "temperature": 0.6, "num_predict": 2048 if think else 256}}
    request = Request("http://127.0.0.1:11434/api/generate",
                      data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=180) as response:
        result = json.load(response)
    reply = result["response"]
    return {"task": task.as_dict(), "request": payload, "raw_reply": reply,
            "done_reason": result.get("done_reason"), "verification": grade(task, reply)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--model-seed", type=int, default=1)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    record = run(args.seed, args.model_seed)
    report = json.dumps(record, ensure_ascii=False, indent=2)
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            output.write(report + "\n")
    print(report)
