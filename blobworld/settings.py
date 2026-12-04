"""
  settings.py — All game constants and configuration
  Speeds and counts are defined per-level in levels.py
"""
import pathlib
import importlib.resources as _pkg

# --- Display ---
SCREEN_W: int = 1280
SCREEN_H: int = 720
FPS: int = 60
TITLE: str = "Blob World"
FULLSCREEN: bool = False
HUD_ON: bool = True
DEBUG_ON: bool = False
FRAME_W: int = 5

# --- Game play ---
DIFFICULT_LEVELS = ("easy", "medium" , "hard")
DEFAULT_DIFFICULTY = "easy"
SPAWN_MARGIN: int       = 60     # keep blobs away from the walls
SPAWN_CLEAR_RADIUS: int = 200    # keep blobs this far from the player's start

# --- Colours (R, G, B) ---
COLOUR_HUD          = (200, 200, 220)
COLOUR_HUD_LABEL    = (80, 80, 110)
COLOUR_HUD_ICE      = (140, 200, 255)
COLOUR_DARK_BG      = (15,  15,  30)
COLOUR_BLACK        = (0,   0,   0)
COLOUR_WHITE        = (255, 255, 255)
COLOUR_PLAYER       = (80,  140, 255)
COLOUR_GREEN        = (60,  210, 90)
COLOUR_RED          = (220, 50,  50)
COLOUR_DRED         = (100, 30,  30)
COLOUR_PURPLE       = (160, 60,  220)
COLOUR_CYAN         = (60,  220, 220)
COLOUR_YELLOW       = (240, 210, 40)
COLOUR_ORANGE       = (255, 140,0)
COLOUR_BROWN        = (101, 67, 33)
COLOUR_WHITE_DIM    = (180, 180, 180)
COLOUR_YELLOW_DIM   = (255, 240, 120)
COLOUR_LBLUE_DIM    = (160, 200, 255)
COLOUR_NAVY         = (40, 40, 70)
COLOUR_PINK         = (255, 105, 180)
COLOUR_OBLOOM       = (160, 160, 190)   # orchid bloom(frozen)
COLOUR_ACCENT_GREEN = (80, 200, 120)    # titles, menu selection, success message, button hover
COLOUR_WIN_GREEN    = (80, 220, 120)
COLOUR_DANGER       = (220, 60, 60)     # "GAME OVER" header, install-failed message
COLOUR_GOLD         = (220, 200, 40)    # high-score title, new high score, highlighted entry
COLOUR_HINT         = (100, 100, 140)
COLOUR_HINT_LIGHT   = (180, 180, 200)
COLOUR_LINK         = (100, 160, 255)
COLOUR_TEXT_MUTED   = (120, 120, 150)
COLOUR_BUTTON       = (50, 130, 80)
COLOUR_TABLE_HEAD   = (140, 140, 180)
COLOUR_TABLE_LINE   = (60, 60, 90)

# --- Blob sizes ---
BLOB_MIN_RADIUS: int    = 6
BLOB_MAX_RADIUS: int    = 30

PURPLE_START_RADIUS: int = 14
ORANGE_START_RADIUS: int = 14
PLAYER_START_RADIUS: int = 12
GREEN_START_RADIUS: int  = 10
RED_START_RADIUS: int    = 10
YELLOW_START_RADIUS: int = 8
WHITE_START_RADIUS: int = 8
PINK_START_RADIUS: int  = 8
BROWN_START_RADIUS: int = 7
CYAN_START_RADIUS: int = 6


# --- Player ---
PLAYER_SPEED: float = 4.0

# --- Yellow ---
YELLOW_FREEZE_SECONDS: float = 3.0

# --- White ---
WHITE_SHRINK: int = 5

#--- Cyan ---
CYAN_KILL: int = 0
CYAN_SPEED_MIN: float  = 3.0
CYAN_SPEED_MAX: float  = 4.0
CYAN_RING_OFFSET: int = 3        # gap between blob edge and outer ring

# --- Purple ---
PURPLE_SPEED_MIN: float  = 0.5
PURPLE_SPEED_MAX: float  = 2.0
PURPLE_SHRINK: float     = 3.0

# --- Orange ---
ORANGE_SPEED_MIN: float  = 0.1
ORANGE_SPEED_MAX: float  = 1.0
ORANGE_EXPAND: float     = 3.0

# --- Pink ---
PINK_SPEED: float        = 1.0
PINK_SLOW_FACTOR: float  = 0.5   # player speed multiplier while slowed
PINK_SLOW_SECONDS: float = 4.0   # overridden per difficulty in config.py

# --- Brown ---
BROWN_SPEED_MIN: float = 0.5
BROWN_SPEED_MAX: float = 3.5
BROWN_PENALTY: int     = 25

# --- Fixed counts ---
GREEN_COUNT: int  = 15
RED_COUNT: int = 5
PURPLE_COUNT: int = 4
ORANGE_COUNT: int = 2
YELLOW_COUNT: int = 1
WHITE_COUNT: int = 1
CYAN_COUNT: int = 1
PINK_COUNT: int  = 1
BROWN_COUNT: int = 1

# --- Flee / chase detection radii ---
FLEE_RADIUS: float  = 180.0
CHASE_RADIUS: float = 250.0

# --- Collision ---
COLLISION_THRESHOLD: float = 0.85

# --- Red clustering ---
CLUSTER_RADIUS: float = 80.0
CLUSTER_FORCE: float  = 0.08

# --- Scoring ---
SCORE_PER_GREEN: int  = 10

# --- Levels ---
TOTAL_LEVELS: int = 10

# --- Highscores ---
DB_DIR  = pathlib.Path.home() / ".local" / "share" / "blobworld"
DB_PATH = DB_DIR / "scores.db"
MAX_HIGH_SCORES: int = 10

# --- Audio ---
MUSIC_VOLUME: float = 0.5
SFX_VOLUME: float   = 0.8

# --- Assets ---
_ASSETS = _pkg.files("blobworld") / "assets"

def asset(subfolder: str, filename: str) -> str:
    """ aquire global asset path for given asset """
    return str(_ASSETS / subfolder / filename)
