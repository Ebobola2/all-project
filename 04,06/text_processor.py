# text_processor.py — обработка текста, стоп-слова, эмодзи, биграммы
# (без внешних зависимостей: только стандартная библиотека + pandas)
import re
import unicodedata
from collections import Counter

# ── Стоп-слова (встроенные, без nltk) ────────────────────────────────────────
RU_STOPWORDS = {
    'и','в','не','на','что','он','она','они','мы','вы','я','то','же',
    'ли','бы','это','вот','так','там','тут','ну','да','нет','ни',
    'ещё','уже','всё','все','как','то','же','ли','бы','ок','окей','ага','угу',
    'просто','очень','ну','вот','тоже','ещё','уже','только','можно','надо',
    'нужно','там','тут','сейчас','потом','если','или','но','а','с','по',
    'для','при','до','из','за','без','под','над','об','от','до','через',
    'был','была','было','были','быть','есть','это','тот','та','те','этот',
    'эта','эти','тогда','когда','где','куда','откуда','почему','зачем',
    'его','её','их','нас','вас','мне','тебе','ему','ей','им','нам','вам',
    'меня','тебя','нас','вас','себя','себе','себя','мой','твой','наш','ваш',
    'который','которая','которое','которые','чтобы','хотя','пока','после',
    'перед','между','около','вместо','кроме','будет','буду','будем','будете',
    'хорошо','плохо','очень','очень','ладно','короче','такой','такое','такие',
}


def clean_text(text: str) -> list:
    """
    Очистить и токенизировать текст.

    Шаги: убрать URL → убрать пунктуацию → нижний регистр →
          убрать стоп-слова и слова < 3 символов.

    Принимает: строку
    Возвращает: список слов
    """
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = text.lower().split()
    return [
        t for t in tokens
        if len(t) >= 3
        and not t.isdigit()
        and t not in RU_STOPWORDS
    ]


def _is_emoji(char: str) -> bool:
    """Проверить, является ли символ эмодзи по Unicode-категории."""
    cp = ord(char)
    return (
        0x1F600 <= cp <= 0x1F64F or   # Emoticons
        0x1F300 <= cp <= 0x1F5FF or   # Misc symbols & pictographs
        0x1F680 <= cp <= 0x1F6FF or   # Transport & map
        0x1F700 <= cp <= 0x1F77F or   # Alchemical
        0x1F780 <= cp <= 0x1F7FF or
        0x1F800 <= cp <= 0x1F8FF or
        0x1F900 <= cp <= 0x1F9FF or   # Supplemental symbols
        0x1FA00 <= cp <= 0x1FA6F or
        0x1FA70 <= cp <= 0x1FAFF or
        0x2600  <= cp <= 0x26FF  or   # Misc symbols
        0x2700  <= cp <= 0x27BF  or   # Dingbats
        0xFE00  <= cp <= 0xFE0F  or   # Variation selectors
        0x1F1E0 <= cp <= 0x1F1FF      # Flags
    )


def extract_emojis(df) -> Counter:
    """
    Извлечь все эмодзи из сообщений и посчитать частоту.

    Принимает: DataFrame
    Возвращает: Counter {эмодзи: частота}
    """
    emoji_list = []
    for text in df['text'].dropna():
        for char in str(text):
            if _is_emoji(char):
                emoji_list.append(char)
    counter = Counter(emoji_list)

    print(f'\n=== Топ-10 эмодзи ===')
    for em, cnt in counter.most_common(10):
        print(f'  {cnt:5d} × {em}')
    print(f'[i] Уникальных эмодзи: {len(counter)}')
    return counter


def get_top_words(df, n: int = 20) -> Counter:
    """
    Топ-N слов из всех текстовых сообщений (без стоп-слов).

    Принимает: DataFrame, n — количество топ-слов
    Возвращает: Counter {слово: частота}
    """
    all_words = []
    for text in df['text'].dropna():
        all_words.extend(clean_text(text))
    counter = Counter(all_words)

    print(f'\n=== Топ-{n} слов (без стоп-слов) ===')
    for word, cnt in counter.most_common(n):
        print(f'  {cnt:5d} × {word}')
    return counter


def get_bigrams(df, n: int = 10) -> Counter:
    """
    Топ-N биграмм (пар слов, идущих рядом).

    Принимает: DataFrame, n — количество топ-биграмм
    Возвращает: Counter {(слово1, слово2): частота}
    """
    all_bigrams = []
    for text in df['text'].dropna():
        tokens = clean_text(text)
        pairs  = [(tokens[i], tokens[i+1]) for i in range(len(tokens)-1)]
        all_bigrams.extend(pairs)
    counter = Counter(all_bigrams)

    print(f'\n=== Топ-{n} биграмм ===')
    for pair, cnt in counter.most_common(n):
        print(f'  {cnt:4d} × "{pair[0]} {pair[1]}"')
    return counter


def get_all_text_for_wordcloud(df) -> str:
    """
    Собрать весь очищенный текст в одну строку для word cloud.

    Принимает: DataFrame
    Возвращает: строку из очищенных слов через пробел
    """
    all_words = []
    for text in df['text'].dropna():
        all_words.extend(clean_text(text))
    return ' '.join(all_words)
