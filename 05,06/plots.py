# plots.py — четыре функции отрисовки графиков для F1 дашборда
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from config import PALETTE, HIST_BINS, SCATTER_ALPHA, PIE_BINS, DATE_COL


def clear_axes(axes: list) -> None:
    """Очистить список Axes перед перерисовкой."""
    for ax in axes:
        ax.cla()


# ── График 1: Линейный ──────────────────────────────────────────────────────
def plot_line(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Линейный график col по дате.
    Добавляет скользящее среднее (7 точек) и аннотацию максимума.
    Использует тёмную F1-палитру с циановым цветом.
    """
    if df.empty or col not in df.columns:
        ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                transform=ax.transAxes, color='white', fontsize=12)
        return

    # Фоновая линия значений
    ax.plot(df[DATE_COL], df[col],
            color=PALETTE[0], alpha=0.35, linewidth=1.2, label='Значения')

    # Скользящее среднее
    window = min(7, len(df))
    rolling = df[col].rolling(window, min_periods=1).mean()
    ax.plot(df[DATE_COL], rolling,
            color=PALETTE[0], linewidth=2.5, label=f'Среднее ({window})')

    # Заливка под кривой
    ax.fill_between(df[DATE_COL], df[col], alpha=0.08, color=PALETTE[0])

    # Форматирование
    ax.set_title(f'Динамика: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=11)
    ax.set_xlabel('')
    ax.set_ylabel(label, color=PALETTE[0], fontsize=9)
    ax.legend(loc='upper left', fontsize=8, framealpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.tick_params(axis='x', rotation=30, labelsize=8)
    ax.tick_params(colors='#AAAAAA')
    ax.spines['bottom'].set_color('#444444')
    ax.spines['left'].set_color('#444444')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Аннотация: максимум
    if df[col].notna().any():
        idx_max = df[col].idxmax()
        ax.annotate(
            f'max={df.loc[idx_max, col]:.2f}',
            xy=(df.loc[idx_max, DATE_COL], df.loc[idx_max, col]),
            xytext=(10, -18), textcoords='offset points',
            fontsize=8, color=PALETTE[4],
            arrowprops=dict(arrowstyle='->', color=PALETTE[4], lw=1.2)
        )


# ── График 2: Гистограмма ─────────────────────────────────────────────────────
def plot_histogram(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Гистограмма распределения col.
    Добавляет вертикальные линии mean и median на тёмном фоне.
    """
    data = df[col].dropna()
    if data.empty:
        return

    n, bins, patches = ax.hist(
        data, bins=HIST_BINS,
        color=PALETTE[2], edgecolor='#1a1a2e',
        linewidth=0.5, alpha=0.85
    )

    # Градиент по высоте столбца
    max_n = n.max() if n.max() > 0 else 1
    for patch, height in zip(patches, n):
        patch.set_alpha(0.5 + 0.5 * height / max_n)

    mean_val   = data.mean()
    median_val = data.median()

    ax.axvline(mean_val,   color=PALETTE[4], linewidth=2,
               linestyle='--', label=f'mean={mean_val:.2f}')
    ax.axvline(median_val, color=PALETTE[3], linewidth=2,
               linestyle=':',  label=f'median={median_val:.2f}')

    ax.set_title(f'Распределение: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=11)
    ax.set_xlabel(label, color='#AAAAAA', fontsize=9)
    ax.set_ylabel('Частота', color='#AAAAAA', fontsize=9)
    ax.legend(fontsize=8, framealpha=0.3)
    ax.tick_params(colors='#AAAAAA')
    ax.spines['bottom'].set_color('#444444')
    ax.spines['left'].set_color('#444444')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)


# ── График 3: Scatter plot ────────────────────────────────────────────────────
def plot_scatter(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Scatter plot col по времени.
    Цвет точек отражает относительную величину (plasma colormap).
    Добавляет линию тренда.
    """
    data = df[col].dropna()
    if data.empty:
        return

    normed = (data - data.min()) / (data.max() - data.min() + 1e-9)
    ax.scatter(
        range(len(data)), data.values,
        c=normed, cmap='plasma',
        alpha=SCATTER_ALPHA, s=22,
        edgecolors='none',
    )

    # Линия тренда (полином 1-й степени)
    z     = np.polyfit(range(len(data)), data.values, 1)
    trend = np.poly1d(z)(range(len(data)))
    ax.plot(range(len(data)), trend,
            color=PALETTE[3], linewidth=2,
            linestyle='--', label=f'Тренд (k={z[0]:+.3f})')

    ax.set_title(f'Разброс + тренд: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=11)
    ax.set_xlabel('Гонка №', color='#AAAAAA', fontsize=9)
    ax.set_ylabel(label, color='#AAAAAA', fontsize=9)
    ax.legend(fontsize=8, framealpha=0.3)
    ax.tick_params(colors='#AAAAAA')
    ax.spines['bottom'].set_color('#444444')
    ax.spines['left'].set_color('#444444')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)


# ── График 4: Pie chart ───────────────────────────────────────────────────────
def plot_pie(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Pie chart распределения по квантилям.
    Разбивает значения на PIE_BINS диапазонов.
    """
    data = df[col].dropna()
    if data.empty:
        return

    try:
        cats = pd.qcut(data, q=PIE_BINS, duplicates='drop')
    except ValueError:
        cats = pd.cut(data, bins=PIE_BINS)

    counts = cats.value_counts().sort_index()
    labels = [str(i).replace('(', '').replace(']', '').replace(', ', '–')
              for i in counts.index]

    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=labels,
        autopct='%1.1f%%',
        colors=PALETTE[:len(counts)],
        startangle=90,
        wedgeprops={'edgecolor': '#0d0d1a', 'linewidth': 2.5},
        pctdistance=0.72,
    )
    for t in texts:
        t.set_fontsize(7)
        t.set_color('#CCCCCC')
    for at in autotexts:
        at.set_fontsize(8)
        at.set_fontweight('bold')
        at.set_color('white')

    ax.set_title(f'Квантильные доли: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=11)
