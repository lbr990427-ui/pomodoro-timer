"""
番茄钟桌面应用
一个基于 Python tkinter 的番茄工作法计时器
"""

import tkinter as tk
from datetime import datetime
import json
import os


# ============================================================
# 配置
# ============================================================
class 配置:
    工作时间 = 25 * 60       # 25 分钟
    短休息时间 = 5 * 60      # 5 分钟
    长休息时间 = 15 * 60     # 15 分钟
    长休息间隔 = 4           # 每 4 个番茄钟长休息
    颜色 = {
        "背景": "#1A0F0F",       # 深红黑背景
        "卡片": "#2D1818",       # 深红卡片
        "文字": "#FFEFD5",       # 暖白文字
        "次要文字": "#E8A0A0",   # 柔和粉红
        "工作": "#FF6347",       # 番茄红 Tomato
        "休息": "#3CB371",       # 番茄叶绿 Medium Sea Green
        "长休息": "#2E8B57",     # 深叶绿 Sea Green
        "按钮": "#FF6347",       # 番茄红按钮
        "按钮文字": "#FFFFFF",
        "进度": "#FF6347",       # 番茄红进度
    }
    窗口大小 = "400x500"
    标题 = "番茄钟"


# 模式常量
MODE_WORK = "工作"
MODE_SHORT_BREAK = "短休息"
MODE_LONG_BREAK = "长休息"


# ============================================================
# 番茄钟应用
# ============================================================
class 番茄钟应用:
    def __init__(self, 根窗口):
        self.根窗口 = 根窗口
        self.根窗口.title(配置.标题)
        self.根窗口.geometry(配置.窗口大小)
        self.根窗口.configure(bg=配置.颜色["背景"])
        self.根窗口.resizable(False, False)

        # 居中显示
        屏幕宽 = self.根窗口.winfo_screenwidth()
        屏幕高 = self.根窗口.winfo_screenheight()
        窗口宽, 窗口高 = map(int, 配置.窗口大小.split("x"))
        x = (屏幕宽 - 窗口宽) // 2
        y = (屏幕高 - 窗口高) // 2
        self.根窗口.geometry(f"{配置.窗口大小}+{x}+{y}")

        self.当前模式 = MODE_WORK  # 工作 / 短休息 / 长休息
        self.剩余时间 = 配置.工作时间
        self.是否运行 = False
        self.已暂停 = False
        self.番茄计数 = 0
        self.已完成任务 = []
        self.当前任务 = ""

        self.数据目录 = os.path.join(os.path.expanduser("~"), ".番茄钟")
        os.makedirs(self.数据目录, exist_ok=True)

        self.加载数据()
        self.构建界面()
        self.更新计时器()

    # --------------------------------------------------------
    # 界面构建
    # --------------------------------------------------------
    def 构建界面(self):
        # 标题
        标题框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"])
        标题框.pack(pady=(20, 0))

        tk.Label(
            标题框, text="🍅 番茄钟", font=("微软雅黑", 18, "bold"),
            fg=配置.颜色["工作"], bg=配置.颜色["背景"]
        ).pack()

        # 装饰分隔线
        分隔框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"])
        分隔框.pack(pady=(8, 0))
        tk.Canvas(分隔框, width=60, height=3, bg=配置.颜色["工作"],
                  highlightthickness=0, bd=0).pack()

        # 模式标签
        self.模式标签 = tk.Label(
            标题框, text="🍅 工作时间", font=("微软雅黑", 12),
            fg=配置.颜色["次要文字"], bg=配置.颜色["背景"]
        )
        self.模式标签.pack()

        # 番茄计数显示
        self.计数标签 = tk.Label(
            标题框, text=f"今日完成: {self.番茄计数} 个番茄",
            font=("微软雅黑", 10), fg=配置.颜色["次要文字"],
            bg=配置.颜色["背景"]
        )
        self.计数标签.pack()

        # 计时器显示
        计时框 = tk.Frame(self.根窗口, bg=配置.颜色["卡片"], highlightthickness=0)
        计时框.pack(pady=25, padx=30, fill="x")

        内边距 = tk.Frame(计时框, bg=配置.颜色["卡片"], height=20)
        内边距.pack()

        self.计时标签 = tk.Label(
            计时框, text=self.格式化时间(配置.工作时间),
            font=("微软雅黑", 56, "bold"),
            fg=配置.颜色["工作"], bg=配置.颜色["卡片"]
        )
        self.计时标签.pack()

        # 进度条框架
        进度框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"], height=6)
        进度框.pack(padx=40, pady=(0, 10), fill="x")

        self.进度条 = tk.Canvas(进度框, height=6, bg=配置.颜色["卡片"],
                             highlightthickness=0, bd=0)
        self.进度条.pack(fill="x")

        # 按钮
        按钮框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"])
        按钮框.pack(pady=20)

        self.开始按钮 = self.创建按钮(按钮框, "▶ 开始", 配置.颜色["按钮"],
                                  self.切换计时)
        self.开始按钮.pack(side="left", padx=5)

        self.重置按钮 = self.创建按钮(按钮框, "⟳ 重置", 配置.颜色["卡片"],
                                  self.重置计时)
        self.重置按钮.pack(side="left", padx=5)

        self.跳过按钮 = self.创建按钮(按钮框, "⏭ 跳过", 配置.颜色["卡片"],
                                  self.跳过阶段)
        self.跳过按钮.pack(side="left", padx=5)

        # 任务输入
        任务框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"])
        任务框.pack(pady=(10, 5), padx=30, fill="x")

        tk.Label(
            任务框, text="当前任务:", font=("微软雅黑", 10),
            fg=配置.颜色["次要文字"], bg=配置.颜色["背景"]
        ).pack(anchor="w")

        输入行 = tk.Frame(任务框, bg=配置.颜色["背景"])
        输入行.pack(fill="x", pady=(3, 0))

        self.任务输入 = tk.Entry(
            输入行, font=("微软雅黑", 11), bg=配置.颜色["卡片"],
            fg=配置.颜色["文字"], borderwidth=0,
            insertbackground=配置.颜色["文字"], relief="flat"
        )
        self.任务输入.pack(side="left", fill="x", expand=True, ipady=5, ipadx=8)

        self.任务输入.insert(0, self.当前任务)
        self.任务输入.bind("<Return>", lambda e: self.添加任务())

        任务按钮 = tk.Label(
            输入行, text="＋", font=("微软雅黑", 16, "bold"),
            fg=配置.颜色["按钮"], bg=配置.颜色["背景"], cursor="hand2"
        )
        任务按钮.pack(side="left", padx=(5, 0))
        任务按钮.bind("<Button-1>", lambda e: self.添加任务())

        # 任务列表
        列表框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"])
        列表框.pack(pady=(5, 0), padx=30, fill="both", expand=True)

        self.任务画布 = tk.Canvas(列表框, bg=配置.颜色["背景"],
                              highlightthickness=0, bd=0)
        滚动条 = tk.Scrollbar(列表框, orient="vertical",
                            command=self.任务画布.yview)
        self.任务列表 = tk.Frame(self.任务画布, bg=配置.颜色["背景"])

        self.任务列表.bind("<Configure>",
                         lambda e: self.任务画布.configure(
                             scrollregion=self.任务画布.bbox("all")
                         ))

        self.任务画布.create_window((0, 0), window=self.任务列表, anchor="nw",
                                width=320)
        self.任务画布.configure(yscrollcommand=滚动条.set)

        self.任务画布.pack(side="left", fill="both", expand=True)
        滚动条.pack(side="right", fill="y")

        # 刷新任务列表
        self.刷新任务列表()

        # 底部状态
        状态框 = tk.Frame(self.根窗口, bg=配置.颜色["背景"])
        状态框.pack(pady=(5, 15))

        self.状态标签 = tk.Label(
            状态框, text="🍅 点击「开始」开启第一个番茄",
            font=("微软雅黑", 9), fg=配置.颜色["次要文字"],
            bg=配置.颜色["背景"]
        )
        self.状态标签.pack()

    def 创建按钮(self, 父容器, 文本, 颜色, 命令):
        按钮 = tk.Button(
            父容器, text=文本, font=("微软雅黑", 11, "bold"),
            bg=颜色, fg=配置.颜色["按钮文字"],
            relief="flat", borderwidth=0, padx=18, pady=8,
            cursor="hand2", activebackground=颜色,
            activeforeground=配置.颜色["按钮文字"],
            command=命令
        )
        # 悬浮效果
        按钮.bind("<Enter>", lambda e: 按钮.configure(bg=self.变亮(颜色)))
        按钮.bind("<Leave>", lambda e: 按钮.configure(bg=颜色))
        return 按钮

    def 变亮(self, 颜色):
        try:
            颜色 = 颜色.lstrip("#")
            r, g, b = int(颜色[0:2], 16), int(颜色[2:4], 16), int(颜色[4:6], 16)
            r = min(255, r + 30)
            g = min(255, g + 30)
            b = min(255, b + 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        except:
            return 颜色

    # --------------------------------------------------------
    # 计时器逻辑
    # --------------------------------------------------------
    def 格式化时间(self, 秒数):
        分 = 秒数 // 60
        秒 = 秒数 % 60
        return f"{分:02d}:{秒:02d}"

    def 获取总时间(self):
        if self.当前模式 == MODE_WORK:
            return 配置.工作时间
        elif self.当前模式 == MODE_LONG_BREAK:
            return 配置.长休息时间
        else:
            return 配置.短休息时间

    def 切换计时(self):
        if not self.是否运行:
            self.是否运行 = True
            self.已暂停 = False
            self.开始按钮.configure(text="⏸ 暂停")
            self.状态标签.configure(text="🍅 专注工作，保持节奏")
        elif self.已暂停:
            self.已暂停 = False
            self.开始按钮.configure(text="⏸ 暂停")
            self.状态标签.configure(text="🍅 继续工作")
        else:
            self.已暂停 = True
            self.开始按钮.configure(text="▶ 继续")
            self.状态标签.configure(text="⏸ 已暂停")

    def 重置计时(self):
        self.是否运行 = False
        self.已暂停 = False
        总时间 = self.获取总时间()
        self.剩余时间 = 总时间
        self.开始按钮.configure(text="▶ 开始")
        self.更新显示()
        self.状态标签.configure(text="🔄 已重置")

    def 跳过阶段(self):
        if self.当前模式 == MODE_WORK:
            self.完成工作阶段()
        else:
            self.开始工作阶段()

    def _停止计时(self):
        self.是否运行 = False
        self.已暂停 = False
        self.开始按钮.configure(text="▶ 开始")
        self.更新显示()

    def 完成工作阶段(self):
        self.番茄计数 += 1
        self.保存数据()
        self.计数标签.configure(text=f"今日完成: {self.番茄计数} 个番茄")

        if self.番茄计数 % 配置.长休息间隔 == 0:
            self.当前模式 = MODE_LONG_BREAK
            self.剩余时间 = 配置.长休息时间
            self.模式标签.configure(text="🎉 长休息时间", fg=配置.颜色["长休息"])
            self.计时标签.configure(fg=配置.颜色["长休息"])
            消息 = "🍅 太棒了！休息 15 分钟，奖励自己一下吧！"
        else:
            self.当前模式 = MODE_SHORT_BREAK
            self.剩余时间 = 配置.短休息时间
            self.模式标签.configure(text="🌿 休息时间", fg=配置.颜色["休息"])
            self.计时标签.configure(fg=配置.颜色["休息"])
            消息 = "🌿 做得很好！休息 5 分钟"

        self._停止计时()
        self.状态标签.configure(text=消息)
        self.发送通知("番茄钟", 消息)

    def 开始工作阶段(self):
        self.当前模式 = MODE_WORK
        self.剩余时间 = 配置.工作时间
        self.模式标签.configure(text="🍅 工作时间", fg=配置.颜色["工作"])
        self.计时标签.configure(fg=配置.颜色["工作"])
        self._停止计时()
        self.状态标签.configure(text="🍅 休息结束，开始新的番茄！")
        self.发送通知("番茄钟", "休息结束，开始新的番茄！")

    def 更新计时器(self):
        if self.是否运行 and not self.已暂停:
            self.剩余时间 -= 1
            self.更新显示()

            if self.剩余时间 <= 0:
                self.是否运行 = False
                if self.当前模式 == MODE_WORK:
                    self.完成工作阶段()
                else:
                    self.开始工作阶段()

        self.根窗口.after(1000, self.更新计时器)

    def 更新显示(self):
        self.计时标签.configure(text=self.格式化时间(self.剩余时间))

        总时间 = self.获取总时间()
        if 总时间 > 0:
            进度 = 1 - (self.剩余时间 / 总时间)
            self.绘制进度(进度)

    def 绘制进度(self, 比例):
        self.进度条.delete("all")
        宽 = self.进度条.winfo_width()
        if 宽 < 10:
            return
        高 = 6

        self.进度条.create_rounded_rect(0, 0, 宽, 高, 3,
                                         fill=配置.颜色["卡片"], outline="")

        if 比例 > 0:
            填充宽 = int(宽 * 比例)
            颜色 = 配置.颜色["进度"]
            if self.当前模式 != MODE_WORK:
                颜色 = 配置.颜色["休息"]
            self.进度条.create_rounded_rect(0, 0, 填充宽, 高, 3,
                                             fill=颜色, outline="")

    # --------------------------------------------------------
    # 任务管理
    # --------------------------------------------------------
    def 添加任务(self):
        任务 = self.任务输入.get().strip()
        if 任务:
            if 任务 not in self.已完成任务 and 任务 != self.当前任务:
                self.当前任务 = 任务
                self.状态标签.configure(text=f"当前任务: {任务}")

    def 完成任务(self, 任务名):
        if 任务名 and 任务名 not in self.已完成任务:
            self.已完成任务.append(任务名)
            self.保存数据()
        self.刷新任务列表()

    def 删除任务(self, 任务名):
        if 任务名 in self.已完成任务:
            self.已完成任务.remove(任务名)
            self.保存数据()
        self.刷新任务列表()

    def 刷新任务列表(self):
        for 组件 in self.任务列表.winfo_children():
            组件.destroy()

        if not self.已完成任务 and not self.当前任务:
            tk.Label(
                self.任务列表,
                text="还没有任务\n在输入框中添加吧",
                font=("微软雅黑", 10),
                fg=配置.颜色["次要文字"], bg=配置.颜色["背景"],
                justify="center"
            ).pack(pady=30)
            return

        # 当前任务
        if self.当前任务:
            任务行 = tk.Frame(self.任务列表, bg=配置.颜色["背景"])
            任务行.pack(fill="x", pady=2)

            圆点 = tk.Label(任务行, text="●", font=("微软雅黑", 8),
                          fg=配置.颜色["进度"], bg=配置.颜色["背景"])
            圆点.pack(side="left", padx=(0, 5))

            tk.Label(
                任务行, text=self.当前任务, font=("微软雅黑", 10),
                fg=配置.颜色["文字"], bg=配置.颜色["背景"],
                anchor="w"
            ).pack(side="left", fill="x", expand=True)

            完成标签 = tk.Label(任务行, text="✔", font=("微软雅黑", 12),
                             fg="#2ecc71", bg=配置.颜色["背景"],
                             cursor="hand2")
            完成标签.pack(side="right", padx=2)
            完成标签.bind("<Button-1>",
                         lambda e, t=self.当前任务: self.完成任务(t))

        # 已完成任务
        for 任务 in reversed(self.已完成任务):
            任务行 = tk.Frame(self.任务列表, bg=配置.颜色["背景"])
            任务行.pack(fill="x", pady=2)

            tk.Label(
                任务行, text="✔", font=("微软雅黑", 10),
                fg="#2ecc71", bg=配置.颜色["背景"]
            ).pack(side="left", padx=(0, 5))

            tk.Label(
                任务行, text=任务, font=("微软雅黑", 10),
                fg=配置.颜色["次要文字"], bg=配置.颜色["背景"],
                anchor="w"
            ).pack(side="left", fill="x", expand=True)

            删除标签 = tk.Label(任务行, text="✕", font=("微软雅黑", 12),
                              fg=配置.颜色["次要文字"],
                              bg=配置.颜色["背景"], cursor="hand2")
            删除标签.pack(side="right", padx=2)
            删除标签.bind("<Button-1>",
                         lambda e, t=任务: self.删除任务(t))

    # --------------------------------------------------------
    # 通知
    # --------------------------------------------------------
    def 发送通知(self, 标题, 消息):
        try:
            # 使用 Windows 通知
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, 消息, 标题, 0x40 | 0x1000)
        except:
            # 备用方案：使窗口闪烁
            try:
                self.根窗口.attributes("-topmost", True)
                self.根窗口.after(500, lambda: self.根窗口.attributes("-topmost", False))
            except:
                pass

    # --------------------------------------------------------
    # 数据持久化
    # --------------------------------------------------------
    def 获取数据路径(self):
        return os.path.join(self.数据目录, "数据.json")

    def 保存数据(self):
        数据 = {
            "番茄计数": self.番茄计数,
            "已完成任务": self.已完成任务,
            "当前任务": self.当前任务,
            "日期": datetime.now().strftime("%Y-%m-%d")
        }
        try:
            with open(self.获取数据路径(), "w", encoding="utf-8") as f:
                json.dump(数据, f, ensure_ascii=False, indent=2)
        except:
            pass

    def 加载数据(self):
        try:
            with open(self.获取数据路径(), "r", encoding="utf-8") as f:
                数据 = json.load(f)
            # 如果是今天的日期才加载
            if 数据.get("日期") == datetime.now().strftime("%Y-%m-%d"):
                self.番茄计数 = 数据.get("番茄计数", 0)
                self.已完成任务 = 数据.get("已完成任务", [])
                self.当前任务 = 数据.get("当前任务", "")
        except:
            self.番茄计数 = 0
            self.已完成任务 = []
            self.当前任务 = ""


def _create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return self.create_polygon(points, smooth=True, **kwargs)


if __name__ == "__main__":
    tk.Canvas.create_rounded_rect = _create_rounded_rect

    根窗口 = tk.Tk()
    应用 = 番茄钟应用(根窗口)
    根窗口.mainloop()
