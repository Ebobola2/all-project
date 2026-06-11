# visualizer.py — обязательные графики (часы, дни, эмодзи, участники)
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from config import OUTPUT_DIR

plt.rcParams.update({
    'font.family':        'DejaVu Sans',
    'figure.dpi':         120,
    'axes.spines.top':    False,
    'axes.spines.right':  False,
})

PALETTE = ['#1A56DB', '#0891B2', '#7C3AED', '#D97706', '#059669', '#E11D48', '#F59E0B']


# ── График 1: Активность по часам суток ──────────────────────────────────────
def plot_hourly_activity(by_hour: pd.Series) -> str:
    """
    Столбчатый график активности по часу суток (0–23).
    Пиковый час выделяется красным.

    Принимает: Series index=0..23
    Возвращает: путь к сохранённому файлу
    """
    fig, ax = plt.subplots(figsize=(12, 5))
    bars = ax.bar(by_hour.index, by_hour.values,
                  color=PALETTE[0], alpha=0.85, edgecolor='white')

    peak = int(by_hour.idxmax())
    bars[peak].set_color('#E11D48')
    bars[peak].set_alpha(1.0)

    ax.set_xlabel('Час суток', fontsize=12)
    ax.set_ylabel('Количество сообщений', fontsize=12)
    ax.set_title('Активность по часам суток', fontsize=14, fontweight='bold', pad=15)
    ax.set_xticks(range(24))
    ax.annotate(
        f'Пик: {peak}:00\n({by_hour[peak]} сообщений)',
        xy=(peak, by_hour[peak]),
        xytext=(peak + 1.5, by_hour[peak] * 0.85),
        arrowprops=dict(arrowstyle='->', color='black'),
        fontsize=9,
    )
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'activity_hours.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ── График 2: Активность по дням (последние 30 дней) ─────────────────────────
def plot_daily_activity(by_day: pd.Series) -> str:
    """
    Линейный график активности за последние 30 дней со скользящим средним (7 дней).

    Принимает: Series index=date
    Возвращает: путь к сохранённому файлу
    """
    fig, ax = plt.subplots(figsize=(14, 5))
    dates   = [pd.Timestamp(d) for d in by_day.index]
    rolling = by_day.rolling(7, min_periods=1).mean()

    ax.fill_between(dates, by_day.values, alpha=0.25, color=PALETTE[1])
    ax.plot(dates, by_day.values, color=PALETTE[1], linewidth=1.5,
            marker='o', markersize=3, label='Сообщений в день')
    ax.plot(dates, rolling.values, color=PALETTE[5], linewidth=2.2,
            linestyle='--', label='Скользящее среднее (7 дней)')

    ax.set_xlabel('Дата', fontsize=12)
    ax.set_ylabel('Сообщений', fontsize=12)
    ax.set_title('Активность по дням (последние 30 дней)',
                 fontsize=14, fontweight='bold', pad=15)
    ax.legend()
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'activity_days.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ── График 3: Топ-10 эмодзи ───────────────────────────────────────────────────
def plot_top_emoji(emoji_counter, n: int = 10) -> str:
    """
    Горизонтальный bar chart топ-N эмодзи.

    Принимает: Counter {эмодзи: частота}, n — сколько показать
    Возвращает: путь к сохранённому файлу
    """
    top = emoji_counter.most_common(n)
    if not top:
        print('[!] Эмодзи не найдены')
        return ''

    emojis, counts = zip(*top)
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(list(emojis), list(counts),
                   color=PALETTE[:n], edgecolor='white', height=0.6)

    for bar in bars:
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                str(int(bar.get_width())), va='center', ha='left', fontsize=10)

    ax.set_xlabel('Количество использований', fontsize=12)
    ax.set_title(f'Топ-{n} эмодзи в переписке', fontsize=14,
                 fontweight='bold', pad=15)
    ax.invert_yaxis()
    ax.tick_params(axis='y', labelsize=16)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'top_emoji.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ── График 4: Доля сообщений по участникам ────────────────────────────────────
def plot_sender_share(sender_counts: pd.Series, top_n: int = 6) -> str:
    """
    Bar chart + pie chart активности участников.

    Принимает: Series (sender → count), top_n — сколько участников показать
    Возвращает: путь к сохранённому файлу
    """
    data = sender_counts.head(top_n)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    axes[0].barh(data.index, data.values,
                 color=PALETTE[:len(data)], height=0.6)
    axes[0].set_xlabel('Сообщений', fontsize=12)
    axes[0].set_title('Кол-во сообщений по участнику', fontweight='bold')
    axes[0].invert_yaxis()

    axes[1].pie(
        data.values, labels=data.index, autopct='%1.1f%%',
        colors=PALETTE[:len(data)], startangle=140,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
    )
    axes[1].set_title('Доля сообщений', fontweight='bold')

    plt.suptitle('Активность участников', fontsize=14, fontweight='bold')
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'sender_activity.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path
