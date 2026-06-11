# widgets_ctrl.py — Slider, RadioButtons, Button + callback'и
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button
import numpy as np
from config import NUMERIC_COLS, DEFAULT_COL, PALETTE
from data_loader import filter_by_period, get_date_labels
from plots import plot_line, plot_histogram, plot_scatter, plot_pie, clear_axes


def setup_widgets(fig, axes_plots: dict, df_full):
    """
    Создать все виджеты, зарегистрировать callback'и.

    axes_plots — словарь {'line': ax, 'hist': ax, 'scat': ax, 'pie': ax}
    Возвращает словарь виджетов (обязательно держать в памяти, иначе GC удалит).
    """
    n = len(df_full)
    ax_line = axes_plots['line']
    ax_hist = axes_plots['hist']
    ax_scat = axes_plots['scat']
    ax_pie  = axes_plots['pie']

    # ── Цвета виджетов (тёмная тема) ─────────────────────────────────────────
    DARK_BG   = '#0d0d1a'
    WIDGET_BG = '#1a1a2e'
    TEXT_CLR  = '#CCCCCC'

    # ── Зарезервировать Axes для виджетов ────────────────────────────────────
    # add_axes([left, bottom, width, height]) — в долях Figure
    ax_sl_start = fig.add_axes([0.08, 0.11, 0.40, 0.025], facecolor=WIDGET_BG)
    ax_sl_end   = fig.add_axes([0.08, 0.06, 0.40, 0.025], facecolor=WIDGET_BG)
    ax_radio    = fig.add_axes([0.55, 0.01, 0.22, 0.18],  facecolor=WIDGET_BG)
    ax_reset    = fig.add_axes([0.80, 0.06, 0.10, 0.05],  facecolor=WIDGET_BG)

    # ── Создать виджеты ───────────────────────────────────────────────────────
    sl_start = Slider(
        ax=ax_sl_start,
        label='Начало',
        valmin=0, valmax=n - 1,
        valinit=0, valstep=1,
        color=PALETTE[0],
    )
    sl_start.label.set_color(TEXT_CLR)
    sl_start.valtext.set_color(PALETTE[0])

    sl_end = Slider(
        ax=ax_sl_end,
        label='Конец ',
        valmin=0, valmax=n - 1,
        valinit=n - 1, valstep=1,
        color=PALETTE[1],
    )
    sl_end.label.set_color(TEXT_CLR)
    sl_end.valtext.set_color(PALETTE[1])

    radio = RadioButtons(
        ax=ax_radio,
        labels=list(NUMERIC_COLS.keys()),
        activecolor=PALETTE[0],
    )
    # Стилизация radio-кнопок
    for lbl in radio.labels:
        lbl.set_fontsize(8.5)
        lbl.set_color(TEXT_CLR)
    radio.ax.set_title('Показатель:', color=TEXT_CLR, fontsize=9,
                       fontweight='bold', pad=4)

    btn_reset = Button(
        ax_reset, '↺  СБРОС',
        color=WIDGET_BG, hovercolor='#2a2a4e'
    )
    btn_reset.label.set_color(PALETTE[4])
    btn_reset.label.set_fontsize(9)
    btn_reset.label.set_fontweight('bold')

    # ── Метки дат под слайдерами ──────────────────────────────────────────────
    date_labels = get_date_labels(df_full, n=7)
    for i, lbl in enumerate(date_labels):
        fig.text(0.08 + i * 0.0667, 0.145, lbl,
                 fontsize=7, ha='center', color='#888888')

    # ── Заголовок панели управления ───────────────────────────────────────────
    fig.text(0.08, 0.195, '◀  УПРАВЛЕНИЕ ДАШБОРДОМ  ▶',
             fontsize=9, fontweight='bold', color=PALETTE[0])
    fig.text(0.08, 0.175, 'Диапазон гонок:',
             fontsize=8, color='#888888')

    # ── Информационная панель (Вариант A улучшения) ───────────────────────────
    _info_texts = []

    def update_info(df_filt, col):
        """Обновить метрики в правой панели."""
        for txt in _info_texts:
            txt.remove()
        _info_texts.clear()

        data = df_filt[col].dropna()
        if data.empty:
            return

        metrics = [
            f'n    = {len(data)}',
            f'mean = {data.mean():.3f}',
            f'std  = {data.std():.3f}',
            f'min  = {data.min():.3f}',
            f'max  = {data.max():.3f}',
            f'Δ    = {data.iloc[-1] - data.iloc[0]:+.3f}',
        ]

        t_title = fig.text(0.905, 0.160, 'СТАТИСТИКА',
                           fontsize=8, fontweight='bold',
                           ha='center', color=PALETTE[0])
        t_body = fig.text(0.875, 0.08, '\n'.join(metrics),
                          fontsize=8.5, va='center', ha='left',
                          family='monospace', color=TEXT_CLR,
                          bbox=dict(boxstyle='round,pad=0.5',
                                    facecolor='#1a1a2e',
                                    edgecolor=PALETTE[0],
                                    linewidth=1, alpha=0.9))
        _info_texts.extend([t_title, t_body])

    # ── Центральный updater ───────────────────────────────────────────────────
    def redraw():
        """Пересчитать и перерисовать все 4 графика."""
        start = int(sl_start.val)
        end   = int(sl_end.val)

        # Гарантировать start < end
        if start >= end:
            end = min(start + 1, n - 1)
            sl_end.set_val(end)

        df_filt   = filter_by_period(df_full, start, end)
        col_label = radio.value_selected
        col_key   = NUMERIC_COLS[col_label]

        # Обновить заголовок Figure с диапазоном дат
        from config import TITLE, DATE_COL
        d_from = df_filt[DATE_COL].min().strftime('%d.%m.%Y')
        d_to   = df_filt[DATE_COL].max().strftime('%d.%m.%Y')
        fig.suptitle(
            f'{TITLE}\n{d_from}  →  {d_to}   |   {col_label}',
            fontsize=13, fontweight='bold', y=0.99, color='white'
        )

        clear_axes([ax_line, ax_hist, ax_scat, ax_pie])
        plot_line      (ax_line, df_filt, col_key, col_label)
        plot_histogram (ax_hist, df_filt, col_key, col_label)
        plot_scatter   (ax_scat, df_filt, col_key, col_label)
        plot_pie       (ax_pie,  df_filt, col_key, col_label)

        update_info(df_filt, col_key)
        fig.canvas.draw_idle()

    # ── Зарегистрировать callback'и ───────────────────────────────────────────
    sl_start.on_changed(lambda val: redraw())
    sl_end.on_changed(  lambda val: redraw())
    radio.on_clicked(   lambda lbl: redraw())

    def on_reset(event):
        sl_start.reset()
        sl_end.reset()
        redraw()

    btn_reset.on_clicked(on_reset)

    # Вернуть виджеты — ОБЯЗАТЕЛЬНО, иначе Python уничтожит их!
    return {
        'sl_start':  sl_start,
        'sl_end':    sl_end,
        'radio':     radio,
        'btn_reset': btn_reset,
    }
