"""Deterministic warehouse tasks and a shortest-path reference solver.

Run from the repository root: python -m warehouse.environment --seed 19
Only the Python standard library is required.
"""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
import json
import random


MOVES = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
Position = tuple[int, int]


@dataclass(frozen=True)
class Task:
    seed: int
    grid: tuple[str, ...]
    max_steps: int

    def __post_init__(self) -> None:
        if not self.grid or not self.grid[0]:
            raise ValueError("Grid must be nonempty")
        if any(len(row) != len(self.grid[0]) for row in self.grid):
            raise ValueError("Grid must be rectangular")
        cells = "".join(self.grid)
        if set(cells) - set(".#SPG"):
            raise ValueError("Unknown grid character")
        if any(cells.count(symbol) != 1 for symbol in "SPG"):
            raise ValueError("Grid needs exactly one S, P and G")
        if type(self.max_steps) is not int or self.max_steps < 1:
            raise ValueError("max_steps must be a positive integer")

    def locate(self, symbol: str) -> Position:
        return next((r, c) for r, row in enumerate(self.grid)
                    for c, cell in enumerate(row) if cell == symbol)

    def walkable(self, position: Position) -> bool:
        r, c = position
        return (0 <= r < len(self.grid) and 0 <= c < len(self.grid[0])
                and self.grid[r][c] != "#")

    def as_dict(self) -> dict:
        return {"seed": self.seed, "grid": list(self.grid), "max_steps": self.max_steps}


class Warehouse:
    """Invalid actions leave state unchanged; verification still rejects them."""

    def __init__(self, task: Task):
        self.task = task
        self.position = task.locate("S")
        self.has_package = False
        self.steps = 0

    @property
    def success(self) -> bool:
        return self.has_package and self.position == self.task.locate("G")

    def step(self, action: str) -> dict:
        if self.success:
            return {"ok": False, "reason": "already_finished"}
        if self.steps >= self.task.max_steps:
            return {"ok": False, "reason": "step_limit"}
        if not isinstance(action, str) or action not in MOVES:
            return {"ok": False, "reason": "invalid_action"}
        dr, dc = MOVES[action]
        target = self.position[0] + dr, self.position[1] + dc
        if not self.task.walkable(target):
            return {"ok": False, "reason": "blocked_or_out_of_bounds"}
        self.position = target
        self.steps += 1
        self.has_package |= target == self.task.locate("P")
        return {"ok": True, "position": list(target),
                "has_package": self.has_package, "steps": self.steps,
                "success": self.success}


def solve(task: Task) -> list[str] | None:
    """BFS over (row, column, package collected); None means unreachable."""
    start = (*task.locate("S"), False)
    queue = deque([start])
    parents = {start: None}
    goal = task.locate("G")
    package = task.locate("P")
    while queue:
        state = queue.popleft()
        r, c, picked = state
        if (r, c) == goal and picked:
            path = []
            while parents[state] is not None:
                state, action = parents[state]
                path.append(action)
            return path[::-1]
        for action, (dr, dc) in MOVES.items():
            position = r + dr, c + dc
            nxt = (*position, picked or position == package)
            if task.walkable(position) and nxt not in parents:
                parents[nxt] = state, action
                queue.append(nxt)
    return None


def reset(seed: int, size: int = 5, wall_rate: float = 0.18) -> Warehouse:
    """Same seed/config yields the same solvable task, independent of global RNG."""
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    if type(size) is not int or not 3 <= size <= 20:
        raise ValueError("size must be an integer between 3 and 20")
    if not 0 <= wall_rate <= 0.6:
        raise ValueError("wall_rate must be between 0 and 0.6")
    rng = random.Random(seed)
    for _ in range(1000):
        grid = [["#" if rng.random() < wall_rate else "." for _ in range(size)]
                for _ in range(size)]
        for symbol, index in zip("SPG", rng.sample(range(size * size), 3)):
            grid[index // size][index % size] = symbol
        task = Task(seed, tuple("".join(row) for row in grid), size * size * 2)
        path = solve(task)
        if path is not None:
            # Give the model some slack; shortest routes are not required.
            task = Task(seed, task.grid, max(8, len(path) * 2))
            return Warehouse(task)
    raise RuntimeError("Could not generate a solvable task within 1000 attempts")


def verify(task: Task, actions: object) -> dict:
    """Replay actions in fresh state; never trust a claimed position/success."""
    if not isinstance(actions, list):
        return {"pass": False, "reason": "actions_must_be_list"}
    if len(actions) > task.max_steps:
        return {"pass": False, "reason": "step_limit"}
    env = Warehouse(task)
    for index, action in enumerate(actions):
        observation = env.step(action)
        if not observation["ok"]:
            return {"pass": False, "reason": observation["reason"],
                    "action_index": index}
    return {"pass": env.success,
            "reason": "success" if env.success else
                      "package_not_collected" if not env.has_package else "goal_not_reached",
            "steps": env.steps, "position": list(env.position),
            "has_package": env.has_package}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--size", type=int, default=5)
    args = parser.parse_args()
    task = reset(args.seed, args.size).task
    path = solve(task)
    print(json.dumps({"task": task.as_dict(), "reference_actions": path,
                      "verification": verify(task, path)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
