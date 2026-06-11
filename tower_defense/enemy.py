# enemy.py — класс врага, движущегося по пути
import pygame
import math
from settings import *


class Enemy(pygame.sprite.Sprite):
    """Враг, следующий по заданному пути к базе.

    Поддерживает эффект замедления (slow), полосу здоровья,
    нарастание характеристик по волнам.
    """

    def __init__(self, path_points, wave_num, enemy_type='normal'):
        super().__init__()
        self.path = path_points
        self.path_idx = 0           # текущая точка пути
        self.wave = wave_num
        self.enemy_type = enemy_type

        # ── Масштабирование по волне ──────────────────
        hp_mult    = ENEMY_HP_SCALE    ** (wave_num - 1)
        spd_mult   = ENEMY_SPEED_SCALE ** (wave_num - 1)
        self.max_hp = int(ENEMY_BASE_HP * hp_mult)
        self.hp     = self.max_hp
        self.base_speed  = ENEMY_BASE_SPEED * spd_mult
        self.speed       = self.base_speed

        # ── Внешний вид ───────────────────────────────
        sz = 28
        if enemy_type == 'fast':
            sz = 22
            self.max_hp = max(30, self.max_hp // 2)
            self.hp     = self.max_hp
            self.base_speed *= 2
            self.speed      = self.base_speed
            self.color = (255, 180, 50)
        elif enemy_type == 'tank':
            sz = 36
            self.max_hp = self.max_hp * 3
            self.hp     = self.max_hp
            self.base_speed *= 0.5
            self.speed      = self.base_speed
            self.color = (180, 80, 255)
        else:
            self.color = (RED_BRIGHT[0], RED_BRIGHT[1], RED_BRIGHT[2])

        self.size = sz
        self.image = pygame.Surface((sz + 4, sz + 4), pygame.SRCALPHA)
        self.rect  = self.image.get_rect()

        # Стартовая позиция
        sx, sy = self.path[0]
        self.x = float(sx)
        self.y = float(sy)
        self.rect.center = (int(self.x), int(self.y))

        # Эффект замедления
        self.slow_timer = 0
        self.slow_factor = 1.0

        # Анимация попадания
        self.hit_flash = 0

        self._draw_sprite()

    def _draw_sprite(self):
        """Отрисовывает пиксельный облик врага на surface."""
        s = self.size
        surf = self.image
        surf.fill((0, 0, 0, 0))
        cx, cy = s // 2 + 2, s // 2 + 2

        # Корпус
        col = self.color if self.hit_flash == 0 else WHITE
        pygame.draw.polygon(surf, col, [
            (cx,     cy - s//2),
            (cx + s//2, cy),
            (cx,     cy + s//2),
            (cx - s//2, cy),
        ])
        # Обводка
        pygame.draw.polygon(surf, (20, 20, 40), [
            (cx,     cy - s//2),
            (cx + s//2, cy),
            (cx,     cy + s//2),
            (cx - s//2, cy),
        ], 2)
        # Центральная точка
        inner = (min(col[0]+60,255), min(col[1]+60,255), min(col[2]+60,255))
        pygame.draw.circle(surf, inner, (cx, cy), s // 5)

    def update(self):
        """Перемещает врага по пути, обновляет эффекты."""
        # Обновить замедление
        if self.slow_timer > 0:
            self.slow_timer -= 1
            self.speed = self.base_speed * self.slow_factor
        else:
            self.slow_factor = 1.0
            self.speed = self.base_speed

        # Обновить вспышку попадания
        if self.hit_flash > 0:
            self.hit_flash -= 1
            self._draw_sprite()

        # Движение к следующей точке пути
        if self.path_idx + 1 >= len(self.path):
            return True   # достиг базы

        tx, ty = self.path[self.path_idx + 1]
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist < self.speed:
            self.x = float(tx)
            self.y = float(ty)
            self.path_idx += 1
        else:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

        self.rect.center = (int(self.x), int(self.y))
        return False

    def take_damage(self, dmg, slow_factor=1.0, slow_duration=0):
        """Получить урон и, опционально, замедление."""
        self.hp -= dmg
        self.hit_flash = 6
        if slow_factor < 1.0 and slow_duration > 0:
            self.slow_factor = slow_factor
            self.slow_timer  = slow_duration

    def draw_healthbar(self, surface):
        """Рисует полоску HP над врагом."""
        bar_w = self.size + 8
        bar_h = 4
        bx = self.rect.centerx - bar_w // 2
        by = self.rect.top - 8
        # Фон
        pygame.draw.rect(surface, (60, 20, 20), (bx, by, bar_w, bar_h))
        # Заполнение
        ratio = max(0, self.hp / self.max_hp)
        if ratio > 0.6:
            hcol = GREEN
        elif ratio > 0.3:
            hcol = ORANGE
        else:
            hcol = RED_BRIGHT
        pygame.draw.rect(surface, hcol, (bx, by, int(bar_w * ratio), bar_h))
