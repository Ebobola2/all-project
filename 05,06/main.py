# main.py — F1 Performance Analytics Dashboard
# Тема: Тёмная / Ночная  |  Данные: Формула-1 (2018–2024)
# История: «Эволюция скорости: как F1 менялась за 7 сезонов?»

import matplotlib.pyplot as plt
from config import STYLE, FIG_SIZE, TITLE, DEFAULT_COL, NUMERIC_COLS
from data_loader import load_and_prepare
from plots import plot_line, plot_histogram, plot_scatter, plot_pie
from widgets_ctrl import setup_widgets

# ── 1. Тёмная тема ────────────────────────────────────────────────────────────
plt.style.use(STYLE)

# Дополнительная кастомизация тёмного стиля
plt.rcParams.update({
    'figure.facecolor':  '#0d0d1a',
    'axes.facecolor':    '#0d0d1a',
    'axes.edgecolor':    '#444444',
    'grid.color':        '#1e1e3a',
    'grid.linewidth':    0.5,
    'text.color':        'white',
    'xtick.color':       '#AAAAAA',
    'ytick.color':       '#AAAAAA',
    'font.family':       'DejaVu Sans',
})

# ── 2. Данные ──────────────────────────────────────────────────────────────────
df = load_and_prepare()

# ── 3. Figure с сеткой subplot'ов ─────────────────────────────────────────────
fig, axes = plt.subplots(
    nrows=2, ncols=2,
    figsize=FIG_SIZE,
    gridspec_kw={
        'hspace':  0.45,
        'wspace':  0.35,
        'bottom':  0.22,  # 22% снизу — место для виджетов
        'top':     0.88,
    },
)

fig.patch.set_facecolor('#0d0d1a')
fig.suptitle(TITLE, fontsize=14, fontweight='bold', y=0.99, color='white')

# Декоративная линия под заголовком
fig.add_artist(plt.matplotlib.lines.Line2D(
    [0.05, 0.95], [0.875, 0.875],
    transform=fig.transFigure,
    color='#00D2BE', linewidth=1.5, alpha=0.6
))

ax_line, ax_hist = axes[0]
ax_scat, ax_pie  = axes[1]
axes_dict = {'line': ax_line, 'hist': ax_hist, 'scat': ax_scat, 'pie': ax_pie}

# ── 4. Начальная отрисовка ─────────────────────────────────────────────────────
label = {v: k for k, v in NUMERIC_COLS.items()}[DEFAULT_COL]
plot_line      (ax_line, df, DEFAULT_COL, label)
plot_histogram (ax_hist, df, DEFAULT_COL, label)
plot_scatter   (ax_scat, df, DEFAULT_COL, label)
plot_pie       (ax_pie,  df, DEFAULT_COL, label)

# ── 5. Виджеты ─────────────────────────────────────────────────────────────────
# ВАЖНО: сохранить в переменную — иначе GC удалит виджеты!
widgets = setup_widgets(fig, axes_dict, df)

# ── 6. Показать ────────────────────────────────────────────────────────────────
plt.show()
