# data_loader.py — загрузка и подготовка F1 CSV
import pandas as pd
import numpy as np
from config import CSV_PATH, DATE_COL, DATE_FMT, NUMERIC_COLS


def load_and_prepare(path: str = CSV_PATH) -> pd.DataFrame:
    """
    Загрузить CSV, привести типы, убрать выбросы.
    Возвращает готовый DataFrame с отсортированными датами.
    """
    df = pd.read_csv(path)
    print(f'[i] Загружено: {df.shape[0]} строк × {df.shape[1]} колонок')

    # Дата → datetime
    df[DATE_COL] = pd.to_datetime(df[DATE_COL], format=DATE_FMT, errors='coerce')
    df = df.dropna(subset=[DATE_COL])
    df = df.sort_values(DATE_COL).reset_index(drop=True)

    # Числовые колонки → float
    for col in NUMERIC_COLS.values():
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Убрать строки где все числовые = NaN
    df = df.dropna(subset=list(NUMERIC_COLS.values()), how='all')

    print(f'[i] После очистки: {df.shape[0]} строк')
    print(f'[i] Период: {df[DATE_COL].min().date()} → {df[DATE_COL].max().date()}')
    return df


def filter_by_period(df: pd.DataFrame, start_idx: int, end_idx: int) -> pd.DataFrame:
    """
    Отфильтровать по индексному диапазону.
    Slider возвращает индексы (0..N), не даты.
    """
    return df.iloc[start_idx:end_idx + 1].copy()


def get_date_labels(df: pd.DataFrame, n: int = 6) -> list:
    """Вернуть n равномерно распределённых меток дат (для оси Slider)."""
    indices = np.linspace(0, len(df) - 1, n, dtype=int)
    return [df.iloc[i][DATE_COL].strftime('%b %Y') for i in indices]
