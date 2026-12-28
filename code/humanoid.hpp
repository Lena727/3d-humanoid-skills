// Degrees, metres, seconds, kilograms. Positive rate increases compression.
#pragma once
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace humanoid {

inline double limitDeg(double angle, double lo, double hi) {
    if (!std::isfinite(angle) || !std::isfinite(lo) || !std::isfinite(hi) || lo > hi)
        throw std::domain_error("limitDeg");
    return std::max(lo, std::min(hi, angle));
}

inline double bendDeg(double a, double b, double distance) {
    if (!std::isfinite(a) || !std::isfinite(b) || !std::isfinite(distance) || a <= 0 || b <= 0 || distance < 0 || distance < std::abs(a - b) - 1e-12 * (a + b) || distance > (a + b) * (1.0 + 1e-12))
        throw std::domain_error("bendDeg");
    double cosine = (distance * distance - a * a - b * b) / (2.0 * a * b);
    return std::acos(std::max(-1.0, std::min(1.0, cosine))) * 57.29577951308232;
}

inline double reachError(double a, double b, double distance, double bend) {
    if (!std::isfinite(a) || !std::isfinite(b) || !std::isfinite(distance) || !std::isfinite(bend) || a <= 0 || b <= 0 || distance < 0 || bend < 0 || bend > 180)
        throw std::domain_error("reachError");
    double squared = a * a + b * b + 2.0 * a * b * std::cos(bend * 0.017453292519943295);
    return std::abs(distance - std::sqrt(std::max(0.0, squared)));
}

inline double cycleHz(double speed, double stride) {
    if (!std::isfinite(speed) || !std::isfinite(stride) || stride <= 0)
        throw std::domain_error("cycleHz");
    return std::abs(speed) / stride;
}

inline double contactN(double depth, double rate, double stiffness, double damping) {
    if (!std::isfinite(depth) || !std::isfinite(rate) || !std::isfinite(stiffness) || !std::isfinite(damping) || stiffness < 0 || damping < 0)
        throw std::domain_error("contactN");
    return depth <= 0 ? 0.0 : std::max(0.0, stiffness * depth + damping * rate);
}

inline double impactJ(double mass, double closing) {
    if (!std::isfinite(mass) || !std::isfinite(closing) || mass <= 0)
        throw std::domain_error("impactJ");
    return 0.5 * mass * std::max(0.0, closing) * std::max(0.0, closing);
}
}
