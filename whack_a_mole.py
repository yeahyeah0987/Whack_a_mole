import tkinter as tk
import random

# ─────────────────────────────────────────
#  설정값 (한 곳에 모아두면 수정이 편해요)
# ─────────────────────────────────────────
GRID_SIZE   = 3          # 3×3 격자
CELL_SIZE   = 140        # 각 칸의 픽셀 크기
GAME_TIME   = 30         # 게임 시간 (초)
MOLE_DELAY  = 900        # 두더지 등장 간격 (ms)
MOLE_STAY   = 700        # 두더지가 버티는 시간 (ms)

COLORS = {
    "bg":      "#2d4a2d",   # 배경 (잔디색)
    "hole":    "#1a1a1a",   # 구멍
    "mole":    "#8B4513",   # 두더지
    "hit":     "#FFD700",   # 클릭 성공
    "text":    "#ffffff",
    "button":  "#4CAF50",
}

EMOJI = {"mole": "🐹", "empty": "  "}


# ─────────────────────────────────────────
#  게임 클래스
# ─────────────────────────────────────────
class WhackAMole:
    def __init__(self, root):
        self.root = root
        self.root.title("🐹 두더지 잡기 — Python tkinter 데모")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS["bg"])

        # 게임 상태 변수
        self.score     = 0
        self.time_left = GAME_TIME
        self.running   = False
        self.mole_index = None   # 현재 두더지가 있는 칸 번호

        self._build_ui()

    # ── UI 구성 ──────────────────────────
    def _build_ui(self):
        # 상단 정보 바
        info_frame = tk.Frame(self.root, bg=COLORS["bg"])
        info_frame.pack(pady=12)

        self.score_label = tk.Label(
            info_frame, text="점수: 0",
            font=("Courier", 22, "bold"),
            bg=COLORS["bg"], fg=COLORS["text"]
        )
        self.score_label.pack(side="left", padx=30)

        self.time_label = tk.Label(
            info_frame, text=f"⏱ {GAME_TIME}초",
            font=("Courier", 22, "bold"),
            bg=COLORS["bg"], fg=COLORS["text"]
        )
        self.time_label.pack(side="left", padx=30)

        # 3×3 격자 버튼
        grid_frame = tk.Frame(self.root, bg=COLORS["bg"])
        grid_frame.pack(padx=20, pady=10)

        self.buttons = []
        for i in range(GRID_SIZE * GRID_SIZE):
            row, col = divmod(i, GRID_SIZE)
            btn = tk.Button(
                grid_frame,
                text=EMOJI["empty"],
                font=("Arial", 36),
                width=3, height=1,
                bg=COLORS["hole"],
                activebackground=COLORS["hit"],
                relief="sunken", bd=4,
                command=lambda idx=i: self._on_click(idx)
            )
            btn.grid(row=row, column=col, padx=8, pady=8)
            self.buttons.append(btn)

        # 시작/재시작 버튼
        self.start_btn = tk.Button(
            self.root, text="▶  게임 시작",
            font=("Courier", 16, "bold"),
            bg=COLORS["button"], fg="white",
            activebackground="#388E3C",
            relief="flat", padx=20, pady=8,
            command=self._start_game
        )
        self.start_btn.pack(pady=14)

    # ── 게임 시작 ──────────────────────────
    def _start_game(self):
        # 상태 초기화
        self.score      = 0
        self.time_left  = GAME_TIME
        self.running    = True
        self.mole_index = None

        self.score_label.config(text="점수: 0")
        self.time_label.config(text=f"⏱ {GAME_TIME}초", fg=COLORS["text"])
        self.start_btn.config(state="disabled")

        # 모든 칸 초기화
        for btn in self.buttons:
            btn.config(text=EMOJI["empty"], bg=COLORS["hole"])

        # 루프 시작
        self._spawn_mole()
        self._tick()

    # ── 두더지 등장 ──────────────────────
    def _spawn_mole(self):
        if not self.running:
            return

        # 이전 두더지 제거
        if self.mole_index is not None:
            self.buttons[self.mole_index].config(
                text=EMOJI["empty"], bg=COLORS["hole"]
            )

        # 랜덤 위치 선택
        self.mole_index = random.randint(0, GRID_SIZE ** 2 - 1)
        self.buttons[self.mole_index].config(
            text=EMOJI["mole"], bg=COLORS["mole"]
        )

        # MOLE_STAY ms 후 두더지 숨기고 다시 등장
        self.root.after(MOLE_STAY,  self._hide_mole)
        self.root.after(MOLE_DELAY, self._spawn_mole)

    def _hide_mole(self):
        if self.mole_index is not None:
            self.buttons[self.mole_index].config(
                text=EMOJI["empty"], bg=COLORS["hole"]
            )
            self.mole_index = None

    # ── 클릭 처리 ──────────────────────
    def _on_click(self, idx):
        if not self.running:
            return

        if idx == self.mole_index:
            # 성공!
            self.score += 1
            self.score_label.config(text=f"점수: {self.score}")
            self.buttons[idx].config(text="💥", bg=COLORS["hit"])
            self.mole_index = None   # 중복 클릭 방지
        else:
            # 빈 칸 클릭 — 짧은 깜빡임 효과
            self.buttons[idx].config(bg="#555555")
            self.root.after(120, lambda: self.buttons[idx].config(bg=COLORS["hole"]))

    # ── 타이머 ─────────────────────────
    def _tick(self):
        if not self.running:
            return

        self.time_label.config(text=f"⏱ {self.time_left}초")

        if self.time_left <= 5:
            self.time_label.config(fg="#FF5555")   # 긴박감

        if self.time_left <= 0:
            self._end_game()
            return

        self.time_left -= 1
        self.root.after(1000, self._tick)   # 1초 뒤 재귀 호출

    # ── 게임 종료 ──────────────────────
    def _end_game(self):
        self.running = False

        # 두더지 숨기기
        for btn in self.buttons:
            btn.config(text=EMOJI["empty"], bg=COLORS["hole"])

        # 결과 메시지
        msg = self._result_message()
        self.time_label.config(text="⏱ 종료!", fg="#FFD700")

        result_win = tk.Toplevel(self.root)
        result_win.title("결과")
        result_win.configure(bg=COLORS["bg"])
        result_win.resizable(False, False)

        tk.Label(
            result_win, text=f"최종 점수: {self.score}",
            font=("Courier", 28, "bold"),
            bg=COLORS["bg"], fg=COLORS["text"]
        ).pack(padx=40, pady=(30, 5))

        tk.Label(
            result_win, text=msg,
            font=("Courier", 16),
            bg=COLORS["bg"], fg="#FFD700"
        ).pack(pady=(0, 20))

        tk.Button(
            result_win, text="다시 하기",
            font=("Courier", 14, "bold"),
            bg=COLORS["button"], fg="white",
            relief="flat", padx=16, pady=6,
            command=lambda: [result_win.destroy(), self._start_game()]
        ).pack(pady=(0, 24))

        self.start_btn.config(state="normal", text="🔄 다시 시작")

    def _result_message(self):
        if self.score >= 20:
            return "🏆 두더지 헌터!"
        elif self.score >= 12:
            return "👍 꽤 잘 잡았어요!"
        elif self.score >= 5:
            return "🐹 두더지가 빠르죠?"
        else:
            return "😅 다시 도전해 보세요!"


# ─────────────────────────────────────────
#  진입점
# ─────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    game = WhackAMole(root)
    root.mainloop()
