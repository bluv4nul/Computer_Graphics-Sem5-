import math
from dataclasses import dataclass, field

import numpy as np

from .transform import square_steps


ORIGINAL = (34, 91, 178)
RESULT = (184, 59, 39)
MIDPOINTS = (102, 55, 152)
T = np.array([[1, 3], [4, 1]])
T4 = np.array([[1, 2], [3, 1]])


@dataclass
class Scene:
    title: str
    details: tuple[str, ...] = ()
    shapes: list[tuple[np.ndarray, tuple[int, int, int]]] = field(default_factory=list)
    dots: list[tuple[np.ndarray, tuple[int, int, int]]] = field(default_factory=list)
    contours: list[np.ndarray] = field(default_factory=list)


def describe(point):
    x, y = point
    return f"({x:.6g}, {y:.6g})"


def compare(title, source, result, *details):
    return Scene(title, details, [(source, ORIGINAL), (result, RESULT)])


def transform_point(point):
    source = np.asarray(point, dtype=float)
    return source, source @ T


def point_scene(point):
    source, result = transform_point(point)
    return Scene(
        "Преобразование точки",
        (f"Исходная точка A {describe(source)}     После преобразования A′ {describe(result)}",),
        dots=[(source, ORIGINAL), (result, RESULT)],
    )


def midpoint_scene():
    source = np.array([[0, 100], [200, 300]])
    result = source @ T4
    first, second = source.mean(axis=0), result.mean(axis=0)
    scene = compare(
        "Середины отрезков", source, result,
        f"Исходная середина M {describe(first)}     Новая середина M′ {describe(second)}",
        "Фиолетовый отрезок соединяет середины.",
    )
    scene.shapes.append((np.array([first, second]), MIDPOINTS))
    scene.dots.extend([(first, MIDPOINTS), (second, MIDPOINTS)])
    return scene


def slopes(segments):
    delta = segments[:, 1] - segments[:, 0]
    return delta[:, 1] / delta[:, 0]


def parallel_scene():
    source = np.array([[[50, 100], [250, 200]], [[50, 200], [250, 300]]])
    result = source @ T4
    initial, final = slopes(source), slopes(result)
    return Scene(
        "Параллельные отрезки",
        (f"Исходные наклоны: k₁ = {initial[0]:g}, k₂ = {initial[1]:g}",
         f"После преобразования: k′₁ = {final[0]:g}, k′₂ = {final[1]:g}"),
        [(segment, ORIGINAL) for segment in source] + [(segment, RESULT) for segment in result],
    )


def intersecting_scene():
    original = np.array([[[-1 / 2, 3 / 2], [3, -2]], [[-1, -1], [3, 5 / 3]]])
    source = original * 100
    result = source @ np.array([[1, 2], [1, -3]])
    return Scene(
        "Пересекающиеся отрезки",
        ("Координаты обеих пар отрезков умножены на 100 перед преобразованием.",
         "Начало координат смещено при отрисовке всех отрезков."),
        [(segment, ORIGINAL) for segment in source] + [(segment, RESULT) for segment in result],
    )


def limacon_scene():
    a, b = 1, 1.3
    theta = np.linspace(0, math.tau, 720, endpoint=False)
    r = b + 2 * a * np.cos(theta)
    points = np.column_stack((r * np.cos(theta), r * np.sin(theta)))
    return Scene(
        "Улитка Паскаля",
        ("r = b + 2a cos θ     x = r cos θ     y = r sin θ",
         "a = 1, b = 1.3. При отрицательном r образуется внутренняя петля."),
        [(points, ORIGINAL)],
    )


def make_scenes():
    segment = np.array([[40, 60], [170, 100]])
    rotation = np.array([[3, -1], [4, 1], [2, 1]]) * 100
    reflection = np.array([[8, 1], [7, 3], [6, 2]]) * 100
    scaling = np.array([[5, 1], [5, 2], [3, 2]]) * 100
    return [
        point_scene((2, 1)),
        Scene("Графические примитивы", ("Окружность, отрезки и текст нарисованы средствами Pygame.",)),
        compare("Преобразование отрезка", segment, segment @ T,
                "Исходные концы (40, 60) и (170, 100). Матрица T = ((1, 3), (4, 1))."),
        midpoint_scene(),
        parallel_scene(),
        intersecting_scene(),
        compare("Поворот треугольника", rotation, rotation @ np.array([[0, 1], [-1, 0]]),
                "Поворот на 90° против часовой стрелки вокруг начала координат."),
        compare("Отражение треугольника", reflection, reflection @ np.array([[0, 1], [1, 0]]),
                "Пунктир показывает прямую y = x. При отражении координаты меняются местами."),
        compare("Масштабирование треугольника", scaling, scaling @ np.diag([2, 2]),
                "Масштаб по обеим осям увеличен вдвое относительно начала координат."),
        limacon_scene(),
        Scene("Поворот и масштабирование квадрата",
              ("Центр (0, 0). За один шаг сторона умножается на 0.9, угол поворота равен π/32.",),
              contours=square_steps(np.array([[2, -2], [-2, -2], [-2, 2], [2, 2]]) * 100,
                                    0.9, math.pi / 32, 20)),
        Scene("Квадрат в однородных координатах",
              ("Центр (5, 3.5). За один шаг сторона умножается на 0.95, угол поворота равен π/64.",),
              contours=square_steps([[2, 0.5], [8, 0.5], [8, 6.5], [2, 6.5]], 0.95, math.pi / 64, 50)),
    ]
