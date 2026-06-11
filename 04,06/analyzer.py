# analyzer.py — базовый статистический анализ
import pandas as pd


def general_stats(df: pd.DataFrame) -> dict:
    """
    Общая сводка чата.

    Принимает: DataFrame из loader.load_chat()
    Возвращает: словарь с ключевыми метриками
    """
    total_words = int(df['word_count'].sum())
    stats = {
        'total_messages':  len(df),
        'total_words':     total_words,
        'unique_senders':  df['sender'].nunique(),
        'date_from':       df['date'].min().strftime('%d.%m.%Y'),
        'date_to':         df['date'].max().strftime('%d.%m.%Y'),
        'avg_per_day':     round(len(df) / df['day'].nunique(), 1),
        'most_active':     df['sender'].value_counts().idxmax(),
        'peak_hour':       int(df.groupby('hour').size().idxmax()),
    }

    print('\n========== ОБЩАЯ СТАТИСТИКА ==========')
    print(f"  Всего сообщений:        {stats['total_messages']}")
    print(f"  Всего слов:             {stats['total_words']}")
    print(f"  Участников:             {stats['unique_senders']}")
    print(f"  Период:                 {stats['date_from']} → {stats['date_to']}")
    print(f"  Среднее сообщений/день: {stats['avg_per_day']}")
    print(f"  Самый активный:         {stats['most_active']}")
    print(f"  Пик активности:         {stats['peak_hour']}:00")
    print('======================================\n')

    return stats


def messages_per_sender(df: pd.DataFrame) -> pd.Series:
    """
    Топ участников по количеству сообщений.

    Принимает: DataFrame
    Возвращает: Series (sender → count), отсортированная по убыванию
    """
    counts = df['sender'].value_counts()
    pct    = (counts / len(df) * 100).round(1)
    result = pd.DataFrame({'Сообщений': counts, 'Доля, %': pct})
    print('=== Топ участников ===')
    print(result.to_string())
    return counts


def activity_by_hour(df: pd.DataFrame) -> pd.Series:
    """
    Распределение сообщений по часу суток (0–23).

    Принимает: DataFrame
    Возвращает: Series index=0..23, values=кол-во сообщений
    """
    by_hour = df.groupby('hour').size().reindex(range(24), fill_value=0)
    peak    = int(by_hour.idxmax())
    quiet   = int(by_hour.idxmin())
    print(f'\n[i] Пик активности:    {peak}:00–{peak+1}:00  ({by_hour[peak]} сообщений)')
    print(f'[i] Самое тихое время: {quiet}:00')
    return by_hour


def activity_last_30_days(df: pd.DataFrame) -> pd.Series:
    """
    Активность по дням за последние 30 дней.

    Принимает: DataFrame
    Возвращает: Series index=date, values=кол-во сообщений
    """
    last_date = df['date'].max().date()
    cutoff    = pd.Timestamp(last_date) - pd.Timedelta(days=29)
    recent    = df[df['date'] >= cutoff]
    by_day    = recent.groupby('day').size()

    print(f'\n[i] Последние 30 дней: {len(by_day)} активных дней')
    print(f'[i] Среднее сообщений/день: {by_day.mean():.1f}')
    print(f'[i] Максимум за день: {by_day.max()} ({by_day.idxmax()})')
    return by_day


def avg_message_length(df: pd.DataFrame) -> pd.DataFrame:
    """
    Средняя длина сообщения по участнику (символов и слов).

    Принимает: DataFrame
    Возвращает: DataFrame со статистикой по отправителям
    """
    text_only = df[df['text'].str.len() > 0]
    stats = text_only.groupby('sender').agg(
        avg_chars=('text_len',   'mean'),
        avg_words=('word_count', 'mean'),
        total_msgs=('sender',    'count'),
    ).round(1).sort_values('total_msgs', ascending=False)
    print('\n=== Длина сообщений по участнику ===')
    print(stats.to_string())
    return stats


def media_breakdown(df: pd.DataFrame) -> pd.Series:
    """
    Разбивка типов сообщений (текст/фото/документ/аудио/стикер).

    Принимает: DataFrame
    Возвращает: Series (media_type → count)
    """
    breakdown = df['media_type'].value_counts()
    print('\n=== Типы сообщений ===')
    print(breakdown.to_string())
    return breakdown
