"""Jump, grab, climb and stand on top. Written from `python3 code/ask.py --task jump climb` alone.
Run here: python3 climb.py actor.vrm   Points are (right, up, forward) in metres, times in seconds."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"code"))
from vrm_motion import Rig, check, save, solve  # noqa: E402

WALL, TOP, LIP, STEP = .46, 2.95, .37, .385          # wall face, its height, front of a hold, ball of the foot on a hold
hand = lambda t, x, y: {"t": t, "on": "lip", "at": (x, y, LIP)}
top = lambda t, x: {"t": t, "on": "lip", "at": (x, TOP, WALL)}
press = lambda t, x, f: {"t": t, "on": "deck", "at": (x, TOP, f)}
foot = lambda t, x, y: {"t": t, "on": "step", "at": (x, y, STEP)}
floor = lambda t, x: {"t": t, "on": "floor", "at": (x, 0, .13)}
deck = lambda t, x, f: {"t": t, "on": "deck", "at": (x, TOP, f)}
b = lambda t, y, f, tilt, bend, x=0., **k: dict(dict(t=t, hips=(x, y, f), tilt=tilt, bend=bend, knees=.5 if 2.3 < t < 9.4 else .32 if 9.4 < t < 11.3 else .15), **k)   # knees open at the wall

free = lambda t, *o: {"t": t, "free": o}
via = lambda t, *o: {"t": t, "world": o}

plan = {
    "fps": 30, "length": 12.8,
    "surfaces": {"floor": {}, "step": {"out": 14}, "deck": {}, "lip": {"grip": True, "palm": (0, 0, 1), "heading": (0, 1, 0)}},
    # The pelvis stays below the lowest loaded foot + 0.96 and waits while a limb reaches.
    "body": [
        b(0, .975, -.14, 0, 3), b(.55, .975, -.14, 0, 3), b(1.02, .70, -.24, 42, 26), b(1.30, 1.05, -.10, 8, 2),          # crouch, push
        b(1.53, 1.325, .05, 0, -4), b(1.85, 1.24, .12, -6, 6), b(2.15, 1.25, .07, 4, 4), b(2.45, 1.25, .06, 4, 8),         # grab, swing, settle
        b(2.75, 1.26, .04, 8, 12), b(3.10, 1.45, .10, 4, 6, .04), b(3.45, 1.46, .10, 4, 6, .04, side=5),                  # legs push, right hand
        b(3.80, 1.46, .02, 12, 16, .05), b(4.15, 1.72, .11, 4, 6, -.04), b(4.50, 1.73, .11, 4, 6, -.04, side=-5),          # left foot, push, left hand
        b(4.90, 1.73, .02, 12, 16, -.05), b(5.30, 1.96, .11, 4, 6, .04), b(5.70, 1.97, .11, 4, 6, .04, side=5),            # right foot, push, right hand on top
        b(6.10, 1.98, .02, 12, 16, .05), b(6.50, 2.24, .10, 6, 8, -.03), b(6.85, 2.25, .09, 8, 10, -.03),                   # left foot, push, left hand on top
        b(7.25, 2.26, .02, 14, 18), b(7.60, 2.48, .06, 18, 18), b(7.95, 2.50, .03, 18, 20), b(8.30, 2.53, .02, 20, 20),   # right foot, pull, right palm, left foot
        b(8.66, 2.59, .02, 22, 24), b(9.00, 2.84, .12, 40, 34), b(9.32, 3.10, .26, 60, 42), b(9.70, 3.41, .49, 68, 44, .03),   # left palm, press, lean over, knee up
        b(10.05, 3.44, .55, 44, 38, .05), b(10.55, 3.46, .60, 18, 30, .03), b(11.05, 3.58, .80, 36, 22, -.04),            # foot forward, weight over it
        b(11.75, TOP+.975, .93, 0, 3), b(12.8, TOP+.975, .93, 0, 3)],
    "limbs": {
        "rightHand": [free(0, .12, -.49, .05), free(.5, .12, -.49, .05), free(1.0, .14, -.40, -.24), free(1.16, .10, -.24, .20), free(1.30, .04, .42, .14),
                      hand(1.53, .20, 2.28), hand(3.12, .20, 2.28), hand(3.45, .18, 2.44), hand(5.35, .18, 2.44), top(5.70, .25), top(7.60, .25), via(7.76, .32, TOP+.15, .36), press(7.98, .30, .74), press(8.84, .30, .74),
                      press(9.14, .26, .90), press(9.72, .26, .90), free(10.12, .16, -.44, .16), free(11.6, .12, -.49, .05)],
        "leftHand": [free(0, .12, -.49, .05), free(.55, .12, -.49, .05), free(1.03, .14, -.40, -.24), free(1.18, .10, -.24, .20), free(1.31, .04, .42, .14),
                     hand(1.53, -.20, 2.28), hand(4.17, -.20, 2.28), hand(4.50, -.18, 2.68), hand(6.52, -.18, 2.68), top(6.85, -.25), top(7.98, -.25), via(8.14, -.32, TOP+.15, .36), press(8.36, -.30, .68), press(9.18, -.30, .68), press(9.48, -.27, .90), press(9.76, -.27, .90),
                     free(10.16, .16, -.44, .16), free(11.7, .12, -.49, .05)],
        "rightFoot": [floor(0, .11), floor(1.30, .11), free(1.55, .02, -.80, -.12), free(1.95, .03, -.74, .12), free(2.35, .03, -.76, .0),
                      foot(2.75, .15, .78), foot(4.55, .15, .78), foot(4.90, .16, 1.30), foot(6.90, .16, 1.30), foot(7.25, .17, 1.84), foot(8.86, .17, 1.84),
                      via(9.28, .30, 2.74, -.08), via(9.52, .27, TOP+.12, .02), via(9.74, .19, TOP+.10, .17), via(10.75, .19, TOP+.10, .17), via(11.05, .19, TOP+.20, .55), deck(11.40, .11, 1.02), deck(12.8, .11, 1.02)],
        "leftFoot": [floor(0, -.11), floor(1.30, -.11), free(1.55, .02, -.78, -.20), free(1.98, .03, -.74, .10), free(2.12, .03, -.72, .08),
                     foot(2.45, -.15, .50), foot(3.47, -.15, .50), foot(3.80, -.16, 1.02), foot(5.75, -.16, 1.02), foot(6.10, -.16, 1.56), foot(8.34, -.16, 1.56), foot(8.66, -.16, 2.04), foot(9.20, -.16, 2.04),
                     via(9.75, -.24, 2.66, .10), via(10.12, -.23, TOP+.28, .42), deck(10.55, -.20, 1.0), deck(12.8, -.20, 1.0)]},
    "flight": [(1.30, 1.53)],
    "look": [{"t": 0, "at": (0, 1.5, 3)}, {"t": .5, "at": (0, 2.6, 1.0)}, {"t": 2.7, "at": (0, 2.6, .5)}, {"t": 3.3, "at": (.2, 2.9, .5)}, {"t": 5, "at": (.1, 3.3, .5)},
             {"t": 7.3, "at": (0, 3.3, 1.2)}, {"t": 9.0, "at": (0, 3.1, 1.9)}, {"t": 10.6, "at": (0, 3.6, 4)}, {"t": 11.2, "at": (.4, 4.3, 4)}, {"t": 12.3, "at": (1.4, 4.4, 4)}],
    "solids": [((-1.1, 0, WALL), (1.1, TOP, 1.9))],
}
HOLDS = sorted({(k["at"][0], k["at"][1]) for keys in plan["limbs"].values() for k in keys if k.get("on") in ("step", "lip") and k["at"][1] < TOP})
plan["props"] = [((x-.07, y-.05, LIP-.02), (x+.07, y, WALL)) for x, y in HOLDS]

if __name__ == "__main__":
    here = Path(__file__).parent
    rig = Rig(sys.argv[1]); clip = solve(rig, plan); check(rig, clip, plan)
    save(clip, here/"motion.json"); (here/"plan.json").write_text(json.dumps(plan))
