"""算法效率对比：BFS 与 A*（三种启发式）在随机样例上的访问节点数、耗时与路径长度。

运行：python benchmark.py
"""

from __future__ import annotations

import random
import time

from puzzle import GOAL_8, linear_conflict, manhattan, misplaced, neighbors
from solver import bfs, astar

HEURISTICS = {
    "h1 错位数": misplaced,
    "h2 曼哈顿": manhattan,
    "h3 线性冲突": linear_conflict,
}


def random_solvable_state(steps: int = 20) -> str:
    """从目标态做 steps 次随机合法移动，保证可解。"""
    s = GOAL_8
    for _ in range(steps):
        s = random.choice(neighbors(s))[0]
    return s


def bench(start: str, goal: str) -> None:
    print(f"初始状态: {start}  目标: {goal}\n")
    print(f"{'算法':<14}{'路径长度':>8}{'访问节点':>10}{'frontier峰值':>12}{'耗时(ms)':>10}")

    def run(name: str, fn):
        t0 = time.perf_counter()
        res = fn()
        dt = (time.perf_counter() - t0) * 1000
        length = len(res.path) if res.path is not None else "-"
        print(f"{name:<14}{length:>8}{res.explored:>10}{res.max_frontier:>12}{dt:>10.2f}")

    run("BFS", lambda: bfs(start, goal))
    for name, h in HEURISTICS.items():
        run("A* " + name, lambda h=h: astar(start, goal, h))
    print()


def main() -> None:
    random.seed(2026)
    print("=" * 60)
    print("八数码求解算法对比")
    print("=" * 60 + "\n")

    for steps in (15, 25, 31):
        start = random_solvable_state(steps)
        print(f"[随机打乱 {steps} 步]\n")
        bench(start, GOAL_8)


if __name__ == "__main__":
    main()
