WIDTH = 1280
HEIGHT = 720
FPS = 60

TITLE = "Tiki Topple: Island Dominion"

TRACK_LENGTH = 12
TOKENS_PER_PLAYER = 3
MAX_PLAYERS = 4
MIN_PLAYERS = 2
MAX_TURNS = 28

# ── Colour Palette ──────────────────────────────────────────────────
BG_COLOR      = (8,  20,  28)
BG_DARK       = (5,  13,  19)
PANEL_COLOR   = (16, 36,  48)
PANEL_LIGHT   = (22, 50,  66)
CARD_COLOR    = (28, 62,  80)
CARD_HOVER    = (35, 78, 100)

TEXT_COLOR    = (235, 238, 220)
TEXT_DIM      = (140, 160, 150)
TEXT_BRIGHT   = (255, 255, 255)

ACCENT        = (255, 196,  72)   # golden yellow
ACCENT_DARK   = (200, 148,  30)
ACCENT_2      = ( 64, 210, 158)   # teal green
ACCENT_3      = (255, 132,  72)   # warm orange

RED           = (230,  85,  85)
BLUE          = ( 90, 145, 255)
GREEN         = ( 64, 210, 140)
PURPLE        = (170, 110, 255)
YELLOW        = (255, 214,  10)
ORANGE        = (255, 147,  60)
PINK          = (255, 120, 170)

SHADOW        = (3,   8,   12)
GLOW_GOLD     = (255, 196,  72,  60)
TRACK_LINE    = (30,  70,  90)
NODE_COLOR    = (20,  52,  68)
NODE_BORDER   = (45, 100, 120)

PLAYER_COLORS = [RED, BLUE, GREEN, PURPLE]
PLAYER_NAMES  = ["Crimson Clan", "Ocean Tribe", "Jungle Spirits", "Royal Tiki"]

TOKEN_RADIUS  = 18
STACK_SPACING = 17

# ── Layout ──────────────────────────────────────────────────────────
TOP_BAR_H      = 60
LEFT_PANEL_W   = 210
RIGHT_PANEL_W  = 220
BOTTOM_BAR_H   = 110

# Central play area
PLAY_X  = LEFT_PANEL_W + 14
PLAY_Y  = TOP_BAR_H + 10
PLAY_W  = WIDTH  - LEFT_PANEL_W - RIGHT_PANEL_W - 28
PLAY_H  = HEIGHT - TOP_BAR_H   - BOTTOM_BAR_H  - 20

# Track sits in upper portion of play area
TRACK_Y       = PLAY_Y + 80
TRACK_START_X = PLAY_X + 44
TRACK_END_X   = PLAY_X + PLAY_W - 44

# Stack sits in centre-lower portion of play area
STACK_X = PLAY_X + PLAY_W // 2
STACK_Y = PLAY_Y + PLAY_H - 95

ANIMATION_SPEED = 8