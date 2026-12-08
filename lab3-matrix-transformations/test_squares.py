import math
import unittest

import numpy as np

from squares.graphics import Origin, ReferenceFrame, Unit, get_length, get_x, get_y
from squares.main import parse_point
from squares.tasks import make_scenes, slopes, transform_point
from squares.transform import square_steps


class TransformTests(unittest.TestCase):
    def test_point_input_and_row_vector_convention(self):
        source, result = transform_point(parse_point("-2 1.5"))
        np.testing.assert_allclose(source, [-2, 1.5])
        np.testing.assert_allclose(result, [4, -4.5])
        for invalid in ("1", "1 2 3", "nan 1", "1 inf", "1e101 0"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                parse_point(invalid)

    def test_midpoints_and_parallel_slopes(self):
        scenes = make_scenes()
        np.testing.assert_allclose(scenes[3].shapes[-1][0], [[100, 200], [700, 400]])
        all_segments = np.array([points for points, _ in scenes[4].shapes])
        np.testing.assert_allclose(slopes(all_segments), [0.5, 0.5, 1, 1])

    def test_square_contours(self):
        scenes = make_scenes()
        for scene, steps, factor, angle, center, first in (
            (scenes[10], 20, 0.9, math.pi / 32, [0, 0], [200, -200]),
            (scenes[11], 50, 0.95, math.pi / 64, [5, 3.5], [2, 0.5]),
        ):
            with self.subTest(steps=steps):
                contours = np.array(scene.contours)
                self.assertEqual(len(contours), steps + 1)
                np.testing.assert_allclose(contours[0, 0], first)
                np.testing.assert_allclose(contours.mean(axis=1), np.tile(center, (steps + 1, 1)), atol=1e-12)
                initial = complex(*(contours[0, 0] - center))
                final = complex(*(contours[-1, 0] - center))
                expected = initial * factor ** steps * complex(math.cos(steps * angle), math.sin(steps * angle))
                self.assertAlmostEqual(abs(final - expected), 0)

    def test_manysquares_pixel_conversion(self):
        frame = ReferenceFrame(Origin(60, 450), Unit(60), Unit(20))
        self.assertEqual(get_x(frame, 2.04), 182)
        self.assertEqual(get_x(frame, -1.03), -1)
        self.assertEqual(get_y(frame, 6.52), 319)
        self.assertEqual(get_length(frame.unit_y, 2.54), 50)

    def test_matrix_step_matches_manysquares_with_equivalent_parameters(self):
        source = make_scenes()[11].contours[0]
        p = 0.95
        q = 1 - p
        c_next = p * source + q * np.roll(source, -1, axis=0)
        _, matrix_next = square_steps(source, math.hypot(p, q), math.atan2(q, p), 1)
        np.testing.assert_allclose(matrix_next, c_next)


if __name__ == "__main__":
    unittest.main()
