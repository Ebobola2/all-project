# config.py — настройки для motorcycle-specs.net
import os

# ── Источник ─────────────────────────────────────────────────
SOURCE_NAME = 'Motorcycle Specs & Data'
BASE_URL    = 'https://www.motorcycle-specs.net/'
# Страница с мотоциклами одного бренда (Honda — первый в алфавите)
BRAND_URL_1 = 'https://www.motorcycle-specs.net/make/honda'
BRAND_URL_2 = 'https://www.motorcycle-specs.net/make/ducati'

# ── Пути к файлам ─────────────────────────────────────────────
DATA_DIR   = os.path.join(os.path.dirname(__file__), 'data')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
SNAPSHOT_1 = os.path.join(DATA_DIR, 'snapshot_1.csv')   # Honda
SNAPSHOT_2 = os.path.join(DATA_DIR, 'snapshot_2.csv')   # Yamaha

# ── HTTP-настройки ────────────────────────────────────────────
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/124.0 Safari/537.36'
    ),
    'Accept-Language': 'en-US,en;q=0.9',
}
REQUEST_DELAY = 1.5   # секунд между запросами
TIMEOUT       = 15    # таймаут одного запроса, сек

# ── Поля CSV ──────────────────────────────────────────────────
# Собираемые поля для каждого мотоцикла:
#   model      — название модели
#   year       — год выпуска (числовой)
#   engine_cc  — объём двигателя в см³ (числовой)
#   category   — тип мотоцикла (Sport, Cruiser, Naked…)
#   make       — бренд (Honda / Yamaha)
#   scraped_at — метка времени
CSV_FIELDS = ['make', 'model', 'year', 'engine_cc', 'category', 'scraped_at']

os.makedirs(DATA_DIR,   exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
