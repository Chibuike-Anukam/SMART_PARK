import pygame as pg


class Camera:
    def __init__(self, ox: float, oy: float, s: float):
        self.ox = ox  # offset x
        self.oy = oy  # offset y
        self.speed = s

    def update(self):
        keys = pg.key.get_pressed()

        if keys[pg.K_w] or keys[pg.K_UP]:
            self.oy -= self.speed
        if keys[pg.K_a] or keys[pg.K_LEFT]:
            self.ox -= self.speed
        if keys[pg.K_s] or keys[pg.K_DOWN]:
            self.oy += self.speed
        if keys[pg.K_d] or keys[pg.K_RIGHT]:
            self.ox += self.speed

        if keys[pg.K_r]:
            self.ox = 0
            self.oy = 0

        dx, dy = pg.mouse.get_rel()
        if pg.mouse.get_pressed()[0]:
            self.ox += dx
            self.oy += dy
