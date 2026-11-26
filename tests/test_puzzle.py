"""puzzle 模块单元测试：移动、可解性、启发式、康托展开。"""

import pytest

from puzzle import (
    GOAL_8,
    is_solvable,
    linear_conflict,
    manhattan,
    misplaced,
    neighbors,
)
from cantor import cantor_rank, cantor_unrank


def test_neighbors_center():
    # 空格在 (2,2)，仅可与上(6)、左(8)交换
    res = neighbors("123456780")
    states = {s for s, _ in res}
    assert states == {"123450786", "123456708"}


def test_neighbors_corner():
    # 空格在 (0,0)，仅可与右(1)、下(3)交换
    res = neighbors("012345678")
    states = {s for s, _ in res}
    assert states == {"102345678", "312045678"}


def test_neighbors_no_out_of_bounds():
    for s, _ in neighbors("123456780"):
        assert s.index("0") in range(9)


def test_is_solvable_goal():
    assert is_solvable(GOAL_8) is True


def test_is_solvable_unsolvable_swap():
    # 交换 1、2 → 逆序数奇偶翻转 → 不可解
    assert is_solvable("213456780") is False


def test_is_solvable_invariant_under_legal_move():
    # 合法滑动不改变可解性
    for s, _ in neighbors(GOAL_8):
        assert is_solvable(s) is True


def test_misplaced():
    assert misplaced(GOAL_8) == 0
    assert misplaced("213456780") == 2


def test_manhattan():
    assert manhattan(GOAL_8) == 0
    assert manhattan("213456780") == 2  # 1、2 各离目标 1 格


def test_linear_conflict_detects_reversal():
    # 1、2 在同一目标行但顺序颠倒 → 曼哈顿 2 + 2*冲突 2 = 4
    assert linear_conflict("213456780") == 4
    assert linear_conflict(GOAL_8) == 0


@pytest.mark.parametrize(
    "perm,expected",
    [("012", 0), ("021", 1), ("102", 2), ("120", 3), ("201", 4), ("210", 5)],
)
def test_cantor_rank(perm, expected):
    assert cantor_rank(perm) == expected


def test_cantor_roundtrip_small():
    n = 3
    for rank in range(6):
        assert cantor_rank(cantor_unrank(rank, n)) == rank


def test_cantor_roundtrip_8puzzle():
    # 对目标态做若干次合法移动得到的可解状态，验证 rank/unrank 往返一致
    states = {"123456780", "123450786", "123456708"}
    for s in states:
        rank = cantor_rank(s)
        assert 0 <= rank < 362880
        assert cantor_unrank(rank, 9) == s
