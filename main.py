#!/usr/bin/env python3
"""
============================================================
 RASTER MASTER  –  Educational Raster Graphics Game
============================================================
 Entry-point.  Run:
     pip install pygame numpy
     python main.py

 Keyboard shortcuts (always active):
   P          – Play / Pause animation
   N          – Step forward one iteration
   R          – Reset current visualisation
   C          – Clear canvas
   1-5        – Jump to level
   ← →        – Previous / Next level
   ESC        – Quit
   S          – Quick-save
   L          – Quick-load
   A          – Toggle algorithm-comparison mode (levels 1&2)
============================================================
"""

import sys, os
# --------------- make sibling imports work ---------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
import numpy as np

from algorithms  import DDAAlgorithm, BresenhamAlgorithm, MidpointCircle, MidpointEllipse
from levels      import LevelManager
from game_state  import GameState
from ui          import UIRenderer
from save_load   import SaveManager

# ─── constants ──────────────────────────────────────────
WINDOW_W, WINDOW_H = 1280, 720
FPS                 = 60
TITLE               = "RASTER MASTER – Learn Raster Graphics"


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption(TITLE)
    clock  = pygame.time.Clock()

    # ── subsystems ──
    state   = GameState()
    levels  = LevelManager(state)
    ui      = UIRenderer(state, levels, screen)
    saver   = SaveManager(state)

    # load saved progress (silently ignore if no file)
    saver.load()

    # start first level
    levels.start_current_level()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0          # seconds

        # ── event loop ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                running = _handle_key(event.key, state, levels, saver)
                if not running:
                    break

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:                          # left-click
                    ui.handle_click(event.pos)

            elif event.type == pygame.MOUSEMOTION:
                ui.handle_mouse_move(event.pos)

            elif event.type == pygame.MOUSEWHEEL:
                # speed slider via scroll when mouse is over right panel
                mx = event.pos[0]
                if mx > WINDOW_W // 2:
                    state.anim_speed = max(1, min(20, state.anim_speed + event.y))

        # ── animation tick ──
        if state.playing and state.algo_instance is not None:
            state.anim_accum += dt * state.anim_speed
            while state.anim_accum >= 1.0 and state.current_step < len(state.steps):
                state.current_step += 1
                state.anim_accum -= 1.0

        # ── draw ──
        ui.draw()
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


# ─── key dispatch ───────────────────────────────────────
def _handle_key(key, state, levels, saver):
    """Return False to quit."""
    if key == pygame.K_ESCAPE:
        return False

    elif key == pygame.K_p:
        state.playing = not state.playing

    elif key == pygame.K_n:                        # step forward
        state.playing = False
        if state.current_step < len(state.steps):
            state.current_step += 1

    elif key == pygame.K_r:                        # reset vis
        state.current_step = 0
        state.playing      = False

    elif key == pygame.K_c:                        # clear / re-run setup
        levels.start_current_level()

    elif key == pygame.K_s:
        saver.save()

    elif key == pygame.K_l:
        saver.load()

    elif key == pygame.K_a:                        # comparison toggle
        state.comparison_mode = not state.comparison_mode

    elif key == pygame.K_LEFT:
        levels.prev_level()

    elif key == pygame.K_RIGHT:
        levels.next_level()

    # number keys 1-5 → jump to level
    elif pygame.K_1 <= key <= pygame.K_5:
        levels.goto_level(key - pygame.K_1)        # 0-based

    return True


if __name__ == "__main__":
    main()
