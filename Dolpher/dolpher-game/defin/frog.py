# defin/frog.py
from pygame import Rect
from defin.constants import TILE, ROWS
from defin.utils import grid_to_px, in_bounds_rect  # below I'll add utils; or inline small helpers

class Frog:
    def __init__(self, spawn_col, spawn_row, tile=TILE):
        self.w = int(tile * 0.9)
        self.h = int(tile * 0.9)
        self.spawn_col = spawn_col
        self.spawn_row = spawn_row
        self.input_cooldown = 0.0
        self.cooldown_time = 0.12
        self.reset()

    def reset(self):
        x, y = (self.spawn_col * 48, self.spawn_row * 48)  # usa grid_to_px si lo importas
        self.rect = Rect(x+(48-self.w)//2, y+(48-self.h)//2, self.w, self.h)
        self.on_platform = None
        self.furthest_row = self.spawn_row
        self.alive = True

    def row(self):
        return max(0, min(ROWS-1, self.rect.centery // 48))

    def move(self, dx_tiles, dy_tiles):
        self.rect.x += dx_tiles * 48
        self.rect.y += dy_tiles * 48

    def update(self, dt):
        if self.input_cooldown > 0:
            self.input_cooldown -= dt

    def draw(self, surf, img):
        from pygame import transform
        img_scaled = transform.scale(img, (self.rect.w, self.rect.h))
        surf.blit(img_scaled, self.rect.topleft)
