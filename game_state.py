"""
============================================================
 game_state.py  –  Centralised mutable game state
============================================================
 All subsystems read/write a single GameState instance.
 No pygame dependency here – it is pure data.
============================================================
"""

from __future__ import annotations
from typing import Any, List, Optional, Tuple


class GameState:
    """Single source of truth for the entire application."""

    def __init__(self):
        # ── level & progression ──────────────────────────
        self.current_level: int    = 0          # 0-based index
        self.levels_completed: List[int] = []   # scores per completed level
        self.total_score: int      = 0

        # ── animation playback ───────────────────────────
        self.playing:       bool  = False
        self.anim_speed:    int   = 5           # steps/sec  (1-20)
        self.anim_accum:    float = 0.0         # fractional accumulator
        self.current_step:  int   = 0           # index into self.steps

        # ── algorithm & steps ────────────────────────────
        self.algo_instance: Any              = None
        self.algo_name:     str              = ""
        self.steps:         List[dict]       = []   # StepDicts from algo.run()

        # ── user-selected parameters ─────────────────────
        self.start_point:   Optional[Tuple[int, int]] = None
        self.end_point:     Optional[Tuple[int, int]] = None
        self.radius:        int              = 40
        self.semi_a:        int              = 60    # ellipse semi-major
        self.semi_b:        int              = 35    # ellipse semi-minor
        self.center:        Tuple[int, int]  = (200, 200)

        # ── target shape (what the level wants the user to match) ─
        self.target_pixels: List[Tuple[int,int]] = []
        self.target_params: dict             = {}   # level-supplied ideal params

        # ── UI interaction helpers ───────────────────────
        self.click_mode:    str              = "start"   # "start" | "end" | "radius" | None
        self.comparison_mode: bool           = False
        # comparison holds a *second* set of steps (e.g. DDA vs Bresenham)
        self.comparison_steps: List[dict]    = []
        self.comparison_algo_name: str       = ""

        # ── per-level feedback ───────────────────────────
        self.feedback_text: str              = ""
        self.level_complete: bool            = False
        self.time_elapsed:  float            = 0.0
        self.time_limit:    Optional[float]  = None   # None = no time limit

        # ── mouse hover (for tooltip / highlight) ────────
        self.mouse_pos:     Tuple[int,int]   = (0, 0)

    # ── convenience ──────────────────────────────────────
    def reset_animation(self):
        self.current_step  = 0
        self.playing       = False
        self.anim_accum    = 0.0
        self.level_complete = False
        self.feedback_text = ""
        self.time_elapsed  = 0.0

    def current_pixels(self) -> List[Tuple[int,int]]:
        """All pixels plotted up to current_step (left-panel preview)."""
        if not self.steps or self.current_step == 0:
            return []
        idx = min(self.current_step, len(self.steps)) - 1
        return self.steps[idx].get("all_pixels", [])

    def current_step_data(self) -> Optional[dict]:
        if not self.steps or self.current_step == 0:
            return None
        idx = min(self.current_step, len(self.steps)) - 1
        return self.steps[idx]

    @property
    def progress_pct(self) -> float:
        if not self.steps:
            return 0.0
        return min(self.current_step / len(self.steps), 1.0) * 100
