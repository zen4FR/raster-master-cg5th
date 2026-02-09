# 🎮 Raster Master — Educational Raster Graphics Game

An interactive, level-based Python game that teaches the four classic raster-graphics
algorithms by visualising every single pixel decision in real time.

---

## 📦 Requirements

| Package  | Purpose                              |
|----------|--------------------------------------|
| Python 3.8+ | Language runtime                  |
| **pygame**   | Window, event loop, 2-D drawing  |
| **numpy**    | (optional) numerical helpers     |

```bash
pip install pygame numpy
```

> **numpy** is listed as a dependency but the core algorithms are pure-Python
> integer math; the app will run without it if you remove the import.

---

## 🚀 How to Run

```bash
# 1.  cd into the project folder
cd raster_master

# 2.  launch
python main.py
```

A **1 280 × 720** window opens immediately.  No configuration files needed.

---

## 🗺️  Project Layout

```
raster_master/
├── main.py              ← entry-point & event loop
├── algorithms.py        ← DDA, Bresenham, Midpoint Circle & Ellipse
├── game_state.py        ← shared mutable state (single source of truth)
├── levels.py            ← level definitions, scoring, progression
├── ui.py                ← all pygame drawing & click handling
├── save_load.py         ← JSON quick-save / quick-load
├── test_algorithms.py   ← 31 unit tests (no pygame needed)
└── README.md            ← this file
```

---

## ⌨️  Keyboard Shortcuts

| Key       | Action                                     |
|-----------|--------------------------------------------|
| **P**     | Play / Pause animation                     |
| **N**     | Step forward one iteration                 |
| **R**     | Reset visualisation to step 0              |
| **C**     | Clear & restart current level              |
| **1–5**   | Jump directly to Level 1–5                 |
| **← →**   | Previous / Next level                      |
| **A**     | Toggle DDA ↔ Bresenham comparison overlay  |
| **S**     | Quick-save progress                        |
| **L**     | Quick-load progress                        |
| **ESC**   | Quit                                       |
| **Scroll** (right panel) | Adjust animation speed (1–20) |

---

## 🎯  Level Guide

### Level 1 – DDA Line Drawing
* **Algorithm:** Digital Differential Analyser
* **What you do:** Click a start point, then an end point on the left canvas.
* **Watch:** The floating-point increments `x_inc` and `y_inc` in the variable
  watch panel; each step rounds to the nearest pixel.

### Level 2 – Bresenham's Line
* **Algorithm:** Bresenham (integer only)
* **What you do:** Same click workflow as Level 1.
* **Watch:** The `err` decision variable flip-flopping between positive and
  negative — that's how it avoids any floating-point math.
* **Tip:** Press **A** to overlay the DDA result and compare pixel-by-pixel.

### Level 3 – Midpoint Circle
* **Algorithm:** Midpoint decision parameter, 8-fold symmetry
* **What you do:** Click the centre on the left canvas.  Scroll on the right
  panel to change the radius, then press **C** to re-run.
* **Watch:** Only one octant is truly computed; the other 7 are mirrored.

### Level 4 – Midpoint Ellipse
* **Algorithm:** Two-region midpoint approach, 4-fold symmetry
* **What you do:** Click the centre.  Scroll to change `a` (semi-major);
  hold **Shift** while scrolling to change `b` (semi-minor).
* **Watch:** The `region` variable switch from 1 → 2; that's where the slope
  crosses 45°.

### Level 5 – Mixed Challenge ⏱️
* **Timed (60 s):** Draw a line AND a circle as close to the target as possible.
* Press **Finish** (or wait for the timer) to see your Jaccard-overlap score.

---

## 📊  Scoring

Score is computed as the **Jaccard index** between your drawn pixels and the
ideal (pre-computed) target:

```
Score = |drawn ∩ target|  /  |drawn ∪ target|  ×  100
```

* **100** = perfect overlap
*  **0**  = no overlap at all
* A "ghost" of the target is shown in dim green on the left canvas so you can
  visually aim for it.

---

## 🧪  Running Tests

```bash
python test_algorithms.py        # or: pytest test_algorithms.py -v
```

31 tests covering:

| Suite                | Cases                                                       |
|----------------------|-------------------------------------------------------------|
| `TestDDA`            | single point, H/V/diagonal lines, reversed direction       |
| `TestBresenham`      | single point, H/V, all octants, integer-only variables     |
| `TestMidpointCircle` | r=0, r=1, 8-fold symmetry, pixel-count scaling             |
| `TestMidpointEllipse`| circle case (a=b), wide, tall, two-region detection        |
| `TestScoringLogic`   | perfect/zero/partial overlap, empty sets                   |

---

## 🎨  Colour Legend (left canvas)

| Colour            | Meaning                              |
|-------------------|--------------------------------------|
| Dim green         | Target ghost (ideal solution)        |
| Cyan / bright blue| Pixels plotted by the algorithm      |
| Yellow glow       | Currently active pixel (this step)   |
| Orange dots       | Comparison algorithm overlay         |

---

## 🏗️  Architecture Notes

* **`GameState`** is the single mutable object shared by every subsystem.
  No subsystem owns state; they all read/write through it.
* **Algorithm classes** are stateless; `run()` returns a flat list of step
  dicts.  This makes pause/resume/seek trivial.
* **`UIRenderer`** owns all `pygame.draw` calls.  It registers clickable
  button rects each frame and hit-tests them on `MOUSEBUTTONDOWN`.
* **`LevelManager`** decides which algorithm to instantiate, wires user
  parameters into it, and owns the scoring calculation.
* **`SaveManager`** serialises only the three fields that need to persist
  (`current_level`, `total_score`, `levels_completed`) to a JSON file.

---

## 📖  Algorithm Quick-Reference

### DDA
```
steps = max(|dx|, |dy|)
x_inc = dx / steps        ← float
y_inc = dy / steps        ← float
each iteration: plot(round(x), round(y)); x += x_inc; y += y_inc
```

### Bresenham
```
err = dx - dy             ← integer
each iteration:
  e2 = 2·err
  if  e2 > -dy:  err -= dy;  x += sx
  if  e2 <  dx:  err += dx;  y += sy
```

### Midpoint Circle  (one octant)
```
p = 1 - r
while x > y:
  y += 1
  if p < 0:  p += 2y + 1
  else:      x -= 1; p += 2(y-x) + 1
  plot 8 symmetric points
```

### Midpoint Ellipse  (Region 1 → Region 2)
```
Region 1  (b²·x < a²·y):   increment x, optionally decrement y
Region 2  (y ≥ 0):          decrement y, optionally increment x
4-fold mirror after each step
```

---

*Happy rasterising! 🖥️*
