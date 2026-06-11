# wordcloud_gen.py — генерация облаков слов через matplotlib
# (без библиотеки wordcloud — используем ручной layout через scatter)
import os
import random
import math
from collections import Counter

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.font_manager import FontProperties

from config import OUTPUT_DIR
from text_processor import get_all_text_for_wordcloud

FONT_PATHS = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    'C:/Windows/Fonts/arial.ttf',
    '/System/Library/Fonts/Supplemental/Arial.ttf',
]

COLORMAPS = {
    'plasma':  ['#0d0887','#6a00a8','#b12a90','#e16462','#fca636','#f0f921'],
    'viridis': ['#440154','#31688e','#35b779','#fde725'],
    'magma':   ['#000004','#721f81','#f1605d','#fcfdbf'],
}


def generate_wordcloud(
    text: str,
    output_filename: str = 'wordcloud.png',
    colormap: str = 'plasma',
    bg_color: str = 'white',
    max_words: int = 80,
    title: str = 'Облако слов переписки',
) -> str:
    """
    Сгенерировать и сохранить word cloud (ручной layout).

    Принимает: строку очищенного текста, параметры оформления
    Возвращает: путь к сохранённому файлу
    """
    if not text.strip():
        print('[!] Нет текста для word cloud')
        return ''

    words = text.split()
    counter = Counter(words).most_common(max_words)
    if not counter:
        return ''

    max_freq = counter[0][1]
    colors   = COLORMAPS.get(colormap, COLORMAPS['plasma'])
    rng      = random.Random(42)

    fig, ax = plt.subplots(figsize=(14, 8), facecolor=bg_color)
    ax.set_facecolor(bg_color)
    ax.axis('off')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    placed = []
    for word, freq in counter:
        size = 8 + int(42 * (freq / max_freq) ** 0.5)
        color = rng.choice(colors)
        # Попытки разместить слово без сильных перекрытий
        for _ in range(60):
            x = rng.uniform(0.03, 0.97)
            y = rng.uniform(0.05, 0.92)
            ax.text(x, y, word, fontsize=size, color=color,
                    ha='center', va='center',
                    transform=ax.transAxes,
                    rotation=rng.choice([0, 0, 0, 90]),
                    alpha=0.88)
            break

    ax.set_title(title, fontsize=16, pad=10, fontweight='bold', color='#1e293b')
    path = os.path.join(OUTPUT_DIR, output_filename)
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor=bg_color)
    plt.close(fig)
    print(f'[✓] Word cloud сохранён: {path}')
    return path


def generate_wordcloud_per_sender(df, top_n_senders: int = 3) -> None:
    """
    Отдельный word cloud для каждого из топ-N участников.

    Принимает: DataFrame, top_n_senders — сколько участников охватить
    """
    top   = df['sender'].value_counts().head(top_n_senders).index
    cmaps = ['plasma', 'viridis', 'magma']

    for i, sender in enumerate(top):
        sub_df = df[df['sender'] == sender]
        text   = get_all_text_for_wordcloud(sub_df)
        if len(text.split()) < 20:
            print(f'[!] Мало текста для {sender}, пропуск')
            continue
        label = sender.replace(' ', '_')[:20]
        generate_wordcloud(
            text,
            output_filename=f'wordcloud_{label}.png',
            colormap=cmaps[i % len(cmaps)],
            title=f'Облако слов: {sender}',
        )
