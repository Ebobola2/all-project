# comparator.py — сравнение двух срезов данных
"""
Срез 1: мотоциклы Honda  → data/snapshot_1.csv
Срез 2: мотоциклы Ducati → data/snapshot_2.csv

Сравниваем:
  • распределение по категориям
  • статистику объёма двигателя (engine_cc)
  • топ-5 категорий: что вошло/выбыло
"""

import pandas as pd
import matplotlib.pyplot as plt
import os

from config import SNAPSHOT_1, SNAPSHOT_2, OUTPUT_DIR, SOURCE_NAME

COLORS = ['#0E7490', '#059669']   # срез 1 — синий, срез 2 — зелёный


# ─────────────────────────────────────────────────────────────
def load_both(path1: str = SNAPSHOT_1,
              path2: str = SNAPSHOT_2) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Загрузить оба среза и добавить метки источников.

    Args:
        path1: путь к CSV первого среза (Honda).
        path2: путь к CSV второго среза (Ducati).

    Returns:
        Кортеж (df1, df2) — DataFrame для каждого среза.
    """
    df1 = pd.read_csv(path1)
    df2 = pd.read_csv(path2)
    df1['snapshot'] = 'Honda'
    df2['snapshot'] = 'Ducati'

    # Нормализация числовых полей
    for df in (df1, df2):
        df['engine_cc'] = pd.to_numeric(df['engine_cc'], errors='coerce')
        df['year']      = pd.to_numeric(df['year'],      errors='coerce')

    print(f'[i] Honda: {len(df1)} строк  │  Ducati: {len(df2)} строк')
    return df1, df2


# ─────────────────────────────────────────────────────────────
def compare_top_categories(df1: pd.DataFrame, df2: pd.DataFrame,
                            cat_col: str = 'category',
                            n: int = 5) -> dict:
    """
    Сравнить топ-N категорий между двумя срезами.

    Args:
        df1:     DataFrame первого среза.
        df2:     DataFrame второго среза.
        cat_col: колонка-категория.
        n:       сколько топ-категорий сравнивать.

    Returns:
        Словарь с ключами 'stayed', 'new', 'dropped'.
    """
    top1 = set(df1[cat_col].value_counts().head(n).index)
    top2 = set(df2[cat_col].value_counts().head(n).index)

    stayed  = top1 & top2
    new_in2 = top2 - top1
    dropped = top1 - top2

    print(f'\n=== Сравнение топ-{n} по «{cat_col}» ===')
    print(f'  Общие категории:           {stayed}')
    print(f'  Только у Ducati (новые):   {new_in2}')
    print(f'  Только у Honda (выбыли):   {dropped}')
    return {'stayed': stayed, 'new': new_in2, 'dropped': dropped}


# ─────────────────────────────────────────────────────────────
def compare_numeric(df1: pd.DataFrame, df2: pd.DataFrame,
                    col: str = 'engine_cc') -> pd.DataFrame:
    """
    Сравнить описательную статистику числового поля между срезами.

    Args:
        df1: DataFrame первого среза.
        df2: DataFrame второго среза.
        col: числовая колонка для сравнения.

    Returns:
        DataFrame со статистиками обоих срезов рядом.
    """
    stats = pd.DataFrame({
        'Honda':  df1[col].describe().round(1),
        'Ducati': df2[col].describe().round(1),
    })
    print(f'\n=== Сравнение «{col}»: Honda vs Ducati ===')
    print(stats.to_string())
    return stats


# ─────────────────────────────────────────────────────────────
def plot_comparison_bar(df1: pd.DataFrame, df2: pd.DataFrame,
                        cat_col: str = 'category',
                        n: int = 5) -> str:
    """
    Grouped bar chart: топ-N категорий Honda vs Ducati.

    Args:
        df1:     DataFrame первого среза (Honda).
        df2:     DataFrame второго среза (Ducati).
        cat_col: колонка-категория.
        n:       сколько категорий показывать.

    Returns:
        Путь к сохранённому PNG-файлу.
    """
    # Берём топ-N по общему числу моделей в обоих срезах
    top_cats = (pd.concat([df1, df2])[cat_col]
                .value_counts().head(n).index.tolist())

    counts1 = [df1[df1[cat_col] == c].shape[0] for c in top_cats]
    counts2 = [df2[df2[cat_col] == c].shape[0] for c in top_cats]

    x = range(len(top_cats))
    w = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))
    b1 = ax.bar([i - w / 2 for i in x], counts1, w,
                label='Honda', color=COLORS[0], edgecolor='white')
    b2 = ax.bar([i + w / 2 for i in x], counts2, w,
                label='Ducati', color=COLORS[1], edgecolor='white')

    # Подписи значений
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        if h > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.15,
                    str(int(h)), ha='center', va='bottom', fontsize=9)

    ax.set_xticks(list(x))
    ax.set_xticklabels(top_cats, rotation=15, ha='right')
    ax.set_ylabel('Количество моделей')
    ax.set_title(
        f'Топ-{n} категорий: Honda vs Ducati — {SOURCE_NAME}', pad=15
    )
    ax.legend()
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'comparison.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────
def run_comparison() -> tuple[dict, pd.DataFrame]:
    """
    Запустить полный сравнительный анализ Honda vs Ducati.

    Returns:
        Кортеж (diff, num_stats):
          diff       — словарь с изменениями топ-категорий,
          num_stats  — DataFrame со сравнительной статистикой engine_cc.
    """
    df1, df2 = load_both()
    diff      = compare_top_categories(df1, df2)
    num_stats = compare_numeric(df1, df2, 'engine_cc')
    plot_comparison_bar(df1, df2)
    return diff, num_stats


# ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    # Для второго среза сначала запустите:
    #   python scraper.py  (поменяйте BRAND_URL_1 на BRAND_URL_2 и SNAPSHOT_1 на SNAPSHOT_2)
    # или измените config.py перед запуском comparator.py
    diff, stats = run_comparison()
