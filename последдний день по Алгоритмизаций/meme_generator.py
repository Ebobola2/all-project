"""
Часть 1.1 — Мем-генератор
Генерация мемов с текстом, демотиваторов, deep fried эффекта
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import random
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output', 'memes')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Шаблоны фраз ──────────────────────────────────────────────────────────────
TOP_PHRASES = [
    "КОГДА ПРЕПОД ГОВОРИТ",
    "Я В НАЧАЛЕ СЕМЕСТРА",
    "ТЫ В ПЯТНИЦУ ВЕЧЕРОМ",
    "МОЙ КОД ВО ВРЕМЯ ДЕБАГА",
    "КОГДА НАКОНЕЦ ЗАПУСТИЛОСЬ",
]
BOTTOM_PHRASES = [
    "ВСЁ БУДЕТ ОК",
    "А ПОТОМ ВСЫЛАЕТ ДЕДЛАЙН",
    "КОФЕ РЕШИТ ВСЁ",
    "ЭТО ФИЧА, НЕ БАГ",
    "ПРОСТО ПЕРЕЗАПУСТИ",
]

# ── Вспомогательные функции ───────────────────────────────────────────────────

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


def draw_text_with_outline(draw: ImageDraw.ImageDraw,
                           text: str,
                           position: tuple,
                           font,
                           fill=(255, 255, 255),
                           outline=(0, 0, 0),
                           stroke_width: int = 3):
    """Рисует текст с чёрной обводкой (стиль интернет-мемов)."""
    x, y = position
    # Обводка: рисуем текст со смещением во все стороны
    for dx in range(-stroke_width, stroke_width + 1):
        for dy in range(-stroke_width, stroke_width + 1):
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=outline)
    # Основной текст
    draw.text((x, y), text, font=font, fill=fill)


def add_meme_text(img: Image.Image,
                  top_text: str = "",
                  bottom_text: str = "") -> Image.Image:
    """Добавляет верхний и нижний текст по центру изображения."""
    img = img.convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size

    font_size = max(30, w // 12)
    font = get_font(font_size)

    def center_x(text, fnt):
        bbox = draw.textbbox((0, 0), text, font=fnt)
        tw = bbox[2] - bbox[0]
        return (w - tw) // 2

    margin = h // 20

    if top_text:
        x = center_x(top_text, font)
        draw_text_with_outline(draw, top_text.upper(), (x, margin), font)

    if bottom_text:
        bbox = draw.textbbox((0, 0), bottom_text.upper(), font=font)
        th = bbox[3] - bbox[1]
        x = center_x(bottom_text.upper(), font)
        y = h - th - margin
        draw_text_with_outline(draw, bottom_text.upper(), (x, y), font)

    return img


# ── Стиль 1: Базовый мем ─────────────────────────────────────────────────────

def generate_base_meme(top: str = None, bottom: str = None) -> str:
    """Создаёт мем с цветным фоном и текстом."""
    top = top or random.choice(TOP_PHRASES)
    bottom = bottom or random.choice(BOTTOM_PHRASES)

    # Генерируем «базовое» изображение — яркий однотонный фон с рожицей
    w, h = 600, 450
    bg_color = random.choice([
        (70, 130, 180), (220, 80, 60), (60, 160, 90), (200, 150, 30)
    ])
    img = Image.new("RGB", (w, h), bg_color)
    draw = ImageDraw.Draw(img)

    # Рисуем простое «лицо»
    cx, cy, r = w // 2, h // 2, 100
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 220, 100), outline=(0, 0, 0), width=4)
    # Глаза
    for ex in [cx - 35, cx + 35]:
        draw.ellipse([ex - 12, cy - 30 - 12, ex + 12, cy - 30 + 12],
                     fill=(30, 30, 30))
    # Улыбка
    draw.arc([cx - 50, cy - 10, cx + 50, cy + 50], start=10, end=170,
             fill=(30, 30, 30), width=5)

    img = add_meme_text(img, top, bottom)
    path = os.path.join(OUTPUT_DIR, "base_meme.png")
    img.save(path)
    print(f"[✓] Базовый мем сохранён: {path}")
    return path


# ── Стиль 2: Deep Fried мем ──────────────────────────────────────────────────

def deep_fry(img: Image.Image) -> Image.Image:
    """
    Deep fried эффект:
    1. Увеличиваем контраст и насыщенность до предела
    2. Добавляем JPEG-артефакты (многократное пересохранение)
    3. Повышаем резкость
    """
    import io

    # Контраст ×3, яркость ×1.4, насыщенность ×5, резкость ×6
    img = ImageEnhance.Contrast(img).enhance(3.0)
    img = ImageEnhance.Brightness(img).enhance(1.4)
    img = ImageEnhance.Color(img).enhance(5.0)
    img = ImageEnhance.Sharpness(img).enhance(6.0)

    # JPEG-артефакты: несколько итераций сохранения с низким качеством
    for quality in [15, 10, 8]:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        buf.seek(0)
        img = Image.open(buf).copy()

    # Финальный контраст
    img = ImageEnhance.Contrast(img).enhance(2.0)
    return img


def generate_deep_fried_meme() -> str:
    """Создаёт deep fried мем."""
    w, h = 600, 450
    img = Image.new("RGB", (w, h), (255, 200, 50))
    draw = ImageDraw.Draw(img)

    # Красный круг — «виноватый» объект
    draw.ellipse([150, 100, 450, 350], fill=(255, 80, 80), outline=(200, 0, 0), width=8)
    font = get_font(60)
    draw.text((220, 185), "💀", font=font, fill=(255, 255, 255))

    img = add_meme_text(img, "МОЙ КОД", "ВО ВРЕМЯ ПРЕЗЕНТАЦИИ")
    img = deep_fry(img)

    path = os.path.join(OUTPUT_DIR, "deep_fried_meme.jpg")
    img.save(path)
    print(f"[✓] Deep fried мем сохранён: {path}")
    return path


# ── Стиль 3: Демотиватор ─────────────────────────────────────────────────────

def generate_demotivator(title: str = "ПРОГРАММИРОВАНИЕ",
                         subtitle: str = "Когда баг исчез сам по себе и ты не знаешь почему") -> str:
    """
    Демотиватор в стиле русских форумов:
    — Чёрный фон
    — Изображение в белой рамке с внешней чёрной рамкой
    — Текст под картинкой
    """
    inner_w, inner_h = 480, 320
    border_outer = 6
    border_inner = 3
    gap = 8
    text_area_h = 130
    padding = 40

    total_w = inner_w + 2 * (border_outer + gap + border_inner) + 2 * padding
    total_h = inner_h + 2 * (border_outer + gap + border_inner) + text_area_h + 2 * padding

    canvas = Image.new("RGB", (total_w, total_h), (0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Создаём «внутреннее» изображение (синий градиент с фигурой)
    inner_img = Image.new("RGB", (inner_w, inner_h), (10, 20, 60))
    id_ = ImageDraw.Draw(inner_img)
    # Простой прямоугольник + крест — символ «ошибки»
    id_.rectangle([80, 60, 400, 260], outline=(200, 50, 50), width=5)
    id_.line([80, 60, 400, 260], fill=(200, 50, 50), width=5)
    id_.line([80, 260, 400, 60], fill=(200, 50, 50), width=5)
    font_big = get_font(48)
    id_.text((inner_w // 2 - 30, inner_h // 2 - 30), "✗", font=font_big, fill=(255, 80, 80))

    # Позиция внутреннего изображения
    ix = padding + border_outer + gap + border_inner
    iy = padding + border_outer + gap + border_inner

    # Внешняя белая рамка
    draw.rectangle(
        [ix - border_inner - gap - border_outer,
         iy - border_inner - gap - border_outer,
         ix + inner_w + border_inner + gap + border_outer - 1,
         iy + inner_h + border_inner + gap + border_outer - 1],
        outline=(255, 255, 255), width=border_outer
    )
    # Внутренняя белая рамка
    draw.rectangle(
        [ix - border_inner, iy - border_inner,
         ix + inner_w + border_inner - 1, iy + inner_h + border_inner - 1],
        outline=(255, 255, 255), width=border_inner
    )
    # Вставляем изображение
    canvas.paste(inner_img, (ix, iy))

    # Заголовок (большой белый текст)
    title_font = get_font(42)
    sub_font = get_font(22)

    ty = iy + inner_h + gap * 3 + border_inner + border_outer

    # Центрируем заголовок
    tb = draw.textbbox((0, 0), title, font=title_font)
    tx = (total_w - (tb[2] - tb[0])) // 2
    draw.text((tx, ty), title, font=title_font, fill=(255, 255, 255))

    # Подзаголовок (серый курсив)
    ty2 = ty + (tb[3] - tb[1]) + 12
    sb = draw.textbbox((0, 0), subtitle, font=sub_font)
    sx = (total_w - (sb[2] - sb[0])) // 2
    draw.text((sx, ty2), subtitle, font=sub_font, fill=(180, 180, 180))

    path = os.path.join(OUTPUT_DIR, "demotivator.png")
    canvas.save(path)
    print(f"[✓] Демотиватор сохранён: {path}")
    return path


# ── Стиль 4: Мем с эмодзи-стикером ──────────────────────────────────────────

def generate_emoji_meme() -> str:
    """
    Создаёт мем с «наклеенными» эмодзи/символами поверх изображения.
    Так как PIL не всегда рендерит цветные эмодзи,
    рисуем символьные стикеры через геометрию.
    """
    w, h = 600, 450
    img = Image.new("RGB", (w, h), (30, 30, 60))
    draw = ImageDraw.Draw(img)

    # Фон — тёмный с «пузырями»
    for _ in range(15):
        rx = random.randint(0, w)
        ry = random.randint(0, h)
        rr = random.randint(20, 80)
        rc = (random.randint(40, 100), random.randint(40, 100), random.randint(80, 160))
        draw.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=rc)

    # «Стикер» — жёлтый смайл
    def draw_smile_sticker(cx, cy, r):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 220, 50), outline=(200, 160, 0), width=3)
        draw.ellipse([cx - r // 3 - 6, cy - r // 4 - 6,
                      cx - r // 3 + 6, cy - r // 4 + 6], fill=(50, 30, 0))
        draw.ellipse([cx + r // 3 - 6, cy - r // 4 - 6,
                      cx + r // 3 + 6, cy - r // 4 + 6], fill=(50, 30, 0))
        draw.arc([cx - r // 2, cy, cx + r // 2, cy + r // 2],
                 start=10, end=170, fill=(50, 30, 0), width=4)

    draw_smile_sticker(300, 200, 90)

    # Звёздочка-стикер
    def draw_star(cx, cy, r, color):
        import math
        points = []
        for i in range(10):
            angle = math.pi / 2 + i * math.pi / 5
            radius = r if i % 2 == 0 else r // 2
            points.append((cx + radius * math.cos(angle),
                            cy - radius * math.sin(angle)))
        draw.polygon(points, fill=color, outline=(200, 160, 0))

    draw_star(100, 100, 40, (255, 230, 50))
    draw_star(500, 350, 35, (255, 200, 50))
    draw_star(480, 80, 25, (255, 240, 80))

    img = add_meme_text(img, "КОГДА СДАЛ ВСЕ РАБОТЫ", "В ПОСЛЕДНИЙ ДЕНЬ 🌟")

    path = os.path.join(OUTPUT_DIR, "emoji_meme.png")
    img.save(path)
    print(f"[✓] Emoji-мем сохранён: {path}")
    return path


# ── Запуск ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Мем-генератор ===")
    generate_base_meme()
    generate_deep_fried_meme()
    generate_demotivator()
    generate_emoji_meme()
    print("Все мемы сгенерированы!")