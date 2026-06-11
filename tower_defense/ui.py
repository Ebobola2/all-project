# ui.py — отрисовка интерфейса: HUD, боковая панель, меню, Game Over
import pygame
from settings import *


def _font(size, bold=False):
    """Создать шрифт с fallback-цепочкой для кириллицы."""
    names = ['Arial', 'DejaVu Sans', 'FreeSans', 'Liberation Sans']
    for n in names:
        try:
            f = pygame.font.SysFont(n, size, bold=bold)
            return f
        except Exception:
            pass
    return pygame.font.Font(None, size)


class UI:
    """Управляет всеми элементами пользовательского интерфейса.

    Рисует HUD, боковую панель выбора башен, подсказки,
    экраны меню и Game Over.
    """

    def __init__(self, screen):
        self.screen = screen
        self.f_big   = _font(36, bold=True)
        self.f_med   = _font(22, bold=True)
        self.f_small = _font(16)
        self.f_tiny  = _font(13)

        self.selected_type = 'gun'       # выбранный тип башни
        self.selected_tower = None       # выбранная башня на карте
        self.hover_type  = None
        self._build_panel_rects()

    def _build_panel_rects(self):
        """Вычисляет прямоугольники кнопок в боковой панели."""
        self.panel_rects = {}
        types = list(TOWER_TYPES.keys())
        for i, t in enumerate(types):
            rect = pygame.Rect(8, 80 + i * 110, MAP_OFFSET_X - 16, 100)
            self.panel_rects[t] = rect

    # ── HUD (верхняя полоска) ─────────────────────────────────
    def draw_hud(self, resources, wave, total_waves, base_hp):
        """Рисует ресурсы, волну и HP базы в верхнем HUD."""
        s = self.screen
        # Фон HUD
        pygame.draw.rect(s, HUD_BG, (0, 0, SCREEN_WIDTH, MAP_OFFSET_Y - 2))
        pygame.draw.line(s, CYAN_DARK, (0, MAP_OFFSET_Y - 2),
                         (SCREEN_WIDTH, MAP_OFFSET_Y - 2), 1)

        # Ресурсы
        self._label(f'РЕСУРСЫ:  {resources}', 20, 18, CYAN, bold=True)

        # Волна
        wave_txt = f'ВОЛНА:  {wave} / {total_waves}'
        wsurf = self.f_med.render(wave_txt, True, YELLOW)
        s.blit(wsurf, wsurf.get_rect(center=(SCREEN_WIDTH // 2, 32)))

        # HP базы — полоса
        hp_ratio = max(0, base_hp / START_BASE_HP)
        bx = SCREEN_WIDTH - 280
        self._label('БАЗА:', bx, 18, GRAY_LIGHT, bold=True)
        hp_pct = self.f_med.render(f'{base_hp}%', True, GREEN if hp_ratio > 0.5 else RED)
        s.blit(hp_pct, (bx + 70, 18))
        bar_x, bar_y, bar_w, bar_h = bx + 120, 22, 130, 16
        pygame.draw.rect(s, (40, 15, 15), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
        col = GREEN if hp_ratio > 0.5 else (ORANGE if hp_ratio > 0.25 else RED)
        pygame.draw.rect(s, col, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h),
                         border_radius=3)
        pygame.draw.rect(s, CYAN_DARK, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=3)

        # Иконки шестерёнки/паузы (декоративные, не интерактивные)
        for i, sym in enumerate(['⚙', '‖']):
            bx2 = SCREEN_WIDTH - 55 + i * 28
            pygame.draw.rect(s, (25, 40, 70), (bx2, 12, 22, 22), border_radius=4)
            pygame.draw.rect(s, CYAN_DARK, (bx2, 12, 22, 22), 1, border_radius=4)

    # ── Боковая панель башен ──────────────────────────────────
    def draw_panel(self, resources):
        """Рисует левую панель со списком башен и их стоимостью."""
        s = self.screen
        # Фон панели
        pygame.draw.rect(s, HUD_BG, (0, MAP_OFFSET_Y, MAP_OFFSET_X - 1,
                                      SCREEN_HEIGHT - MAP_OFFSET_Y))
        pygame.draw.line(s, CYAN_DARK, (MAP_OFFSET_X - 1, MAP_OFFSET_Y),
                         (MAP_OFFSET_X - 1, SCREEN_HEIGHT), 1)

        # Заголовок
        t = self.f_small.render('БАШНИ', True, CYAN)
        s.blit(t, t.get_rect(centerx=MAP_OFFSET_X // 2, y=MAP_OFFSET_Y + 8))

        for ttype, rect in self.panel_rects.items():
            cfg = TOWER_TYPES[ttype]
            affordable = resources >= cfg['cost']
            selected   = (ttype == self.selected_type)
            hover      = (ttype == self.hover_type)

            # Фон кнопки
            bg = (20, 35, 65) if selected else (12, 20, 42) if hover else (10, 16, 35)
            border_col = CYAN if selected else (CYAN_DARK if hover else (30, 50, 80))
            bw = 2 if selected else 1
            pygame.draw.rect(s, bg, rect, border_radius=6)
            pygame.draw.rect(s, border_col, rect, bw, border_radius=6)

            # Иконка башни (цветной квадрат)
            ic = pygame.Rect(rect.x + 6, rect.y + 12, 40, 40)
            pygame.draw.rect(s, (cfg['color'][0]//4, cfg['color'][1]//4,
                                  cfg['color'][2]//4), ic, border_radius=4)
            pygame.draw.rect(s, cfg['color'], ic, 2, border_radius=4)
            dot_c = cfg['color']
            pygame.draw.circle(s, dot_c, ic.center, 10)

            # Название
            name_col = WHITE if affordable else GRAY
            nm = self.f_tiny.render(cfg['name'].upper(), True, name_col)
            s.blit(nm, (rect.x + 54, rect.y + 14))

            # Цена
            cost_col = YELLOW if affordable else (100, 90, 50)
            cs = self.f_small.render(f"{cfg['cost']} ◈", True, cost_col)
            s.blit(cs, (rect.x + 54, rect.y + 36))

            # Недоступно
            if not affordable:
                overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 90))
                s.blit(overlay, rect.topleft)

    # ── Нижняя панель info / upgrade ─────────────────────────
    def draw_info_bar(self, resources):
        """Рисует нижнюю информационную/upgrade-панель."""
        s = self.screen
        bar_y = SCREEN_HEIGHT - 80
        pygame.draw.rect(s, HUD_BG, (0, bar_y, SCREEN_WIDTH, 80))
        pygame.draw.line(s, CYAN_DARK, (0, bar_y), (SCREEN_WIDTH, bar_y), 1)

        t = self.selected_tower
        if t is None:
            # Показать описание выбранной башни в панели
            cfg = TOWER_TYPES[self.selected_type]
            ic = pygame.Rect(12, bar_y + 12, 50, 50)
            pygame.draw.rect(s, cfg['color'], ic, 2, border_radius=6)
            pygame.draw.circle(s, cfg['color'], ic.center, 18)
            nm = self.f_med.render(cfg['name'].upper() + ' БАШНЯ', True, WHITE)
            s.blit(nm, (74, bar_y + 10))
            desc_lines = [
                f"Урон: {cfg['damage']}",
                f"Скорострельность: {cfg['fire_rate']}",
                f"Дальность: {cfg['range']}",
            ]
            for i, ln in enumerate(desc_lines):
                col = GRAY_LIGHT
                ls = self.f_tiny.render(ln, True, col)
                s.blit(ls, (74 + (i % 2) * 160, bar_y + 36 + (i // 2) * 18))
            hint = self.f_tiny.render('Нажмите на клетку для постройки', True, CYAN_DARK)
            s.blit(hint, (74, bar_y + 60))
        else:
            # Показать info выбранной башни + кнопка Upgrade
            cfg = TOWER_TYPES[t.tower_type]
            ic = pygame.Rect(12, bar_y + 12, 50, 50)
            pygame.draw.rect(s, cfg['color'], ic, 2, border_radius=6)
            pygame.draw.circle(s, cfg['color'], ic.center, 18)
            nm = self.f_med.render(cfg['name'].upper() + f' (ур. {t.level})', True, WHITE)
            s.blit(nm, (74, bar_y + 8))
            stats = [
                f"Урон: {t.damage}",
                f"Дальность: {t.range_cells:.1f}",
            ]
            for i, ln in enumerate(stats):
                ls = self.f_tiny.render(ln, True, GRAY_LIGHT)
                s.blit(ls, (74 + i * 160, bar_y + 36))

            # Кнопка Улучшить
            btn = pygame.Rect(SCREEN_WIDTH - 200, bar_y + 16, 140, 46)
            can = resources >= t.upgrade_cost
            bcol = CYAN if can else GRAY
            pygame.draw.rect(s, (20, 40, 70) if can else (25, 25, 35),
                             btn, border_radius=6)
            pygame.draw.rect(s, bcol, btn, 2, border_radius=6)
            upt = self.f_small.render(
                f'УЛУЧШИТЬ  {t.upgrade_cost} ◈', True, bcol)
            s.blit(upt, upt.get_rect(center=btn.center))
            self._upgrade_btn_rect = btn
        return getattr(self, '_upgrade_btn_rect', None)

    # ── Экран главного меню ───────────────────────────────────
    def draw_menu(self, title_pulse):
        """Рисует главное меню с анимированным заголовком."""
        s = self.screen
        s.fill(BG_COLOR)
        self._draw_grid_bg()

        # Заголовок с пульсацией
        alpha = int(180 + 75 * title_pulse)
        col   = (0, alpha, min(255, alpha + 20))
        ts = self.f_big.render('CYBER  BASTION', True, col)
        s.blit(ts, ts.get_rect(center=(SCREEN_WIDTH // 2, 220)))
        sub = self.f_med.render('TOWER DEFENSE', True, CYAN_DARK)
        s.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 278)))

        # Линия
        pygame.draw.line(s, CYAN_DARK,
                         (SCREEN_WIDTH//2 - 200, 310),
                         (SCREEN_WIDTH//2 + 200, 310), 1)

        # Подсказка
        hint = self.f_med.render('Нажмите  ENTER  для начала', True, WHITE)
        s.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, 360)))

        desc = self.f_small.render(
            'Стройте башни, отражайте волны врагов, защищайте ядро базы',
            True, GRAY_LIGHT)
        s.blit(desc, desc.get_rect(center=(SCREEN_WIDTH // 2, 410)))

        pygame.display.flip()

    # ── Экран Game Over ───────────────────────────────────────
    def draw_gameover(self, score, victory=False):
        """Рисует экран Game Over / победы."""
        s = self.screen
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        s.blit(overlay, (0, 0))

        if victory:
            txt = self.f_big.render('ПОБЕДА!', True, YELLOW)
            col = GREEN
        else:
            txt = self.f_big.render('БАЗА УНИЧТОЖЕНА', True, RED_BRIGHT)
            col = RED

        s.blit(txt, txt.get_rect(center=(SCREEN_WIDTH // 2, 260)))
        sc = self.f_med.render(f'Очки: {score}', True, col)
        s.blit(sc, sc.get_rect(center=(SCREEN_WIDTH // 2, 330)))

        hint = self.f_med.render('R — заново     ESC — в меню', True, GRAY_LIGHT)
        s.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, 400)))
        pygame.display.flip()

    # ── Вспомогательные ───────────────────────────────────────
    def draw_wave_banner(self, wave, total_waves, alpha):
        """Временный баннер начала волны."""
        if alpha <= 0:
            return
        surf = pygame.Surface((500, 70), pygame.SRCALPHA)
        surf.fill((0, 0, 0, min(200, int(alpha * 2.2))))
        pygame.draw.rect(surf, (*CYAN, min(200, int(alpha * 2.2))),
                         (0, 0, 500, 70), 2, border_radius=8)
        txt = self.f_big.render(f'ВОЛНА  {wave} / {total_waves}', True,
                                 (255, 255, 255, min(255, int(alpha * 3))))
        surf.blit(txt, txt.get_rect(center=(250, 35)))
        self.screen.blit(surf, (SCREEN_WIDTH // 2 - 250,
                                 SCREEN_HEIGHT // 2 - 35))

    def _label(self, text, x, y, color, bold=False):
        f = self.f_med if bold else self.f_small
        s = f.render(text, True, color)
        self.screen.blit(s, (x, y))

    def _draw_grid_bg(self):
        """Рисует фоновую сетку для экрана меню."""
        for c in range(GRID_COLS + 1):
            x = MAP_OFFSET_X + c * CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR,
                             (x, MAP_OFFSET_Y), (x, MAP_OFFSET_Y + GRID_ROWS * CELL_SIZE))
        for r in range(GRID_ROWS + 1):
            y = MAP_OFFSET_Y + r * CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR,
                             (MAP_OFFSET_X, y),
                             (MAP_OFFSET_X + GRID_COLS * CELL_SIZE, y))
