# main.py — запуск полного пайплайна анализа
# Угол исследования: «Аналитик роста»
#
# Запуск:  python main.py
# Результаты сохраняются в папку output/

from loader         import load_chat, print_sample
from analyzer       import (general_stats, messages_per_sender,
                             activity_by_hour, activity_last_30_days,
                             avg_message_length, media_breakdown)
from text_processor import get_top_words, extract_emojis, get_bigrams
from wordcloud_gen  import generate_wordcloud, generate_wordcloud_per_sender
from visualizer     import (plot_hourly_activity, plot_daily_activity,
                             plot_top_emoji, plot_sender_share)
from angle_analysis import (plot_cumulative, plot_monthly_heatmap,
                             plot_activity_anomalies, growth_metrics)
from text_processor import get_all_text_for_wordcloud


def main():
    print('=' * 50)
    print('  АНАЛИЗ ЧАТА — АНАЛИТИК РОСТА')
    print('=' * 50)

    # ── Шаг 1: Загрузка данных ────────────────────────
    print('\n[ШАГ 1] Загрузка и парсинг чата...')
    df = load_chat()
    print_sample(df)

    # ── Шаг 2: Базовая статистика ─────────────────────
    print('\n[ШАГ 2] Базовая статистика...')
    stats         = general_stats(df)
    sender_counts = messages_per_sender(df)
    by_hour       = activity_by_hour(df)
    by_day_30     = activity_last_30_days(df)
    avg_msg_len   = avg_message_length(df)
    media         = media_breakdown(df)

    # ── Шаг 3: Текстовый анализ ───────────────────────
    print('\n[ШАГ 3] Текстовый анализ...')
    word_counter  = get_top_words(df, n=20)
    emoji_counter = extract_emojis(df)
    bigram_counter = get_bigrams(df, n=10)

    # ── Шаг 4: Word Cloud ─────────────────────────────
    print('\n[ШАГ 4] Генерация word cloud...')
    all_text = get_all_text_for_wordcloud(df)
    if all_text.strip():
        generate_wordcloud(all_text, 'wordcloud.png', colormap='plasma')
        generate_wordcloud_per_sender(df, top_n_senders=3)
    else:
        print('[!] Нет текстовых сообщений для word cloud')

    # ── Шаг 5: Обязательные графики ──────────────────
    print('\n[ШАГ 5] Обязательные графики...')
    plot_hourly_activity(by_hour)
    plot_daily_activity(by_day_30)
    if emoji_counter:
        plot_top_emoji(emoji_counter, n=10)
    plot_sender_share(sender_counts, top_n=6)

    # ── Шаг 6: Угол «Аналитик роста» ─────────────────
    print('\n[ШАГ 6] Дополнительный анализ: Аналитик роста...')
    plot_cumulative(df)
    plot_monthly_heatmap(df)
    plot_activity_anomalies(df)
    growth_metrics(df)

    print('\n' + '=' * 50)
    print('  ГОТОВО! Все графики сохранены в папку output/')
    print('=' * 50)


if __name__ == '__main__':
    main()
