# loader.py — загрузка и парсинг WhatsApp TXT экспорта
import re
import pandas as pd
from config import DATA_PATH


# Паттерн строки WhatsApp: [DD.MM.YYYY, HH:MM:SS] Имя: текст
MSG_PATTERN = re.compile(
    r'^\[?(\d{2}\.\d{2}\.\d{4}),\s(\d{2}:\d{2}:\d{2})\]\s([^:]+):\s(.+)',
    re.MULTILINE
)

# Системные сообщения (не несут смысла для анализа)
SYSTEM_KEYWORDS = [
    'Сообщения и звонки защищены',
    'создали эту группу',
    'изменили картинку',
    'изменили название',
    'добавил',
    'удалили контакт',
    'вышел',
    'вышла',
]


def is_system(text: str) -> bool:
    """Проверить, является ли сообщение системным уведомлением WhatsApp."""
    return any(kw in text for kw in SYSTEM_KEYWORDS)


def load_chat(path: str = DATA_PATH) -> pd.DataFrame:
    """
    Загрузить WhatsApp TXT экспорт и вернуть pandas DataFrame.

    Принимает: путь к файлу .txt
    Возвращает: DataFrame с колонками:
        date, sender, text, media_type, hour, weekday, weekday_num,
        month, year, day, text_len, word_count
    """
    with open(path, encoding='utf-8') as f:
        content = f.read()

    # Убрать символ \u200e (невидимый символ направления текста)
    content = content.replace('\u200e', '')

    matches = MSG_PATTERN.findall(content)
    print(f'[i] Всего строк с паттерном сообщения: {len(matches)}')

    rows = []
    for date_str, time_str, sender, text in matches:
        sender = sender.strip()
        text   = text.strip()

        # Пропустить системные уведомления
        if is_system(text):
            continue

        # Определить тип медиа
        if 'документ отсутствует' in text or '<Медиафайл' in text:
            media_type = 'document'
        elif 'изображение отсутствует' in text or 'image omitted' in text:
            media_type = 'photo'
        elif 'видео отсутствует' in text or 'video omitted' in text:
            media_type = 'video'
        elif 'аудио отсутствует' in text or 'audio omitted' in text:
            media_type = 'audio'
        elif 'стикер отсутствует' in text or 'sticker omitted' in text:
            media_type = 'sticker'
        else:
            media_type = 'text'

        rows.append({
            'date_str':  f'{date_str} {time_str}',
            'sender':    sender,
            'text':      text if media_type == 'text' else '',
            'media_type': media_type,
        })

    df = pd.DataFrame(rows)
    print(f'[i] Сообщений после фильтрации системных: {len(df)}')

    # Привести типы
    df['date']        = pd.to_datetime(df['date_str'], format='%d.%m.%Y %H:%M:%S')
    df['hour']        = df['date'].dt.hour
    df['weekday']     = df['date'].dt.day_name()
    df['weekday_num'] = df['date'].dt.weekday          # 0=Пн … 6=Вс
    df['month']       = df['date'].dt.month
    df['year']        = df['date'].dt.year
    df['day']         = df['date'].dt.date
    df['text_len']    = df['text'].str.len()
    df['word_count']  = df['text'].str.split().str.len().fillna(0).astype(int)

    df = df.drop(columns=['date_str'])
    df = df.sort_values('date').reset_index(drop=True)

    print(f'[i] Период: {df["date"].min().date()} → {df["date"].max().date()}')
    print(f'[i] Участников: {df["sender"].nunique()}')
    for s, cnt in df['sender'].value_counts().items():
        print(f'    {s}: {cnt}')

    return df


def print_sample(df: pd.DataFrame, n: int = 5) -> None:
    """Напечатать первые n строк DataFrame для проверки."""
    print('\n=== Пример загруженных данных ===')
    print(df[['date', 'sender', 'text', 'media_type']].head(n).to_string())
