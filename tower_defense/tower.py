# tower.py — класс башни и класс пули
import pygame
import math
import random
from settings import *


class Bullet(pygame.sprite.Sprite):
    """Снаряд, выпущенный башней, летит к цели."""

    def __init__(self, x, y, target, damage, color, slow_factor=1.0):
        super().__init__()
        self.image = pygame.Surface((BULLET_RADIUS * 2 + 2,
                                     BULLET_RADIUS * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color,
                           (BULLET_RADIUS + 1, BULLET_RADIUS + 1), BULLET_RADIUS)
        # Свечение
        glow = (*color[:3], 80)
        pygame.draw.circle(self.image, glow,
                           (BULLET_RADIUS + 1, BULLET_RADIUS + 1), BULLET_RADIUS + 3)
        self.rect   = self.image.get_rect(center=(x, y))
        self.x      = float(x)
        self.y      = float(y)
        self.target = target
        self.damage = damage
        self.color  = color
        self.slow_factor = slow_factor
        self.speed  = BULLET_SPEED

    def update(self):
        """Летит к цели; при попадании наносит урон."""
        if not self.target or not self.target.alive():
            self.kill()
            return

        tx, ty = self.target.rect.centerx, self.target.rect.centery
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)

        if dist < self.speed + 4:
            # Попали
            slow_dur = 90 if self.slow_factor < 1.0 else 0
            self.target.take_damage(self.damage, self.slow_factor, slow_dur)
            self.kill()
        else:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            self.rect.center = (int(self.x), int(self.y))


class Tower(pygame.sprite.Sprite):
    """Оборонительная башня на клетке сетки.

    Автоматически выбирает ближайшего врага в радиусе,
    стреляет с заданной скорострельностью, поддерживает улучшение.
    """

    def __init__(self, grid_col, grid_row, tower_type):
        super().__init__()
        self.grid_col   = grid_col
        self.grid_row   = grid_row
        self.tower_type = tower_type
        cfg             = TOWER_TYPES[tower_type]

        self.damage     = cfg['damage']
        self.fire_rate  = cfg['fire_rate']
        self.range_cells= cfg['range']
        self.color      = cfg['color']
        self.b_color    = cfg['bullet_color']
        self.slow_factor= cfg.get('slow_factor', 1.0)
        self.level      = 1
        self.upgrade_cost = cfg['upgrade_cost']
        self.dmg_upgrade  = cfg['dmg_upgrade']

        # Экранные координаты центра клетки
        self.cx = MAP_OFFSET_X + grid_col * CELL_SIZE + CELL_SIZE // 2
        self.cy = MAP_OFFSET_Y + grid_row * CELL_SIZE + CELL_SIZE // 2
        self.range_px = self.range_cells * CELL_SIZE

        # Таймер стрельбы: fire_rate — вероятность выстрела за кадр
        self.fire_timer = 0
        self.fire_cooldown = int(FPS * (1.0 / (self.fire_rate * FPS)))

        self.image = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(
            topleft=(MAP_OFFSET_X + grid_col * CELL_SIZE,
                     MAP_OFFSET_Y + grid_row * CELL_SIZE))
        self._draw()

    def _draw(self):
        """Отрисовывает геометрический облик башни."""
        self.image.fill((0, 0, 0, 0))
        s  = CELL_SIZE
        cx, cy = s // 2, s // 2
        col = self.color
        lvl = self.level

        # Платформа
        pygame.draw.rect(self.image, (col[0]//4, col[1]//4, col[2]//4),
                         (4, 4, s - 8, s - 8), border_radius=6)
        pygame.draw.rect(self.image, col, (4, 4, s - 8, s - 8),
                         2, border_radius=6)

        if self.tower_type == 'gun':
            pygame.draw.circle(self.image, col, (cx, cy), 14)
            pygame.draw.circle(self.image, (20, 20, 40), (cx, cy), 14, 2)
            pygame.draw.rect(self.image, col, (cx - 3, 8, 6, cy - 6))
        elif self.tower_type == 'laser':
            pygame.draw.polygon(self.image, col, [
                (cx, 10), (cx+16, cy+10), (cx-16, cy+10)])
            pygame.draw.polygon(self.image, (20,20,40), [
                (cx, 10), (cx+16, cy+10), (cx-16, cy+10)], 2)
            pygame.draw.line(self.image, RED_BRIGHT, (cx, 10), (cx, cy), 3)
        elif self.tower_type == 'rocket':
            pygame.draw.circle(self.image, col, (cx, cy), 12)
            pygame.draw.polygon(self.image, ORANGE, [
                (cx-4, cy+6), (cx+4, cy+6), (cx, cy-16)])
        elif self.tower_type == 'plasma':
            for i in range(3):
                ang = math.radians(i * 120)
                px = int(cx + math.cos(ang) * 10)
                py = int(cy + math.sin(ang) * 10)
                pygame.draw.circle(self.image, col, (px, py), 7)
            pygame.draw.circle(self.image, WHITE, (cx, cy), 5)
        elif self.tower_type == 'slow':
            pygame.draw.circle(self.image, col, (cx, cy), 16)
            pygame.draw.circle(self.image, (20,20,40), (cx, cy), 16, 2)
            pygame.draw.circle(self.image, (20, 180, 180), (cx, cy), 8)

        # Звёздочки уровня
        for i in range(lvl - 1):
            px = 8 + i * 10
            pygame.draw.polygon(self.image, YELLOW, [
                (px, s-12), (px+3, s-7), (px+8, s-7),
                (px+4, s-4), (px+6, s), (px, s-4),
                (px-6, s), (px-4, s-4), (px-8, s-7), (px-3, s-7)])

    def upgrade(self):
        """Улучшить башню: +урон, +1 к уровню."""
        self.level  += 1
        self.damage += TOWER_TYPES[self.tower_type]['dmg_upgrade']
        self.range_cells += 0.5
        self.range_px = int(self.range_cells * CELL_SIZE)
        self._draw()

    def find_target(self, enemies):
        """Выбрать врага, который дальше всего прошёл по пути (приоритет)."""
        best = None
        best_idx = -1
        for e in enemies:
            dx = e.rect.centerx - self.cx
            dy = e.rect.centery  - self.cy
            if math.hypot(dx, dy) <= self.range_px:
                if e.path_idx > best_idx:
                    best_idx = e.path_idx
                    best = e
        return best

    def shoot(self, target, bullets_group):
        """Создать пулю и добавить в группу."""
        b = Bullet(self.cx, self.cy, target, self.damage,
                   self.b_color, self.slow_factor)
        bullets_group.add(b)

    def update(self, enemies, bullets_group):
        """Тик башни: поиск цели и выстрел по таймеру."""
        self.fire_timer += 1
        if self.fire_timer >= self.fire_cooldown:
            target = self.find_target(enemies)
            if target:
                self.shoot(target, bullets_group)
                self.fire_timer = 0

    def draw_range(self, surface):
        """Рисует полупрозрачный круг радиуса башни."""
        ring = pygame.Surface((self.range_px * 2, self.range_px * 2),
                              pygame.SRCALPHA)
        pygame.draw.circle(ring, (*self.color[:3], 25),
                           (self.range_px, self.range_px), self.range_px)
        pygame.draw.circle(ring, (*self.color[:3], 80),
                           (self.range_px, self.range_px), self.range_px, 1)
        surface.blit(ring, (self.cx - self.range_px, self.cy - self.range_px))


class Particle(pygame.sprite.Sprite):
    """Короткоживущая частица взрыва при гибели врага."""

    def __init__(self, x, y, color):
        super().__init__()
        sz = random.randint(3, 8)
        self.image = pygame.Surface((sz * 2, sz * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (sz, sz), sz)
        self.rect  = self.image.get_rect(center=(x, y))
        spd = random.uniform(1.5, 4.5)
        ang = random.uniform(0, 2 * math.pi)
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd
        self.lifetime = random.randint(18, 36)

    def update(self):
        self.rect.x  += int(self.vx)
        self.rect.y  += int(self.vy)
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()
