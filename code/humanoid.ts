// Degrees, metres, seconds, kilograms. Positive rate increases compression.


export function limitDeg(angle: number, lo: number, hi: number): number {
    if (!Number.isFinite(angle) || !Number.isFinite(lo) || !Number.isFinite(hi) || lo > hi)
        throw new RangeError("limitDeg");
    return Math.max(lo, Math.min(hi, angle));
}

export function bendDeg(a: number, b: number, distance: number): number {
    if (!Number.isFinite(a) || !Number.isFinite(b) || !Number.isFinite(distance) || a <= 0 || b <= 0 || distance < 0 || distance < Math.abs(a - b) - 1e-12 * (a + b) || distance > (a + b) * (1.0 + 1e-12))
        throw new RangeError("bendDeg");
    const cosine = (distance * distance - a * a - b * b) / (2.0 * a * b);
    return Math.acos(Math.max(-1.0, Math.min(1.0, cosine))) * 57.29577951308232;
}

export function reachError(a: number, b: number, distance: number, bend: number): number {
    if (!Number.isFinite(a) || !Number.isFinite(b) || !Number.isFinite(distance) || !Number.isFinite(bend) || a <= 0 || b <= 0 || distance < 0 || bend < 0 || bend > 180)
        throw new RangeError("reachError");
    const squared = a * a + b * b + 2.0 * a * b * Math.cos(bend * 0.017453292519943295);
    return Math.abs(distance - Math.sqrt(Math.max(0.0, squared)));
}

export function cycleHz(speed: number, stride: number): number {
    if (!Number.isFinite(speed) || !Number.isFinite(stride) || stride <= 0)
        throw new RangeError("cycleHz");
    return Math.abs(speed) / stride;
}

export function contactN(depth: number, rate: number, stiffness: number, damping: number): number {
    if (!Number.isFinite(depth) || !Number.isFinite(rate) || !Number.isFinite(stiffness) || !Number.isFinite(damping) || stiffness < 0 || damping < 0)
        throw new RangeError("contactN");
    return depth <= 0 ? 0.0 : Math.max(0.0, stiffness * depth + damping * rate);
}

export function impactJ(mass: number, closing: number): number {
    if (!Number.isFinite(mass) || !Number.isFinite(closing) || mass <= 0)
        throw new RangeError("impactJ");
    return 0.5 * mass * Math.max(0.0, closing) * Math.max(0.0, closing);
}
