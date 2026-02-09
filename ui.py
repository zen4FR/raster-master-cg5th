"""
============================================================
 ui.py  –  All pygame rendering & mouse-click handling
============================================================
 Layout (1280 × 720):
   LEFT  panel  [0 … 639]   – final rendered graphic (grid + pixels)
   RIGHT panel  [640 … 1279] – step-by-step viz, pseudo-code, vars
============================================================
"""

from __future__ import annotations
from typing import TYPE_CHECKING, List, Tuple, Optional
import pygame
import math

if TYPE_CHECKING:
    from game_state  import GameState
    from levels      import LevelManager

# ── colour palette (dark retro-futuristic) ─────────────
C_BG            = (18,  18,  30)        # window background
C_PANEL_L       = (24,  24,  40)        # left panel bg
C_PANEL_R       = (22,  22,  36)        # right panel bg
C_GRID          = (40,  40,  60)        # dim grid lines
C_AXIS          = (80, 120, 160)        # axis lines
C_AXIS_LABEL    = (100,140, 180)
C_TARGET        = (60, 100,  60)        # ghost target (dim green)
C_PIXEL         = (80, 200, 255)        # algorithm-drawn pixel
C_PIXEL_EDGE    = (60, 160, 210)
C_ACTIVE        = (255, 220,  60)       # currently-active pixel glow
C_ACTIVE_INNER  = (255, 255, 140)
C_TEXT          = (210, 215, 225)
C_TEXT_DIM      = (120, 125, 140)
C_TITLE         = (180, 220, 255)
C_PSEUDO_BG     = (28,  28,  48)
C_PSEUDO_LINE   = (45,  80, 120)        # active pseudo-code line bg
C_PSEUDO_TEXT   = (190, 220, 255)
C_PSEUDO_DIM    = (100, 110, 130)
C_VAR_KEY       = (180, 160, 100)
C_VAR_VAL       = (160, 220, 180)
C_BTN_BG        = (38,  38,  62)
C_BTN_HOVER     = (55,  55,  90)
C_BTN_ACTIVE    = (70, 120, 180)
C_BTN_TEXT      = (220, 225, 240)
C_PROGRESS_BG   = (35,  35,  55)
C_PROGRESS_FG   = (70, 180, 140)
C_DIVIDER       = (50,  50,  80)
C_COMP_LINE     = (255, 140,  80)       # comparison algo colour
C_COMP_PIXEL    = (255, 160, 100)
C_FEEDBACK_BG   = (40,  60,  40)
C_FEEDBACK_TXT  = (180, 240, 180)
C_SCORE_GOLD    = (255, 210,  60)

# ── geometry constants ───────────────────────────────────
PANEL_W       = 640
GRID_MARGIN   = 40                      # px inside panel before grid starts
GRID_SIZE     = 400                     # grid square size in screen-px
CELL_SIZE     = 20                      # one logical pixel = 20 screen-px
GRID_CELLS    = GRID_SIZE // CELL_SIZE  # 20 × 20 logical grid

# left-panel grid origin (top-left corner in screen coords)
L_GRID_X      = GRID_MARGIN
L_GRID_Y      = 100


class UIRenderer:

    def __init__(self, state: "GameState", levels: "LevelManager",
                 screen: pygame.Surface):
        self.state  = state
        self.levels = levels
        self.screen = screen
        pygame.font.init()
        self.font_sm  = pygame.font.SysFont("monospace", 13)
        self.font_md  = pygame.font.SysFont("monospace", 15)
        self.font_lg  = pygame.font.SysFont("monospace", 18)
        self.font_ttl = pygame.font.SysFont("monospace", 22, bold=True)

        # ── button registry  [(rect, label, callback), …] ──
        self._buttons: List[Tuple[pygame.Rect, str, object]] = []
        self._hovered_btn: Optional[int] = None

    # ════════════════════════════════════════════════════
    # PUBLIC API
    # ════════════════════════════════════════════════════
    def draw(self):
        self.screen.fill(C_BG)
        self._buttons.clear()

        self._draw_top_bar()          # 1st – paints the 26-px header strip
        self._draw_bottom_bar()       # 2nd – paints the status strip at 700
        self._draw_left_panel()       # 3rd – left canvas (starts at y=26)
        self._draw_right_panel()      # 4th – right panel (starts at y=28)
        self._draw_divider()          # 5th – centre line
        self._draw_feedback_banner()  # 6th – modal overlay, always on top

    def handle_click(self, pos: Tuple[int, int]):
        """Route left-mouse-button clicks."""
        # ── button hit-test ──
        for i, (rect, label, cb) in enumerate(self._buttons):
            if rect.collidepoint(pos):
                cb()
                return

        # ── left-panel grid click → set start/end/center ──
        if pos[0] < PANEL_W:
            logical = self._screen_to_logical(pos)
            if logical is None:
                return
            self._on_grid_click(logical)

        # ── right-panel scroll-wheel area: radius / semi axes ──
        # (handled via MOUSEWHEEL event in main, not here)

    def handle_mouse_move(self, pos: Tuple[int, int]):
        self.state.mouse_pos = pos
        # update button hover
        self._hovered_btn = None
        for i, (rect, _, _) in enumerate(self._buttons):
            if rect.collidepoint(pos):
                self._hovered_btn = i
                break

    # ════════════════════════════════════════════════════
    # LEFT PANEL  –  rendered graphic
    # ════════════════════════════════════════════════════
    def _draw_left_panel(self):
        # background
        panel_rect = pygame.Rect(0, 0, PANEL_W, 720)
        pygame.draw.rect(self.screen, C_PANEL_L, panel_rect)

        self._draw_grid(L_GRID_X, L_GRID_Y)
        self._draw_target_ghost(L_GRID_X, L_GRID_Y)
        self._draw_pixels(L_GRID_X, L_GRID_Y)
        self._draw_active_pixel(L_GRID_X, L_GRID_Y)

        # comparison overlay (if active)
        if self.state.comparison_mode:
            self._draw_comparison_pixels(L_GRID_X, L_GRID_Y)

        # label
        self._blit(self.font_md, "◀  FINAL RENDER", (L_GRID_X, L_GRID_Y - 22), C_TITLE)
        # show click-mode hint
        hint = {"start": "Click → set START point",
                "end":   "Click → set END point",
                "center":"Click → set CENTRE"}
        if self.state.click_mode in hint:
            self._blit(self.font_sm, hint[self.state.click_mode],
                       (L_GRID_X, L_GRID_Y + GRID_SIZE + 8), C_BTN_ACTIVE)

    def _draw_grid(self, ox: int, oy: int):
        """Thin grid lines + axis labels."""
        for i in range(GRID_CELLS + 1):
            px = ox + i * CELL_SIZE
            py = oy + i * CELL_SIZE
            # vertical
            pygame.draw.line(self.screen, C_GRID, (px, oy), (px, oy + GRID_SIZE))
            # horizontal
            pygame.draw.line(self.screen, C_GRID, (ox, py), (ox + GRID_SIZE, py))

        # axes (slightly brighter)
        pygame.draw.line(self.screen, C_AXIS, (ox, oy), (ox + GRID_SIZE, oy), 2)
        pygame.draw.line(self.screen, C_AXIS, (ox, oy), (ox, oy + GRID_SIZE), 2)

        # tick labels every 5 cells
        for i in range(0, GRID_CELLS + 1, 5):
            label = str(i)
            surf  = self.font_sm.render(label, True, C_AXIS_LABEL)
            self.screen.blit(surf, (ox + i * CELL_SIZE - 4, oy + GRID_SIZE + 2))
            self.screen.blit(surf, (ox - 18,                oy + i * CELL_SIZE - 6))

    def _draw_target_ghost(self, ox: int, oy: int):
        """Semi-transparent ghost of the ideal target."""
        for (lx, ly) in self.state.target_pixels:
            sx, sy = self._logical_to_screen(lx, ly, ox, oy)
            if self._in_grid(sx, sy):
                pygame.draw.rect(self.screen, C_TARGET,
                                 pygame.Rect(sx + 1, sy + 1, CELL_SIZE - 2, CELL_SIZE - 2))

    def _draw_pixels(self, ox: int, oy: int):
        """All pixels plotted so far."""
        for (lx, ly) in self.state.current_pixels():
            sx, sy = self._logical_to_screen(lx, ly, ox, oy)
            if self._in_grid(sx, sy):
                pygame.draw.rect(self.screen, C_PIXEL_EDGE,
                                 pygame.Rect(sx, sy, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(self.screen, C_PIXEL,
                                 pygame.Rect(sx + 2, sy + 2, CELL_SIZE - 4, CELL_SIZE - 4))

    def _draw_active_pixel(self, ox: int, oy: int):
        """Glowing highlight on the most-recently-plotted pixel."""
        step = self.state.current_step_data()
        if step is None:
            return
        lx, ly = step["pixel"]
        sx, sy = self._logical_to_screen(lx, ly, ox, oy)
        if not self._in_grid(sx, sy):
            return
        # outer glow
        glow_r = pygame.Rect(sx - 3, sy - 3, CELL_SIZE + 6, CELL_SIZE + 6)
        pygame.draw.rect(self.screen, (80, 70, 20), glow_r, border_radius=3)
        # bright centre
        pygame.draw.rect(self.screen, C_ACTIVE,
                         pygame.Rect(sx, sy, CELL_SIZE, CELL_SIZE), border_radius=2)
        pygame.draw.rect(self.screen, C_ACTIVE_INNER,
                         pygame.Rect(sx + 3, sy + 3, CELL_SIZE - 6, CELL_SIZE - 6), border_radius=1)

    def _draw_comparison_pixels(self, ox: int, oy: int):
        """Draw comparison algorithm pixels in a distinct colour (semi-transparent overlay)."""
        if not self.state.comparison_steps:
            return
        idx = min(self.state.current_step, len(self.state.comparison_steps))
        if idx == 0:
            return
        comp_pixels = self.state.comparison_steps[idx - 1].get("all_pixels", [])
        for (lx, ly) in comp_pixels:
            sx, sy = self._logical_to_screen(lx, ly, ox, oy)
            if self._in_grid(sx, sy):
                # draw a small diamond / dot in orange
                cx_c = sx + CELL_SIZE // 2
                cy_c = sy + CELL_SIZE // 2
                pygame.draw.circle(self.screen, C_COMP_PIXEL, (cx_c, cy_c), 3)

    # ════════════════════════════════════════════════════
    # RIGHT PANEL  –  step-by-step details
    # ════════════════════════════════════════════════════
    def _draw_right_panel(self):
        panel_rect = pygame.Rect(PANEL_W, 0, PANEL_W, 720)
        pygame.draw.rect(self.screen, C_PANEL_R, panel_rect)

        y = 28                          # start below the 26-px top bar
        # ── title ──
        title = self.levels.current_def().get("title", "")
        self._blit(self.font_ttl, title, (PANEL_W + 12, y), C_TITLE)
        y += 30

        # ── description (short, wrapped) ──
        desc = self.levels.current_def().get("description", "")
        y = self._draw_wrapped(desc, PANEL_W + 12, y, 615, self.font_sm, C_TEXT_DIM, max_lines=4)
        y += 8

        # ── progress bar ──
        y = self._draw_progress_bar(y)
        y += 14

        # ── controls row ──
        y = self._draw_controls(y)
        y += 18

        # ── pseudo-code box ──
        y = self._draw_pseudocode(y)
        y += 14

        # ── variable watch ──
        y = self._draw_variables(y)
        y += 10

        # ── step explanation ──
        step = self.state.current_step_data()
        if step:
            self._blit(self.font_sm, "▸ " + step.get("explanation", ""),
                       (PANEL_W + 12, y), (180, 210, 255))
            y += 18

        # ── comparison label ──
        if self.state.comparison_mode:
            self._blit(self.font_sm,
                       f"Comparison ON  ({self.state.algo_name} vs {self.state.comparison_algo_name})",
                       (PANEL_W + 12, y), C_COMP_PIXEL)
            y += 18

        # ── score live ──
        score = self.levels.compute_score()
        self._blit(self.font_md, f"Live Score: {score}/100",
                   (PANEL_W + 12, y), C_SCORE_GOLD)
        y += 22

        # ── keyboard hint ──
        self._blit(self.font_sm,
                   "P=Play  N=Step  R=Reset  C=Clear  A=Compare  S/L=Save/Load",
                   (PANEL_W + 12, 700), C_TEXT_DIM)

    # ── progress bar ─────────────────────────────────────
    def _draw_progress_bar(self, y: int) -> int:
        bar_x  = PANEL_W + 12
        bar_w  = 610
        bar_h  = 14
        bg     = pygame.Rect(bar_x, y, bar_w, bar_h)
        pygame.draw.rect(self.screen, C_PROGRESS_BG, bg, border_radius=4)

        fill_w = int(bar_w * (self.state.progress_pct / 100.0))
        if fill_w > 0:
            fg = pygame.Rect(bar_x, y, fill_w, bar_h)
            pygame.draw.rect(self.screen, C_PROGRESS_FG, fg, border_radius=4)

        # label
        label = f"{self.state.current_step}/{len(self.state.steps)} steps  ({self.state.progress_pct:.0f}%)"
        self._blit(self.font_sm, label, (bar_x + bar_w + 6, y - 1), C_TEXT_DIM)

        # time remaining (mixed level)
        if self.state.time_limit:
            rem = max(0, self.state.time_limit - self.state.time_elapsed)
            self._blit(self.font_sm, f"⏱ {rem:.0f}s", (bar_x + 520, y - 1),
                       (255, 140, 100) if rem < 15 else C_TEXT)

        return y + bar_h

    # ── buttons ──────────────────────────────────────────
    def _draw_controls(self, y: int) -> int:
        buttons_spec = [
            ("▶ Play"  if not self.state.playing else "⏸ Pause", self._btn_play),
            ("⏭ Step",  self._btn_step),
            ("↺ Reset", self._btn_reset),
            ("✕ Clear", self._btn_clear),
            ("◀ Prev",  self._btn_prev),
            ("Next ▶",  self._btn_next),
            ("Finish",  self._btn_finish),
        ]
        x = PANEL_W + 12
        for label, cb in buttons_spec:
            w = max(70, self.font_sm.size(label)[0] + 16)
            h = 26
            rect = pygame.Rect(x, y, w, h)

            # colour
            idx   = len(self._buttons)
            is_hov = (self._hovered_btn == idx)
            colour = C_BTN_HOVER if is_hov else C_BTN_BG
            if label.startswith("▶") or label.startswith("⏸"):
                colour = (50, 100, 140) if not is_hov else (65, 130, 180)

            pygame.draw.rect(self.screen, colour, rect, border_radius=5)
            pygame.draw.rect(self.screen, C_DIVIDER, rect, 1, border_radius=5)
            self._blit(self.font_sm, label, (x + 8, y + 6), C_BTN_TEXT)

            self._buttons.append((rect, label, cb))
            x += w + 6

        # speed indicator
        self._blit(self.font_sm, f"Speed: {self.state.anim_speed}  (scroll ↕)",
                   (PANEL_W + 12, y + 30), C_TEXT_DIM)

        return y + 52

    # ── pseudo-code ──────────────────────────────────────
    def _draw_pseudocode(self, y: int) -> int:
        from algorithms import DDAAlgorithm, BresenhamAlgorithm, MidpointCircle, MidpointEllipse
        algo_classes = {
            "dda":       DDAAlgorithm,
            "bresenham": BresenhamAlgorithm,
            "circle":    MidpointCircle,
            "ellipse":   MidpointEllipse,
        }
        algo_key = self.state.algo_name
        if algo_key == "mixed":
            algo_key = "bresenham"                 # mixed uses bresenham + circle

        cls = algo_classes.get(algo_key)
        if cls is None:
            return y

        code_lines = cls.PSEUDOCODE
        active_line = -1
        step = self.state.current_step_data()
        if step:
            active_line = step.get("pseudo_line", -1)

        # header
        self._blit(self.font_sm, "PSEUDO-CODE", (PANEL_W + 12, y), C_TITLE)
        y += 17

        box_x  = PANEL_W + 10
        box_w  = 614
        line_h = 17
        box_h  = len(code_lines) * line_h + 6
        pygame.draw.rect(self.screen, C_PSEUDO_BG, pygame.Rect(box_x, y, box_w, box_h), border_radius=4)

        for i, line in enumerate(code_lines):
            ly = y + 3 + i * line_h
            if i == active_line:
                pygame.draw.rect(self.screen, C_PSEUDO_LINE,
                                 pygame.Rect(box_x, ly, box_w, line_h))
                colour = C_PSEUDO_TEXT
            else:
                colour = C_PSEUDO_DIM
            self._blit(self.font_sm, f"  {i:2d} │ {line}", (box_x + 4, ly), colour)

        return y + box_h

    # ── variables ────────────────────────────────────────
    def _draw_variables(self, y: int) -> int:
        self._blit(self.font_sm, "VARIABLE WATCH", (PANEL_W + 12, y), C_TITLE)
        y += 17

        step = self.state.current_step_data()
        if step is None:
            self._blit(self.font_sm, "(waiting…)", (PANEL_W + 12, y), C_TEXT_DIM)
            return y + 18

        variables = step.get("variables", {})
        x = PANEL_W + 12
        col_w = 100
        for i, (k, v) in enumerate(variables.items()):
            col = i % 6
            row = i // 6
            px  = x + col * col_w
            py  = y + row * 18
            self._blit(self.font_sm, f"{k}=", (px, py), C_VAR_KEY)
            self._blit(self.font_sm, str(v),   (px + self.font_sm.size(f"{k}=")[0], py), C_VAR_VAL)

        rows = (len(variables) + 5) // 6
        return y + max(rows, 1) * 18

    # ════════════════════════════════════════════════════
    # SHARED ELEMENTS
    # ════════════════════════════════════════════════════
    def _draw_divider(self):
        pygame.draw.line(self.screen, C_DIVIDER, (PANEL_W, 0), (PANEL_W, 720), 2)

    def _draw_top_bar(self):
        """Score & level bar across the very top."""
        bar = pygame.Rect(0, 0, 1280, 26)
        pygame.draw.rect(self.screen, (15, 15, 25), bar)
        pygame.draw.line(self.screen, C_DIVIDER, (0, 26), (1280, 26))

        self._blit(self.font_md, "RASTER MASTER", (12, 4), C_TITLE)

        # level tabs
        x = 200
        from levels import NUM_LEVELS
        for i in range(NUM_LEVELS):
            label  = f"L{i+1}"
            active = (i == self.state.current_level)
            w, h   = 42, 22
            rect   = pygame.Rect(x, 2, w, h)
            colour = C_BTN_ACTIVE if active else C_BTN_BG
            pygame.draw.rect(self.screen, colour, rect, border_radius=4)
            self._blit(self.font_sm, label, (x + 12, 5),
                       C_BTN_TEXT if active else C_TEXT_DIM)

            # click target
            def _goto(idx=i):
                self.levels.goto_level(idx)
            self._buttons.append((rect, label, _goto))
            x += w + 4

        # total score
        self._blit(self.font_md, f"⭐ {self.state.total_score}",
                   (1100, 4), C_SCORE_GOLD)

    def _draw_bottom_bar(self):
        """Thin status bar."""
        pygame.draw.line(self.screen, C_DIVIDER, (0, 700), (1280, 700))
        info = (f"Level {self.state.current_level + 1}/5  |  "
                f"Step {self.state.current_step}/{max(len(self.state.steps),1)}  |  "
                f"Playing: {'Yes' if self.state.playing else 'No'}")
        self._blit(self.font_sm, info, (12, 703), C_TEXT_DIM)

    def _draw_feedback_banner(self):
        if not self.state.feedback_text:
            return
        lines = self.state.feedback_text.split("\n")
        h = len(lines) * 18 + 12
        rect = pygame.Rect(200, 300, 880, h)
        pygame.draw.rect(self.screen, C_FEEDBACK_BG, rect, border_radius=8)
        pygame.draw.rect(self.screen, C_PROGRESS_FG,  rect, 2, border_radius=8)
        for i, line in enumerate(lines):
            self._blit(self.font_md, line, (220, 312 + i * 18), C_FEEDBACK_TXT)

    # ════════════════════════════════════════════════════
    # BUTTON CALLBACKS
    # ════════════════════════════════════════════════════
    def _btn_play(self):
        self.state.playing = not self.state.playing

    def _btn_step(self):
        self.state.playing = False
        if self.state.current_step < len(self.state.steps):
            self.state.current_step += 1

    def _btn_reset(self):
        self.state.current_step = 0
        self.state.playing      = False
        self.state.anim_accum   = 0.0

    def _btn_clear(self):
        self.levels.start_current_level()

    def _btn_prev(self):
        self.levels.prev_level()

    def _btn_next(self):
        self.levels.next_level()

    def _btn_finish(self):
        # jump to end
        self.state.current_step = len(self.state.steps)
        self.state.playing      = False
        self.levels.finish_level()

    # ════════════════════════════════════════════════════
    # GRID-CLICK ROUTING
    # ════════════════════════════════════════════════════
    def _on_grid_click(self, logical: Tuple[int, int]):
        mode  = self.state.click_mode
        algo  = self.state.algo_name

        if mode == "start":
            self.state.start_point = logical
            if algo in ("dda", "bresenham", "mixed"):
                self.state.click_mode = "end"
                self.state.feedback_text = "Now click END point…"
            elif algo in ("circle", "ellipse"):
                self.state.center     = logical
                self.state.click_mode = None
                self._rerun_current()

        elif mode == "end":
            self.state.end_point  = logical
            self.state.click_mode = None
            self.state.feedback_text = ""
            self._rerun_current()

        elif mode == "center":
            self.state.center     = logical
            self.state.click_mode = None
            self._rerun_current()

    def _rerun_current(self):
        """Re-run the current algorithm with updated params, keep comparison in sync."""
        algo = self.state.algo_name
        if algo in ("dda", "bresenham"):
            self.levels._run_line_algo()
            if self.state.comparison_mode:
                self.levels.toggle_comparison()
        elif algo == "circle":
            self.levels._run_circle_algo()
        elif algo == "ellipse":
            self.levels._run_ellipse_algo()
        elif algo == "mixed":
            self.levels._run_mixed_algo()

    # ════════════════════════════════════════════════════
    # COORDINATE HELPERS
    # ════════════════════════════════════════════════════
    @staticmethod
    def _logical_to_screen(lx: int, ly: int, ox: int, oy: int) -> Tuple[int, int]:
        return (ox + lx * CELL_SIZE, oy + ly * CELL_SIZE)

    def _screen_to_logical(self, pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        sx, sy = pos
        lx = (sx - L_GRID_X) // CELL_SIZE
        ly = (sy - L_GRID_Y) // CELL_SIZE
        if 0 <= lx < GRID_CELLS and 0 <= ly < GRID_CELLS:
            return (lx, ly)
        return None

    @staticmethod
    def _in_grid(sx: int, sy: int) -> bool:
        return (L_GRID_X <= sx < L_GRID_X + GRID_SIZE and
                L_GRID_Y <= sy < L_GRID_Y + GRID_SIZE)

    # ════════════════════════════════════════════════════
    # TINY HELPERS
    # ════════════════════════════════════════════════════
    def _blit(self, font, text: str, pos: Tuple[int, int], colour):
        surf = font.render(text, True, colour)
        self.screen.blit(surf, pos)

    def _draw_wrapped(self, text: str, x: int, y: int, max_w: int,
                      font, colour, max_lines: int = 999) -> int:
        """Word-wrap text into multiple lines; return y after last line."""
        words = text.replace("\n", " ").split()
        lines: List[str] = []
        current = ""
        for w in words:
            test = (current + " " + w).strip()
            if font.size(test)[0] <= max_w:
                current = test
            else:
                if current:
                    lines.append(current)
                current = w
        if current:
            lines.append(current)

        for i, line in enumerate(lines[:max_lines]):
            self._blit(font, line, (x, y), colour)
            y += font.get_linesize()
        return y
