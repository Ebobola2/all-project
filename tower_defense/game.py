# game.py — основной класс Game: игровой цикл, карта, волны, логика
import pygame
import math
import random
from settings import *
from enemy  import Enemy
from tower  import Tower, Particle
from ui     import UI


# ── Карта (путь врагов) ────────────────────────────────────────────
# Координаты в клетках сетки (col, row); первая точка — вход, последняя — база
RAW_PATH = [
    (0,  1), (3,  1), (3,  4), (6,  4),
    (6,  1), (9,  1), (9,  7), (12, 7),
    (12, 4), (15, 4),
]

def path_to_pixels(raw):
    """Конвертирует путь из клеток в пиксельные координаты центров."""
    return [
        (MAP_OFFSET_X + c * CELL_SIZE + CELL_SIZE // 2,
         MAP_OFFSET_Y + r * CELL_SIZE + CELL_SIZE // 2)
        for c, r in raw
    ]

# Пересчитать путь с промежуточными точками для плавности
def expand_path(raw):
    """Расширяет путь, добавляя все клетки вдоль прямых отрезков."""
    full = []
    for i in range(len(raw) - 1):
        c0, r0 = raw[i]
        c1, r1 = raw[i+1]
        dc = (1 if c1 > c0 else -1 if c1 < c0 else 0)
        dr = (1 if r1 > r0 else -1 if r1 < r0 else 0)
        c, r = c0, r0
        while (c, r) != (c1, r1):
            full.append((c, r))
            c += dc
            r += dr
    full.append(raw[-1])
    return full

PATH_CELLS = expand_path(RAW_PATH)
PATH_PX    = path_to_pixels(PATH_CELLS)

# Набор клеток, занятых путём
PATH_SET = set(PATH_CELLS)


class Game:
    """Основной класс игры Tower Defense 'Cyber Bastion'.

    Содержит игровой цикл, управление волнами, отрисовку карты,
    взаимодействие с мышью и обработку всей игровой логики.
    """

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock   = pygame.time.Clock()
        self.running = True
        self.ui      = UI(self.screen)

        # Состояние игры
        self.state = 'menu'    # 'menu' | 'playing' | 'gameover' | 'victory'
        self.menu_timer = 0
        self.new_game()

    # ── Инициализация нового раунда ────────────────────────────
    def new_game(self):
        """Сбросить все игровые объекты для нового раунда."""
        self.resources = START_RESOURCES
        self.base_hp   = START_BASE_HP
        self.score     = 0
        self.wave      = 0
        self.wave_active  = False
        self.wave_banner  = 0        # таймер баннера волны
        self.spawn_timer  = 0
        self.enemies_to_spawn = []   # очередь типов врагов
        self.between_waves = True    # ожидание кнопки "Начать волну"

        # Группы спрайтов
        self.towers   = pygame.sprite.Group()
        self.enemies  = pygame.sprite.Group()
        self.bullets  = pygame.sprite.Group()
        self.particles= pygame.sprite.Group()

        # Сетка занятости клеток
        self.grid = {}    # (col, row): Tower

        # Сброс UI
        self.ui.selected_type  = 'gun'
        self.ui.selected_tower = None

    # ── Обработка событий ──────────────────────────────────────
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if self.state == 'menu':
                    if event.key == pygame.K_RETURN:
                        self.state = 'playing'
                elif self.state == 'gameover' or self.state == 'victory':
                    if event.key == pygame.K_r:
                        self.new_game()
                        self.state = 'playing'
                    elif event.key == pygame.K_ESCAPE:
                        self.new_game()
                        self.state = 'menu'
                elif self.state == 'playing':
                    if event.key == pygame.K_ESCAPE:
                        self.state = 'menu'

            elif event.type == pygame.MOUSEBUTTONDOWN and self.state == 'playing':
                self._handle_click(event.pos, event.button)

            elif event.type == pygame.MOUSEMOTION and self.state == 'playing':
                self._handle_hover(event.pos)

    def _handle_hover(self, pos):
        """Обновить hover-состояние кнопок панели."""
        self.ui.hover_type = None
        for ttype, rect in self.ui.panel_rects.items():
            if rect.collidepoint(pos):
                self.ui.hover_type = ttype
                return

    def _handle_click(self, pos, button):
        """Обработать клик мышью: выбор башни / постройка / upgrade."""
        mx, my = pos

        # Клик по кнопке "Начать волну"
        btn_rect = pygame.Rect(SCREEN_WIDTH - 260, SCREEN_HEIGHT - 70, 240, 50)
        if btn_rect.collidepoint(pos) and self.between_waves:
            self._start_next_wave()
            return

        # Клик по боковой панели — выбрать тип башни
        for ttype, rect in self.ui.panel_rects.items():
            if rect.collidepoint(pos):
                self.ui.selected_type  = ttype
                self.ui.selected_tower = None
                return

        # Клик по кнопке Upgrade
        upbtn = getattr(self.ui, '_upgrade_btn_rect', None)
        if upbtn and upbtn.collidepoint(pos) and self.ui.selected_tower:
            t = self.ui.selected_tower
            if self.resources >= t.upgrade_cost:
                self.resources -= t.upgrade_cost
                t.upgrade()
            return

        # Клик по карте
        col = (mx - MAP_OFFSET_X) // CELL_SIZE
        row = (my - MAP_OFFSET_Y) // CELL_SIZE
        if not (0 <= col < GRID_COLS and 0 <= row < GRID_ROWS):
            self.ui.selected_tower = None
            return

        # Если на клетке уже башня — выбрать её
        if (col, row) in self.grid:
            self.ui.selected_tower = self.grid[(col, row)]
            return

        # Нельзя строить на пути
        if (col, row) in PATH_SET:
            return

        # Построить башню
        cfg = TOWER_TYPES[self.ui.selected_type]
        if self.resources >= cfg['cost']:
            self.resources -= cfg['cost']
            t = Tower(col, row, self.ui.selected_type)
            self.towers.add(t)
            self.grid[(col, row)] = t
            self.ui.selected_tower = t

    # ── Запуск волны ────────────────────────────────────────────
    def _start_next_wave(self):
        """Запустить следующую волну врагов."""
        self.wave += 1
        if self.wave > TOTAL_WAVES:
            return
        self.between_waves = False
        self.wave_active   = True
        self.wave_banner   = 150
        self.spawn_timer   = 0

        # Сформировать очередь врагов
        count = ENEMIES_PER_WAVE + (self.wave - 1) * WAVE_ENEMY_SCALE
        self.enemies_to_spawn = []
        for _ in range(count):
            # С ростом волн добавляются тяжёлые и быстрые
            roll = random.random()
            if self.wave >= 4 and roll < 0.2:
                self.enemies_to_spawn.append('tank')
            elif self.wave >= 2 and roll < 0.4:
                self.enemies_to_spawn.append('fast')
            else:
                self.enemies_to_spawn.append('normal')
        random.shuffle(self.enemies_to_spawn)

    # ── Обновление состояния ────────────────────────────────────
    def update(self):
        if self.state != 'playing':
            return

        # Спаун врагов
        if self.wave_active and self.enemies_to_spawn:
            self.spawn_timer += 1
            if self.spawn_timer >= SPAWN_INTERVAL:
                self.spawn_timer = 0
                etype = self.enemies_to_spawn.pop(0)
                e = Enemy(PATH_PX, self.wave, etype)
                self.enemies.add(e)

        # Волна завершена
        if self.wave_active and not self.enemies_to_spawn and len(self.enemies) == 0:
            self.wave_active   = False
            self.between_waves = True
            self.resources    += WAVE_BONUS
            if self.wave >= TOTAL_WAVES:
                self.state = 'victory'
                return

        # Обновить баннер волны
        if self.wave_banner > 0:
            self.wave_banner -= 1

        # Обновить врагов
        for e in list(self.enemies):
            reached_base = e.update()
            if reached_base:
                self.base_hp -= 10
                e.kill()
                if self.base_hp <= 0:
                    self.state = 'gameover'
                    return
            elif e.hp <= 0:
                # Частицы взрыва
                for _ in range(12):
                    p = Particle(e.rect.centerx, e.rect.centery, e.color)
                    self.particles.add(p)
                self.score     += e.max_hp // 5
                self.resources += KILL_BONUS
                e.kill()

        # Обновить башни
        for t in self.towers:
            t.update(self.enemies, self.bullets)

        # Обновить пули
        self.bullets.update()

        # Обновить частицы
        self.particles.update()

    # ── Отрисовка ────────────────────────────────────────────────
    def draw(self):
        self.screen.fill(BG_COLOR)

        if self.state == 'menu':
            import math as _m
            pulse = _m.sin(self.menu_timer * 0.04)
            self.menu_timer += 1
            self.ui.draw_menu(pulse)
            return

        # ── Карта ──────────────────────────────────────────────
        self._draw_map()

        # ── Радиус выбранной башни ─────────────────────────────
        if self.ui.selected_tower and self.ui.selected_tower.alive():
            self.ui.selected_tower.draw_range(self.screen)

        # ── Частицы ────────────────────────────────────────────
        self.particles.draw(self.screen)

        # ── Враги + HP-бары ────────────────────────────────────
        self.enemies.draw(self.screen)
        for e in self.enemies:
            e.draw_healthbar(self.screen)

        # ── Башни ──────────────────────────────────────────────
        self.towers.draw(self.screen)

        # ── Пули ───────────────────────────────────────────────
        self.bullets.draw(self.screen)

        # ── HUD и панели ───────────────────────────────────────
        self.ui.draw_hud(self.resources, self.wave, TOTAL_WAVES, self.base_hp)
        self.ui.draw_panel(self.resources)
        self.ui.draw_info_bar(self.resources)

        # ── Кнопка "Начать волну" ──────────────────────────────
        if self.between_waves and self.wave < TOTAL_WAVES:
            self._draw_start_wave_btn()

        # ── Баннер волны ───────────────────────────────────────
        self.ui.draw_wave_banner(self.wave, TOTAL_WAVES, self.wave_banner)

        # ── Превью башни на курсоре ────────────────────────────
        self._draw_tower_preview()

        pygame.display.flip()

        # ── Оверлей Game Over / Victory ────────────────────────
        if self.state in ('gameover', 'victory'):
            self.ui.draw_gameover(self.score, self.state == 'victory')

    def _draw_map(self):
        """Рисует сетку, путь врагов, ядро базы."""
        s = self.screen
        map_rect = pygame.Rect(MAP_OFFSET_X, MAP_OFFSET_Y,
                               GRID_COLS * CELL_SIZE, GRID_ROWS * CELL_SIZE)
        pygame.draw.rect(s, DARK_BLUE, map_rect)

        # Путевые клетки
        for c, r in PATH_CELLS:
            rx = MAP_OFFSET_X + c * CELL_SIZE
            ry = MAP_OFFSET_Y + r * CELL_SIZE
            pygame.draw.rect(s, PATH_COLOR, (rx, ry, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(s, PATH_EDGE,  (rx, ry, CELL_SIZE, CELL_SIZE), 1)

        # Стрелки направления на пути
        for i in range(1, len(PATH_CELLS) - 1, 2):
            c, r = PATH_CELLS[i]
            nc, nr = PATH_CELLS[i + 1]
            cx = MAP_OFFSET_X + c * CELL_SIZE + CELL_SIZE // 2
            cy = MAP_OFFSET_Y + r * CELL_SIZE + CELL_SIZE // 2
            dc, dr = nc - c, nr - r
            ang = math.atan2(dr, dc)
            ax = cx + math.cos(ang) * 10
            ay = cy + math.sin(ang) * 10
            pygame.draw.polygon(s, (40, 80, 120), [
                (int(ax), int(ay)),
                (int(cx + math.cos(ang + 2.4) * 8),
                 int(cy + math.sin(ang + 2.4) * 8)),
                (int(cx + math.cos(ang - 2.4) * 8),
                 int(cy + math.sin(ang - 2.4) * 8)),
            ])

        # Сетка
        for c in range(GRID_COLS + 1):
            x = MAP_OFFSET_X + c * CELL_SIZE
            pygame.draw.line(s, GRID_COLOR, (x, MAP_OFFSET_Y),
                             (x, MAP_OFFSET_Y + GRID_ROWS * CELL_SIZE))
        for r in range(GRID_ROWS + 1):
            y = MAP_OFFSET_Y + r * CELL_SIZE
            pygame.draw.line(s, GRID_COLOR, (MAP_OFFSET_X, y),
                             (MAP_OFFSET_X + GRID_COLS * CELL_SIZE, y))

        # Ядро базы (правая нижняя область)
        core_c, core_r = RAW_PATH[-1]
        kx = MAP_OFFSET_X + core_c * CELL_SIZE
        ky = MAP_OFFSET_Y + (core_r - 1) * CELL_SIZE
        core_rect = pygame.Rect(kx, ky, CELL_SIZE, CELL_SIZE * 2)
        pygame.draw.rect(s, (10, 30, 60), core_rect, border_radius=8)
        pygame.draw.rect(s, CYAN, core_rect, 2, border_radius=8)
        # Кристалл
        ccx, ccy = core_rect.centerx, core_rect.centery
        pygame.draw.polygon(s, (60, 180, 255), [
            (ccx,     ccy - 28),
            (ccx + 16, ccy - 8),
            (ccx + 12, ccy + 22),
            (ccx - 12, ccy + 22),
            (ccx - 16, ccy - 8),
        ])
        pygame.draw.polygon(s, CYAN, [
            (ccx,     ccy - 28),
            (ccx + 16, ccy - 8),
            (ccx + 12, ccy + 22),
            (ccx - 12, ccy + 22),
            (ccx - 16, ccy - 8),
        ], 2)
        pygame.draw.polygon(s, (160, 220, 255), [
            (ccx, ccy - 28),
            (ccx + 16, ccy - 8),
            (ccx,      ccy + 4),
        ])

        # Подпись
        try:
            from ui import _font
            f = _font(13)
            label = f.render('ЯДРО БАЗЫ', True, CYAN)
            s.blit(label, label.get_rect(centerx=ccx, bottom=ky - 2))
        except Exception:
            pass

        # Точка входа врагов
        ex = MAP_OFFSET_X - 2
        ey = MAP_OFFSET_Y + PATH_CELLS[0][1] * CELL_SIZE + CELL_SIZE // 2
        pygame.draw.polygon(s, RED_BRIGHT, [
            (ex, ey - 10),
            (ex + 16, ey),
            (ex, ey + 10),
        ])

    def _draw_start_wave_btn(self):
        """Рисует кнопку 'Начать следующую волну'."""
        btn = pygame.Rect(SCREEN_WIDTH - 260, SCREEN_HEIGHT - 70, 240, 50)
        nw  = self.wave + 1
        can = nw <= TOTAL_WAVES
        col = CYAN if can else GRAY
        pygame.draw.rect(self.screen, (10, 30, 55), btn, border_radius=8)
        pygame.draw.rect(self.screen, col, btn, 2, border_radius=8)
        from ui import _font
        f   = _font(16, bold=True)
        txt = f.render(f'НАЧАТЬ ВОЛНУ  {nw}  ▶', True, col)
        self.screen.blit(txt, txt.get_rect(center=btn.center))

    def _draw_tower_preview(self):
        """Рисует полупрозрачный превью башни под курсором."""
        mx, my = pygame.mouse.get_pos()
        col = (mx - MAP_OFFSET_X) // CELL_SIZE
        row = (my - MAP_OFFSET_Y) // CELL_SIZE
        if not (0 <= col < GRID_COLS and 0 <= row < GRID_ROWS):
            return
        if (col, row) in PATH_SET or (col, row) in self.grid:
            return
        cfg = TOWER_TYPES[self.ui.selected_type]
        can = self.resources >= cfg['cost']
        oc  = (0, 200, 100, 60) if can else (200, 50, 50, 60)
        rx  = MAP_OFFSET_X + col * CELL_SIZE
        ry  = MAP_OFFSET_Y + row * CELL_SIZE
        overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        overlay.fill(oc)
        pygame.draw.rect(overlay, cfg['color'] if can else RED,
                         (0, 0, CELL_SIZE, CELL_SIZE), 2, border_radius=4)
        self.screen.blit(overlay, (rx, ry))

    # ── Главный цикл ─────────────────────────────────────────────
    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
        pygame.quit()
