"""
============================================================
 levels.py  –  Level definitions & progression logic
============================================================
 Level 0: DDA   line drawing
 Level 1: Bresenham line drawing
 Level 2: Midpoint circle
 Level 3: Midpoint ellipse
 Level 4: Mixed challenge  (timed)
============================================================
"""

from __future__ import annotations
from typing import TYPE_CHECKING
import math

if TYPE_CHECKING:                              # avoid circular at runtime
    from game_state import GameState

from algorithms import (
    DDAAlgorithm, BresenhamAlgorithm, MidpointCircle, MidpointEllipse
)


# ── level descriptors ────────────────────────────────────
LEVEL_DEFS = [
    {   # 0 – DDA
        "title":       "Level 1 – DDA Line Drawing",
        "algo":        "dda",
        "description": (
            "The Digital Differential Analyser (DDA) draws a line by dividing it "
            "into the maximum number of unit-length steps along either axis, then "
            "incrementing both coordinates by a constant amount each iteration.\n\n"
            "• Uses floating-point increments\n"
            "• Simple to implement\n"
            "• Click two points on the LEFT canvas to set start & end."
        ),
        "default_start": (80,  280),
        "default_end":   (320, 80),
        "click_sequence": ["start", "end"],
        "time_limit":    None,
    },
    {   # 1 – Bresenham
        "title":       "Level 2 – Bresenham's Line",
        "algo":        "bresenham",
        "description": (
            "Bresenham's algorithm uses only integer arithmetic.  An error term "
            "accumulates the deviation from the ideal line and decides which "
            "adjacent pixel is closest.\n\n"
            "• Integer-only → very fast\n"
            "• Produces the same visual result as DDA\n"
            "• Click two points on the LEFT canvas to set start & end."
        ),
        "default_start": (60,  300),
        "default_end":   (340, 60),
        "click_sequence": ["start", "end"],
        "time_limit":    None,
    },
    {   # 2 – Circle
        "title":       "Level 3 – Midpoint Circle",
        "algo":        "circle",
        "description": (
            "The midpoint circle algorithm computes one octant and mirrors the "
            "result into 8 symmetric arcs.  A decision parameter (integer) "
            "chooses the next pixel.\n\n"
            "• Only 1/8 of the circle is actually computed\n"
            "• Click the centre on the LEFT canvas, then scroll to set radius."
        ),
        "default_center": (200, 200),
        "default_radius": 80,
        "click_sequence": ["center"],
        "time_limit":     None,
    },
    {   # 3 – Ellipse
        "title":       "Level 4 – Midpoint Ellipse",
        "algo":        "ellipse",
        "description": (
            "The midpoint ellipse algorithm splits the first-quadrant arc into "
            "two regions (slope < 1 and slope ≥ 1), then mirrors to 4 quadrants.\n\n"
            "• Two decision parameters, one per region\n"
            "• Click centre; use scroll-wheel for a, shift+scroll for b."
        ),
        "default_center": (200, 200),
        "default_a":      90,
        "default_b":      50,
        "click_sequence": ["center"],
        "time_limit":     None,
    },
    {   # 4 – Mixed (timed)
        "title":       "Level 5 – Mixed Challenge",
        "algo":        "mixed",
        "description": (
            "Draw the target shapes as accurately as possible within the time "
            "limit.  You will be asked to draw a line and a circle.  "
            "Your score depends on pixel-overlap with the ideal solution.\n\n"
            "• Timed – 60 seconds\n"
            "• Use all controls you have learned"
        ),
        "default_start":  (60, 300),
        "default_end":    (340, 100),
        "default_center": (200, 200),
        "default_radius": 70,
        "click_sequence": ["start", "end"],
        "time_limit":     60.0,
    },
]

NUM_LEVELS = len(LEVEL_DEFS)


class LevelManager:
    """Orchestrates level transitions, parameter setup, scoring."""

    def __init__(self, state: "GameState"):
        self.state = state
        self._algo_map = {
            "dda":       DDAAlgorithm,
            "bresenham": BresenhamAlgorithm,
            "circle":    MidpointCircle,
            "ellipse":   MidpointEllipse,
        }

    # ── public API ───────────────────────────────────────
    def current_def(self) -> dict:
        return LEVEL_DEFS[self.state.current_level]

    def start_current_level(self):
        """Reset state and populate defaults for the active level."""
        lvl = self.current_def()
        self.state.reset_animation()
        self.state.algo_name    = lvl["algo"]
        self.state.steps        = []
        self.state.target_pixels = []
        self.state.comparison_steps = []
        self.state.comparison_mode  = False
        self.state.level_complete   = False

        algo_key = lvl["algo"]

        if algo_key in ("dda", "bresenham"):
            self.state.start_point = lvl.get("default_start")
            self.state.end_point   = lvl.get("default_end")
            self.state.click_mode  = "start"
            self._run_line_algo()

        elif algo_key == "circle":
            self.state.center = lvl.get("default_center", (200, 200))
            self.state.radius = lvl.get("default_radius", 80)
            self.state.click_mode = "center"
            self._run_circle_algo()

        elif algo_key == "ellipse":
            self.state.center = lvl.get("default_center", (200, 200))
            self.state.semi_a = lvl.get("default_a", 90)
            self.state.semi_b = lvl.get("default_b", 50)
            self.state.click_mode = "center"
            self._run_ellipse_algo()

        elif algo_key == "mixed":
            self.state.start_point = lvl.get("default_start")
            self.state.end_point   = lvl.get("default_end")
            self.state.center      = lvl.get("default_center", (200,200))
            self.state.radius      = lvl.get("default_radius", 70)
            self.state.click_mode  = "start"
            self.state.time_limit  = lvl.get("time_limit")
            self.state.time_elapsed = 0.0
            self._run_mixed_algo()

        # generate target (ideal) pixels for scoring
        self._generate_target()

    def next_level(self):
        if self.state.current_level < NUM_LEVELS - 1:
            self.state.current_level += 1
            self.start_current_level()

    def prev_level(self):
        if self.state.current_level > 0:
            self.state.current_level -= 1
            self.start_current_level()

    def goto_level(self, idx: int):
        if 0 <= idx < NUM_LEVELS:
            self.state.current_level = idx
            self.start_current_level()

    # ── run helpers ──────────────────────────────────────
    def _run_line_algo(self):
        if self.state.start_point is None or self.state.end_point is None:
            return
        x1, y1 = self.state.start_point
        x2, y2 = self.state.end_point
        algo_key = self.state.algo_name

        if algo_key == "dda":
            algo = DDAAlgorithm()
        else:
            algo = BresenhamAlgorithm()

        self.state.algo_instance = algo
        self.state.steps         = algo.run(x1, y1, x2, y2)
        self.state.current_step  = 0
        self.state.playing       = True

    def _run_circle_algo(self):
        cx, cy = self.state.center
        algo   = MidpointCircle()
        self.state.algo_instance = algo
        self.state.steps         = algo.run(cx, cy, self.state.radius)
        self.state.current_step  = 0
        self.state.playing       = True

    def _run_ellipse_algo(self):
        cx, cy = self.state.center
        algo   = MidpointEllipse()
        self.state.algo_instance = algo
        self.state.steps         = algo.run(cx, cy, self.state.semi_a, self.state.semi_b)
        self.state.current_step  = 0
        self.state.playing       = True

    def _run_mixed_algo(self):
        """Mixed: run Bresenham line + circle, concatenate steps."""
        x1, y1 = self.state.start_point or (60, 300)
        x2, y2 = self.state.end_point   or (340, 100)
        line_algo   = BresenhamAlgorithm()
        line_steps  = line_algo.run(x1, y1, x2, y2)

        cx, cy = self.state.center
        circ_algo   = MidpointCircle()
        circ_steps  = circ_algo.run(cx, cy, self.state.radius)

        # merge: adjust all_pixels in circle steps to include line pixels
        all_line_px = line_steps[-1]["all_pixels"] if line_steps else []
        for s in circ_steps:
            s["all_pixels"] = list(all_line_px) + s["all_pixels"]

        self.state.algo_instance = line_algo
        self.state.steps         = line_steps + circ_steps
        self.state.current_step  = 0
        self.state.playing       = True

    # ── comparison mode ──────────────────────────────────
    def toggle_comparison(self):
        """Fill comparison_steps with the *other* line algorithm."""
        if self.state.start_point is None or self.state.end_point is None:
            return
        x1, y1 = self.state.start_point
        x2, y2 = self.state.end_point

        if self.state.algo_name == "dda":
            other = BresenhamAlgorithm()
            self.state.comparison_algo_name = "bresenham"
        else:
            other = DDAAlgorithm()
            self.state.comparison_algo_name = "dda"

        self.state.comparison_steps = other.run(x1, y1, x2, y2)

    # ── scoring ──────────────────────────────────────────
    def _generate_target(self):
        """Pre-compute the ideal pixel set for the current level."""
        lvl = self.current_def()
        algo_key = lvl["algo"]

        if algo_key in ("dda", "bresenham"):
            # ideal = Bresenham (integer-exact)
            s, e = lvl["default_start"], lvl["default_end"]
            ideal = BresenhamAlgorithm().run(s[0], s[1], e[0], e[1])
        elif algo_key == "circle":
            c = lvl.get("default_center", (200,200))
            r = lvl.get("default_radius", 80)
            ideal = MidpointCircle().run(c[0], c[1], r)
        elif algo_key == "ellipse":
            c = lvl.get("default_center", (200,200))
            a = lvl.get("default_a", 90)
            b = lvl.get("default_b", 50)
            ideal = MidpointEllipse().run(c[0], c[1], a, b)
        elif algo_key == "mixed":
            s  = lvl.get("default_start", (60,300))
            e  = lvl.get("default_end", (340,100))
            c  = lvl.get("default_center", (200,200))
            r  = lvl.get("default_radius", 70)
            line_s  = BresenhamAlgorithm().run(s[0], s[1], e[0], e[1])
            circ_s  = MidpointCircle().run(c[0], c[1], r)
            ideal   = line_s + circ_s
        else:
            ideal = []

        self.state.target_pixels = ideal[-1]["all_pixels"] if ideal else []
        self.state.target_params = lvl

    def compute_score(self) -> int:
        """
        Jaccard-index style score (0-100).
        Measures overlap between current drawn pixels and target.
        """
        drawn  = set(map(tuple, self.state.current_pixels()))
        target = set(map(tuple, self.state.target_pixels))

        if not target and not drawn:
            return 100
        if not target or not drawn:
            return 0

        intersection = len(drawn & target)
        union        = len(drawn | target)
        return int((intersection / union) * 100)

    def finish_level(self):
        """Call when the user completes a level."""
        score = self.compute_score()
        self.state.total_score += score
        self.state.level_complete = True
        self.state.feedback_text  = (
            f"Level complete!  Score: {score}/100\n"
            f"(Jaccard overlap with ideal solution)"
        )
        # record
        idx = self.state.current_level
        while len(self.state.levels_completed) <= idx:
            self.state.levels_completed.append(0)
        self.state.levels_completed[idx] = max(
            self.state.levels_completed[idx], score
        )
