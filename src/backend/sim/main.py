import pygame as pg
import pywinstyles
import sys

from src.backend.sim.camera import Camera
from src.backend.sim.spot import Spot
from src.backend.sim.node import Node
from src.backend.sim.djikstra import djikstra

import math
import random

pg.init()
pg.font.init()

font = pg.font.SysFont("Fredoka", 20, True)


class Simulation:
    def __init__(self):
        self.DEBUGGING = False

        self.SCREEN_WIDTH = 1280
        self.SCREEN_HEIGHT = 720
        self.SCREEN_CENTER: list[int] = [self.SCREEN_WIDTH / 2, self.SCREEN_HEIGHT / 2]

        self.screen = pg.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pg.display.set_caption("Smark Park Simulation")
        pywinstyles.change_header_color(self.screen, "black")

        self.clock = pg.time.Clock()
        self.FPS = 60

        self.running = True

        self.cam = Camera(0, 0, 10)

        self.setup_parking_lot()
        self.setup_graph()

        self.starting_node_id = random.choice(list(self.nodes.keys()))

        self.empty_spot_ids: list[int] = self.get_empty_spot_ids()

        self.shortest_path: list[int] = self.get_shortest_path(
            self.starting_node_id, random.choice(self.empty_spot_ids)
        )

    def get_empty_spot_ids(self) -> list[int]:
        return [
            id
            for id in list(self.nodes.keys())
            if self.nodes[id].spot_id != -1
            and self.lot[self.nodes[id].spot_id].state == 0
        ]

    def get_shortest_path(self, a: int, b: int):
        paths_from_a: dict[int, list[float | int]] = djikstra(a, self.nodes)

        shortest_path_from_a_to_b: list[int] = []

        curr_node_id = b
        while curr_node_id != a:
            shortest_path_from_a_to_b.append(curr_node_id)
            curr_node_id = paths_from_a[curr_node_id][1]
        shortest_path_from_a_to_b.append(curr_node_id)

        return shortest_path_from_a_to_b

    def get_closet_empty_parking_spot(self):
        self.shortest_path = []
        for spot_id in self.empty_spot_ids:
            temp_path = self.get_shortest_path(
                self.starting_node_id,
                spot_id,
            )
            if len(self.shortest_path):
                if len(temp_path) < len(self.shortest_path):
                    self.shortest_path = temp_path
            else:
                self.shortest_path = temp_path

    def setup_parking_lot(self):
        self.lot: list[Spot] = []

        w_amt = 10
        h_amt = 2

        spot_w = 100
        spot_h = 200

        lot_w = w_amt * spot_w * 1.1
        lot_h = h_amt * spot_h * 1.05

        self.lot_center: list[float] = [
            lot_w / 2 - ((1.1 * w_amt) / 2),
            lot_h / 2 - ((1.05 * h_amt) / 2),
        ]

        dx = self.SCREEN_CENTER[0] - self.lot_center[0]
        dy = self.SCREEN_CENTER[1] - self.lot_center[1]

        counter = 0
        for i in range(2):
            for j in range(10):
                if j != 2 and j != 3 and j != 6 and j != 7:
                    self.lot.append(
                        Spot(
                            counter,
                            j * spot_w * 1.1 + dx,
                            i * spot_h * 1.05 + dy,
                            spot_w,
                            spot_h,
                        )
                    )
                    counter += 1

    def setup_graph(self):
        self.nodes: dict[int, Node] = {}

        # parse the hard-coded nodes info
        with open("src/backend/sim/nodes.txt", mode="r", encoding="utf-8") as f:
            lines = f.readlines()
            for line in lines:
                if len(line) and "#" not in line:
                    row = line.strip().split(",")
                    if "" not in row:
                        node = Node(
                            int(row[0]),
                            float(row[1]),
                            float(row[2]),
                            10,
                            {int(id): 0 for id in row[3].strip("[]").split(";")},
                            int(row[4]),
                        )
                        self.nodes[int(row[0])] = node

        for id, node in self.nodes.items():
            for nid in node.n:
                dis = math.sqrt(
                    math.pow(node.center[0] - self.nodes[nid].center[0], 2)
                    + math.pow(node.center[1] - self.nodes[nid].center[1], 2)
                )
                self.nodes[id].n[nid] = round(dis, 2)

    def draw_shortest_path(self, screen: pg.Surface, ox: float, oy: float):
        for i in range(len(self.shortest_path) - 1):
            pg.draw.line(
                screen,
                "orange",
                (
                    self.nodes[self.shortest_path[i]].center[0] + ox,
                    self.nodes[self.shortest_path[i]].center[1] + oy,
                ),
                (
                    self.nodes[self.shortest_path[i + 1]].center[0] + ox,
                    self.nodes[self.shortest_path[i + 1]].center[1] + oy,
                ),
                2,
            )

    def update(self):
        self.cam.update()

        self.mx, self.my = pg.mouse.get_pos()

        for spot in self.lot:
            spot.update()
            self.empty_spot_ids: list[int] = self.get_empty_spot_ids()
            self.get_closet_empty_parking_spot()

        for node in self.nodes.values():
            if node.id == self.starting_node_id:
                node.state = 1
            else:
                node.state = 0

    def draw(self, screen: pg.Surface):
        screen.fill("black")

        for spot in self.lot:
            spot.draw(screen, self.cam.ox, self.cam.oy)

        for node in self.nodes.values():
            mx, my = pg.mouse.get_pos()
            if node.is_touching_mouse(mx, my, self.cam.ox, self.cam.oy):
                pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND)
                break
            else:
                if pg.mouse.get_pressed()[0]:
                    pg.mouse.set_cursor(pg.SYSTEM_CURSOR_CROSSHAIR)
                else:
                    pg.mouse.set_cursor(pg.SYSTEM_CURSOR_ARROW)

        for node in self.nodes.values():
            node.draw(screen, self.cam.ox, self.cam.oy)

            for nid in node.n:
                if self.DEBUGGING:
                    pg.draw.line(
                        screen,
                        "cyan",
                        (node.center[0] + self.cam.ox, node.center[1] + self.cam.oy),
                        (
                            self.nodes[nid].center[0] + self.cam.ox,
                            self.nodes[nid].center[1] + self.cam.oy,
                        ),
                        2,
                    )

                    dis_text_surface = font.render(f"{node.n[nid]:.1f}", True, "yellow")
                    dis_text_rect = (
                        ((node.center[0] + self.nodes[nid].center[0]) / 2)
                        - (dis_text_surface.width / 2),
                        ((node.center[1] + self.nodes[nid].center[1]) / 2)
                        - (dis_text_surface.height / 2),
                    )

                    screen.blit(dis_text_surface, dis_text_rect)

        self.draw_shortest_path(screen, self.cam.ox, self.cam.oy)

        pg.display.flip()

    def run(self):
        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE or event.key == pg.K_q:
                        self.running = False
                if event.type == pg.MOUSEBUTTONDOWN:
                    if event.button == pg.BUTTON_LEFT:
                        mx, my = pg.mouse.get_pos()
                        for id, node in self.nodes.items():
                            if node.is_touching_mouse(mx, my, self.cam.ox, self.cam.oy):
                                self.starting_node_id = id

            self.update()

            self.draw(self.screen)

            self.clock.tick(self.FPS)

        pg.quit()
        sys.exit()


if __name__ == "__main__":
    sim = Simulation()
    sim.run()
