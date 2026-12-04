"""
 hud.py — In-game heads-up display (bottom bar)
"""

from __future__ import annotations

import math
import pygame

from blobworld import settings as cfg
from blobworld.levels import TOTAL_LEVELS


class HUD:  # pylint: disable=too-few-public-methods
    """ In-game heads-up display class control"""
    def __init__(self) -> None:
        self.font_large = pygame.font.SysFont("monospace", 20, bold=True)
        self.font_small = pygame.font.SysFont("monospace", 14)

    def draw(self, surface: pygame.Surface, world, fps: float = 0.0) -> None:
        """ Draw the heads-up display along the bottom of the screen """
        if not cfg.HUD_ON:
            return
        p = world.player
        slots = 9
        slot_w = cfg.SCREEN_W / slots
        y_val = cfg.SCREEN_H - 58
        y_lbl = cfg.SCREEN_H - 30
        def cx(i: int) -> int:
            return int(slot_w * (i + 0.5))

        # 0 Score
        total = world.total_score + p.score
        self._stat(surface, cx(0), y_val, y_lbl, "SCORE", [(f"{total}", None)])
        # 1 Level
        self._stat(surface, cx(1), y_val, y_lbl, "LEVEL",
                   [(f"{world.current_level}/{TOTAL_LEVELS}", (cfg.COLOUR_YELLOW))])
        # 2 Timer (current level)
        secs = int(world.elapsed_this_level)
        self._stat(surface, cx(2), y_val, y_lbl, "TIME",
                   [(f"{secs // 60:02d}:{secs % 60:02d}", None)])
        # 3 Greens
        remaining = world.greens_remaining
        self._stat(surface, cx(3), y_val, y_lbl, "GREEN",
                   [(f"{remaining}/{cfg.GREEN_COUNT}", cfg.COLOUR_GREEN)])
        # 4 Size bar
        self._draw_size_bar(surface, p.radius, cx(4), y_val + 6)
        self._label(surface, cx(4), y_lbl, "SIZE")
        # 5 Player speed (pink while slowed, with seconds remaining)
        spd_col = cfg.COLOUR_PINK if p.slow_timer > 0 else None
        spd_parts = [(f"{p.speed:.1f}", spd_col)]
        if p.slow_timer > 0:
            spd_parts.append((f"  {math.ceil(p.slow_timer)}s", cfg.COLOUR_PINK))
        self._stat(surface, cx(5), y_val, y_lbl, "SPEED", spd_parts)
        # 6 Reds
        self._stat(surface, cx(6), y_val, y_lbl, "REDS", self._red_parts(world))
        # 7 Difficulty
        self._stat(surface, cx(7), y_val, y_lbl, "MODE", [(cfg.DEFAULT_DIFFICULTY, None)])
        # 8 FPS
        if cfg.DEBUG_ON:
            self._stat(surface, cx(8), y_val, y_lbl, "FPS", [(f"{fps:.0f}", None)])

    # Helpers

    def _stat(self, surface, cx, y_val, y_lbl, label, parts) -> None:
        """Draw a centred value (one or more coloured parts) with a label below."""
        rendered = [self.font_large.render(t, True, c or cfg.COLOUR_HUD) for t, c in parts]
        x = cx - sum(s.get_width() for s in rendered) // 2
        for s in rendered:
            surface.blit(s, (x, y_val))
            x += s.get_width()
        self._label(surface, cx, y_lbl, label)

    def _label(self, surface, cx, y, text) -> None:
        surf = self.font_small.render(text, True, cfg.COLOUR_HUD)
        surface.blit(surf, (cx - surf.get_width() // 2, y))

    def _draw_size_bar(self, surface: pygame.Surface, radius: float, cx: int, y: int) -> None:
        bar_w, bar_h = 100, 8
        x = cx - bar_w // 2
        if cfg.BLOB_MAX_RADIUS > cfg.BLOB_MIN_RADIUS:
            pct = (radius - cfg.BLOB_MIN_RADIUS) / (cfg.BLOB_MAX_RADIUS - cfg.BLOB_MIN_RADIUS)
            pct = max(0.0, min(pct, 1.0))
        else:
            pct = 0.0
        pygame.draw.rect(surface, cfg.COLOUR_NAVY, (x, y, bar_w, bar_h), border_radius=4)
        if pct > 0:
            pygame.draw.rect(surface, cfg.COLOUR_PLAYER,
                             (x, y, int(bar_w * pct), bar_h), border_radius=4)
        pygame.draw.rect(surface, cfg.COLOUR_HUD, (x, y, bar_w, bar_h), 1, border_radius=4)

    def _red_parts(self, world) -> list[tuple[str, tuple]]:
        """Return coloured text parts for the reds display."""
        active = sum(1 for r in world.reds if r.alive and not r.frozen)
        frozen = sum(1 for r in world.reds if r.alive and r.frozen)
        colour = (cfg.COLOUR_RED) if active > 0 else (cfg.COLOUR_HUD_LABEL)
        parts = [(f"{active}", colour)]
        if frozen:
            parts.append((f"  {frozen} FRZ", cfg.COLOUR_HUD_ICE))
        return parts
