# config.py — F1 Аналитический дашборд · Тёмная / Ночная тема
import matplotlib.pyplot as plt

# ── Данные ───────────────────────────────────────────────────────────────────
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(_BASE, 'data', 'f1_data.csv')
DATE_COL   = 'date'
DATE_FMT   = '%Y-%m-%d'

# Четыре числовые колонки для RadioButtons
NUMERIC_COLS = {
    '🏎  Время круга (с)':    'lap_time',
    '💨  Макс. скорость (км/ч)': 'top_speed',
    '🔴  Износ шин (%/круг)':  'tire_degradation',
    '⏱  Пит-стоп (с)':       'pit_stop_duration',
}
DEFAULT_COL = 'lap_time'

# ── Оформление: Тёмная / Ночная тема ─────────────────────────────────────────
STYLE   = 'dark_background'

# F1 фирменная палитра на тёмном фоне
PALETTE = [
    '#00D2BE',   # F1 циан — основной
    '#FF1801',   # F1 красный — акцент
    '#B08FFF',   # фиолетовый — scatter/гисто
    '#FFD700',   # золотой — аннотации/тренд
    '#FF6B35',   # оранжевый — max/min маркеры
]

TITLE    = '🏁  F1 PERFORMANCE ANALYTICS  🏁'
FIG_SIZE = (17, 9)

# ── Параметры графиков ────────────────────────────────────────────────────────
HIST_BINS     = 20
SCATTER_ALPHA = 0.7
PIE_BINS      = 4