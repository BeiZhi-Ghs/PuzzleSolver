"""solver 模块单元测试：BFS 与 A* 的正确性、最优性与不可解检测。"""

import random

import pytest

from puzzle import GOAL_8, is_solvable, misplaced, manhattan, linear_conflict, neighbors
from solver import bfs, astar


def apply_moves(state, path):
    """按 path 依次移动块，验证每一步合法，返回最终状态。"""
    s = state
    n = int(len(s) ** 0.5)
    for tile in path:
        b = s.index("0")
        t = s.index(tile)
        br, bc = divmod(b, n)
        tr, tc = divmod(t, n)
        assert abs(br - tr) + abs(bc - tc) == 1, "非法移动：块与空格不相邻"
        chars = list(s)
        chars[b], chars[t] = chars[t], chars[b]
        s = "".join(chars)
    return s


def random_solvable_state(steps=20):
    """从目标态做 steps 次随机合法移动，保证可解。"""
    s = GOAL_8
    for _ in range(steps):
        s = random.choice(neighbors(s))[0]
    return s


def test_bfs_goal_zero_steps():
    res = bfs(GOAL_8, GOAL_8)
    assert res.solvable is True
    assert res.path == []


def test_bfs_single_move():
    # 空格与 8 交换 → 1 步
    res = bfs("123456708", GOAL_8)
    assert res.solvable is True
    assert len(res.path) == 1
    assert apply_moves("123456708", res.path) == GOAL_8


def test_bfs_path_valid():
    s = random_solvable_state()
    res = bfs(s, GOAL_8)
    assert res.solvable is True
    assert apply_moves(s, res.path) == GOAL_8


def test_astar_path_valid_all_heuristics():
    s = random_solvable_state()
    for h in (misplaced, manhattan, linear_conflict):
        res = astar(s, GOAL_8, h)
        assert res.solvable is True
        assert apply_moves(s, res.path) == GOAL_8


def test_astar_matches_bfs_optimal_length():
    # 一致启发式下 A* 保证最短，与 BFS 路径长度一致
    random.seed(42)
    for _ in range(10):
        s = random_solvable_state()
        b = bfs(s, GOAL_8)
        a = astar(s, GOAL_8, manhattan)
        assert a.solvable and b.solvable
        assert len(a.path) == len(b.path)


def test_heuristics_agree_on_length():
    s = random_solvable_state()
    lengths = []
    for h in (misplaced, manhattan, linear_conflict):
        res = astar(s, GOAL_8, h)
        assert res.solvable is True
        lengths.append(len(res.path))
    assert len(set(lengths)) == 1


def test_unsolvable_returns_none():
    unsolvable = "213456780"
    assert is_solvable(unsolvable) is False
    assert bfs(unsolvable, GOAL_8).solvable is False
    assert bfs(unsolvable, GOAL_8).path is None
    for h in (misplaced, manhattan, linear_conflict):
        assert astar(unsolvable, GOAL_8, h).solvable is False


def test_astar_explores_fewer_than_bfs():
    # 启发式越强，A* 访问节点通常越少；至少曼哈顿应不多于 BFS
    random.seed(7)
    s = random_solvable_state(steps=30)
    b = bfs(s, GOAL_8)
    a = astar(s, GOAL_8, manhattan)
    assert b.solvable and a.solvable
    assert a.explored <= b.explored
