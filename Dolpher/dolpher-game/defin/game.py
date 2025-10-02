# defin/game.py
import random
import pygame
from pygame import Rect
from .constants import *
from .spawner import Spawner
from .frog import Frog

class Game:
    def __init__(self, images, screen):
        self.images = images
        self.screen = screen
        self.level = 1
        self.score = 0
        self.lives = 5
        self.home_occupied = [False]*5
        self.state = 'PLAYING'
        self.time_left = TIME_PER_ATTEMPT
        spawn_row = max(i for i,t in enumerate(LANE_LAYOUT) if t == 'SAFE')
        spawn_col = COLS // 2
        self.frog = Frog(spawn_col, spawn_row)
        self.vehicles = []
        self.platforms = []
        self.spawners = []
        self.home_rects = []
        for idx, c in enumerate(HOME_COLS):
            x, y = c * TILE, 0
            self.home_rects.append(Rect(x+4, y+4, TILE-8, TILE-8))
        self.build_spawners()

    def build_spawners(self):
        self.vehicles.clear()
        self.platforms.clear()
        self.spawners.clear()
        level_scale = 1.0 + (self.level-1)*0.12
        for r, kind in enumerate(LANE_LAYOUT):
            if kind == 'ROAD':
                direction = -1 if (r % 2 == 0) else 1
                speed_range = (50, 120)
                size_tiles  = (2, 3)
                gap_range   = (2.2, 5)
                s = Spawner(r, 'VEHICLE', direction, speed_range, size_tiles, gap_range, level_scale, images=self.images, tile=TILE, width=WIDTH)
                self.spawners.append(s)
            elif kind == 'RIVER':
                direction = 1 if (r % 2 == 0) else -1
                speed_range = (80, 150)
                gap_range   = (1.3, 2.5)
                if r % 3 == 0:
                    size_tiles = (1, 2)
                    self.spawners.append(Spawner(r, 'TURTLE', direction, speed_range, size_tiles, gap_range, level_scale, images=self.images, tile=TILE, width=WIDTH))
                else:
                    size_tiles = (2, 3)
                    self.spawners.append(Spawner(r, 'LOG', direction, speed_range, size_tiles, gap_range, level_scale, images=self.images, tile=TILE, width=WIDTH))

    def reset_attempt(self, lose_life=True):
        if lose_life:
            self.lives -= 1
            if self.lives <= 0:
                self.state = 'GAMEOVER'
                return
        self.time_left = TIME_PER_ATTEMPT
        self.frog.reset()

    def all_homes_filled(self):
        return all(self.home_occupied)

    def next_level(self):
        self.level += 1
        self.home_occupied = [False]*5
        self.build_spawners()
        self.reset_attempt(lose_life=False)
        self.state = 'PLAYING'

    def handle_input(self, key):
        if self.state != 'PLAYING':
            return
        if self.frog.input_cooldown > 0:
            return
        dx = dy = 0
        if key == pygame.K_UP: dy = -1
        elif key == pygame.K_DOWN: dy = 1
        elif key == pygame.K_LEFT: dx = -1
        elif key == pygame.K_RIGHT: dx = 1
        else: return
        prev_row = self.frog.row()
        self.frog.move(dx, dy)
        if not (0 <= self.frog.rect.left and self.frog.rect.right <= WIDTH and 0 <= self.frog.rect.top and self.frog.rect.bottom <= HEIGHT):
            self.reset_attempt(lose_life=True)
            return
        new_row = self.frog.row()
        if new_row < self.frog.furthest_row:
            self.score += POINT_PER_NEW_ROW
            self.frog.furthest_row = new_row
        self.frog.input_cooldown = self.frog.cooldown_time

    def update(self, dt):
        if self.state != 'PLAYING':
            return
        self.time_left -= dt
        if self.time_left <= 0:
            self.reset_attempt(lose_life=True)
            return
        for sp in self.spawners:
            if LANE_LAYOUT[sp.row] == 'ROAD':
                sp.update(dt, self.vehicles)
            elif LANE_LAYOUT[sp.row] == 'RIVER':
                sp.update(dt, self.platforms)
        for v in self.vehicles: v.update(dt)
        for p in self.platforms: p.update(dt)
        self.vehicles = [v for v in self.vehicles if v.alive]
        self.platforms = [p for p in self.platforms if p.alive]
        self.frog.update(dt)
        r = self.frog.row()
        kind = LANE_LAYOUT[r]
        # lógica de hogar
        if r == 0:
            on_empty_home = False
            for i, rect in enumerate(self.home_rects):
                if self.frog.rect.colliderect(rect):
                    if not self.home_occupied[i]:
                        self.home_occupied[i] = True
                        self.score += POINT_PER_HOME
                        self.reset_attempt(lose_life=False)
                        if self.all_homes_filled():
                            self.state = 'LEVEL_CLEARED'
                    else:
                        self.reset_attempt(lose_life=True)
                    on_empty_home = True
                    break
            if not on_empty_home and self.state == 'PLAYING':
                self.reset_attempt(lose_life=True)
            return
        if kind == 'ROAD':
            for v in self.vehicles:
                if self.frog.rect.colliderect(v.rect):
                    self.reset_attempt(lose_life=True)
                    return
        elif kind == 'RIVER':
            supported = False
            carry_vx = 0.0
            for p in self.platforms:
                if self.frog.rect.colliderect(p.rect):
                    # asume Turtle tiene is_submerged
                    try:
                        submerged = getattr(p, "is_submerged", False)
                        if hasattr(p, "is_submerged") and p.is_submerged:
                            continue
                    except:
                        pass
                    supported = True
                    carry_vx = p.vx
            if supported:
                self.frog.rect.x += int(carry_vx * dt)
                if not (0 <= self.frog.rect.left and self.frog.rect.right <= WIDTH and 0 <= self.frog.rect.top and self.frog.rect.bottom <= HEIGHT):
                    self.reset_attempt(lose_life=True)
                    return
            else:
                self.reset_attempt(lose_life=True)
                return

    def draw_grid_bg(self, surf):
        surf.blit(self.images['background'], (0,0))
        for row in range(ROWS):
            kind = LANE_LAYOUT[row]
            rect = pygame.Rect(0, row*TILE, WIDTH, TILE)
            if kind == 'SAFE':
                s = pygame.Surface((WIDTH, TILE), pygame.SRCALPHA)
                s.fill((236,226,198,100))
                surf.blit(s, (0, row*TILE))
            elif kind in ('ROAD','RIVER'):
                s = pygame.Surface((WIDTH, TILE), pygame.SRCALPHA)
                s.fill((30,90,140,100))
                surf.blit(s, (0, row*TILE))
        for i, r in enumerate(self.home_rects):
            color = (236,226,198,150) if not self.home_occupied[i] else (90,190,110,200)
            s = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            s.fill(color)
            surf.blit(s, r.topleft)
            if self.home_occupied[i]:
                img_scaled = pygame.transform.scale(self.images['home_frog'], (r.w, r.h))
                surf.blit(img_scaled, r.topleft)

    def draw_hud(self, surf, font, font2):
        hud_text = f"Puntos: {self.score}   Vidas: {self.lives}   Nivel: {self.level}   Tiempo: {int(self.time_left)}s"
        txt = font.render(hud_text, True, WHITE)
        s = pygame.Surface((WIDTH, 30), pygame.SRCALPHA)
        s.fill((0,0,0,150))
        surf.blit(s, (0, 0))
        surf.blit(txt, (8, 6))

    def draw(self, surf, font, font2):
        self.draw_grid_bg(surf)
        for v in self.vehicles: v.draw(surf)
        for p in self.platforms: p.draw(surf)
        if self.state == 'PLAYING':
            self.frog.draw(surf, self.images['frog'])
        self.draw_hud(surf, font, font2)

        if self.state == 'LEVEL_CLEARED':
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0,0,0,160))
            surf.blit(shade,(0,0))
            txt1 = font2.render("¡Nivel completado!", True, WHITE)
            txt2 = font.render("Pulsa ENTER para continuar", True, WHITE)
            surf.blit(txt1, (WIDTH//2-txt1.get_width()//2, HEIGHT//2-40))
            surf.blit(txt2, (WIDTH//2-txt2.get_width()//2, HEIGHT//2+8))

        if self.state == 'GAMEOVER':
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0,0,0,180))
            surf.blit(shade,(0,0))
            txt1 = font2.render("GAME OVER", True, RED)
            txt2 = font.render("Pulsa R para reiniciar", True, WHITE)
            txt3 = font.render(f"Puntuación final: {self.score}", True, WHITE)
            surf.blit(txt1, (WIDTH//2-txt1.get_width()//2, HEIGHT//2-60))
            surf.blit(txt3, (WIDTH//2-txt3.get_width()//2, HEIGHT//2-16))
            surf.blit(txt2, (WIDTH//2-txt2.get_width()//2, HEIGHT//2+24))

        if self.state == 'PAUSED':
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0,0,0,180))
            surf.blit(shade,(0,0))
            txt1 = font2.render("PAUSA", True, WHITE)
            txt2 = font.render("Pulsa P para continuar", True, WHITE)
            surf.blit(txt1, (WIDTH//2 - txt1.get_width()//2, HEIGHT//2 - 40))
            surf.blit(txt2, (WIDTH//2 - txt2.get_width()//2, HEIGHT//2 + 10))
