"""
    highscores.py — SQLite highscore persistence
    Schema: name, score, level_reached, time_seconds, date
"""

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime

from blobworld import settings as cfg

@dataclass
class ScoreEntry:
    """ dataclass to store high score details"""
    name:          str
    score:         int
    level_reached: int
    time_seconds:  float
    date:          str
    difficulty:    str
    rank:          int = 0

    @property
    def time_display(self) -> str:
        """Format seconds as M:SS"""
        m, s = divmod(int(self.time_seconds), 60)
        return f"{m}:{s:02d}"

def _log(action: str, err: Exception) -> None:
    if cfg.DEBUG_ON:
        print(f"[highscores] {action} failed: {err}")

def _connect() -> sqlite3.Connection:
    cfg.DB_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(cfg.DB_PATH)

def init_db() -> bool:
    """ Create the highscores database if needed. Returns False on failure. """
    try:
        with closing(_connect()) as con:
            with con:
                con.execute("""
                    CREATE TABLE IF NOT EXISTS scores (
                        id            INTEGER PRIMARY KEY AUTOINCREMENT,
                        name          TEXT    NOT NULL,
                        score         INTEGER NOT NULL,
                        level_reached INTEGER NOT NULL DEFAULT 1,
                        time_seconds  REAL    NOT NULL DEFAULT 0,
                        date          TEXT    NOT NULL,
                        difficulty    TEXT    NOT NULL
                    )
                """)
        return True
    except (sqlite3.Error, OSError) as e:
        _log("init_db", e)
        return False

def save_score(name: str, score: int,
               level_reached: int = 1, time_seconds: float = 0.0) -> int | None:
    """ Save a score. Returns the new row id, or None if it could not be saved. """
    name = name.strip()[:16] or "PLAYER"
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    try:
        with closing(_connect()) as con:
            with con:                       # ← commit / rollback
                cur = con.execute(
                    "INSERT INTO scores (name, score, level_reached, time_seconds, date, difficulty) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (name, score, level_reached, time_seconds, date, cfg.DEFAULT_DIFFICULTY),
                )
                row_id = cur.lastrowid
                con.execute("""
                    DELETE FROM scores WHERE id NOT IN (
                        SELECT id FROM scores ORDER BY score DESC LIMIT ?
                    )
                """, (cfg.MAX_HIGH_SCORES,))
        return row_id
    except (sqlite3.Error, OSError) as e:
        _log("save_score", e)
        return None


def _fetch_top(limit: int) -> list[ScoreEntry] | None:
    """ Return entries, or None if the database could not be read. """
    try:
        with closing(_connect()) as con:
            rows = con.execute(
                "SELECT name, score, level_reached, time_seconds, date, difficulty "
                "FROM scores ORDER BY score DESC LIMIT ?",
                (limit,),
            ).fetchall()
    except (sqlite3.Error, OSError) as e:
        _log("get_top_scores", e)
        return None
    return [
        ScoreEntry(name=r[0], score=r[1], level_reached=r[2],
                   time_seconds=r[3], date=r[4], difficulty=r[5], rank=i + 1)
        for i, r in enumerate(rows)
    ]


def get_top_scores(limit: int = cfg.MAX_HIGH_SCORES) -> list[ScoreEntry]:
    """ Read the high scores for display; empty list if unavailable. """
    return _fetch_top(limit) or []

def is_high_score(score: int) -> bool:
    """ True if the score makes the table. False if the DB is unavailable. """
    if score <= 0:
        return False
    entries = _fetch_top(cfg.MAX_HIGH_SCORES)
    if entries is None:
        return False
    if len(entries) < cfg.MAX_HIGH_SCORES:
        return True
    return score > entries[-1].score
