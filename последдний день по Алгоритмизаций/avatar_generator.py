"""
Часть 2.3 — Генератор аватарок
Стили: базовый, cyberpunk, pixel-art, RPG guild icon, магические символы
"""

from PIL import Image, ImageDraw, ImageFont
import random
import math
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output', 'avatars')
os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_font(size: int):
    """Загружает шрифт с поддержкой кириллицы."""
    cyrillic_fonts = [
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in cyrillic_fonts:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            pass
    return ImageFont.load_default()


def random_color(bright: bool = True) -> tuple:
    if bright:
        h = random.randint(0, 360)
        # Конвертация HSV → RGB (s=0.7, v=0.9)
        s, v = 0.7, 0.9
        c = v * s
        x = c * (1 - abs((h / 60) % 2 - 1))
        m = v - c
        h6 = h // 60
        rgb_map = [(c, x, 0), (x, c, 0), (0, c, x),
                   (0, x, c), (x, 0, c), (c, 0, x)]
        r, g, b = rgb_map[h6 % 6]
        return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
    return (random.randint(30, 220),) * 3


# ── 1. Базовый аватар с инициалами ────────────────────────────────────────────

def generate_basic_avatar(initials: str = "АБ", size: int = 256,
                          shape: str = "circle") -> str:
    """
    Базовый аватар:
    - Случайный цветной фон
    - Геометрическая фигура (circle / square / hexagon)
    - Инициалы по центру
    """
    bg = random_color()
    img = Image.new("RGB", (size, size), bg)
    draw = ImageDraw.Draw(img)

    # Контрастный цвет текста
    luminance = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
    text_color = (20, 20, 20) if luminance > 140 else (240, 240, 240)

    # Геометрическая фигура
    margin = size // 8
    if shape == "circle":
        draw.ellipse([margin, margin, size - margin, size - margin],
                     fill=(*[max(0, c - 40) for c in bg],), )
    elif shape == "square":
        draw.rectangle([margin, margin, size - margin, size - margin],
                       fill=(*[max(0, c - 40) for c in bg],))
    else:  # hexagon
        cx, cy, r = size // 2, size // 2, size // 2 - margin
        pts = [(cx + r * math.cos(math.radians(60 * i - 30)),
                cy + r * math.sin(math.radians(60 * i - 30))) for i in range(6)]
        draw.polygon(pts, fill=(*[max(0, c - 40) for c in bg],))

    # Инициалы
    font = get_font(size // 3)
    bbox = draw.textbbox((0, 0), initials[:2].upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) // 2, (size - th) // 2 - bbox[1]),
              initials[:2].upper(), font=font, fill=text_color)

    path = os.path.join(OUTPUT_DIR, f"avatar_basic_{initials.lower()}.png")
    img.save(path)
    print(f"[✓] Базовый аватар: {path}")
    return path


# ── 2. Cyberpunk-аватар ───────────────────────────────────────────────────────

def generate_cyberpunk_avatar(initials: str = "CY", size: int = 256) -> str:
    """
    Cyberpunk-стиль:
    - Тёмный фон с неоновой сеткой
    - Инициалы в неоновом цвете с «глитч»-смещением
    - Горизонтальные сканлайны
    """
    img = Image.new("RGB", (size, size), (5, 0, 15))
    draw = ImageDraw.Draw(img)

    # Фоновая сетка
    grid_c = (0, 180, 120)
    for x in range(0, size, 20):
        draw.line([x, 0, x, size], fill=(*grid_c, ), width=1)
    for y in range(0, size, 20):
        draw.line([0, y, size, y], fill=(*grid_c, ), width=1)

    # Угловые «уголки» (HUD-рамка)
    corner = size // 6
    frame_color = (0, 255, 180)
    for sx, sy, ex, ey in [
        (0, 0, corner, 0), (0, 0, 0, corner),
        (size - corner, 0, size, 0), (size, 0, size, corner),
        (0, size - corner, 0, size), (0, size, corner, size),
        (size - corner, size, size, size), (size, size - corner, size, size),
    ]:
        draw.line([sx, sy, ex, ey], fill=frame_color, width=3)

    # Глитч-эффект: смещённые копии инициалов
    font = get_font(size // 3)
    text = initials[:2].upper()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx, ty = (size - tw) // 2, (size - th) // 2 - bbox[1]

    # Глитч-слои
    for dx, col in [(-3, (255, 0, 100)), (3, (0, 255, 200))]:
        draw.text((tx + dx, ty), text, font=font, fill=(*col, 120))

    # Основной текст
    draw.text((tx, ty), text, font=font, fill=(0, 255, 180))

    # Сканлайны
    scan_img = img.copy()
    sd = ImageDraw.Draw(scan_img)
    for y in range(0, size, 4):
        sd.line([0, y, size, y], fill=(0, 0, 0), width=1)

    from PIL import Image as PILImage
    result = PILImage.blend(img, scan_img, 0.4)

    path = os.path.join(OUTPUT_DIR, "avatar_cyberpunk.png")
    result.save(path)
    print(f"[✓] Cyberpunk аватар: {path}")
    return path


# ── 3. Pixel-art аватар ───────────────────────────────────────────────────────

def generate_pixel_avatar(initials: str = "PX", size: int = 256) -> str:
    """
    Pixel-art аватар:
    - Рисуется на сетке 16×16
    - Масштабируется в 256×256 через NEAREST (без сглаживания)
    - Простое «лицо» из пикселей
    """
    px_size = 16
    img_small = Image.new("RGB", (px_size, px_size), (30, 30, 60))
    pix = img_small.load()

    palette = {
        "bg": (30, 30, 60),
        "skin": (255, 200, 150),
        "hair": (80, 40, 20),
        "eye": (30, 30, 100),
        "shirt": random_color(),
    }

    # Пиксельное «лицо» (шаблон 16×16)
    face_template = [
        "................",
        "....HHHHHHHH....",
        "...HHHHHHHHH....",
        "..HSSSSSSSSSH...",
        "..HSSSSSSSSS....",
        "..HSSESSSSE S...",
        "..HSSSSSSSSS....",
        "..HSSSMSSSSS....",
        "..HSSSMMMSS S...",
        "..HSSSSSSSSS....",
        "..HSSSSSSSSS....",
        "...TTTTTTTT.....",
        "...TTTTTTTT.....",
        "................",
        "................",
        "................",
    ]
    color_map = {
        ".": palette["bg"],
        "H": palette["hair"],
        "S": palette["skin"],
        "E": palette["eye"],
        "M": (200, 100, 100),  # рот
        "T": palette["shirt"],
    }
    for y, row in enumerate(face_template):
        for x, ch in enumerate(row):
            pix[x, y] = color_map.get(ch, palette["bg"])

    # Масштабирование NEAREST — сохраняет пиксели чёткими
    img = img_small.resize((size, size), Image.NEAREST)
    draw = ImageDraw.Draw(img)

    # Инициалы поверх (тоже «пиксельным» шрифтом)
    font = get_font(12)
    draw.text((4, 4), initials[:2].upper(), font=font, fill=(255, 255, 100))

    path = os.path.join(OUTPUT_DIR, "avatar_pixel.png")
    img.save(path)
    print(f"[✓] Pixel-art аватар: {path}")
    return path


# ── 4. RPG Guild Icon ─────────────────────────────────────────────────────────

def generate_rpg_guild_icon(guild_letter: str = "D", size: int = 256) -> str:
    """
    RPG-иконка гильдии:
    - Щит с металлическим градиентом
    - Эмблема (буква) гильдии
    - Орнаментальная окантовка
    """
    img = Image.new("RGB", (size, size), (20, 15, 10))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    # Тёмный фон с «камнем»
    for y in range(size):
        for x in range(size):
            noise = random.randint(-5, 5)
            img.putpixel((x, y), (20 + noise, 15 + noise, 10 + noise))

    draw = ImageDraw.Draw(img)

    # Форма щита (многоугольник)
    shield_pts = [
        (cx, cy - size // 2 + 20),        # верхняя середина
        (cx + size // 2 - 20, cy - 20),   # правый верх
        (cx + size // 2 - 30, cy + 40),   # правый низ
        (cx, cy + size // 2 - 10),        # нижний острый конец
        (cx - size // 2 + 30, cy + 40),   # левый низ
        (cx - size // 2 + 20, cy - 20),   # левый верх
    ]

    # Заливка щита (металлик: несколько слоёв)
    colors = [(100, 80, 30), (160, 130, 50), (200, 170, 70), (180, 150, 60)]
    for i, col in enumerate(colors):
        offset = i * 4
        pts_inner = [(x + (cx - x) * offset // 40, y + (cy - y) * offset // 40)
                     for (x, y) in shield_pts]
        draw.polygon(pts_inner, fill=col)

    draw.polygon(shield_pts, outline=(220, 190, 80), width=4)

    # Внутренняя линия щита
    inner = [(x + (cx - x) * 6 // 40, y + (cy - y) * 6 // 40) for (x, y) in shield_pts]
    draw.polygon(inner, outline=(255, 215, 0), width=2)

    # Буква гильдии
    font = get_font(size // 3)
    text = guild_letter.upper()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # Тень
    draw.text((cx - tw // 2 + 3, cy - th // 2 + 3 - bbox[1]),
              text, font=font, fill=(80, 60, 10))
    # Текст
    draw.text((cx - tw // 2, cy - th // 2 - bbox[1]),
              text, font=font, fill=(255, 240, 150))

    # Угловые звёзды
    def small_star(x, y, r):
        pts = []
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r // 2
            pts.append((x + rad * math.cos(a), y - rad * math.sin(a)))
        draw.polygon(pts, fill=(255, 200, 50))

    small_star(30, 30, 12)
    small_star(size - 30, 30, 12)
    small_star(30, size - 30, 12)
    small_star(size - 30, size - 30, 12)

    path = os.path.join(OUTPUT_DIR, "avatar_rpg_guild.png")
    img.save(path)
    print(f"[✓] RPG Guild Icon: {path}")
    return path


# ── 5. Магические символы ─────────────────────────────────────────────────────

def generate_magic_sigil(size: int = 256) -> str:
    """
    Магический символ:
    - Тёмный фон
    - Пентаграмма / магический круг
    - Светящиеся руны по окружности
    """
    img = Image.new("RGB", (size, size), (8, 5, 20))
    draw = ImageDraw.Draw(img)

    cx, cy, r = size // 2, size // 2, size // 2 - 15

    # Внешний круг (несколько слоёв для «свечения»)
    for glow in range(6, 0, -1):
        alpha_r = int(150 * (1 - glow / 7))
        draw.ellipse([cx - r - glow, cy - r - glow,
                      cx + r + glow, cy + r + glow],
                     outline=(alpha_r, 0, alpha_r + 50), width=1)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                 outline=(180, 0, 220), width=2)

    # Внутренний круг
    r2 = int(r * 0.75)
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2],
                 outline=(120, 0, 180), width=1)

    # Пентаграмма
    def penta_point(i, radius):
        a = math.pi / 2 + i * 2 * math.pi / 5
        return (cx + radius * math.cos(a), cy - radius * math.sin(a))

    star_pts = [penta_point(i, r2) for i in range(5)]
    # Соединяем через одну вершину (пентаграмма)
    order = [0, 2, 4, 1, 3, 0]
    for i in range(len(order) - 1):
        draw.line([star_pts[order[i]], star_pts[order[i + 1]]],
                  fill=(200, 50, 255), width=2)

    # «Руны» по окружности (простые символы)
    rune_chars = "ᚠᚢᚦᚨᚱᚲᚷᚹᚺ"
    rune_font = get_font(16)
    for i, ch in enumerate(rune_chars):
        a = i * 2 * math.pi / len(rune_chars) - math.pi / 2
        rx = cx + (r - 12) * math.cos(a)
        ry = cy - (r - 12) * math.sin(a)
        draw.text((rx - 5, ry - 8), ch, font=rune_font, fill=(200, 100, 255))

    # Центральный глаз
    draw.ellipse([cx - 20, cy - 10, cx + 20, cy + 10],
                 fill=(100, 0, 150), outline=(220, 80, 255), width=2)
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(0, 0, 20))
    draw.ellipse([cx - 3, cy - 5, cx + 1, cy - 1], fill=(255, 255, 255))

    path = os.path.join(OUTPUT_DIR, "avatar_magic_sigil.png")
    img.save(path)
    print(f"[✓] Магический символ: {path}")
    return path


# ── Запуск ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Генератор аватарок ===")
    generate_basic_avatar("АБ", shape="circle")
    generate_basic_avatar("ИВ", shape="hexagon")
    generate_cyberpunk_avatar("CY")
    generate_pixel_avatar("PX")
    generate_rpg_guild_icon("D")
    generate_magic_sigil()
    print("Все аватары сгенерированы!")