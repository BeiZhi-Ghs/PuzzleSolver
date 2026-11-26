"""八数码 / 15-puzzle 的状态表示、移动与启发式函数。

状态用不可变字符串表示，例如八数码目标态 "123456780"（"0" 为空格）。
字符串不可变 → 可哈希 → 可直接作为 visited 集合 / 字典的键。
"""

from __future__ import annotations

from typing import Iterable, List, Tuple

# 八数码标准目标态
GOAL_8 = "123456780"


def size(state: str) -> int:
    """由状态长度推导棋盘边长（3 → 八数码，4 → 15-puzzle）。"""
    return int(len(state) ** 0.5)


def blank_index(state: str) -> int:
    """空格 "0" 的下标。"""
    return state.index("0")


def neighbors(state: str) -> List[Tuple[str, str]]:
    """返回所有合法后继 (新状态, 被移动的块)。"""
    n = size(state)
    b = blank_index(state)
    r, c = divmod(b, n)
    result: List[Tuple[str, str]] = []
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n:
            nb = nr * n + nc
            chars = list(state)
            chars[b], chars[nb] = chars[nb], chars[b]
            result.append(("".join(chars), state[nb]))
    return result


def inversions(state: str) -> int:
    """忽略空格，统计一维序列的逆序数。"""
    seq = [ch for ch in state if ch != "0"]
    inv = 0
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                inv += 1
    return inv


def is_solvable(state: str, goal: str = GOAL_8) -> bool:
    """判定状态是否可解（逆序数奇偶性判据）。

    - 奇数宽度棋盘：可解 ⟺ 逆序数为偶数。
    - 偶数宽度棋盘：可解 ⟺ (逆序数 + 空格自底向上的行号) 为奇数。
    """
    n = size(state)
    inv = inversions(state)
    if n % 2 == 1:
        return inv % 2 == 0
    blank_row_from_bottom = n - (blank_index(state) // n)
    return (inv + blank_row_from_bottom) % 2 == 1


def misplaced(state: str, goal: str = GOAL_8) -> int:
    """h1：不在目标位置的块数（忽略空格）。"""
    return sum(1 for a, b in zip(state, goal) if a != "0" and a != b)


def manhattan(state: str, goal: str = GOAL_8) -> int:
    """h2：各块到目标位置的曼哈顿距离之和（忽略空格）。可采纳且一致。"""
    n = size(state)
    total = 0
    for idx, ch in enumerate(state):
        if ch == "0":
            continue
        r, c = divmod(idx, n)
        gr, gc = divmod(goal.index(ch), n)
        total += abs(r - gr) + abs(c - gc)
    return total


def _linear_conflict_in_line(cells: Iterable[Tuple[int, int]]) -> int:
    """统计一行/一列内的线性冲突数。

    输入为 [(当前位置, 目标位置), ...]（仅含本行应在本行的块）。
    若两块的相对顺序与目标顺序相反，则记为一次冲突。
    """
    ordered = sorted(cells, key=lambda p: p[0])
    conflict = 0
    for i in range(len(ordered)):
        for j in range(i + 1, len(ordered)):
            if ordered[i][1] > ordered[j][1]:
                conflict += 1
    return conflict


def linear_conflict(state: str, goal: str = GOAL_8) -> int:
    """h3：曼哈顿距离 + 2 × 线性冲突修正。

    线性冲突：两块位于同一目标行（列），但左右（上下）顺序颠倒，
    必须额外绕行，每处冲突至少 +2 步。仍可采纳。
    """
    n = size(state)
    base = manhattan(state, goal)

    conflict = 0
    # 逐行检查
    for r in range(n):
        cells: List[Tuple[int, int]] = []
        for c in range(n):
            idx = r * n + c
            ch = state[idx]
            if ch == "0":
                continue
            gr, gc = divmod(goal.index(ch), n)
            if gr == r:
                cells.append((c, gc))
        conflict += _linear_conflict_in_line(cells)
    # 逐列检查
    for c in range(n):
        cells = []
        for r in range(n):
            idx = r * n + c
            ch = state[idx]
            if ch == "0":
                continue
            gr, gc = divmod(goal.index(ch), n)
            if gc == c:
                cells.append((r, gr))
        conflict += _linear_conflict_in_line(cells)

    return base + 2 * conflict
