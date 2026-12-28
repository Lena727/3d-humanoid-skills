"""Pure Python 3 checks. Use evaluated vectors in a shared, orthonormal space."""
from math import atan2, degrees, hypot, isfinite


def _vec(v):
    v = tuple(v)
    if len(v) != 3 or not all(map(isfinite, v)):
        raise ValueError("expected three finite coordinates")
    return v


def _sub(a, b):
    return tuple(x - y for x, y in zip(_vec(a), _vec(b)))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(v):
    v = _vec(v)
    length = hypot(*v)
    if length <= 1e-10 or not isfinite(length):
        raise ValueError("unresolved direction")
    return tuple(x / length for x in v)


def _plane(v, normal):
    v, n = _unit(v), _unit(normal)
    return _unit(_sub(v, tuple(_dot(v, n) * x for x in n)))


def angle_deg(actual, target):
    a, b = _unit(actual), _unit(target)
    x, y, z = a
    u, v, w = b
    return degrees(atan2(hypot(y*w-z*v, z*u-x*w, x*v-y*u), _dot(a, b)))


def heading_deg(heel, ball, desired_forward, support_normal):
    return angle_deg(_plane(_sub(ball, heel), support_normal),
                     _plane(desired_forward, support_normal))


def facing(actual, target, tolerance_deg):
    if not 0 <= tolerance_deg <= 180:
        raise ValueError("invalid angular tolerance")
    return angle_deg(actual, target) <= tolerance_deg


def bend_side(start, joint, end, pole_direction):
    """Cosine, positive toward the pole. Straight or folded singularities raise."""
    line = _sub(end, start)
    return _dot(_plane(_sub(joint, start), line), _plane(pole_direction, line))
