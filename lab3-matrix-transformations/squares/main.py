import math

import numpy as np
import pygame

from .graphics import Drawer, Origin, ReferenceFrame, Unit
from .tasks import ORIGINAL, RESULT, make_scenes, point_scene


SIZE = (960, 690)
PLOT = pygame.Rect(28, 99, 904, 445)
PREVIOUS = pygame.Rect(755, 28, 80, 36)
NEXT = pygame.Rect(845, 28, 87, 36)
INPUT = pygame.Rect(28, 619, 290, 40)
INK = (24, 40, 60)
SECONDARY = (76, 93, 113)
BORDER = (212, 223, 236)
GREEN = (22, 111, 82)


def parse_point(text):
    x, y = map(float, text.split())
    if not all(math.isfinite(value) and abs(value) <= 1e100 for value in (x, y)):
        raise ValueError
    return x, y


def draw_primitives(drawer):
    drawer.rf = ReferenceFrame(Origin(PLOT.centerx, PLOT.centery), Unit(51), Unit(51))
    drawer.color = ORIGINAL
    drawer.draw_circle(-5, 0.4, 1.25, 3)
    drawer.draw_text(-6.1, -1.35, "Окружность")
    drawer.color = GREEN
    drawer.draw_line(-1.3, 0.8, 1.4, 1.45, 4)
    drawer.draw_line(-1.3, -0.15, 1.4, 0.5, 4)
    drawer.draw_text(-0.65, -1.35, "Отрезки")
    drawer.color = RESULT
    drawer.text((665, 281), "Pygame", drawer.heading)
    drawer.draw_text(4.5, -1.35, "Текст")


def draw_geometry(drawer, page, scene, step):
    groups = [shape for shape, _ in scene.shapes]
    groups.extend(point.reshape(1, 2) for point, _ in scene.dots)
    groups.extend(scene.contours)
    drawer.rf = ReferenceFrame.fit(PLOT, np.concatenate(groups))
    origin, unit = drawer.rf.origin, drawer.rf.unit_x.pixels
    x_min, x_max = (PLOT.left - origin.x) / unit, (PLOT.right - origin.x) / unit
    unit_y = drawer.rf.unit_y.pixels
    y_min, y_max = (origin.y - PLOT.bottom) / unit_y, (origin.y - PLOT.top) / unit_y
    drawer.draw_axes(x_min, x_max, y_min, y_max)

    if page == 7:
        drawer.color = (103, 116, 135)
        start, end = max(x_min, y_min), min(x_max, y_max)
        for dash in np.linspace(start, end, 38, endpoint=False):
            tip = dash + (end - start) / 76
            drawer.draw_line(dash, dash, tip, tip, 1)

    for shape, color in scene.shapes:
        drawer.color = color
        if len(shape) == 2:
            drawer.draw_line(*shape[0], *shape[1], 3)
        else:
            drawer.draw_polygon(shape, 1 if page == 9 else 2)

    if page == 0:
        source, result = [point for point, _ in scene.dots]
        drawer.color = ORIGINAL
        drawer.draw_circle(*source, 8 / unit, 2)
        drawer.draw_text(source[0] - 25 / unit, source[1] + 30 / unit, "A")
        drawer.color = RESULT
        drawer.draw_circle(*result, 4 / unit)
        drawer.draw_text(result[0] + 12 / unit, result[1] + 14 / unit, "A′")
    else:
        for point, color in scene.dots:
            drawer.color = color
            drawer.draw_circle(*point, 5 / unit)

    if scene.contours:
        drawer.color = INK
        drawer.draw_polygon(scene.contours[0], 2)
        drawer.color = RESULT
        for contour in scene.contours[1:step + 1]:
            drawer.draw_polygon(contour, 1)
        center = scene.contours[0].mean(axis=0)
        drawer.draw_circle(*center, 4 / unit)


def render(drawer, page, scene, step, point_input="", error=""):
    screen = drawer.screen
    screen.fill((244, 248, 252))
    number = str(page + 1) if page < 10 else f"11{['а', 'б'][page - 10]}"
    drawer.color = SECONDARY
    drawer.text((28, 14), f"Практическая работа № 3   /   Задание {number}", drawer.small)
    drawer.color = INK
    drawer.text((28, 35), scene.title, drawer.heading)

    for button, label in ((PREVIOUS, "← Назад"), (NEXT, "Далее →")):
        pygame.draw.rect(screen, (255, 255, 255), button, border_radius=6)
        pygame.draw.rect(screen, BORDER, button, width=1, border_radius=6)
        drawer.text((button.x + 10, button.y + 7), label)

    pygame.draw.rect(screen, (255, 255, 255), PLOT)
    screen.set_clip(PLOT)
    if page == 1:
        draw_primitives(drawer)
    else:
        draw_geometry(drawer, page, scene, step)
    screen.set_clip(None)
    pygame.draw.rect(screen, BORDER, PLOT, width=1)

    if page in (0, 2, 3, 4, 5, 6, 7, 8):
        drawer.color = ORIGINAL
        drawer.text((628, 77), "● Исходная геометрия", drawer.small)
        drawer.color = RESULT
        drawer.text((788, 77), "● После преобразования", drawer.small)

    drawer.color = INK
    for row, line in enumerate(scene.details):
        drawer.text((28, 558 + row * 25), line)

    if page == 0:
        pygame.draw.rect(screen, (255, 255, 255), INPUT, border_radius=6)
        pygame.draw.rect(screen, RESULT if error else ORIGINAL, INPUT, width=1, border_radius=6)
        drawer.color = INK if point_input else SECONDARY
        visible = point_input
        while drawer.font.size(visible)[0] > INPUT.width - 22:
            visible = visible[1:]
        drawer.text((INPUT.x + 10, INPUT.y + 8), visible or "Координаты x y, например 2 1")
        drawer.color = RESULT if error else SECONDARY
        drawer.text((330, 629), error or "Enter — применить, Ctrl+A — очистить")
    elif scene.contours:
        drawer.color = RESULT
        drawer.text((28, 617), f"Шаг {step} из {len(scene.contours) - 1}")
        drawer.color = SECONDARY
        drawer.text((28, 646), "R — запустить заново")

    drawer.color = SECONDARY
    drawer.text((749, 646), "← / → — задания    Esc — выход", drawer.small)
    pygame.display.flip()


def main():
    scenes = make_scenes()
    drawer = Drawer(*SIZE, 32, ReferenceFrame(Origin(0, 0), Unit(1), Unit(1)))
    drawer.initialize("Практическая работа № 3 — матричные преобразования")
    clock = pygame.time.Clock()
    page, step, started = 0, 0, 0
    point_input, error = "", ""
    pygame.key.start_text_input()
    pygame.key.set_text_input_rect(INPUT)

    try:
        while True:
            next_page = page
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_LEFT:
                        next_page = (next_page - 1) % len(scenes)
                    if event.key == pygame.K_RIGHT:
                        next_page = (next_page + 1) % len(scenes)
                    if event.key == pygame.K_r and scenes[page].contours:
                        started = pygame.time.get_ticks()
                    if page == 0:
                        if event.key == pygame.K_BACKSPACE:
                            point_input, error = point_input[:-1], ""
                        if event.key == pygame.K_a and event.mod & pygame.KMOD_CTRL:
                            point_input, error = "", ""
                        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            try:
                                scenes[0] = point_scene(parse_point(point_input))
                                error = ""
                            except ValueError:
                                error = "Введите два числа через пробел (модуль до 1e100)."
                if event.type == pygame.TEXTINPUT and page == 0:
                    point_input = (point_input + event.text)[:96]
                    error = ""
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if PREVIOUS.collidepoint(event.pos):
                        next_page = (next_page - 1) % len(scenes)
                    if NEXT.collidepoint(event.pos):
                        next_page = (next_page + 1) % len(scenes)

            if next_page != page:
                page = next_page
                started = pygame.time.get_ticks()
                if page == 0:
                    pygame.key.start_text_input()
                else:
                    pygame.key.stop_text_input()

            scene = scenes[page]
            if scene.contours:
                step = min((pygame.time.get_ticks() - started) // 65, len(scene.contours) - 1)
            render(drawer, page, scene, step, point_input, error)
            clock.tick(30)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
