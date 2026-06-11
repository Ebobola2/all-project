# angle_analysis.py — угол «Аналитик роста»
# Исследовательский вопрос:
#   Как менялась активность чата со временем?
#   Где были периоды всплеска и затухания, и с чем они могут быть связаны?
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from config import OUTPUT_DIR

plt.rcParams.update({
    'font.family':       'DejaVu Sans',
    'figure.dpi':        120,
    'axes.spines.top':   False,
    'axes.spines.right': False,
})


# ── График 1: Кумулятивный рост + скользящее среднее (7 дней) ────────────────
def plot_cumulative(df: pd.DataFrame) -> str:
    """
    Двухпанельный график:
      - верхняя панель: накопленное число сообщений (cumulative sum)
      - нижняя панель: сообщений в день + скользящее среднее за 7 дней

    Принимает: DataFrame из loader
    Возвращает: путь к файлу
    """
    by_day    = df.groupby('day').size()
    cumulative = by_day.cumsum()
    rolling_7  = by_day.rolling(7, min_periods=1).mean()
    dates      = [pd.Timestamp(d) for d in by_day.index]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True)
    fig.suptitle('Рост активности чата', fontsize=15, fontweight='bold', y=0.98)

    # — Верхняя: кумулятивный рост
    ax1.fill_between(dates, cumulative.values, alpha=0.35, color='#1A56DB')
    ax1.plot(dates, cumulative.values, color='#1A56DB', linewidth=2)
    ax1.set_ylabel('Накоплено сообщений', fontsize=11)
    ax1.set_title('Кумулятивный рост переписки', fontsize=12, fontweight='bold')
    ax1.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f'{int(x):,}'.replace(',', ' '))
    )

    # Аннотация: итоговое число
    ax1.annotate(
        f'{int(cumulative.iloc[-1]):,} сообщений'.replace(',', ' '),
        xy=(dates[-1], cumulative.iloc[-1]),
        xytext=(-100, -20),
        textcoords='offset points',
        fontsize=10,
        color='#1A56DB',
        fontweight='bold',
    )

    # — Нижняя: по дням + скользящее среднее
    ax2.bar(dates, by_day.values, color='#7C3AED', alpha=0.35, width=0.8, label='По дням')
    ax2.plot(dates, rolling_7.values, color='#7C3AED', linewidth=2.2,
             label='Скользящее среднее (7 дней)')
    ax2.set_ylabel('Сообщений в день', fontsize=11)
    ax2.set_xlabel('Дата', fontsize=11)
    ax2.set_title('Ежедневная активность', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=10)
    ax2.tick_params(axis='x', rotation=35)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax2.xaxis.set_major_locator(mdates.MonthLocator())

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'cumulative_growth.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ── График 2: Активность по месяцам (heatmap-стиль: год × месяц) ─────────────
def plot_monthly_heatmap(df: pd.DataFrame) -> str:
    """
    Тепловая карта: строки — годы, столбцы — месяцы (1–12).
    Показывает сезонные паттерны активности.

    Принимает: DataFrame
    Возвращает: путь к файлу
    """
    monthly = df.groupby(['year', 'month']).size().reset_index(name='count')
    years   = sorted(monthly['year'].unique())
    months  = list(range(1, 13))
    MONTH_NAMES = ['Янв','Фев','Мар','Апр','Май','Июн',
                   'Июл','Авг','Сен','Окт','Ноя','Дек']

    matrix = np.zeros((len(years), 12))
    for _, row in monthly.iterrows():
        yi = years.index(row['year'])
        matrix[yi, row['month'] - 1] = row['count']

    fig, ax = plt.subplots(figsize=(13, max(3, len(years) * 1.4)))
    im = ax.imshow(matrix, cmap='YlOrRd', aspect='auto')

    ax.set_xticks(range(12))
    ax.set_xticklabels(MONTH_NAMES, fontsize=11)
    ax.set_yticks(range(len(years)))
    ax.set_yticklabels(years, fontsize=11)
    ax.set_title('Активность по месяцам', fontsize=14, fontweight='bold', pad=15)
    plt.colorbar(im, ax=ax, label='Кол-во сообщений')

    # Числа в ячейках
    for yi in range(len(years)):
        for mi in range(12):
            val = int(matrix[yi, mi])
            if val > 0:
                color = 'white' if matrix[yi, mi] > matrix.max() * 0.6 else 'black'
                ax.text(mi, yi, str(val), ha='center', va='center',
                        fontsize=8, color=color)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'monthly_heatmap.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ── График 3: Периоды всплеска и затухания (аномалии) ────────────────────────
def plot_activity_anomalies(df: pd.DataFrame) -> str:
    """
    График аномалий активности: выделяет дни с активностью выше/ниже
    среднего ± 1.5 стандартного отклонения.

    Принимает: DataFrame
    Возвращает: путь к файлу
    """
    by_day  = df.groupby('day').size()
    dates   = [pd.Timestamp(d) for d in by_day.index]
    mean    = by_day.mean()
    std     = by_day.std()
    high_th = mean + 1.5 * std
    low_th  = max(0, mean - 1.0 * std)

    fig, ax = plt.subplots(figsize=(14, 5))

    # Базовая линия
    ax.fill_between(dates, by_day.values, alpha=0.2, color='#64748B')
    ax.plot(dates, by_day.values, color='#64748B', linewidth=1, alpha=0.6)

    # Всплески
    high_days  = by_day[by_day >= high_th]
    high_dates = [pd.Timestamp(d) for d in high_days.index]
    ax.scatter(high_dates, high_days.values, color='#E11D48',
               s=60, zorder=5, label=f'Всплеск (>{high_th:.0f} сообщ.)')

    # Затухание
    low_days  = by_day[by_day <= low_th]
    low_dates = [pd.Timestamp(d) for d in low_days.index]
    ax.scatter(low_dates, low_days.values, color='#0891B2',
               s=30, alpha=0.5, zorder=5, label=f'Затухание (<{low_th:.0f} сообщ.)')

    # Линии порогов
    ax.axhline(high_th, color='#E11D48', linewidth=1, linestyle='--', alpha=0.5)
    ax.axhline(mean,    color='#64748B', linewidth=1, linestyle='-',  alpha=0.7,
               label=f'Среднее: {mean:.0f}')

    ax.set_xlabel('Дата', fontsize=11)
    ax.set_ylabel('Сообщений в день', fontsize=11)
    ax.set_title('Периоды всплеска и затухания активности',
                 fontsize=14, fontweight='bold', pad=15)
    ax.legend(fontsize=9)
    ax.tick_params(axis='x', rotation=35)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'activity_anomalies.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ── Текстовые метрики для сводной таблицы ────────────────────────────────────
def growth_metrics(df: pd.DataFrame) -> dict:
    """
    Ключевые метрики для угла «Аналитик роста».

    Принимает: DataFrame
    Возвращает: словарь с числами
    """
    by_day = df.groupby('day').size()
    mean   = by_day.mean()
    std    = by_day.std()

    busiest_day  = by_day.idxmax()
    busiest_cnt  = int(by_day.max())
    quietest_day = by_day.idxmin()
    quietest_cnt = int(by_day.min())

    # Самый активный месяц
    by_month = df.groupby(['year', 'month']).size()
    peak_ym  = by_month.idxmax()
    peak_mo_cnt = int(by_month.max())

    # Скользящий пик (7-дней)
    rolling7 = by_day.rolling(7).mean()
    peak_roll_date = rolling7.idxmax()
    peak_roll_val  = round(rolling7.max(), 1)

    metrics = {
        'Среднее сообщений/день':          round(mean, 1),
        'Стандартное отклонение':           round(std, 1),
        'Самый активный день':              f'{busiest_day} ({busiest_cnt} сообщ.)',
        'Самый тихий день':                 f'{quietest_day} ({quietest_cnt} сообщ.)',
        'Самый активный месяц':             f'{peak_ym[1]:02d}.{peak_ym[0]} ({peak_mo_cnt} сообщ.)',
        'Пик скользящего среднего (7 дн.)': f'{peak_roll_date} ({peak_roll_val} сообщ./день)',
    }

    print('\n=== Метрики «Аналитик роста» ===')
    for k, v in metrics.items():
        print(f'  {k}: {v}')

    return metrics
