"""python3 -m unittest discover tests"""
import csv
import json
import re
import subprocess
import sys
import tempfile
import unittest
from math import cos, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"code"))
import pose_audit as pa  # noqa: E402

FIX = ROOT/"tests"/"fixtures"
CHAIN = {"hips": None, "spine": "hips", "chest": "spine", "head": "chest"}
OFFSET = {"hips": (0, 1, 0), "spine": (0, .1, 0), "chest": (0, .2, 0), "head": (0, .3, 0)}
for side, s in (("right", 1), ("left", -1)):
    for name, up, o in (("Shoulder", "chest", (.03*s, .15, 0)), ("UpperArm", side+"Shoulder", (.12*s, 0, 0)),
                        ("LowerArm", side+"UpperArm", (.28*s, 0, 0)), ("Hand", side+"LowerArm", (.25*s, 0, 0)),
                        ("UpperLeg", "hips", (.1*s, -.05, 0)), ("LowerLeg", side+"UpperLeg", (0, -.4, 0)),
                        ("Foot", side+"LowerLeg", (0, -.4, 0)), ("Toes", side+"Foot", (0, -.07, -.13))):
        CHAIN[side+name], OFFSET[side+name] = up, o


def turn(axis, deg):
    a, k = radians(deg/2), "xyz".index(axis)
    q = [0.0, 0.0, 0.0, cos(a)]
    q[k] = sin(a)
    return pa.matrix(q)


def pose(**local):
    """Evaluate a T-pose test skeleton, Y up, facing -Z. local maps a bone to its rotation matrix."""
    out = {}
    for b, up in CHAIN.items():
        R = local.get(b, turn("x", 0))
        p = OFFSET[b]
        if up:
            p, R = tuple(x+y for x, y in zip(out[up]["p"], pa.app(out[up]["m"], p))), pa.mul(out[up]["m"], R)
        out[b] = {"p": p, "m": R}
    return out


BASIS = pa.basis_of({"up": (0, 1, 0), "forward": (0, 0, -1)})


def read(**local): return pa.measure(pose(), pose(**local), BASIS)


class Angles(unittest.TestCase):
    def check(self, got, **want):
        for k, v in want.items():
            motion, _, side = k.partition("__")
            self.assertAlmostEqual(got[motion, side], v, 4, k)

    def test_rest_is_zero(self):
        for (motion, _), v in read().items():
            expected = 90 if motion in ("shoulder_abduction_total", "glenohumeral_elevation") else 0
            self.assertAlmostEqual(v, expected, 5, motion)

    def test_every_table_row_is_measured(self):
        found = {k for k, _ in read()} | {"shoulder_flexion_total"}
        self.assertEqual({k for k in pa.limits() if not k.endswith(" loaded")}, found)

    def test_legs(self):
        self.check(read(rightUpperLeg=turn("x", 110)), hip_flexion__right=110, hip_abduction__right=0, hip_outward_rotation__right=0)
        self.check(read(rightUpperLeg=turn("x", -15)), hip_flexion__right=-15)
        self.check(read(rightUpperLeg=turn("z", 30)), hip_abduction__right=30, hip_outward_rotation__right=0)
        self.check(read(leftUpperLeg=turn("z", -30)), hip_abduction__left=30)
        self.check(read(rightLowerLeg=turn("x", -120)), knee_flexion__right=120)
        self.check(read(rightLowerLeg=turn("x", 8)), knee_flexion__right=-8)
        self.check(read(leftFoot=turn("x", 20), leftToes=turn("x", 30)), ankle_dorsiflexion__left=20, toe_extension__left=30)

    def test_seated_knees_apart_keep_rotation_zero(self):
        got = read(rightUpperLeg=pa.mul(turn("x", 90), turn("z", 40)))
        self.check(got, hip_flexion__right=90, hip_abduction__right=40, hip_outward_rotation__right=0)

    def test_pelvic_tilt_spends_hip_flexion(self):
        # thigh horizontal in the world while the pelvis tips 40 degrees forward
        self.check(read(hips=turn("x", -40), rightUpperLeg=turn("x", 130)), hip_flexion__right=130)

    def test_trunk_and_neck(self):
        got = read(spine=turn("x", -25), chest=turn("x", -10), head=turn("y", -40))
        self.check(got, trunk_flexion_total__=35, trunk_twist_total__=0, neck_turn_toward_side__=40)

    def test_shoulder_zeroes_follow_the_clinic(self):
        down = turn("z", -90)
        ahead = pa.mul(turn("x", 90), down)
        self.check(read(rightUpperArm=down), shoulder_flexion_total__right=0, shoulder_outward_rotation__right=0)
        self.check(read(rightUpperArm=ahead), shoulder_flexion_total__right=90, shoulder_outward_rotation__right=0)
        self.check(read(rightUpperArm=turn("x", 90)), shoulder_abduction_total__right=90, shoulder_outward_rotation__right=90)
        self.check(read(rightUpperArm=turn("x", -40)), shoulder_outward_rotation__right=-40)
        self.check(read(leftUpperArm=turn("x", 90)), shoulder_outward_rotation__left=90)

    def test_girdle_takes_its_share(self):
        self.check(read(rightShoulder=turn("z", 20), rightUpperArm=turn("z", 10)), shoulder_abduction_total__right=120, glenohumeral_elevation__right=100)

    def test_arm(self):
        self.check(read(rightLowerArm=turn("y", 100)), elbow_flexion__right=100, forearm_pronation__right=0)
        self.check(read(leftLowerArm=turn("y", -100)), elbow_flexion__left=100)
        self.check(read(rightHand=turn("z", 60)), wrist_flexion__right=-60)
        self.check(read(rightLowerArm=turn("x", 35), rightHand=turn("x", 20)), forearm_pronation__right=-55)
        self.check(read(rightHand=turn("y", -20)), wrist_ulnar_deviation__right=20)

    def test_axes_do_not_matter(self):
        local = dict(hips=turn("x", -30), leftUpperLeg=pa.mul(turn("x", 95), turn("z", -25)), leftUpperArm=turn("x", 50))
        want = read(**local)
        zup = ((1, 0, 0), (0, 0, -1), (0, 1, 0))                            # Y up facing -Z becomes Z up facing +Y
        flip = ((-1, 0, 0), (0, 1, 0), (0, 0, 1))                           # left-handed copy, right given explicitly
        for A, axes in ((zup, {"up": (0, 0, 1), "forward": (0, 1, 0)}), (flip, {"up": (0, 1, 0), "forward": (0, 0, -1), "right": (-1, 0, 0)})):
            conv = lambda P: {b: {"p": pa.app(A, v["p"]), "m": pa.mul(pa.mul(A, v["m"]), pa.tr(A))} for b, v in P.items()}
            got = pa.measure(conv(pose()), conv(pose(**local)), pa.basis_of(axes))
            for k, v in want.items():
                self.assertAlmostEqual(got[k], v, 5, k)


class Clips(unittest.TestCase):
    """Frames of a real dance. Both errors passed the checks made at the time and were found by eye."""
    def run_on(self, name, *args):
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, str(ROOT/"code"/"pose_audit.py"), *args, "--json", d+"/r.json", str(FIX/name)], capture_output=True, text=True)
            return p, {(r["motion"], r["side"]): r for r in json.loads(Path(d, "r.json").read_text())["joints"]} if Path(d, "r.json").exists() else {}

    def test_collapsed_squat(self):
        p, r = self.run_on("squat_hip_over.json")
        self.assertEqual((p.returncode, r["hip_flexion", "right"]["state"]), (1, "OVER"))
        self.assertGreater(r["hip_flexion", "right"]["max"], 150)

    def test_wrung_shoulder(self):
        p, r = self.run_on("descent_shoulder_over.json")
        self.assertEqual((p.returncode, r["shoulder_outward_rotation", "right"]["state"]), (1, "OVER"))

    def test_repaired_squat(self):
        p, _ = self.run_on("squat_repaired.json")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_missing_bone_is_a_gap(self):
        c = json.loads((FIX/"squat_repaired.json").read_text())
        for part in [c["rest"]]+c["frames"]:
            del part["leftToes"], part["leftShoulder"]
        with tempfile.TemporaryDirectory() as d:
            Path(d, "c.json").write_text(json.dumps(c))
            p = subprocess.run([sys.executable, str(ROOT/"code"/"pose_audit.py"), d+"/c.json"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.count("NOT MEASURED"), 2)

    def test_override_needs_a_reason(self):
        self.assertNotEqual(self.run_on("squat_hip_over.json", "--override", "hip_flexion=-20:160")[0].returncode, 0)
        p, r = self.run_on("squat_hip_over.json", "--override", "hip_flexion=-20:160:test performer")
        self.assertEqual(r["hip_flexion", "right"]["state"], "ok")
        self.assertIn("test performer", p.stdout)


class Handbook(unittest.TestCase):
    def test_ranges_nest(self):
        for k, r in pa.limits().items():
            self.assertLess(r["hard"][0], r["hard"][1], k)
            self.assertTrue(r["hard"][0] <= r["soft"][0] and r["soft"][1] <= r["hard"][1], k)

    def test_tables_and_routes(self):
        for t in (ROOT/"tables").glob("*.csv"):
            rows = list(csv.reader(t.read_text().splitlines()))
            self.assertEqual({len(r) for r in rows}, {len(rows[0])}, t.name)
            self.assertIn(t.name, (ROOT/"SKILL.md").read_text(), "table is not routed")
        for md in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:)([^)#]+)", md.read_text()):
                self.assertTrue((md.parent/link).exists(), "%s -> %s" % (md.name, link))

    def test_source_keys_are_explained(self):
        text = (ROOT/"references"/"limits.md").read_text()
        for t in ("envelope.csv", "loaded.csv"):
            for r in csv.DictReader((ROOT/"tables"/t).read_text().splitlines()):
                for key in r["source"].split("+"):
                    self.assertIn(key+" ", text, key)


if __name__ == "__main__":
    unittest.main()
