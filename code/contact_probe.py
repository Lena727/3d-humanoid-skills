"""One-axis press and release of a free mass against a compliant surface.
Run python3 contact_probe.py [mass_kg stiffness_N_m damping_Ns_m force_N].
Synthetic defaults. Output is a numerical diagnostic for one contact only.
"""
import json
import math
import sys
from humanoid import contactN


def probe(mass, stiffness, damping, force, hz):
    if not all(math.isfinite(x) and x > 0 for x in (mass, stiffness, force, hz)):
        raise ValueError("mass, stiffness, load and frequency must be positive")
    if not math.isfinite(damping) or damping < 0:
        raise ValueError("invalid damping")
    h = 1 / hz
    if (stiffness*h*h + 2*damping*h) >= 4*mass:
        raise ValueError("reduce timestep for this explicit contact")
    x = v = peak = 0.0
    release = None
    hold = None
    for i in range(2*hz):
        applied = force * min(1.0, i*h/0.25) if i < hz else 0.0
        reaction = contactN(x, v, stiffness, damping)
        v += h*(applied - reaction)/mass
        x += h*v
        peak = max(peak, x)
        if i == hz - 1:
            hold = x
        if i >= hz and x <= 0:
            release = (i + 1 - hz)*h
            break
    return dict(hz=hz, peak_m=peak, hold_m=hold, static_m=force/stiffness,
                separation_after_unload_s=release)


if __name__ == "__main__":
    args = list(map(float, sys.argv[1:])) or [1, 1000, 20, 10]
    if len(args) != 4:
        raise SystemExit(__doc__)
    print(json.dumps([probe(*args, hz) for hz in (120, 240, 480)], indent=2))
