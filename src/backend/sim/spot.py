import pygame as pg
import random


class Spot:
    def __init__(
        self,
        id: int,
        x: float,
        y: float,
        w: float,
        h: float,
        s: bool = 0,
    ):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

        # 0 = empty, 1 = occupied
        self.state = s

        self.center: list[float] = [x + (w / 2), y + (h / 2)]

        self.DEBUGGING = False

        r = random.randint(0, 1)
        self.state = r

        if not self.state:
            self.c = "green"
        else:
            self.c = "red"

    def update(self):
        g = random.randint(1, 100)
        if g == 1:
            r = random.randint(0, 1)
            self.state = r

        if not self.state:
            self.c = "green"
        else:
            self.c = "red"

    def draw(self, screen: pg.Surface, ox: float, oy: float):
        pg.draw.rect(screen, self.c, (self.x + ox, self.y + oy, self.w, self.h), 2)

        if self.DEBUGGING:
            pg.draw.circle(screen, "white", self.center, 10)
