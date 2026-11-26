"""BFS 与 A* 搜索求解滑动拼图。

统一接口 solve(start, goal, ...) -> SolveResult，包含：
- path: 逐步移动的块序列（如 ["8", "6", ...]），不可解时为 None
- explored: 弹出的节点数（用于算法效率对比）
- max_frontier: frontier 峰值大小
"""

from __future__ import annotations

import heapq
import itertools
from collections import deque
from dataclasses import dataclass
from typing import Callable, Deque, Dict, List, Optional, Tuple

from puzzle import is_solvable, neighbors

Heuristic = Callable[[str, str], int]


@dataclass
class SolveResult:
    solvable: bool
    path: Optional[List[str]]
    explored: int
    max_frontier: int


def _reconstruct(parents: Dict[str, Tuple[Optional[str], Optional[str]]], goal: str) -> List[str]:
    """从 goal 沿 parents 回溯到 start，返回移动块序列。"""
    path: List[str] = []
    cur = goal
    while True:
        parent, tile = parents[cur]
        if parent is None:
            break
        path.append(tile)  # type: ignore[arg-type]
        cur = parent
    path.reverse()
    return path


def bfs(start: str, goal: str) -> SolveResult:
    """广度优先搜索（无权图最短路径，作为 A* 的最优性基准）。"""
    if start == goal:
        return SolveResult(True, [], 0, 0)
    if not is_solvable(start, goal):
        return SolveResult(False, None, 0, 0)

    frontier: Deque[str] = deque([start])
    parents: Dict[str, Tuple[Optional[str], Optional[str]]] = {start: (None, None)}
    explored = 0
    max_frontier = 1

    while frontier:
        cur = frontier.popleft()
        explored += 1
        for nxt, tile in neighbors(cur):
            if nxt not in parents:
                parents[nxt] = (cur, tile)
                if nxt == goal:
                    return SolveResult(True, _reconstruct(parents, goal), explored, max_frontier)
                frontier.append(nxt)
                max_frontier = max(max_frontier, len(frontier))

    return SolveResult(False, None, explored, max_frontier)


def astar(start: str, goal: str, heuristic: Heuristic) -> SolveResult:
    """A* 搜索，f(n) = g(n) + h(n)。

    当启发式可采纳且一致时，A* 保证最优解。
    """
    if start == goal:
        return SolveResult(True, [], 0, 0)
    if not is_solvable(start, goal):
        return SolveResult(False, None, 0, 0)

    tie_breaker = itertools.count()
    g: Dict[str, int] = {start: 0}
    parents: Dict[str, Tuple[Optional[str], Optional[str]]] = {start: (None, None)}
    # 堆元素：(f, 序号, 状态)；序号用于打破 f 相同导致的平局
    heap = [(heuristic(start, goal), next(tie_breaker), start)]
    visited = set()
    explored = 0
    max_frontier = 1

    while heap:
        _, _, cur = heapq.heappop(heap)
        if cur in visited:
            continue
        visited.add(cur)
        explored += 1
        if cur == goal:
            return SolveResult(True, _reconstruct(parents, goal), explored, max_frontier)
        for nxt, tile in neighbors(cur):
            ng = g[cur] + 1
            if nxt not in g or ng < g[nxt]:
                g[nxt] = ng
                parents[nxt] = (cur, tile)
                heapq.heappush(heap, (ng + heuristic(nxt, goal), next(tie_breaker), nxt))
                max_frontier = max(max_frontier, len(heap))

    return SolveResult(False, None, explored, max_frontier)
