// Degrees, metres, seconds, kilograms. Positive rate increases compression.
using System;

public static class Humanoid {

    public static double limitDeg(double angle, double lo, double hi) {
        if (!double.IsFinite(angle) || !double.IsFinite(lo) || !double.IsFinite(hi) || lo > hi)
            throw new ArgumentException("limitDeg");
        return Math.Max(lo, Math.Min(hi, angle));
    }

    public static double bendDeg(double a, double b, double distance) {
        if (!double.IsFinite(a) || !double.IsFinite(b) || !double.IsFinite(distance) || a <= 0 || b <= 0 || distance < 0 || distance < Math.Abs(a - b) - 1e-12 * (a + b) || distance > (a + b) * (1.0 + 1e-12))
            throw new ArgumentException("bendDeg");
        double cosine = (distance * distance - a * a - b * b) / (2.0 * a * b);
        return Math.Acos(Math.Max(-1.0, Math.Min(1.0, cosine))) * 57.29577951308232;
    }

    public static double reachError(double a, double b, double distance, double bend) {
        if (!double.IsFinite(a) || !double.IsFinite(b) || !double.IsFinite(distance) || !double.IsFinite(bend) || a <= 0 || b <= 0 || distance < 0 || bend < 0 || bend > 180)
            throw new ArgumentException("reachError");
        double squared = a * a + b * b + 2.0 * a * b * Math.Cos(bend * 0.017453292519943295);
        return Math.Abs(distance - Math.Sqrt(Math.Max(0.0, squared)));
    }

    public static double cycleHz(double speed, double stride) {
        if (!double.IsFinite(speed) || !double.IsFinite(stride) || stride <= 0)
            throw new ArgumentException("cycleHz");
        return Math.Abs(speed) / stride;
    }

    public static double contactN(double depth, double rate, double stiffness, double damping) {
        if (!double.IsFinite(depth) || !double.IsFinite(rate) || !double.IsFinite(stiffness) || !double.IsFinite(damping) || stiffness < 0 || damping < 0)
            throw new ArgumentException("contactN");
        return depth <= 0 ? 0.0 : Math.Max(0.0, stiffness * depth + damping * rate);
    }

    public static double impactJ(double mass, double closing) {
        if (!double.IsFinite(mass) || !double.IsFinite(closing) || mass <= 0)
            throw new ArgumentException("impactJ");
        return 0.5 * mass * Math.Max(0.0, closing) * Math.Max(0.0, closing);
    }
}
