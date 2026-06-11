"""
Часть 2.4 — Цветовые фильтры (попиксельная обработка)
Все фильтры реализованы через ручной обход пикселей:
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]

Фильтры: оттенки серого, инверсия, сепия
"""

from PIL import Image
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output', 'filters')
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_source_image(size: tuple = (400, 400)) -> Image.Image:
    """
    Создаём тестовое изображение: цветной градиент с геометрией.
    (В реальном проекте можно заменить на Image.open('фото.jpg'))
    """
    from PIL import ImageDraw
    img = Image.new("RGB", size)
    pixels = img.load()

    w, h = size

    # Горизонтальный градиент (красный → синий)
    for x in range(w):
        for y in range(h):
            r = int(255 * x / w)
            g = int(180 * y / h)
            b = int(255 * (1 - x / w))
            pixels[x, y] = (r, g, b)

    # Добавляем несколько цветных кругов
    draw = ImageDraw.Draw(img)
    draw.ellipse([50, 50, 180, 180], fill=(255, 220, 0))
    draw.ellipse([220, 100, 380, 260], fill=(0, 200, 100))
    draw.ellipse([100, 220, 300, 380], fill=(200, 50, 200))
    draw.rectangle([10, 10, 70, 70], fill=(255, 80, 0))

    return img


# ── Фильтр 1: Оттенки серого ─────────────────────────────────────────────────

def apply_grayscale(img: Image.Image) -> Image.Image:
    """
    Перевод в оттенки серого — формула яркости (luminance):
        Y = 0.299·R + 0.587·G + 0.114·B

    Коэффициенты отражают чувствительность человеческого глаза к цветам:
    зелёный воспринимается ярче всего, синий — слабее.
    Результат записывается во все три канала (R=G=B=Y).
    """
    img = img.convert("RGB")
    result = Image.new("RGB", img.size)
    pixels_in = img.load()
    pixels_out = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = pixels_in[x, y]
            # Формула luminance (взвешенное среднее)
            gray = int(0.299 * r + 0.587 * g + 0.114 * b)
            pixels_out[x, y] = (gray, gray, gray)

    return result


# ── Фильтр 2: Инверсия ───────────────────────────────────────────────────────

def apply_invert(img: Image.Image) -> Image.Image:
    """
    Инверсия цветов (негатив):
        R' = 255 - R
        G' = 255 - G
        B' = 255 - B

    Почему 255?
    Значения RGB хранятся в диапазоне [0, 255] (8 бит на канал).
    255 — максимальное значение. Инверсия «зеркалит» каждый канал
    относительно середины (127.5).
    Чёрный (0,0,0)  →  Белый (255,255,255)
    Белый (255,255,255)  →  Чёрный (0,0,0)
    Красный (255,0,0)  →  Голубой (0,255,255)
    """
    img = img.convert("RGB")
    result = Image.new("RGB", img.size)
    pixels_in = img.load()
    pixels_out = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = pixels_in[x, y]
            pixels_out[x, y] = (255 - r, 255 - g, 255 - b)

    return result


# ── Фильтр 3: Сепия ──────────────────────────────────────────────────────────

def apply_sepia(img: Image.Image) -> Image.Image:
    """
    Эффект сепии — имитация старых фотографий.

    Алгоритм:
    1. Вычисляем яркость пикселя Y (как в grayscale)
    2. Применяем матрицу преобразования, которая добавляет тёплый
       коричнево-жёлтый оттенок:

        R' = Y * 1.08
        G' = Y * 0.85
        B' = Y * 0.66

    Почему такие коэффициенты?
    Они подобраны эмпирически, чтобы имитировать химический оттенок
    сульфида серебра — вещества, которое образовывалось на старых
    фотографиях при окислении. Красный канал усилен, синий ослаблен.

    Значения ограничиваются до 255 (min(255, ...)) потому, что умножение
    может дать результат > 255, а в 8-битном пространстве это переполнение
    (цвет «обернётся» к нулю). Ограничение (clamp) гарантирует корректность.
    """
    img = img.convert("RGB")
    result = Image.new("RGB", img.size)
    pixels_in = img.load()
    pixels_out = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = pixels_in[x, y]

            # Шаг 1: вычисляем яркость
            gray = 0.299 * r + 0.587 * g + 0.114 * b

            # Шаг 2: применяем матрицу сепии
            new_r = min(255, int(gray * 1.08))
            new_g = min(255, int(gray * 0.85))
            new_b = min(255, int(gray * 0.66))

            pixels_out[x, y] = (new_r, new_g, new_b)

    return result


# ── Фильтр 4 (бонус): Пиксельный эффект ─────────────────────────────────────

def apply_pixelate(img: Image.Image, block_size: int = 12) -> Image.Image:
    """
    Пикселизация: делим изображение на блоки и заливаем
    каждый блок средним цветом.
    """
    img = img.convert("RGB")
    result = img.copy()
    pixels = result.load()
    width, height = img.size

    for bx in range(0, width, block_size):
        for by in range(0, height, block_size):
            # Вычисляем средний цвет блока
            r_sum = g_sum = b_sum = count = 0
            for dx in range(block_size):
                for dy in range(block_size):
                    px, py = bx + dx, by + dy
                    if px < width and py < height:
                        sr, sg, sb = img.getpixel((px, py))
                        r_sum += sr
                        g_sum += sg
                        b_sum += sb
                        count += 1
            if count > 0:
                avg = (r_sum // count, g_sum // count, b_sum // count)
            else:
                avg = (0, 0, 0)
            # Заполняем блок средним цветом
            for dx in range(block_size):
                for dy in range(block_size):
                    px, py = bx + dx, by + dy
                    if px < width and py < height:
                        pixels[px, py] = avg

    return result


# ── Запуск всех фильтров ─────────────────────────────────────────────────────

def run_all_filters():
    print("=== Цветовые фильтры ===")
    source = load_source_image((400, 400))

    src_path = os.path.join(OUTPUT_DIR, "source.png")
    source.save(src_path)
    print(f"[✓] Исходное изображение: {src_path}")

    filters = [
        ("grayscale", apply_grayscale),
        ("invert",    apply_invert),
        ("sepia",     apply_sepia),
        ("pixelate",  lambda img: apply_pixelate(img, block_size=12)),
    ]

    for name, fn in filters:
        result = fn(source.copy())
        path = os.path.join(OUTPUT_DIR, f"filter_{name}.png")
        result.save(path)
        print(f"[✓] Фильтр '{name}': {path}")


if __name__ == "__main__":
    run_all_filters()
    print("Все фильтры применены!")
