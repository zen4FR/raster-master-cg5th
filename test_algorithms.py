"""
============================================================
 test_algorithms.py  –  Unit tests (no pygame required)
============================================================
 Run:
     python test_algorithms.py   (or pytest test_algorithms.py)
============================================================
"""

import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from algorithms import DDAAlgorithm, BresenhamAlgorithm, MidpointCircle, MidpointEllipse


class TestDDA(unittest.TestCase):

    def setUp(self):
        self.algo = DDAAlgorithm()

    # ── basic geometry ──────────────────────────────────
    def test_single_point(self):
        """Zero-length line → exactly one step with one pixel."""
        steps = self.algo.run(5, 5, 5, 5)
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["pixel"], (5, 5))
        self.assertEqual(steps[0]["all_pixels"], [(5, 5)])

    def test_horizontal_line(self):
        """Horizontal line: y should stay constant."""
        steps = self.algo.run(0, 3, 5, 3)
        pixels = steps[-1]["all_pixels"]
        ys = {p[1] for p in pixels}
        self.assertEqual(ys, {3})
        xs = sorted(p[0] for p in pixels)
        self.assertEqual(xs, [0, 1, 2, 3, 4, 5])

    def test_vertical_line(self):
        """Vertical line: x should stay constant."""
        steps = self.algo.run(7, 0, 7, 4)
        pixels = steps[-1]["all_pixels"]
        xs = {p[0] for p in pixels}
        self.assertEqual(xs, {7})
        ys = sorted(p[1] for p in pixels)
        self.assertEqual(ys, [0, 1, 2, 3, 4])

    def test_diagonal_45(self):
        """45° diagonal: x and y advance together."""
        steps = self.algo.run(0, 0, 4, 4)
        pixels = steps[-1]["all_pixels"]
        self.assertEqual(len(pixels), 5)
        for (x, y) in pixels:
            self.assertEqual(x, y)

    def test_negative_slope(self):
        """Line going right-and-down."""
        steps = self.algo.run(0, 4, 4, 0)
        pixels = steps[-1]["all_pixels"]
        self.assertEqual(len(pixels), 5)
        # first pixel (0,4), last pixel (4,0)
        self.assertEqual(pixels[0],  (0, 4))
        self.assertEqual(pixels[-1], (4, 0))

    def test_reversed_direction(self):
        """Drawing from (5,5) to (0,0) should produce same pixel set as (0,0)→(5,5)."""
        fwd = set(map(tuple, self.algo.run(0, 0, 5, 5)[-1]["all_pixels"]))
        rev = set(map(tuple, self.algo.run(5, 5, 0, 0)[-1]["all_pixels"]))
        self.assertEqual(fwd, rev)

    # ── metadata ─────────────────────────────────────────
    def test_step_has_variables(self):
        steps = self.algo.run(0, 0, 3, 6)
        for s in steps:
            self.assertIn("variables",   s)
            self.assertIn("explanation", s)
            self.assertIn("pseudo_line", s)
            self.assertIn("x_inc",       s["variables"])
            self.assertIn("y_inc",       s["variables"])

    def test_pseudocode_exists(self):
        self.assertIsInstance(DDAAlgorithm.PSEUDOCODE, list)
        self.assertGreater(len(DDAAlgorithm.PSEUDOCODE), 0)


class TestBresenham(unittest.TestCase):

    def setUp(self):
        self.algo = BresenhamAlgorithm()

    def test_single_point(self):
        steps = self.algo.run(3, 3, 3, 3)
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["all_pixels"], [(3, 3)])

    def test_horizontal(self):
        steps = self.algo.run(1, 2, 6, 2)
        pixels = steps[-1]["all_pixels"]
        ys = {p[1] for p in pixels}
        self.assertEqual(ys, {2})
        self.assertEqual(sorted(p[0] for p in pixels), [1, 2, 3, 4, 5, 6])

    def test_vertical(self):
        steps = self.algo.run(4, 1, 4, 5)
        pixels = steps[-1]["all_pixels"]
        xs = {p[0] for p in pixels}
        self.assertEqual(xs, {4})
        self.assertEqual(sorted(p[1] for p in pixels), [1, 2, 3, 4, 5])

    def test_octant_coverage(self):
        """Steep vs shallow lines should both terminate correctly."""
        # steep
        steps = self.algo.run(0, 0, 2, 8)
        self.assertGreater(len(steps), 0)
        self.assertEqual(steps[-1]["all_pixels"][-1], (2, 8))
        # shallow
        steps = self.algo.run(0, 0, 8, 2)
        self.assertEqual(steps[-1]["all_pixels"][-1], (8, 2))

    def test_reversed_direction(self):
        fwd = set(map(tuple, self.algo.run(0, 0, 7, 3)[-1]["all_pixels"]))
        rev = set(map(tuple, self.algo.run(7, 3, 0, 0)[-1]["all_pixels"]))
        self.assertEqual(fwd, rev)

    def test_integer_only_variables(self):
        """All decision variables should be integers."""
        steps = self.algo.run(0, 0, 10, 7)
        for s in steps:
            v = s["variables"]
            for key in ("x", "y", "dx", "dy", "sx", "sy", "err"):
                self.assertIsInstance(v[key], int, f"{key} is not int")

    def test_pseudocode_exists(self):
        self.assertIsInstance(BresenhamAlgorithm.PSEUDOCODE, list)
        self.assertGreater(len(BresenhamAlgorithm.PSEUDOCODE), 0)


class TestMidpointCircle(unittest.TestCase):

    def setUp(self):
        self.algo = MidpointCircle()

    def test_radius_zero(self):
        """Radius 0 → just the centre point (8 copies)."""
        steps = self.algo.run(10, 10, 0)
        self.assertGreater(len(steps), 0)
        # all pixels should be (10,10)
        for px in steps[-1]["all_pixels"]:
            self.assertEqual(px, (10, 10))

    def test_radius_one(self):
        steps = self.algo.run(5, 5, 1)
        pixels = set(steps[-1]["all_pixels"])
        # expected 8 neighbours + centre-ish
        self.assertGreaterEqual(len(pixels), 4)

    def test_symmetry(self):
        """All 8 octants should appear for r=10."""
        steps = self.algo.run(50, 50, 10)
        pixels = set(steps[-1]["all_pixels"])
        # check that (50+10, 50) and (50-10, 50) both present
        self.assertIn((60, 50), pixels)
        self.assertIn((40, 50), pixels)
        # top and bottom
        self.assertIn((50, 60), pixels)
        self.assertIn((50, 40), pixels)

    def test_pixel_count_grows(self):
        """Larger radius → more pixels (roughly 8*r/√2 distinct)."""
        p5  = len(set(self.algo.run(0, 0, 5)[-1]["all_pixels"]))
        p20 = len(set(self.algo.run(0, 0, 20)[-1]["all_pixels"]))
        self.assertGreater(p20, p5)

    def test_variables_present(self):
        steps = self.algo.run(0, 0, 15)
        for s in steps:
            self.assertIn("p", s["variables"])
            self.assertIn("x", s["variables"])
            self.assertIn("y", s["variables"])

    def test_pseudocode_exists(self):
        self.assertIsInstance(MidpointCircle.PSEUDOCODE, list)


class TestMidpointEllipse(unittest.TestCase):

    def setUp(self):
        self.algo = MidpointEllipse()

    def test_circle_case(self):
        """a == b should produce a circle-like shape."""
        steps = self.algo.run(50, 50, 20, 20)
        pixels = set(steps[-1]["all_pixels"])
        # extreme points
        self.assertIn((70, 50), pixels)   # right
        self.assertIn((30, 50), pixels)   # left
        self.assertIn((50, 70), pixels)   # bottom
        self.assertIn((50, 30), pixels)   # top

    def test_wide_ellipse(self):
        """a > b: wider than tall."""
        steps = self.algo.run(100, 100, 60, 30)
        pixels = set(steps[-1]["all_pixels"])
        self.assertIn((160, 100), pixels)  # rightmost
        self.assertIn((40,  100), pixels)  # leftmost
        self.assertIn((100, 130), pixels)  # bottom
        self.assertIn((100,  70), pixels)  # top

    def test_tall_ellipse(self):
        """b > a: taller than wide — swap so a ≥ b internally."""
        # The algorithm expects a = semi-major; if user passes b > a
        # we still get a valid shape (just tall).
        steps = self.algo.run(100, 100, 30, 60)
        self.assertGreater(len(steps), 0)
        pixels = steps[-1]["all_pixels"]
        self.assertGreater(len(pixels), 0)

    def test_two_regions(self):
        """At least some steps should be in region 1 and some in region 2."""
        steps = self.algo.run(50, 50, 40, 20)
        regions = {s["variables"].get("region") for s in steps}
        self.assertIn(1, regions)
        self.assertIn(2, regions)

    def test_pseudocode_exists(self):
        self.assertIsInstance(MidpointEllipse.PSEUDOCODE, list)


class TestScoringLogic(unittest.TestCase):
    """Test the Jaccard scoring without pygame / LevelManager."""

    @staticmethod
    def _jaccard(drawn, target):
        d = set(map(tuple, drawn))
        t = set(map(tuple, target))
        if not t and not d:
            return 100
        if not t or not d:
            return 0
        return int(len(d & t) / len(d | t) * 100)

    def test_perfect_match(self):
        pts = [(0,0),(1,1),(2,2)]
        self.assertEqual(self._jaccard(pts, pts), 100)

    def test_no_overlap(self):
        self.assertEqual(self._jaccard([(0,0)], [(9,9)]), 0)

    def test_partial_overlap(self):
        drawn  = [(0,0),(1,1),(2,2),(3,3)]
        target = [(0,0),(1,1),(5,5),(6,6)]
        # intersection=2, union=6 → 33
        self.assertEqual(self._jaccard(drawn, target), 33)

    def test_empty_both(self):
        self.assertEqual(self._jaccard([], []), 100)

    def test_empty_one(self):
        self.assertEqual(self._jaccard([], [(1,1)]), 0)
        self.assertEqual(self._jaccard([(1,1)], []), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
