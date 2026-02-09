"""
============================================================
 save_load.py  –  JSON-based quick-save / quick-load
============================================================
 Saves:  current_level, total_score, levels_completed
 File:   raster_master_save.json  (next to main.py)
============================================================
"""

from __future__ import annotations
import json, os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game_state import GameState

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "raster_master_save.json")

_KEYS = ["current_level", "total_score", "levels_completed"]


class SaveManager:

    def __init__(self, state: "GameState"):
        self.state = state

    # ── public ───────────────────────────────────────────
    def save(self):
        try:
            data = {k: getattr(self.state, k) for k in _KEYS}
            with open(SAVE_FILE, "w") as fh:
                json.dump(data, fh, indent=2)
            self.state.feedback_text = "Game saved."
        except Exception as exc:                       # pragma: no cover
            self.state.feedback_text = f"Save failed: {exc}"

    def load(self):
        if not os.path.isfile(SAVE_FILE):
            return                                     # no save yet – normal
        try:
            with open(SAVE_FILE, "r") as fh:
                data = json.load(fh)
            for k in _KEYS:
                if k in data:
                    setattr(self.state, k, data[k])
            self.state.feedback_text = "Progress loaded."
        except (json.JSONDecodeError, OSError) as exc: # corrupt / unreadable
            print(f"[SaveManager] Could not load save: {exc}")
            self.state.feedback_text = "Load failed (corrupt file)."
