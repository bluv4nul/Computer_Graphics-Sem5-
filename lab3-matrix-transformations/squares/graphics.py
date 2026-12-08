import math
from dataclasses import dataclass

import numpy as np
import pygame
import pygame.gfxdraw


@dataclass(frozen=True)
class Origin:
    x: float
    y: float


@dataclass(frozen=True)
class Unit:
    pixels: float


@dataclass(frozen=True)
class ReferenceFrame:
    origin: Origin
    unit_x: Unit
    unit_y: Unit

    @classmethod
    def fit(cls, area: pygame.Rect, points: np.ndarray) -> "ReferenceFrame":
        low = np.minimum(points.min(axis=0), 0)
        high = np.maximum(points.max(axis=0), 0)
        center_x, center_y = (low + high) / 2
        span_x, span_y = high - low
        pixels = 1 / max(span_x / (area.width - 96), span_y / (area.height - 96), 1e-100)
        if not (span_x or span_y):
            pixels = 48
        origin = Origin(area.centerx - center_x * pixels, area.centery + center_y * pixels)
        unit = Unit(pixels)
        return cls(origin, unit, unit)


def get_x(rf: ReferenceFrame, x: float) -> int:
    return int(rf.origin.x + x * rf.unit_x.pixels)


def get_y(rf: ReferenceFrame, y: float) -> int:
    return int(rf.origin.y - y * rf.unit_y.pixels)


def get_length(unit: Unit, dl: float) -> int:
    return int(unit.pixels * dl)


class Drawer:
    def __init__(self, res_x: int, res_y: int, color_depth: int, rf: ReferenceFrame):
        self.size = (res_x, res_y)
        self.color_depth = color_depth
        self.rf = rf
        self.color = (24, 40, 60)

    def initialize(self, caption: str):
        pygame.init()
        self.screen = pygame.display.set_mode(self.size, depth=self.color_depth)
        pygame.display.set_caption(caption)
        family = "segoeui,dejavusans,arial"
        self.heading = pygame.font.SysFont(family, 29, bold=True)
        self.font = pygame.font.SysFont(family, 17)
        self.small = pygame.font.SysFont(family, 14)

    @property
    def color(self):
        return self._color

    @color.setter
    def color(self, color: tuple):
        self._color = color

    def _point(self, x, y):
        return get_x(self.rf, x), get_y(self.rf, y)

    def text(self, position, text, font=None):
        self.screen.blit((font or self.font).render(text, True, self.color), position)

    def draw_text(self, x: float, y: float, text: str):
        self.text(self._point(x, y), text)

    def draw_line(self, x1: float, y1: float, x2: float, y2: float, width: int):
        pygame.draw.line(self.screen, self.color, self._point(x1, y1), self._point(x2, y2), width)

    def draw_polygon(self, points: np.ndarray, width: int):
        pixels = [self._point(x, y) for x, y in points]
        if width == 1:
            pygame.draw.aalines(self.screen, self.color, True, pixels)
        else:
            pygame.draw.polygon(self.screen, self.color, pixels, width)

    def draw_circle(self, x: float, y: float, radius: float, width: int = 0):
        px, py = self._point(x, y)
        radius_px = max(1, get_length(self.rf.unit_x, radius))
        if width == 0:
            pygame.gfxdraw.filled_circle(self.screen, px, py, radius_px, self.color)
            pygame.gfxdraw.aacircle(self.screen, px, py, radius_px, self.color)
        else:
            pygame.draw.circle(self.screen, self.color, (px, py), radius_px, width)

    def draw_axes(self, x_min: float, x_max: float, y_min: float, y_max: float):
        original_color = self.color
        distance = 80 / min(self.rf.unit_x.pixels, self.rf.unit_y.pixels)
        base = 10.0 ** math.floor(math.log10(distance))
        step = next(base * n for n in (1, 2, 5, 10) if base * n >= distance)
        for i in range(math.ceil(x_min / step), math.floor(x_max / step) + 1):
            if not i:
                continue
            x = i * step
            self.color = (224, 232, 241)
            self.draw_line(x, y_min, x, y_max, 1)
            self.color = (76, 93, 113)
            label = f"{x:.3g}"
            label_x = min(get_x(self.rf, x) + 4, get_x(self.rf, x_max) - self.small.size(label)[0] - 4)
            self.text((label_x, get_y(self.rf, 0) + 5), label, self.small)
        for i in range(math.ceil(y_min / step), math.floor(y_max / step) + 1):
            if not i:
                continue
            y = i * step
            self.color = (224, 232, 241)
            self.draw_line(x_min, y, x_max, y, 1)
            self.color = (76, 93, 113)
            label_y = max(get_y(self.rf, y) - 18, get_y(self.rf, y_max) + 2)
            self.text((get_x(self.rf, 0) + 4, label_y), f"{y:.3g}", self.small)
        self.color = (114, 132, 155)
        self.draw_line(x_min, 0, x_max, 0, 1)
        self.draw_line(0, y_min, 0, y_max, 1)
        self.color = (53, 70, 91)
        self.text((get_x(self.rf, 0) + 4, get_y(self.rf, 0) + 5), "O", self.small)
        self.text((get_x(self.rf, x_max) - 20, get_y(self.rf, 0) - 20), "X", self.small)
        self.text((get_x(self.rf, 0) - 15, get_y(self.rf, y_max) + 3), "Y", self.small)
        self.color = original_color
