# Degrees, metres, seconds, kilograms. Positive rate increases compression.
import math


def limitDeg(angle, lo, hi):
    if not math.isfinite(angle) or not math.isfinite(lo) or not math.isfinite(hi) or lo > hi:
        raise ValueError("limitDeg")
    return max(lo, min(hi, angle))

def bendDeg(a, b, distance):
    if not math.isfinite(a) or not math.isfinite(b) or not math.isfinite(distance) or a <= 0 or b <= 0 or distance < 0 or distance < abs(a - b) - 1e-12 * (a + b) or distance > (a + b) * (1.0 + 1e-12):
        raise ValueError("bendDeg")
    cosine = (distance * distance - a * a - b * b) / (2.0 * a * b)
    return math.acos(max(-1.0, min(1.0, cosine))) * 57.29577951308232

def reachError(a, b, distance, bend):
    if not math.isfinite(a) or not math.isfinite(b) or not math.isfinite(distance) or not math.isfinite(bend) or a <= 0 or b <= 0 or distance < 0 or bend < 0 or bend > 180:
        raise ValueError("reachError")
    squared = a * a + b * b + 2.0 * a * b * math.cos(bend * 0.017453292519943295)
    return abs(distance - math.sqrt(max(0.0, squared)))

def cycleHz(speed, stride):
    if not math.isfinite(speed) or not math.isfinite(stride) or stride <= 0:
        raise ValueError("cycleHz")
    return abs(speed) / stride

def contactN(depth, rate, stiffness, damping):
    if not math.isfinite(depth) or not math.isfinite(rate) or not math.isfinite(stiffness) or not math.isfinite(damping) or stiffness < 0 or damping < 0:
        raise ValueError("contactN")
    return 0.0 if depth <= 0 else max(0.0, stiffness * depth + damping * rate)

def impactJ(mass, closing):
    if not math.isfinite(mass) or not math.isfinite(closing) or mass <= 0:
        raise ValueError("impactJ")
    return 0.5 * mass * max(0.0, closing) * max(0.0, closing)
