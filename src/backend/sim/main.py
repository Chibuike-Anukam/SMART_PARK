import pygame as pg
import pywinstyles
import sys

from src.backend.sim.spot import Spot


class Simulation:
    def __init__(self):
        pg.init()
        pg.font.init()

        self.SCREEN_WIDTH = 1280
        self.SCREEN_HEIGHT = 720

        self.screen = pg.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pg.display.set_caption("Smark Park Simulation")
        pywinstyles.change_header_color(self.screen, "black")

        self.clock = pg.time.Clock()
        self.FPS = 60

        self.running = True

        self.lot: list[Spot] = []
        spot_w = 100
        spot_h = 200
        for i in range(2):
            for j in range(10):
                self.lot.append(
                    Spot(j * spot_w * 1.1, i * spot_h * 1.1, spot_w, spot_h)
                )

    def update(self):
        for spot in self.lot:
            spot.update()

    def draw(self, screen: pg.Surface):
        screen.fill("black")

        for spot in self.lot:
            spot.draw(screen)

        pg.display.flip()

    def run(self):
        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE or event.key == pg.K_q:
                        self.running = False

            self.update()

            self.draw(self.screen)

            self.clock.tick(self.FPS)

        pg.quit()
        sys.exit()


if __name__ == "__main__":
    sim = Simulation()
    sim.run()
