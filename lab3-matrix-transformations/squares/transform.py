import math

import numpy as np


def translate(dx: float, dy: float) -> np.ndarray:
    return np.array([[1, 0, 0], [0, 1, 0], [dx, dy, 1]])


def scale(sx: float, sy: float) -> np.ndarray:
    return np.diag([sx, sy, 1])


def rotate(angle: float) -> np.ndarray:
    cos = math.cos(angle)
    sin = math.sin(angle)
    return np.array([[cos, sin, 0], [-sin, cos, 0], [0, 0, 1]])


def square_steps(vertices, factor: float, angle: float, steps: int) -> list[np.ndarray]:
    points = np.column_stack((vertices, np.ones(len(vertices))))
    cx, cy = points[:, :2].mean(axis=0)
    matrix = translate(-cx, -cy) @ scale(factor, factor) @ rotate(angle) @ translate(cx, cy)
    contours = [points[:, :2]]
    for _ in range(steps):
        points = points @ matrix
        contours.append(points[:, :2] / points[:, 2:])
    return contours
