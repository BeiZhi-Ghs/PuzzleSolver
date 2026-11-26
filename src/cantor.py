"""康托展开：把 n 个互异符号的排列映射到 [0, n!-1] 的唯一整数。

用于将搜索状态编号，从而可用数组/位图代替哈希表做判重，
展示「唯一编号 + 数组」的判重技巧。
"""

from __future__ import annotations

from typing import List


def _factorials(n: int) -> List[int]:
    fact = [1] * n
    for i in range(1, n):
        fact[i] = fact[i - 1] * i
    return fact


def cantor_rank(perm: str) -> int:
    """返回排列 perm 在字典序下的排名（0 起）。

    例：perm="012" → 0，perm="210" → 5。
    """
    n = len(perm)
    fact = _factorials(n)
    rank = 0
    for i in range(n):
        smaller = 0
        for j in range(i + 1, n):
            if perm[j] < perm[i]:
                smaller += 1
        rank += smaller * fact[n - 1 - i]
    return rank


def cantor_unrank(rank: int, n: int) -> str:
    """由排名还原排列。符号集为 "0".."n-1"。"""
    fact = _factorials(n)
    digits = [str(i) for i in range(n)]
    result: List[str] = []
    for i in range(n):
        f = fact[n - 1 - i]
        idx = rank // f
        rank %= f
        result.append(digits.pop(idx))
    return "".join(result)
