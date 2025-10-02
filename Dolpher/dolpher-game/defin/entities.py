# defin/entities.py
import random
import pygame

class MovingEntity:
    def __init__(self, rect, vx, img):
        self.rect = rect
        self.vx = vx
        self.img = img
        self.alive = True

    def update(self, dt):
        self.rect.x += self.vx * dt
        # offscreen
        if self.rect.right < -2*self.rect.w or self.rect.left > 2000:
            self.alive = False

    def draw(self, surf):
        img_scaled = pygame.transform.scale(self.img, (self.rect.w, self.rect.h))
        surf.blit(img_scaled, self.rect.topleft)

class Vehicle(MovingEntity):
    pass

class Log(MovingEntity):
    pass

class Turtle(MovingEntity):
    def __init__(self, rect, vx, img):
        super().__init__(rect, vx, img)
        self.period_total = 6.0
        self.submerge_time = 1.4
        self.t = random.uniform(0, self.period_total)

    def update(self, dt):
        super().update(dt)
        self.t = (self.t + dt) % self.period_total

    @property
    def is_submerged(self):
        return self.t >= (self.period_total - self.submerge_time)

    def draw(self, surf):
        if self.is_submerged:
            return
        super().draw(surf)
