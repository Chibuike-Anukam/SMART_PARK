import pygame as pg

pg.font.init()
font = pg.font.SysFont("Fredoka", 20, True)


class Node:
    def __init__(
        self,
        id: int,
        x: float,
        y: float,
        r: float,
        n: list[int],
        spot_id: int,
        s: bool = 0,
    ):
        self.id = id
        self.x = x
        self.y = y
        self.r = r
        self.spot_id = spot_id

        # 0 = not using, 1 = using
        self.state = s

        self.center: list[float] = [x, y]

        self.n: dict[int, float] = n  # neighboring node ids and the distance to them

        self.DEBUGGING = False

    def is_touching_mouse(self, mx: int, my: int, ox: float, oy: float):
        return (
            mx > self.x - self.r + ox
            and mx < self.x + self.r + ox
            and my > self.y - self.r + oy
            and my < self.y + self.r + oy
        )

    def update(self):
        pass

    def draw(self, screen: pg.Surface, ox: float, oy: float):
        if self.state:
            pg.draw.circle(
                screen,
                "white",
                (self.center[0] + ox, self.center[1] + oy),
                self.r + 10,
                2,
            )

        pg.draw.circle(
            screen, "purple", (self.center[0] + ox, self.center[1] + oy), self.r
        )

        if self.DEBUGGING:
            center_text_surface = font.render(f"{self.id}", True, "yellow")
            center_text_rect = (
                self.center[0] - (center_text_surface.width / 2) + ox,
                self.center[1] - (center_text_surface.height / 2) + oy,
            )

            screen.blit(center_text_surface, center_text_rect)
