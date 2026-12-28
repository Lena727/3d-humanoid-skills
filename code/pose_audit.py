"""Audit every human joint of an evaluated clip against tables/blocking.csv and tables/envelope.csv.

  python3 code/pose_audit.py clip.json                     evaluated transforms, schema below
  python3 code/pose_audit.py --vrm actor.vrm motion.json   VRM 0/1 skeleton plus local rotations
  --frames 140:160                 audit part of the clip, frame numbers stay those of the clip
  --loaded leftFoot,rightFoot      limbs carrying weight in every frame. Per frame, use contacts below
  --override hip_flexion=-20:145:"contortionist, reference video"
  --json out.json                  the same report for other tools

clip.json: {"axes": {"up": [0,1,0], "forward": [0,0,-1], "right": [1,0,0]},
            "rest": {bone: {"p": [x,y,z], "r": [x,y,z,w]}}, "frames": [{bone: {"p":.., "r":..}}, ..],
            "contacts": [["leftFoot", "rightHand"], ..]}     optional, one list per frame
A VRM motion is a list of {"hips": [x,y,z], "rotations": {bone: [x,y,z,w]}, "contacts": [..]}.
World space, one unit throughout. Bones use VRM humanoid names. right is the character's own right and may be
omitted in right-handed data. The rest pose is a T or A pose with elbow creases forward and palms down or inward.
Exit code 1 means a joint is OVER its reference range or a table row was never measured. Standard library only.
"""
import csv
import json
import os
import struct
import sys
from math import acos, asin, atan2, degrees, sqrt

TABLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tables")
LOADING = 4      # frames around a contact that still count as loaded
LOADED = {"ankle_dorsiflexion": "Foot", "wrist_flexion": "Hand"}
SIDES = (("right", 1.0), ("left", -1.0))
UP, DOWN, FRONT = (0.0, 1.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)   # components are (lateral, up, forward)


# ---- small vector kit. Matrices are row tuples. No cross products, so mirrored and left-handed data stay valid.
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def sub(a, b): return tuple(x-y for x, y in zip(a, b))
def mul(A, B): return tuple(tuple(dot(r, c) for c in zip(*B)) for r in A)
def tr(A): return tuple(zip(*A))
def app(A, v): return tuple(dot(r, v) for r in A)
def safe(f, x): return degrees(f(max(-1.0, min(1.0, x))))


def unit(v):
    n = sqrt(dot(v, v))
    if not 1e-9 < n < 1e12:
        raise ValueError("unresolved direction")
    return tuple(x/n for x in v)


def matrix(q):
    x, y, z, w = unit(q)
    return ((1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)),
            (2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)),
            (2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)))


def turn_of(bone):
    return bone["m"] if "m" in bone else matrix(bone["r"])


def shortest(a, b):
    """Rotation taking unit a to unit b along the shortest arc."""
    k = 1 + dot(a, b)
    if k < 1e-3:
        raise ValueError("opposed directions")
    s = tuple(x+y for x, y in zip(a, b))
    return tuple(tuple((i == j) - s[i]*s[j]/k + 2*b[i]*a[j] for j in range(3)) for i in range(3))


def square(v, axis):
    d = dot(v, axis)
    return unit(tuple(x-d*y for x, y in zip(v, axis)))


def twist(M, axis):
    """Remove the swing of axis from M, leaving the rotation about axis."""
    return mul(tr(shortest(axis, unit(app(M, axis)))), M)


# ---- anatomy
def trunk(C, prefix, turn, out):
    c = app(C, UP)
    out[prefix+"_flexion_total"] = degrees(atan2(c[2], c[1]))
    out[prefix+"_side_total"] = safe(asin, c[0])
    v = app(twist(C, UP), FRONT)
    out[turn] = degrees(atan2(v[0], v[2]))


def measure(rest, frame, basis):
    """Return {(motion, side): degrees}. Side is '' for the trunk and neck."""
    out = {}

    def side_view(sign):
        B = (tuple(sign*x for x in basis[0]), basis[1], basis[2])
        P = {b: app(B, frame[b]["p"]) for b in frame if b in rest}
        P0 = {b: app(B, rest[b]["p"]) for b in rest}
        D = {b: mul(mul(B, mul(turn_of(frame[b]), tr(turn_of(rest[b])))), tr(B)) for b in P}
        return P, P0, D

    P, P0, D = side_view(1.0)
    chest = next((b for b in ("upperChest", "chest", "spine") if b in D), None)
    if chest and "hips" in D:
        t = {}
        trunk(mul(tr(D["hips"]), D[chest]), "trunk", "trunk_twist_total", t)
        if "head" in D:
            trunk(mul(tr(D[chest]), D["head"]), "neck", "neck_turn_toward_side", t)
        out.update({(k, ""): v for k, v in t.items()})

    for side, sign in SIDES:
        P, P0, D = side_view(sign)
        b = {k: side+k for k in ("UpperLeg", "LowerLeg", "Foot", "Toes", "Shoulder", "UpperArm", "LowerArm", "Hand")}
        has = lambda *names: all(n in D for n in names)
        m = {}
        if has("hips", b["UpperLeg"], b["LowerLeg"]):
            H = mul(tr(D["hips"]), D[b["UpperLeg"]])
            t = unit(app(tr(D["hips"]), sub(P[b["LowerLeg"]], P[b["UpperLeg"]])))
            m["hip_abduction"] = safe(asin, t[0])
            # Elevation of the thigh from the pelvis down axis. The projected flexion angle would inflate as the knees open.
            m["hip_flexion"] = safe(acos, -t[1]) * (1 if t[2] >= 0 or t[1] > 0 else -1)
            if abs(m["hip_abduction"]) < 75:            # flex, then abduct about the floating axis, then rotate
                n = unit(sub(P0[b["LowerLeg"]], P0[b["UpperLeg"]]))
                v = app(mul(H, tr(shortest(n, DOWN))), FRONT)
                z = unit((0.0, t[2], -t[1]))
                x = square((1.0, 0.0, 0.0), t)
                m["hip_outward_rotation"] = degrees(atan2(dot(v, x), dot(v, z)))
        if has(b["UpperLeg"], b["LowerLeg"], b["Foot"]):
            s = unit(app(tr(D[b["UpperLeg"]]), sub(P[b["Foot"]], P[b["LowerLeg"]])))
            s0 = unit(sub(P0[b["Foot"]], P0[b["LowerLeg"]]))
            m["knee_flexion"] = safe(acos, dot(s, s0)) * (1 if s[2] <= s0[2] else -1)
            k = unit(app(tr(D[b["Foot"]]), sub(P[b["LowerLeg"]], P[b["Foot"]])))
            k0 = unit(sub(P0[b["LowerLeg"]], P0[b["Foot"]]))
            m["ankle_dorsiflexion"] = degrees(atan2(k[2], k[1]) - atan2(k0[2], k0[1]))
            m["ankle_inversion"] = safe(asin, k[0]) - safe(asin, k0[0])
        if has(b["Foot"], b["Toes"]):
            v = app(mul(tr(D[b["Foot"]]), D[b["Toes"]]), FRONT)
            m["toe_extension"] = degrees(atan2(v[1], v[2]))
        if chest and has(b["UpperArm"], b["LowerArm"]):
            a = unit(app(tr(D[chest]), sub(P[b["LowerArm"]], P[b["UpperArm"]])))
            a0 = unit(sub(P0[b["LowerArm"]], P0[b["UpperArm"]]))
            e, plane = safe(acos, -a[1]), degrees(atan2(a[2], a[0]))     # plane 90 is straight ahead, 0 is sideways
            if plane > 45 or e < 5 or e > 140:              # overhead there is no front or side any more
                m["shoulder_flexion_total"] = e
            elif plane < -45:
                m["shoulder_flexion_total"] = -e
            else:
                m["shoulder_abduction_total"] = e
            if e < 150:                                 # near vertical the arm has no unique rotation zero
                N = shortest(a0, DOWN)
                v = app(twist(mul(mul(tr(D[chest]), D[b["UpperArm"]]), tr(N)), DOWN), FRONT)
                m["shoulder_outward_rotation"] = degrees(atan2(v[0], v[2]))
            if has(b["Shoulder"]):
                g = unit(app(tr(D[b["Shoulder"]]), sub(P[b["LowerArm"]], P[b["UpperArm"]])))
                m["glenohumeral_elevation"] = safe(acos, -g[1])
        if has(b["UpperArm"], b["LowerArm"], b["Hand"]):
            s = unit(app(tr(D[b["UpperArm"]]), sub(P[b["Hand"]], P[b["LowerArm"]])))
            s0 = unit(sub(P0[b["Hand"]], P0[b["LowerArm"]]))
            m["elbow_flexion"] = safe(acos, dot(s, s0)) * (1 if s[2] >= s0[2] - 1e-6 else -1)
            thumb = square(FRONT, s0)
            palm = app(tr(shortest(s0, DOWN)), (-1.0, 0.0, 0.0))
            palm = square(palm, s0)
            roll = 0.0
            hand = mul(tr(D[b["LowerArm"]]), D[b["Hand"]])
            for M in (mul(tr(D[b["UpperArm"]]), D[b["LowerArm"]]), hand):
                v = app(twist(M, s0), thumb)
                roll += degrees(atan2(dot(v, palm), dot(v, thumb)))
            m["forearm_pronation"] = roll
            h = app(hand, s0)
            m["wrist_flexion"] = degrees(atan2(dot(h, palm), dot(h, s0)))
            m["wrist_ulnar_deviation"] = safe(asin, -dot(h, thumb))
        out.update({(k, side): v for k, v in m.items()})
    return out


# ---- input
def read_vrm(path, clip):
    with open(path, "rb") as f:
        f.seek(12)
        n, _ = struct.unpack("<II", f.read(8))
        doc = json.loads(f.read(n))
    nodes, ext = doc["nodes"], doc["extensions"]
    if "VRMC_vrm" in ext:
        bones = {k: v["node"] for k, v in ext["VRMC_vrm"]["humanoid"]["humanBones"].items()}
        forward = (0.0, 0.0, 1.0)
    else:
        bones = {h["bone"]: h["node"] for h in ext["VRM"]["humanoid"]["humanBones"]}
        forward = (0.0, 0.0, -1.0)
    parent = {c: i for i, n_ in enumerate(nodes) for c in n_.get("children", [])}

    def world(rot, hips):
        cache = {}

        def go(i):
            if i in cache:
                return cache[i]
            n_ = nodes[i]
            p = hips if hips and i == bones["hips"] else n_.get("translation", (0, 0, 0))
            R = matrix(rot.get(i, n_.get("rotation", (0, 0, 0, 1))))
            if i in parent:
                Pp, Pr = go(parent[i])
                p, R = tuple(x+y for x, y in zip(Pp, app(Pr, p))), mul(Pr, R)
            cache[i] = (tuple(p), R)
            return cache[i]
        return {k: go(i) for k, i in bones.items()}
    rest = world({}, None)
    frames = [world({bones[k]: q for k, q in f["rotations"].items() if k in bones}, f.get("hips")) for f in clip]
    return rest, frames, {"up": (0.0, 1.0, 0.0), "forward": forward}


def basis_of(axes):
    u = unit(axes["up"])
    f = square(axes["forward"], u)
    r = axes.get("right") or (f[1]*u[2]-f[2]*u[1], f[2]*u[0]-f[0]*u[2], f[0]*u[1]-f[1]*u[0])
    return (unit(r), u, f)


def limits():
    def rows(name, key="motion"):
        with open(os.path.join(TABLES, name), newline="") as f:
            return {r[key]: r for r in csv.DictReader(f)}
    soft = rows("blocking.csv", "positive_motion")
    table = {k: dict(soft=(float(soft[k]["min_deg"]), float(soft[k]["max_deg"])),
                     hard=(float(e["min_deg"]), float(e["max_deg"])), margin=float(e["margin_deg"]), note="")
             for k, e in rows("envelope.csv").items()}
    for k, e in rows("loaded.csv").items():
        r = (float(e["min_deg"]), float(e["max_deg"]))
        table[k+" loaded"] = dict(soft=r, hard=r, margin=float(e["margin_deg"]), note="")
    return table


def audit(rest, frames, axes, table, start=0, contacts=None):
    basis, seen = basis_of(axes), {}
    for i, frame in enumerate(frames, start):
        down = contacts[i-start] if contacts else ()
        for (motion, side), v in measure(rest, frame, basis).items():
            key = (motion+" loaded" if side+LOADED.get(motion, "?") in down else motion, side)
            lo, hi, n = seen.get(key, ((1e9, 0), (-1e9, 0), 0))
            seen[key] = (min(lo, (v, i)), max(hi, (v, i)), n+1)
    report, gaps = [], []
    for motion, lim in table.items():
        found = [s for (k, s) in seen if k == motion]
        want = [""] if motion.startswith(("trunk", "neck")) else ["right", "left"]
        # flexion and abduction split the same elevation, so one of the two is enough
        pair = {"shoulder_flexion_total": "shoulder_abduction_total", "shoulder_abduction_total": "shoulder_flexion_total"}.get(motion)
        pair = pair or (motion+" loaded" if motion in LOADED else None)
        if not motion.endswith(" loaded"):
            gaps += [(motion, s) for s in want if s not in found and not (pair and (pair, s) in seen)]
        for s in found:
            lo, hi, n = seen[motion, s]
            m = lim["margin"]
            state = "ok"
            if lo[0] < lim["soft"][0]-.05 or hi[0] > lim["soft"][1]+.05:
                state = "review"
            if lo[0] < lim["hard"][0]-m or hi[0] > lim["hard"][1]+m:
                state = "OVER"
            report.append(dict(motion=motion, side=s, min=round(lo[0], 1), min_frame=lo[1], max=round(hi[0], 1), max_frame=hi[1],
                               frames=n, blocking=lim["soft"], reference=lim["hard"], margin=m, state=state, note=lim["note"]))
    return report, gaps


def main(argv):
    vrm = out = span = None
    loaded = []
    table, files = limits(), []
    while argv:
        a = argv.pop(0)
        if a == "--vrm": vrm = argv.pop(0)
        elif a == "--json": out = argv.pop(0)
        elif a == "--loaded": loaded = argv.pop(0).split(",")
        elif a == "--frames": span = argv.pop(0)
        elif a == "--override":
            motion, _, rest_ = argv.pop(0).partition("=")
            lo, hi, note = (rest_.split(":", 2) + ["", ""])[:3]
            if motion not in table or not note.strip():   # an exception without a reason hides the problem
                raise SystemExit("--override needs motion=min:max:reason with a motion from envelope.csv")
            table[motion].update(soft=(float(lo), float(hi)), hard=(float(lo), float(hi)), margin=0.0, note=note)
        else: files.append(a)
    if len(files) != 1:
        raise SystemExit(__doc__)
    with open(files[0]) as f:
        clip = json.load(f)
    if vrm:
        raw_rest, raw, axes = read_vrm(vrm, clip)
        as_dict = lambda w: {k: {"p": p, "m": R} for k, (p, R) in w.items()}
        rest, frames = as_dict(raw_rest), [as_dict(w) for w in raw]
        contacts = [f.get("contacts", []) for f in clip]
    else:
        rest, frames, axes = clip["rest"], clip["frames"], clip["axes"]
        contacts = clip.get("contacts") or [[] for _ in frames]
    start = 0
    if span:
        a, _, b = span.partition(":")
        start = int(a or 0)
        end = int(b) if b else None
        frames, contacts = frames[start:end], contacts[start:end]
    if not frames:
        raise SystemExit("no frames selected")
    # taking and giving up the load belongs to the contact
    contacts = [set(loaded).union(*contacts[max(0, i-LOADING):i+LOADING+1]) for i in range(len(contacts))]
    report, gaps = audit(rest, frames, axes, table, start, contacts)
    if out:
        with open(out, "w") as f:
            json.dump({"joints": report, "unmeasured": gaps}, f, indent=1)
    print("%-27s %-5s %7s @%-5s %7s @%-5s %12s %12s  state" % ("motion", "side", "min", "frame", "max", "frame", "blocking", "reference"))
    for r in report:
        rng = lambda t: "%g..%g" % tuple(t)
        print("%-27s %-5s %7.1f @%-5d %7.1f @%-5d %12s %12s  %s%s" % (r["motion"], r["side"], r["min"], r["min_frame"], r["max"], r["max_frame"],
              rng(r["blocking"]), rng(r["reference"]), r["state"], "  (%s)" % r["note"] if r["note"] else ""))
    for motion, s in gaps:
        print("%-27s %-5s NOT MEASURED" % (motion, s))
    over = [r for r in report if r["state"] == "OVER"]
    print("%d frames, %d over reference, %d beyond blocking, %d unmeasured" % (len(frames), len(over), sum(r["state"] == "review" for r in report), len(gaps)))
    return 1 if over or gaps else 0


if __name__ == "__main__":
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)          # stay quiet when the output is cut by head
    except (ImportError, AttributeError, ValueError):
        pass
    sys.exit(main(sys.argv[1:]))
