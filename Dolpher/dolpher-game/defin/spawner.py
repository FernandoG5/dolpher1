# defin/spawner.py
import random
from pygame import Rect
from defin.entities import Vehicle, Log, Turtle

class Spawner:
    def __init__(self, row, entity_kind, direction, speed_range, size_range_tiles, gap_range, level_scale=1.0, images=None, tile=48, width=624):
        self.row = row
        self.entity_kind = entity_kind
        self.direction = direction
        self.speed_range = speed_range
        self.size_range_tiles = size_range_tiles
        self.gap_range = gap_range
        self.level_scale = level_scale
        self.timer = random.uniform(*self.gap_range)
        self.images = images or {}
        self.tile = tile
        self.screen_width = width

    def spawn_one(self):
        y = self.row * self.tile
        h = int(self.tile * 0.9)
        w_tiles = random.randint(*self.size_range_tiles)
        w = int(w_tiles * self.tile)
        if self.direction > 0:
            x = -w - self.tile
        else:
            x = self.screen_width + self.tile
        vx = random.uniform(*self.speed_range) * self.direction * self.level_scale
        rect = Rect(x, y + (self.tile - h)//2, w, h)

        if self.entity_kind == 'VEHICLE':
            img = self.images.get('car')
            return Vehicle(rect, vx, img)
        elif self.entity_kind == 'LOG':
            img = self.images.get('log')
            return Log(rect, vx, img)
        else:
            img = self.images.get('turtle')
            return Turtle(rect, vx, img)

    def update(self, dt, container_list):
        self.timer -= dt
        if self.timer <= 0:
            container_list.append(self.spawn_one())
            self.timer = random.uniform(*self.gap_range)
