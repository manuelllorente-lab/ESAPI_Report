import unittest

from coordinates import (
    calculate_cm_per_pixel,
    create_axes,
    image_point_to_axis_coordinates,
)


class CoordinateTests(unittest.TestCase):
    def test_scale_uses_five_centimetres(self):
        self.assertAlmostEqual(calculate_cm_per_pixel((0, 0), (100, 0)), 0.05)
        self.assertAlmostEqual(calculate_cm_per_pixel((10, 20), (10, 120)), 0.05)

    def test_orthogonal_axes(self):
        axes = create_axes((10, 20), (110, 20), (10, 120))
        x_cm, y_cm = image_point_to_axis_coordinates((60, 70), axes, 0.05)
        self.assertAlmostEqual(x_cm, 2.5)
        self.assertAlmostEqual(y_cm, 2.5)

    def test_y_axis_can_point_up(self):
        axes = create_axes((0, 0), (100, 0), (0, -100))
        x_cm, y_cm = image_point_to_axis_coordinates((10, -20), axes, 0.1)
        self.assertAlmostEqual(x_cm, 1.0)
        self.assertAlmostEqual(y_cm, 2.0)

    def test_non_orthogonal_axes(self):
        axes = create_axes((0, 0), (1, 0), (1, 1))
        x_direction, y_direction = axes[1], axes[2]
        point = (
            2 * x_direction[0] + 3 * y_direction[0],
            2 * x_direction[1] + 3 * y_direction[1],
        )
        x_cm, y_cm = image_point_to_axis_coordinates(point, axes, 1.0)
        self.assertAlmostEqual(x_cm, 2.0)
        self.assertAlmostEqual(y_cm, 3.0)

    def test_collinear_axes_are_rejected(self):
        with self.assertRaises(ValueError):
            create_axes((0, 0), (100, 0), (200, 0))


if __name__ == "__main__":
    unittest.main()
