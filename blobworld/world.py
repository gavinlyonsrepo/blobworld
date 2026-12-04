"""
world.py — Game world: level management, spawning, collision resolution
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import cast

import pygame

from blobworld import settings as cfg
from blobworld import sound
from blobworld.levels import get_level, TOTAL_LEVELS
from blobworld.blob import (
    Blob,
    PlayerBlob,
    OrangeBlob,
    GreenBlob,
    RedBlob,
    PurpleBlob,
    YellowBlob,
    WhiteBlob,
    CyanBlob,
    PinkBlob,
    BrownBlob,
)


class World:
    """Owns all blobs and drives the simulation. Manages level progression."""

    def __init__(self) -> None:
        self.current_level: int  = 1
        self.total_score:   int  = 0
        self.game_over:     bool = False
        self.won:           bool = False
        self.final_score:   int  = 0
        self.level_time:    float = 0.0
        self.total_time:    float = 0.0
        self._total_score_at_level_start: int = 0
        self._advance_pending: bool = False
        self.player = PlayerBlob()
        self.blobs: dict[str, list[Blob]] = {}
        self._load_level(self.current_level)

    def _load_level(self, n: int) -> None:
        lv = get_level(n)
        self.player = PlayerBlob()
        # Dict order is also the draw order (first drawn = furthest back)
        self.blobs = {
            "purple": [PurpleBlob()   for _ in range(cfg.PURPLE_COUNT)],
            "orange": [OrangeBlob()   for _ in range(cfg.ORANGE_COUNT)],
            "green":  [GreenBlob(lv)  for _ in range(cfg.GREEN_COUNT)],
            "red":    [RedBlob(lv)    for _ in range(lv.red_count)],
            "yellow": [YellowBlob(lv) for _ in range(cfg.YELLOW_COUNT)],
            "white":  [WhiteBlob(lv)  for _ in range(cfg.WHITE_COUNT)],
            "cyan":   [CyanBlob()     for _ in range(cfg.CYAN_COUNT)],
            "pink":   [PinkBlob()     for _ in range(cfg.PINK_COUNT)],
            "brown":  [BrownBlob()    for _ in range(cfg.BROWN_COUNT)],
        }
        self._advance_pending = False
        self.level_time = 0.0

    # Level queries

    @property
    def greens(self) -> list[GreenBlob]:
        """Return the green blob list."""
        return cast("list[GreenBlob]", self.blobs["green"])

    @property
    def reds(self) -> list[RedBlob]:
        """Return the red blob list."""
        return cast("list[RedBlob]", self.blobs["red"])

    @property
    def greens_remaining(self) -> int:
        """Return number of alive green blobs."""
        return sum(1 for g in self.greens if g.alive)

    @property
    def elapsed_this_level(self) -> float:
        """Return play time (seconds) for the current level, excluding pauses."""
        return self.level_time

    def update(self) -> None:
        """ Update the level"""
        if self.game_over:
            return
        self.level_time += 1 / cfg.FPS
        p = self.player
        p.update()
        alive_reds = [r for r in self.reds if r.alive]
        for group in self.blobs.values():
            for b in group:
                if b.alive:
                    b.update(player=p, peers=alive_reds)

        self._resolve_player_green()
        self._resolve_player_red()
        self._resolve_player_purple()
        self._resolve_player_orange()
        self._resolve_player_yellow()
        self._resolve_player_white()
        self._resolve_player_cyan()
        self._resolve_player_pink()
        self._resolve_player_brown()
        self._cull_dead()
        self._check_level_complete()

    # Collision handlers

    def _touched(self, kind: str) -> Iterator[Blob]:
        """Yield each live blob of this kind the player is touching, marking it eaten."""
        for b in self.blobs[kind]:
            if b.alive and self.player.collides_with(b):
                b.alive = False
                yield b

    def _resolve_player_green(self) -> None:
        for _ in self._touched("green"):
            self.player.score += cfg.SCORE_PER_GREEN
            self.player.expand(1.5)
            sound.play("eat_green")

    def _resolve_player_red(self) -> None:
        for r in self.reds:
            if r.alive and not r.frozen and self.player.collides_with(r):
                sound.play("eaten_by_red")
                pygame.time.wait(1000)
                self._end_game(won=False)
                return

    def _resolve_player_purple(self) -> None:
        for _ in self._touched("purple"):
            self.player.shrink(cfg.PURPLE_SHRINK)
            sound.play("eat_purple")

    def _resolve_player_orange(self) -> None:
        for _ in self._touched("orange"):
            self.player.expand(cfg.ORANGE_EXPAND)
            sound.play("eat_orange")

    def _resolve_player_yellow(self) -> None:
        for _ in self._touched("yellow"):
            sound.play("eat_yellow")
            for r in self.reds:
                r.freeze(cfg.YELLOW_FREEZE_SECONDS)

    def _resolve_player_white(self) -> None:
        for _ in self._touched("white"):
            sound.play("eat_white")
            for r in self.reds:
                r.shrink(cfg.WHITE_SHRINK)

    def _resolve_player_cyan(self) -> None:
        for _ in self._touched("cyan"):
            # Kill the no of CYAN_KILL reds closest to the player
            alive_reds = [r for r in self.reds if r.alive]
            alive_reds.sort(key=self.player.dist_to)
            for r in alive_reds[:int(cfg.CYAN_KILL)]:
                r.alive = False
            sound.play("eat_cyan")

    def _resolve_player_pink(self) -> None:
        for _ in self._touched("pink"):
            self.player.slow(cfg.PINK_SLOW_SECONDS)
            sound.play("eat_pink")

    def _resolve_player_brown(self) -> None:
        for _ in self._touched("brown"):
            self._take_points(cfg.BROWN_PENALTY)
            sound.play("eat_brown")

    def _take_points(self, amount: int) -> None:
        """Remove points from the level score first, then the banked total (never below 0)."""
        taken = min(self.player.score, amount)
        self.player.score -= taken
        self.total_score = max(0, self.total_score - (amount - taken))

    # Helpers

    def _cull_dead(self) -> None:
        self.blobs = {kind: [b for b in group if b.alive]
                      for kind, group in self.blobs.items()}

    def _check_level_complete(self) -> None:
        if self.greens_remaining == 0:
            self.total_time  += self.level_time
            self.total_score += self.player.score

            if self.current_level >= TOTAL_LEVELS:
                self._end_game(won=True)
            else:
                self._advance_pending = True

    def advance_level(self) -> None:
        """Called by main loop after showing level-complete screen."""
        self.current_level += 1
        prev_score = self.total_score
        self._load_level(self.current_level)
        self.player.score = 0
        self._total_score_at_level_start = prev_score
        self._advance_pending = False

    def _end_game(self, won: bool) -> None:
        self.won         = won
        self.game_over   = True
        self.final_score = self.total_score
        if not won:
            self.final_score += self.player.score
            self.total_time  += self.level_time

    def draw(self, surface: pygame.Surface) -> None:
        """ Draw level """
        for group in self.blobs.values():
            for b in group:
                if b.alive:
                    b.draw(surface)
        self.player.draw(surface)
