# settings.py — константы игры Tower Defense "Cyber Bastion"

# ── Экран ──────────────────────────────────────────────
SCREEN_WIDTH  = 1920
SCREEN_HEIGHT = 1080
TITLE         = "Cyber Bastion — Tower Defense"
FPS           = 60

# ── Цвета (тёмная sci-fi палитра) ──────────────────────
BLACK        = (0,   0,   0)
WHITE        = (255, 255, 255)
BG_COLOR     = (12,  18,  35)      # почти чёрный синий
GRID_COLOR   = (20,  35,  60)      # линии сетки
PATH_COLOR   = (30,  50,  80)      # цвет дорожки
PATH_EDGE    = (40,  70, 110)      # окантовка пути
HUD_BG       = (8,   14,  28)      # фон HUD

CYAN         = (0,  220, 255)
CYAN_DARK    = (0,  140, 180)
RED          = (220,  50,  50)
RED_BRIGHT   = (255,  80,  80)
ORANGE       = (230, 140,  20)
GREEN        = (50,  200,  80)
GREEN_DARK   = (30,  130,  50)
PURPLE       = (160,  60, 220)
PURPLE_DARK  = (90,   30, 140)
BLUE_LIGHT   = (100, 160, 255)
YELLOW       = (255, 220,  40)
GRAY         = (80,   90, 110)
GRAY_LIGHT   = (140, 155, 180)
DARK_BLUE    = (15,   25,  55)

# ── Сетка и карта ──────────────────────────────────────
CELL_SIZE    = 60       # пикселей на клетку
GRID_COLS    = 30       # столбцов
GRID_ROWS    = 15       # строк
MAP_OFFSET_X = 180      # сдвиг карты (левая панель)
MAP_OFFSET_Y = 60       # сдвиг карты (верхний HUD)

# ── Ресурсы и игровая экономика ────────────────────────
START_RESOURCES = 250
START_BASE_HP   = 100
WAVE_BONUS      = 50    # ресурсов за завершённую волну
KILL_BONUS      = 10    # ресурсов за уничтоженного врага
TOTAL_WAVES     = 10

# ── Параметры башен ────────────────────────────────────
TOWER_TYPES = {
    'gun': {
        'name':       'Пулемётная',
        'cost':       100,
        'damage':     10,
        'fire_rate':  0.13,   # выстрелов в секунду (множитель к FPS)
        'range':      4,     # в клетках
        'color':      (100, 160, 255),
        'bullet_color': (200, 230, 255),
        'upgrade_cost': 150,
        'dmg_upgrade':  5,
    },
    'laser': {
        'name':       'Лазерная',
        'cost':       150,
        'damage':     25,
        'fire_rate':  0.08,
        'range':      5,
        'color':      (255,  80,  80),
        'bullet_color': (255, 50, 50),
        'upgrade_cost': 200,
        'dmg_upgrade':  10,
    },
    'rocket': {
        'name':       'Ракетная',
        'cost':       200,
        'damage':     60,
        'fire_rate':  0.04,
        'range':      6,
        'color':      (230, 100,  30),
        'bullet_color': (255, 140, 60),
        'upgrade_cost': 250,
        'dmg_upgrade':  20,
    },
    'plasma': {
        'name':       'Плазменная',
        'cost':       250,
        'damage':     40,
        'fire_rate':  0.12,
        'range':      4,
        'color':      (160,  60, 220),
        'bullet_color': (200, 100, 255),
        'upgrade_cost': 300,
        'dmg_upgrade':  15,
    },
    'slow': {
        'name':       'Замедлитель',
        'cost':       120,
        'damage':     5,
        'fire_rate':  0.15,
        'range':      3,
        'color':      (40,  200, 200),
        'bullet_color': (80, 240, 240),
        'upgrade_cost': 180,
        'dmg_upgrade':  2,
        'slow_factor':  0.2,  # множитель скорости
    },
}

# ── Параметры врагов (по волнам) ───────────────────────
ENEMY_BASE_HP    = 100
ENEMY_BASE_SPEED = 1.2          # пикселей в кадр
ENEMY_HP_SCALE   = 1.5         # рост HP каждую волну
ENEMY_SPEED_SCALE = 1.2        # рост скорости каждую волну
ENEMIES_PER_WAVE  = 10          # врагов в первой волне
WAVE_ENEMY_SCALE  = 5           # +5 врага за волну
SPAWN_INTERVAL    = 50          # кадров между спаунами

# ── Пули ───────────────────────────────────────────────
BULLET_SPEED     = 10
BULLET_RADIUS    = 5
