"""
============================================================
 algorithms.py  –  Raster-graphics algorithm implementations
============================================================
 Each algorithm class exposes:
     run(params) -> list[StepDict]

 A StepDict contains:
     pixel        : (x, y)          – the pixel being plotted this step
     all_pixels   : [(x,y), ...]    – every pixel plotted so far (cumulative)
     variables    : dict            – live decision-variable snapshot
     explanation  : str             – plain-English description of this step
     pseudo_line  : int             – which line of the pseudo-code is active
============================================================
"""

from __future__ import annotations
from typing  import List, Dict, Any
import math


# ── helper type alias ───────────────────────────────────
StepDict = Dict[str, Any]


# ════════════════════════════════════════════════════════
# 1.  DDA  (Digital Differential Analyser)
# ════════════════════════════════════════════════════════
class DDAAlgorithm:
    """
    Conceptual complexity : O(max(|dx|,|dy|))
    Advantage             : Simple, easy to understand
    Disadvantage          : Uses floating-point → slower on old HW
    """

    PSEUDOCODE = [
        "dx = x2 - x1",                          # 0
        "dy = y2 - y1",                           # 1
        "steps = max(|dx|, |dy|)",                # 2
        "x_inc = dx / steps",                     # 3
        "y_inc = dy / steps",                     # 4
        "x = x1;  y = y1",                        # 5
        "FOR i = 0 … steps:",                     # 6
        "    plot( round(x), round(y) )",          # 7
        "    x += x_inc",                         # 8
        "    y += y_inc",                         # 9
    ]

    DESCRIPTION = (
        "The DDA algorithm divides the line into the maximum number of unit steps "
        "along either axis, then increments both x and y by a constant floating-point "
        "value each iteration.  The pixel plotted each step is the rounded position."
    )

    def run(self, x1: int, y1: int, x2: int, y2: int) -> List[StepDict]:
        steps_list: List[StepDict] = []
        pixels: List[tuple] = []

        dx = x2 - x1
        dy = y2 - y1
        num_steps = max(abs(dx), abs(dy))

        if num_steps == 0:
            # single-point line
            pixels.append((x1, y1))
            steps_list.append({
                "pixel": (x1, y1),
                "all_pixels": list(pixels),
                "variables": {"x1": x1, "y1": y1, "x2": x2, "y2": y2,
                              "dx": 0, "dy": 0, "steps": 0, "i": 0,
                              "x": float(x1), "y": float(y1)},
                "explanation": "Start == End → single pixel plotted.",
                "pseudo_line": 7,
            })
            return steps_list

        x_inc = dx / num_steps
        y_inc = dy / num_steps
        x, y  = float(x1), float(y1)

        for i in range(num_steps + 1):
            px, py = round(x), round(y)
            pixels.append((px, py))

            if i == 0:
                expl = f"Initialise: x={x:.2f}, y={y:.2f}  →  plot ({px},{py})"
                pline = 5
            else:
                expl = (f"Step {i}: x += {x_inc:.3f} → {x:.2f},  "
                        f"y += {y_inc:.3f} → {y:.2f}  →  plot ({px},{py})")
                pline = 7

            steps_list.append({
                "pixel": (px, py),
                "all_pixels": list(pixels),
                "variables": {
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "dx": dx, "dy": dy, "steps": num_steps,
                    "x_inc": round(x_inc, 4), "y_inc": round(y_inc, 4),
                    "i": i, "x": round(x, 4), "y": round(y, 4),
                },
                "explanation": expl,
                "pseudo_line": pline,
            })

            x += x_inc
            y += y_inc

        return steps_list


# ════════════════════════════════════════════════════════
# 2.  Bresenham's Line Algorithm
# ════════════════════════════════════════════════════════
class BresenhamAlgorithm:
    """
    Conceptual complexity : O(max(|dx|,|dy|))
    Advantage             : Integer-only math → hardware friendly
    Disadvantage          : Slightly more complex logic
    """

    PSEUDOCODE = [
        "dx = |x2-x1|;  dy = |y2-y1|",           # 0
        "sx = sign(x2-x1); sy = sign(y2-y1)",     # 1
        "err = dx - dy",                           # 2
        "LOOP:",                                   # 3
        "    plot(x, y)",                           # 4
        "    if x==x2 and y==y2: STOP",            # 5
        "    e2 = 2 * err",                        # 6
        "    if e2 > -dy: err -= dy; x += sx",     # 7
        "    if e2 < dx:  err += dx; y += sy",     # 8
    ]

    DESCRIPTION = (
        "Bresenham's algorithm uses only integer addition and subtraction.  "
        "An error term tracks the deviation from the ideal line; at each step the "
        "pixel closest to the true line is chosen by testing the sign of the error."
    )

    @staticmethod
    def _sign(v: int) -> int:
        return (v > 0) - (v < 0)

    def run(self, x1: int, y1: int, x2: int, y2: int) -> List[StepDict]:
        steps_list: List[StepDict] = []
        pixels:     List[tuple]    = []

        dx  = abs(x2 - x1)
        dy  = abs(y2 - y1)
        sx  = self._sign(x2 - x1)
        sy  = self._sign(y2 - y1)
        err = dx - dy

        x, y = x1, y1
        i    = 0
        MAX_ITER = dx + dy + 1          # safety cap

        while i <= MAX_ITER:
            pixels.append((x, y))

            moved_x = moved_y = False
            expl_parts = [f"Step {i}: plot ({x},{y})"]

            if x == x2 and y == y2:
                expl_parts.append("→ reached end-point, STOP.")
                steps_list.append({
                    "pixel": (x, y),
                    "all_pixels": list(pixels),
                    "variables": {"x": x, "y": y, "dx": dx, "dy": dy,
                                  "sx": sx, "sy": sy, "err": err, "i": i},
                    "explanation": "  ".join(expl_parts),
                    "pseudo_line": 5,
                })
                break

            e2 = 2 * err

            if e2 > -dy:
                err -= dy
                x  += sx
                moved_x = True
                expl_parts.append(f"e2={e2} > -{dy} → x += {sx}")

            if e2 < dx:
                err += dx
                y  += sy
                moved_y = True
                expl_parts.append(f"e2={e2} < {dx}  → y += {sy}")

            pline = 7 if moved_x else (8 if moved_y else 6)

            steps_list.append({
                "pixel": (x - sx if moved_x else x, y - sy if moved_y else y),
                "all_pixels": list(pixels),
                "variables": {"x": x, "y": y, "dx": dx, "dy": dy,
                              "sx": sx, "sy": sy, "err": err, "e2": e2, "i": i},
                "explanation": "  |  ".join(expl_parts),
                "pseudo_line": pline,
            })

            i += 1
        else:
            # safety: should not normally reach here
            pass

        return steps_list


# ════════════════════════════════════════════════════════
# 3.  Midpoint Circle
# ════════════════════════════════════════════════════════
class MidpointCircle:
    """
    Uses the midpoint decision parameter to plot 8 symmetric
    octant points per iteration.
    """

    PSEUDOCODE = [
        "x = r;  y = 0",                          # 0
        "p = 1 - r                 (decision)",   # 1
        "plot_8_points(cx,cy,x,y)",                # 2
        "WHILE x > y:",                            # 3
        "    y += 1",                              # 4
        "    IF p < 0:",                           # 5
        "        p += 2*y + 1",                    # 6
        "    ELSE:",                               # 7
        "        x -= 1",                          # 8
        "        p += 2*(y-x) + 1",                # 9
        "    plot_8_points(cx,cy,x,y)",            # 10
    ]

    DESCRIPTION = (
        "The midpoint circle algorithm exploits 8-fold symmetry.  Only one octant "
        "is computed; the other 7 are mirrored.  A decision parameter p (integer) "
        "determines whether the next pixel steps inward or stays at the same radius."
    )

    @staticmethod
    def _octants(cx, cy, x, y):
        """Return all 8 symmetric points."""
        return [
            (cx + x, cy + y), (cx - x, cy + y),
            (cx + x, cy - y), (cx - x, cy - y),
            (cx + y, cy + x), (cx - y, cy + x),
            (cx + y, cy - x), (cx - y, cy - x),
        ]

    def run(self, cx: int, cy: int, r: int) -> List[StepDict]:
        steps_list: List[StepDict] = []
        pixels:     List[tuple]    = []

        x = r
        y = 0
        p = 1 - r

        # initial octant points
        pts = self._octants(cx, cy, x, y)
        pixels.extend(pts)
        steps_list.append({
            "pixel": pts[0],
            "all_pixels": list(pixels),
            "variables": {"cx": cx, "cy": cy, "r": r, "x": x, "y": y, "p": p},
            "explanation": f"Init: x={x}, y={y}, p={p}  →  plot 8 points.",
            "pseudo_line": 2,
        })

        while x > y:
            y += 1
            if p < 0:
                p += 2 * y + 1
                expl = f"p<0 → p = {p} (no x change)"
                pline = 6
            else:
                x -= 1
                p += 2 * (y - x) + 1
                expl = f"p≥0 → x-=1 → x={x}, p = {p}"
                pline = 9

            pts = self._octants(cx, cy, x, y)
            pixels.extend(pts)

            steps_list.append({
                "pixel": pts[0],
                "all_pixels": list(pixels),
                "variables": {"cx": cx, "cy": cy, "r": r, "x": x, "y": y, "p": p},
                "explanation": f"y={y}, {expl}  →  plot 8 pts",
                "pseudo_line": pline,
            })

        return steps_list


# ════════════════════════════════════════════════════════
# 4.  Midpoint Ellipse
# ════════════════════════════════════════════════════════
class MidpointEllipse:
    """
    Two-region approach: Region-1 while dy > dx, then Region-2.
    """

    PSEUDOCODE = [
        "x=0; y=b; p1=b²-a²b+a²/4",              # 0  – Region 1 init
        "REGION 1 (while b²x < a²y):",             # 1
        "    plot_4(cx,cy,x,y)",                    # 2
        "    x += 1",                              # 3
        "    if p1<0: p1 += 2b²x + b²",            # 4
        "    else:  y-=1; p1 += 2b²x - 2a²y + b²",# 5
        "REGION 2 init: p2 = …",                   # 6
        "REGION 2 (while y ≥ 0):",                 # 7
        "    plot_4(cx,cy,x,y)",                    # 8
        "    y -= 1",                              # 9
        "    if p2>0: x+=1; p2 += 2b²x - 2a²y+a²" # 10
        "    else:    p2 += a² - 2a²y",            # 11
    ]

    DESCRIPTION = (
        "The midpoint ellipse algorithm divides the first-quadrant arc into two "
        "regions based on whether the slope is < 1 or ≥ 1, then mirrors to all "
        "four quadrants.  Only integer arithmetic is needed after initial setup."
    )

    @staticmethod
    def _quad(cx, cy, x, y):
        return [
            (cx + x, cy + y), (cx - x, cy + y),
            (cx + x, cy - y), (cx - x, cy - y),
        ]

    def run(self, cx: int, cy: int, a: int, b: int) -> List[StepDict]:
        """a = semi-major (horizontal), b = semi-minor (vertical)."""
        steps_list: List[StepDict] = []
        pixels:     List[tuple]    = []

        a2 = a * a
        b2 = b * b

        x, y = 0, b
        # ── Region 1  (slope magnitude < 1) ──────────────────
        # Decision parameter (rounded integer):
        #   p1 = b² - a²·b + a²/4          (¼ rounded to nearest)
        p1   = b2 - a2 * b + (a2 + 2) // 4

        pts  = self._quad(cx, cy, x, y)
        pixels.extend(pts)
        steps_list.append({
            "pixel": pts[0],
            "all_pixels": list(pixels),
            "variables": {"cx": cx, "cy": cy, "a": a, "b": b,
                          "x": x, "y": y, "p1": p1, "region": 1},
            "explanation": f"Region-1 init: x={x}, y={y}, p1={p1}  →  plot 4 pts.",
            "pseudo_line": 0,
        })

        while b2 * x < a2 * y:
            x += 1
            if p1 < 0:
                p1 += 2 * b2 * x + b2
                expl  = f"p1<0 → p1={p1} (y unchanged)"
                pline = 4
            else:
                y  -= 1
                p1 += 2 * b2 * x - 2 * a2 * y + b2
                expl  = f"p1>=0 → y-=1, p1={p1}"
                pline = 5

            pts = self._quad(cx, cy, x, y)
            pixels.extend(pts)
            steps_list.append({
                "pixel": pts[0],
                "all_pixels": list(pixels),
                "variables": {"cx": cx, "cy": cy, "a": a, "b": b,
                              "x": x, "y": y, "p1": p1, "region": 1},
                "explanation": f"R1 x={x}: {expl}  →  plot 4",
                "pseudo_line": pline,
            })

        # ── Region 2  (slope magnitude ≥ 1) ──────────────────
        # Transition decision parameter evaluated at midpoint (x, y-½):
        #   p2 = b²·x² + a²·(y-1)² - a²·b²
        p2 = b2 * x * x + a2 * (y - 1) * (y - 1) - a2 * b2

        while y >= 0:
            pts = self._quad(cx, cy, x, y)
            pixels.extend(pts)
            steps_list.append({
                "pixel": pts[0],
                "all_pixels": list(pixels),
                "variables": {"cx": cx, "cy": cy, "a": a, "b": b,
                              "x": x, "y": y, "p2": p2, "region": 2},
                "explanation": f"R2 y={y}: plot 4",
                "pseudo_line": 8,
            })

            y -= 1
            if p2 > 0:
                x  += 1
                p2 += 2 * b2 * x - 2 * a2 * y + a2
                expl = f"p2>0 → x+=1, x={x}"
            else:
                p2 += a2 - 2 * a2 * y
                expl = f"p2<=0 → x unchanged"

            steps_list.append({
                "pixel": pts[0],
                "all_pixels": list(pixels),
                "variables": {"cx": cx, "cy": cy, "a": a, "b": b,
                              "x": x, "y": y, "p2": p2, "region": 2},
                "explanation": f"R2 {expl}, y now {y}",
                "pseudo_line": 10,
            })

        # ── guarantee axis endpoints are plotted ──────
        # The ellipse equation guarantees (±a, 0) and (0, ±b) relative to centre.
        # Due to integer rounding in the decision loop these can be missed; add them.
        axis_pts = [
            (cx + a, cy), (cx - a, cy),
            (cx, cy + b), (cx, cy - b),
        ]
        # only add if not already present (avoid duplicate step for them)
        existing = set(map(tuple, pixels))
        new_axis = [p for p in axis_pts if p not in existing]
        if new_axis:
            pixels.extend(new_axis)
            steps_list.append({
                "pixel": new_axis[0],
                "all_pixels": list(pixels),
                "variables": {"cx": cx, "cy": cy, "a": a, "b": b,
                              "x": a, "y": 0, "region": 2},
                "explanation": "Axis endpoints guaranteed.",
                "pseudo_line": 10,
            })

        return steps_list
