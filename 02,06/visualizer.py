# visualizer.py — визуализация данных о мотоциклах
"""
Создаёт 4 графика и сохраняет их в output/:
  bar_chart.png       — топ-5 категорий по количеству моделей
  pie_chart.png       — доля категорий
  bar_mean_cc.png     — средний объём двигателя по категории
  scatter_year_cc.png — корреляция год выпуска ↔ объём двигателя
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pandas as pd
import os

from config import OUTPUT_DIR, SOURCE_NAME

# ── Единый стиль ─────────────────────────────────────────────
plt.rcParams.update({
    'font.family':       'DejaVu Sans',
    'font.size':         11,
    'figure.dpi':        120,
    'axes.spines.top':   False,
    'axes.spines.right': False,
})

COLORS = [
    '#0E7490', '#06B6D4', '#22D3EE', '#67E8F9', '#A5F3FC',
    '#4338CA', '#6366F1', '#818CF8', '#A5B4FC', '#C7D2FE',
]


# ─────────────────────────────────────────────────────────────
def plot_bar_top_categories(top_cats: pd.Series,
                             title: str = None) -> str:
    """
    Горизонтальная столбчатая диаграмма: топ-5 категорий
    по количеству моделей мотоциклов.

    Args:
        top_cats: pd.Series (category → count).
        title:    заголовок графика (опционально).

    Returns:
        Путь к сохранённому PNG-файлу.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(top_cats.index, top_cats.values,
                   color=COLORS[:len(top_cats)], edgecolor='white', height=0.6)

    # Числа на барах
    for bar in bars:
        ax.text(bar.get_width() + 0.2,
                bar.get_y() + bar.get_height() / 2,
                str(int(bar.get_width())),
                va='center', ha='left', fontsize=10)

    ax.set_xlabel('Количество моделей')
    ax.set_title(title or f'Топ-5 категорий по числу моделей — {SOURCE_NAME}', pad=15)
    ax.invert_yaxis()
    ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'bar_chart.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────
def plot_pie_categories(top_cats: pd.Series) -> str:
    """
    Круговая диаграмма долей категорий мотоциклов.

    Args:
        top_cats: pd.Series (category → count) — топ-N категорий.

    Returns:
        Путь к сохранённому PNG-файлу.
    """
    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(
        top_cats.values,
        labels=top_cats.index,
        autopct='%1.1f%%',
        colors=COLORS[:len(top_cats)],
        startangle=140,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        pctdistance=0.8,
    )
    for t in autotexts:
        t.set_fontsize(10)
        t.set_fontweight('bold')

    ax.set_title(f'Доля категорий мотоциклов — {SOURCE_NAME}', pad=20)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'pie_chart.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────
def plot_bar_mean_cc(mean_cc: pd.Series, top_n: int = 8) -> str:
    """
    Горизонтальный bar chart: средний объём двигателя (cc)
    по категории мотоцикла (топ-N категорий).

    Args:
        mean_cc: pd.Series (category → mean engine_cc).
        top_n:   сколько категорий показывать.

    Returns:
        Путь к сохранённому PNG-файлу.
    """
    data = mean_cc.head(top_n)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(data.index, data.values,
                   color=COLORS[:len(data)], edgecolor='white', height=0.6)

    for bar in bars:
        ax.text(bar.get_width() + 5,
                bar.get_y() + bar.get_height() / 2,
                f'{bar.get_width():,.0f} cc',
                va='center', ha='left', fontsize=9)

    ax.set_xlabel('Средний объём двигателя (cc)')
    ax.set_title(f'Средний объём двигателя по категории (топ-{top_n}) — {SOURCE_NAME}', pad=15)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'bar_mean_cc.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────
def plot_scatter_year_cc(df: pd.DataFrame) -> str:
    """
    Scatter plot: год выпуска (ось X) ↔ объём двигателя в cc (ось Y).
    Позволяет визуально оценить тренд роста/снижения объёмов двигателей.

    Args:
        df: полный DataFrame с колонками 'year' и 'engine_cc'.

    Returns:
        Путь к сохранённому PNG-файлу.
    """
    clean = df.dropna(subset=['year', 'engine_cc'])
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(clean['year'], clean['engine_cc'],
               alpha=0.5, color=COLORS[0],
               edgecolors='white', linewidth=0.4, s=55)

    ax.set_xlabel('Год выпуска')
    ax.set_ylabel('Объём двигателя (cc)')
    ax.set_title(f'Год выпуска ↔ объём двигателя — {SOURCE_NAME}', pad=15)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'scatter_year_cc.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────
def run_visualizer(results: dict) -> list[str]:
    """
    Запустить все четыре визуализации.

    Args:
        results: словарь из analyzer.run_analysis()
                 (ключи: df, top_cats, mean_cc, …).

    Returns:
        Список путей к сохранённым PNG-файлам.
    """
    paths = []
    paths.append(plot_bar_top_categories(results['top_cats']))
    paths.append(plot_pie_categories(results['top_cats']))
    paths.append(plot_bar_mean_cc(results['mean_cc']))
    paths.append(plot_scatter_year_cc(results['df']))
    print(f'\n[✓] Все графики сохранены: {paths}')
    return paths


# ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    from analyzer import run_analysis
    results = run_analysis()
    run_visualizer(results)
