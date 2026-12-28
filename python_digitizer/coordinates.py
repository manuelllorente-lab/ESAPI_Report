import math

KNOWN_DISTANCE_CM = 5.0


def calculate_cm_per_pixel(point_a, point_b, known_distance_cm=KNOWN_DISTANCE_CM):
    distance = math.dist(point_a, point_b)
    if distance <= 0:
        raise ValueError("The two scale points must be different.")
    if known_distance_cm <= 0:
        raise ValueError("The known distance must be greater than zero.")
    return known_distance_cm / distance


def unit_vector(start, end):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length <= 0:
        raise ValueError("An axis direction point must be different from the center.")
    return dx / length, dy / length


def create_axes(center, x_axis_point, y_axis_point):
    origin = float(center[0]), float(center[1])
    x_direction = unit_vector(center, x_axis_point)
    y_direction = unit_vector(center, y_axis_point)
    determinant = x_direction[0] * y_direction[1] - x_direction[1] * y_direction[0]
    if abs(determinant) < 1e-9:
        raise ValueError("The X and Y axis directions must not be collinear.")
    return origin, x_direction, y_direction


def image_point_to_axis_coordinates(point, axes, cm_per_pixel):
    origin, x_direction, y_direction = axes
    if cm_per_pixel <= 0:
        raise ValueError("The scale must be greater than zero.")

    vx = point[0] - origin[0]
    vy = point[1] - origin[1]
    determinant = x_direction[0] * y_direction[1] - x_direction[1] * y_direction[0]
    if abs(determinant) < 1e-9:
        raise ValueError("The axes are not valid for coordinate conversion.")

    x_axis_units = (vx * y_direction[1] - vy * y_direction[0]) / determinant
    y_axis_units = (x_direction[0] * vy - x_direction[1] * vx) / determinant
    return x_axis_units * cm_per_pixel, y_axis_units * cm_per_pixel
