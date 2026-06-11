# analyzer.py — анализ данных о мотоциклах через pandas
"""
Исследовательские вопросы:
  1. Какие категории мотоциклов преобладают у бренда?
  2. Как распределяется объём двигателя по категориям?
  3. Есть ли связь между годом выпуска и объёмом двигателя?
"""

import pandas as pd
from config import SNAPSHOT_1


# ─────────────────────────────────────────────────────────────
def load_data(filepath: str) -> pd.DataFrame:
    """
    Загрузить CSV с данными о мотоциклах и выполнить базовую очистку.

    Args:
        filepath: путь к CSV-файлу.

    Returns:
        Очищенный DataFrame.
    """
    df = pd.read_csv(filepath)
    print(f'\n[i] Загружено {len(df)} строк, {len(df.columns)} колонок')
    print(f'[i] Колонки: {list(df.columns)}')
    print(f'[i] Пропущенные значения:\n{df.isnull().sum()}')

    # Очистка текстовых полей
    df['category'] = df['category'].fillna('Unknown').str.strip()
    df['model']    = df['model'].fillna('').str.strip()
    df['make']     = df['make'].fillna('Unknown').str.strip()

    # Числовые поля
    df['engine_cc'] = pd.to_numeric(df['engine_cc'], errors='coerce')
    df['year']      = pd.to_numeric(df['year'],      errors='coerce')

    # Убрать явно некорректные значения
    df = df[df['engine_cc'].isna() | (df['engine_cc'].between(50, 3000))]
    df = df[df['year'].isna()      | (df['year'].between(1960, 2030))]

    print(f'[i] После очистки: {len(df)} строк')
    return df.reset_index(drop=True)


# ─────────────────────────────────────────────────────────────
def top_by_category(df: pd.DataFrame, cat_col: str = 'category',
                    n: int = 5) -> pd.Series:
    """
    Топ-N категорий по количеству моделей.

    Args:
        df:      DataFrame с данными.
        cat_col: колонка для группировки.
        n:       сколько топ-записей показать.

    Returns:
        pd.Series с топ-N значениями.
    """
    top = df[cat_col].value_counts().head(n)
    print(f'\n=== Топ-{n} по полю «{cat_col}» ===')
    print(top.to_string())
    return top


# ─────────────────────────────────────────────────────────────
def mean_by_category(df: pd.DataFrame, cat_col: str = 'category',
                     num_col: str = 'engine_cc') -> pd.Series:
    """
    Среднее числового поля в разбивке по категории (топ-10).

    Args:
        df:      DataFrame с данными.
        cat_col: колонка-группировщик.
        num_col: числовая колонка для усреднения.

    Returns:
        pd.Series со средними значениями, отсортированными по убыванию.
    """
    means = (df.dropna(subset=[num_col])
               .groupby(cat_col)[num_col]
               .mean()
               .sort_values(ascending=False)
               .head(10))
    print(f'\n=== Среднее «{num_col}» по «{cat_col}» ===')
    print(means.round(0).astype(int).to_string())
    return means


# ─────────────────────────────────────────────────────────────
def descriptive_stats(df: pd.DataFrame, num_col: str) -> pd.Series:
    """
    Описательная статистика числового поля.

    Args:
        df:      DataFrame с данными.
        num_col: числовая колонка для анализа.

    Returns:
        pd.Series с describe().
    """
    stats = df[num_col].describe()
    print(f'\n=== Описательная статистика «{num_col}» ===')
    print(stats.round(1).to_string())
    return stats


# ─────────────────────────────────────────────────────────────
def correlation_analysis(df: pd.DataFrame,
                         col1: str = 'year',
                         col2: str = 'engine_cc') -> float:
    """
    Коэффициент корреляции Пирсона между двумя числовыми полями.

    Args:
        df:   DataFrame с данными.
        col1: первая числовая колонка.
        col2: вторая числовая колонка.

    Returns:
        Значение r (float).
    """
    clean = df[[col1, col2]].dropna()
    r = clean.corr().iloc[0, 1]
    print(f'\n=== Корреляция «{col1}» ↔ «{col2}»: r = {r:.3f} ===')
    if   abs(r) > 0.7: print('  → Сильная зависимость')
    elif abs(r) > 0.4: print('  → Умеренная зависимость')
    else:              print('  → Слабая или отсутствует')
    return r


# ─────────────────────────────────────────────────────────────
def top_n_records(df: pd.DataFrame, sort_col: str = 'engine_cc',
                  n: int = 10) -> pd.DataFrame:
    """
    Топ-N записей с наибольшим значением числового поля.

    Args:
        df:       DataFrame с данными.
        sort_col: колонка для сортировки.
        n:        количество строк.

    Returns:
        DataFrame с топ-N записями.
    """
    top = df.nlargest(n, sort_col)
    print(f'\n=== Топ-{n} по «{sort_col}» ===')
    cols = [c for c in ['make', 'model', 'year', sort_col, 'category'] if c in df.columns]
    print(top[cols].to_string(index=False))
    return top


# ─────────────────────────────────────────────────────────────
def run_analysis(filepath: str = SNAPSHOT_1) -> dict:
    """
    Запустить полный анализ данных и вернуть все результаты.

    Args:
        filepath: путь к CSV-файлу.

    Returns:
        Словарь с ключами: df, top_cats, mean_cc, cc_stats, corr, top_cc.
    """
    df = load_data(filepath)

    top_cats = top_by_category(df, 'category', n=5)
    mean_cc  = mean_by_category(df, 'category', 'engine_cc')
    cc_stats = descriptive_stats(df, 'engine_cc')
    corr     = correlation_analysis(df, 'year', 'engine_cc')
    top_cc   = top_n_records(df, 'engine_cc', n=10)

    return {
        'df':       df,
        'top_cats': top_cats,
        'mean_cc':  mean_cc,
        'cc_stats': cc_stats,
        'corr':     corr,
        'top_cc':   top_cc,
    }


# ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    results = run_analysis()
