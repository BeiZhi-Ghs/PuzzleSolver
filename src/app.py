"""八数码求解器图形界面（Tkinter）。

运行：python app.py
交互：
- 点击数字块：与空格相邻时手动移动
- 打乱：随机打乱（保证可解）
- 求解：A* 自动求解并逐步动画回放
- 启发式：错位数 / 曼哈顿 / 线性冲突
"""

from __future__ import annotations

import random
import time
import tkinter as tk
from tkinter import messagebox, ttk

from puzzle import GOAL_8, is_solvable, linear_conflict, manhattan, misplaced, neighbors
from solver import astar

HEURISTICS = {
    "错位数": misplaced,
    "曼哈顿距离": manhattan,
    "线性冲突": linear_conflict,
}


class PuzzleApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("八数码求解器 PuzzleSolver")
        self.root.resizable(False, False)

        self.state = GOAL_8
        self.path: list[str] = []
        self.animating = False
        self.delay = 350  # 动画每步间隔(ms)

        self._build_widgets()
        self._update_board()

    # ---------- 界面搭建 ----------
    def _build_widgets(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.grid(row=0, column=0)

        # 棋盘
        self.buttons: list[tk.Button] = []
        board = tk.Frame(frame, bg="#888888")
        board.grid(row=0, column=0, padx=(0, 16))
        for i in range(9):
            btn = tk.Button(
                board,
                text="",
                font=("Arial", 24, "bold"),
                width=4,
                height=2,
                command=lambda idx=i: self.on_click(idx),
            )
            btn.grid(row=i // 3, column=i % 3, padx=1, pady=1)
            self.buttons.append(btn)

        # 控制面板
        ctrl = ttk.Frame(frame)
        ctrl.grid(row=0, column=1, sticky="n")

        ttk.Label(ctrl, text="启发式:").grid(row=0, column=0, sticky="w", pady=(0, 2))
        self.heur_var = tk.StringVar(value="曼哈顿距离")
        heur_box = ttk.Combobox(
            ctrl, textvariable=self.heur_var, values=list(HEURISTICS), state="readonly", width=10
        )
        heur_box.grid(row=0, column=1, pady=(0, 2))

        ttk.Label(ctrl, text="速度:").grid(row=1, column=0, sticky="w", pady=(0, 2))
        self.speed_var = tk.IntVar(value=350)
        speed = ttk.Scale(
            ctrl, from_=100, to=1200, variable=self.speed_var, command=self._on_speed, length=120
        )
        speed.grid(row=1, column=1, pady=(0, 2))

        ttk.Button(ctrl, text="打乱", command=self.shuffle).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=2
        )
        ttk.Button(ctrl, text="求解", command=self.solve).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=2
        )
        ttk.Button(ctrl, text="重置", command=self.reset).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=2
        )

        # 统计面板
        stat = ttk.LabelFrame(ctrl, text="统计", padding=8)
        stat.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        self.stat_var = tk.StringVar(value="路径: -  访问节点: -  耗时: -")
        ttk.Label(stat, textvariable=self.stat_var, wraplength=180, justify="left").pack()

        # 状态提示
        self.hint_var = tk.StringVar(value="点击数字块移动，或点击『求解』")
        ttk.Label(ctrl, textvariable=self.hint_var, wraplength=180, foreground="#666666").grid(
            row=6, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )

    def _on_speed(self, _val) -> None:
        self.delay = int(self.speed_var.get())

    # ---------- 状态与棋盘 ----------
    def _update_board(self) -> None:
        for i, ch in enumerate(self.state):
            btn = self.buttons[i]
            if ch == "0":
                btn.config(text="", state="disabled", bg="#dddddd", disabledforeground="#000000")
            else:
                btn.config(text=ch, state="normal", bg="#ffffff")

    def _move_tile(self, tile: str) -> None:
        b = self.state.index("0")
        t = self.state.index(tile)
        chars = list(self.state)
        chars[b], chars[t] = chars[t], chars[b]
        self.state = "".join(chars)

    # ---------- 交互回调 ----------
    def on_click(self, idx: int) -> None:
        if self.animating:
            return
        tile = self.state[idx]
        if tile == "0":
            return
        b = self.state.index("0")
        n = 3
        br, bc = divmod(b, n)
        tr, tc = divmod(idx, n)
        if abs(br - tr) + abs(bc - tc) == 1:
            self._move_tile(tile)
            self._update_board()
            if self.state == GOAL_8:
                self.hint_var.set("已完成！")
        else:
            self.hint_var.set("该块与空格不相邻，无法移动")

    def shuffle(self) -> None:
        self.animating = False
        s = GOAL_8
        for _ in range(random.randint(20, 40)):
            s = random.choice(neighbors(s))[0]
        self.state = s
        self.path = []
        self._update_board()
        self.hint_var.set("已随机打乱（保证可解）")

    def reset(self) -> None:
        self.animating = False
        self.state = GOAL_8
        self.path = []
        self._update_board()
        self.stat_var.set("路径: -  访问节点: -  耗时: -")
        self.hint_var.set("点击数字块移动，或点击『求解』")

    def solve(self) -> None:
        if self.animating:
            return
        if self.state == GOAL_8:
            self.hint_var.set("已是目标状态")
            return
        if not is_solvable(self.state):
            messagebox.showwarning("不可解", "当前状态不可解（逆序数为奇数），请重新打乱。")
            return

        h = HEURISTICS[self.heur_var.get()]
        t0 = time.perf_counter()
        res = astar(self.state, GOAL_8, h)
        dt = (time.perf_counter() - t0) * 1000

        if not res.solvable or res.path is None:
            messagebox.showwarning("不可解", "未找到解。")
            return

        self.path = res.path
        self.stat_var.set(
            f"路径: {len(res.path)} 步\n访问节点: {res.explored}\n耗时: {dt:.1f} ms"
        )
        self.hint_var.set("求解完成，播放动画…")
        self.animating = True
        self._animate_step()

    def _animate_step(self) -> None:
        if not self.path:
            self.animating = False
            if self.state == GOAL_8:
                self.hint_var.set("已完成！")
            return
        tile = self.path.pop(0)
        self._move_tile(tile)
        self._update_board()
        self.root.after(self.delay, self._animate_step)


def main() -> None:
    root = tk.Tk()
    PuzzleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
