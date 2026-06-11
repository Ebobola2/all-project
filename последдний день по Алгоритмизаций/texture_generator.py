"""
Часть 1.2 — Процедурные текстуры
Все изображения генерируются без готовых картинок, только математика + PIL
"""

from PIL import Image, ImageDraw
import random
import math
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output', 'textures')
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ── 1. Шахматная доска ───────────────────────────────────────────────────────

def generate_chessboard(size: int = 512, cells: int = 8) -> str:
    """
    Классическая шахматная доска.
    Алгоритм: (row + col) % 2 определяет цвет клетки.
    """
    img = Image.new("RGB", (size, size))
    draw = ImageDraw.Draw(img)
    cell = size // cells

    for row in range(cells):
        for col in range(cells):
            color = (240, 217, 181) if (row + col) % 2 == 0 else (181, 136, 99)
            x0, y0 = col * cell, row * cell
            draw.rectangle([x0, y0, x0 + cell, y0 + cell], fill=color)

    path = os.path.join(OUTPUT_DIR, "chessboard.png")
    img.save(path)
    print(f"[✓] Шахматная доска: {path}")
    return path


# ── 2. Линейный градиент ─────────────────────────────────────────────────────

def generate_gradient(width: int = 512, height: int = 512) -> str:
    """
    Градиент от синего к оранжевому (горизонтальный).
    Алгоритм: линейная интерполяция цвета по позиции пикселя.
      R = R1 + (R2 - R1) * t,  где t = x / (width - 1)
    """
    img = Image.new("RGB", (width, height))
    pixels = img.load()

    c1 = (20, 30, 180)    # левый цвет (синий)
    c2 = (255, 140, 0)    # правый цвет (оранжевый)

    for x in range(width):
        t = x / (width - 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        for y in range(height):
            pixels[x, y] = (r, g, b)

    path = os.path.join(OUTPUT_DIR, "gradient.png")
    img.save(path)
    print(f"[✓] Градиент: {path}")
    return path


# ── 3. Клетчатая сетка ───────────────────────────────────────────────────────

def generate_grid(width: int = 512, height: int = 512,
                  cell: int = 32, line_w: int = 1) -> str:
    """
    Клетчатая сетка на тёмном фоне.
    Алгоритм: пиксель — линия, если (x % cell < line_w) или (y % cell < line_w).
    """
    img = Image.new("RGB", (width, height), (15, 15, 30))
    pixels = img.load()

    line_color = (60, 120, 200)

    for x in range(width):
        for y in range(height):
            if x % cell < line_w or y % cell < line_w:
                pixels[x, y] = line_color

    path = os.path.join(OUTPUT_DIR, "grid.png")
    img.save(path)
    print(f"[✓] Клетчатая сетка: {path}")
    return path


# ── 4. Звёздное небо ─────────────────────────────────────────────────────────

def generate_starfield(width: int = 512, height: int = 512,
                       num_stars: int = 300) -> str:
    """
    Звёздное небо.
    Алгоритм:
    - Фон — тёмно-синий градиент (сверху темнее, снизу чуть светлее).
    - Звёзды: случайные белые точки с разным радиусом (яркость ~ размер).
    - Крупные звёзды рисуются как 4-лучевой «блик».
    """
    img = Image.new("RGB", (width, height))
    pixels = img.load()

    # Фоновый градиент (вертикальный, ночное небо)
    for y in range(height):
        t = y / height
        r = int(0 + 10 * t)
        g = int(0 + 5 * t)
        b = int(20 + 30 * t)
        for x in range(width):
            pixels[x, y] = (r, g, b)

    draw = ImageDraw.Draw(img)
    random.seed(42)

    for _ in range(num_stars):
        sx = random.randint(0, width - 1)
        sy = random.randint(0, height - 1)
        brightness = random.randint(150, 255)
        radius = random.choices([0, 1, 2], weights=[0.7, 0.25, 0.05])[0]
        color = (brightness, brightness, int(brightness * 0.9))

        if radius == 0:
            pixels[sx, sy] = color
        elif radius == 1:
            draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=color)
        else:
            # Блик: 4 луча
            b_len = random.randint(4, 10)
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=color)
            for angle in [0, 90]:
                dx = int(b_len * math.cos(math.radians(angle)))
                dy = int(b_len * math.sin(math.radians(angle)))
                draw.line([sx - dx, sy - dy, sx + dx, sy + dy],
                          fill=(brightness, brightness, brightness), width=1)

    path = os.path.join(OUTPUT_DIR, "starfield.png")
    img.save(path)
    print(f"[✓] Звёздное небо: {path}")
    return path


# ── 5. Киберпанк-сетка ───────────────────────────────────────────────────────

def generate_cyberpunk_grid(width: int = 512, height: int = 512) -> str:
    """
    Киберпанк-перспективная сетка (как в ретро sci-fi).
    Алгоритм: рисуем линии из точки горизонта вниз + горизонтальные полосы
    с цветовым градиентом (голубой → фиолетовый).
    """
    img = Image.new("RGB", (width, height), (5, 0, 20))
    draw = ImageDraw.Draw(img)

    horizon_y = height // 2
    cx = width // 2

    # Вертикальные «сходящиеся» линии
    num_v_lines = 16
    for i in range(num_v_lines + 1):
        t = i / num_v_lines
        bottom_x = int(t * width)
        alpha = int(40 + 180 * (1 - abs(t - 0.5) * 2))
        r = int(0 + 180 * t)
        g = int(200 * (1 - abs(t - 0.5) * 1.5))
        b = int(255 - 100 * t)
        draw.line([cx, horizon_y, bottom_x, height], fill=(r, g, b), width=1)

    # Горизонтальные линии (перспективное сжатие к горизонту)
    num_h_lines = 14
    for i in range(num_h_lines):
        t = (i / num_h_lines) ** 2          # квадратичное ускорение
        y = int(horizon_y + (height - horizon_y) * t)
        intensity = int(60 + 180 * t)
        r = min(255, intensity // 2)
        g = min(255, intensity)
        b = min(255, intensity + 50)
        draw.line([0, y, width, y], fill=(r, g, b), width=1)

    # Неоновое «солнце» на горизонте
    sun_r = 60
    for ring in range(sun_r, 0, -4):
        t = ring / sun_r
        r_col = int(255 * (1 - t * 0.3))
        g_col = int(50 * t)
        b_col = int(200 * t)
        draw.ellipse([cx - ring, horizon_y - ring // 2,
                      cx + ring, horizon_y + ring // 2],
                     outline=(r_col, g_col, b_col), width=2)

    # Горизонтальные полосы на «солнце»
    for y in range(horizon_y - sun_r // 2, horizon_y + sun_r // 2, 6):
        draw.line([cx - sun_r, y, cx + sun_r, y], fill=(5, 0, 20), width=2)

    path = os.path.join(OUTPUT_DIR, "cyberpunk_grid.png")
    img.save(path)
    print(f"[✓] Киберпанк-сетка: {path}")
    return path


# ── 6. Процедурная карта подземелья ──────────────────────────────────────────

def generate_dungeon_map(width: int = 512, height: int = 512,
                         num_rooms: int = 8, seed: int = 7) -> str:
    """
    Процедурная карта подземелья (roguelike-стиль).
    Алгоритм:
    1. Размещаем случайные прямоугольные комнаты (без пересечений).
    2. Соединяем центры соседних комнат L-образными коридорами.
    3. Добавляем тематические символы: вход (@), выход (>), сокровища ($).
    """
    random.seed(seed)
    CELL = 16   # пикселей на «тайл»
    cols = width // CELL
    rows = height // CELL

    # Сетка: 0 = стена, 1 = пол, 2 = коридор
    grid = [[0] * cols for _ in range(rows)]

    rooms = []
    attempts = 0

    def rooms_overlap(r1, r2, margin=1):
        return not (r1[0] + r1[2] + margin <= r2[0] or
                    r2[0] + r2[2] + margin <= r1[0] or
                    r1[1] + r1[3] + margin <= r2[1] or
                    r2[1] + r2[3] + margin <= r1[1])

    while len(rooms) < num_rooms and attempts < 500:
        attempts += 1
        rw = random.randint(4, 10)
        rh = random.randint(3, 7)
        rx = random.randint(1, cols - rw - 2)
        ry = random.randint(1, rows - rh - 2)
        new_room = (rx, ry, rw, rh)
        if any(rooms_overlap(new_room, r) for r in rooms):
            continue
        rooms.append(new_room)
        for r in range(ry, ry + rh):
            for c in range(rx, rx + rw):
                grid[r][c] = 1

    def carve_corridor(x1, y1, x2, y2):
        # Горизонтальный отрезок, затем вертикальный
        step_x = 1 if x2 >= x1 else -1
        for x in range(x1, x2 + step_x, step_x):
            if 0 <= y1 < rows and 0 <= x < cols:
                if grid[y1][x] == 0:
                    grid[y1][x] = 2
        step_y = 1 if y2 >= y1 else -1
        for y in range(y1, y2 + step_y, step_y):
            if 0 <= y < rows and 0 <= x2 < cols:
                if grid[y][x2] == 0:
                    grid[y][x2] = 2

    for i in range(len(rooms) - 1):
        cx1 = rooms[i][0] + rooms[i][2] // 2
        cy1 = rooms[i][1] + rooms[i][3] // 2
        cx2 = rooms[i + 1][0] + rooms[i + 1][2] // 2
        cy2 = rooms[i + 1][1] + rooms[i + 1][3] // 2
        carve_corridor(cx1, cy1, cx2, cy2)

    # Рендер
    img = Image.new("RGB", (width, height), (0, 0, 0))
    pixels = img.load()
    COLORS = {
        0: (15, 10, 20),       # стена
        1: (80, 60, 40),       # пол
        2: (55, 45, 35),       # коридор
    }
    for r in range(rows):
        for c in range(cols):
            color = COLORS[grid[r][c]]
            for dy in range(CELL):
                for dx in range(CELL):
                    py = r * CELL + dy
                    px = c * CELL + dx
                    if py < height and px < width:
                        # Текстура стены: случайный шум
                        if grid[r][c] == 0 and random.random() < 0.03:
                            color = (30, 20, 40)
                        pixels[px, py] = color

    draw = ImageDraw.Draw(img)

    # Стены (контур)
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0:
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != 0:
                        x0 = c * CELL
                        y0 = r * CELL
                        draw.rectangle([x0, y0, x0 + CELL - 1, y0 + CELL - 1],
                                       outline=(120, 100, 80), width=1)
                        break

    # Тематические маркеры
    from PIL import ImageFont as _IF
    marker_font = _IF.load_default()

    def place_marker(room, symbol, color):
        rx, ry, rw, rh = room
        px = (rx + rw // 2) * CELL + 4
        py = (ry + rh // 2) * CELL + 2
        draw.text((px, py), symbol, fill=color, font=marker_font)

    if rooms:
        place_marker(rooms[0], "@", (0, 255, 100))       # Вход
        place_marker(rooms[-1], ">", (255, 200, 0))       # Выход
        for rm in random.sample(rooms[1:-1], min(3, len(rooms) - 2)):
            place_marker(rm, "$", (255, 215, 0))           # Сокровище

    path = os.path.join(OUTPUT_DIR, "dungeon_map.png")
    img.save(path)
    print(f"[✓] Карта подземелья: {path}")
    return path


# ── Запуск ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Процедурные текстуры ===")
    generate_chessboard()
    generate_gradient()
    generate_grid()
    generate_starfield()
    generate_cyberpunk_grid()
    generate_dungeon_map()
    print("Все текстуры сгенерированы!")
