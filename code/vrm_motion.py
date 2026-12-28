"""Turn a support plan into a VRM motion. Needs numpy and scipy.

  from vrm_motion import Rig, solve, check, save
  rig = Rig("actor.vrm"); clip = solve(rig, plan); check(rig, clip, plan); save(clip, "motion.json")

You describe what carries the weight and where the trunk is. The solver places arms and legs, locks contacts,
lifts heels, turns palms, shares arm elevation with the shoulder bone and lets gravity rule in flight.

Every point is (right, up, forward) in metres, seen by a character that stands at the origin and looks forward.

plan = {"fps": 30, "length": 4.0,                        seconds, or beats when "bpm" is given
  "surfaces": {"floor": {},                              default normal is up, toes and fingers point forward
               "wall":  {"normal": (0,0,-1), "heading": (0,1,0)},     sole or palm flat on it, toes up
               "edge":  {"grip": True, "palm": (0,0,1), "heading": (0,1,0)}},   hand hooks over it
  "body":  [{"t":0, "hips":(0,.96,0), "tilt":0, "turn":0, "roll":0, "bend":4, "twist":0, "side":0, "knees":.12}, ..],
  "limbs": {"leftHand":  [{"t":0, "free":(.12,-.49,.05)},             out, up, forward from the shoulder in chest axes
                          {"t":1, "on":"edge", "at":(-.2,2.1,.5)}],   contact, held while the next key repeats it
            "leftFoot":  [{"t":0, "on":"floor", "at":(-.1,0,.12)},    the point under the ball of the foot
                          {"t":1, "free":(.1,-.6,.2)},                from the hip in pelvis axes
                          {"t":2, "world":(-.1,1.0,.3)}], ..},        a waypoint in the scene
  "flight": [(1.0, 1.5)],                                             the mass follows gravity between these times
  "look": [{"t":0, "at":(0,1.5,3)}],
  "solids": [((-1,0,.6),(1,2.1,1.5))]}                                boxes for check and preview
tilt leans forward, turn goes to the character's right, bend rounds the back. Angles in degrees.
"""
import csv
import json
import os
import struct
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

V = lambda *a: np.array(a, float)
UP = V(0, 1, 0)
SIDES = (("right", 1.0), ("left", -1.0))
G = 9.81
TABLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tables")
rot = lambda axis, deg: R.from_euler(axis, deg, degrees=True)
unit = lambda v: np.asarray(v, float)/max(np.linalg.norm(v), 1e-9)
sm = lambda u: (lambda u: u*u*u*(u*(u*6-15)+10))(np.clip(u, 0, 1))
deg = lambda r: np.degrees(r.magnitude())
inner = lambda p: np.array([p[0], p[1], -p[2]], float)      # (right, up, forward) to solver space, which faces -Z


def table(name, key):
    with open(os.path.join(TABLES, name), newline="") as f:
        return {r[key]: r for r in csv.DictReader(f)}


class Rig:
    """Humanoid of a VRM 0 or VRM 1 file. Solver space is metres, Y up, facing -Z, right hand at +X."""
    def __init__(self, path):
        with open(path, "rb") as f:
            raw = f.read()
        n = struct.unpack("<I", raw[12:16])[0]
        self.doc, self.bin, self.path = json.loads(raw[20:20+n]), raw[28+n:], path
        ext, self.nodes = self.doc["extensions"], self.doc["nodes"]
        self.version = 1 if "VRMC_vrm" in ext else 0
        self.flip = np.diag([-1., 1, -1]) if self.version else np.eye(3)
        self.node = {k: v["node"] for k, v in ext["VRMC_vrm"]["humanoid"]["humanBones"].items()} if self.version \
            else {b["bone"]: b["node"] for b in ext["VRM"]["humanoid"]["humanBones"]}
        self.parent = {c: i for i, m in enumerate(self.nodes) for c in m.get("children", [])}
        self.order = []
        stack = [i for i in range(len(self.nodes)) if i not in self.parent][::-1]
        while stack:
            i = stack.pop(); self.order.append(i); stack += self.nodes[i].get("children", [])[::-1]
        F = np.eye(4); F[:3, :3] = self.flip
        self.local = []
        for m in self.nodes:
            M = np.eye(4)
            if "matrix" in m:
                M = np.array(m["matrix"], float).reshape(4, 4).T
            else:
                M[:3, :3] = R.from_quat(m.get("rotation", (0, 0, 0, 1))).as_matrix()*np.array(m.get("scale", (1, 1, 1)))
                M[:3, 3] = m.get("translation", (0, 0, 0))
            self.local.append(F@M@F)
        self.rest = self.world({})
        name = {i: b for b, i in self.node.items()}
        self.owner = {}
        for i in self.order:
            self.owner[i] = name.get(i) or self.owner.get(self.parent.get(i), "hips")
        self.pos0 = {b: self.rest[i][:3, 3] for b, i in self.node.items()}
        self.up_bone = {b: self.owner[self.parent[i]] if i in self.parent and b != "hips" else None for b, i in self.node.items()}
        self.bones = [name[i] for i in self.order if i in name]
        self.off = {b: self.pos0[b]-(self.pos0[self.up_bone[b]] if self.up_bone[b] else 0) for b in self.bones}
        self.spine = [b for b in ("spine", "chest", "upperChest") if b in self.off]
        self.chest = self.spine[-1]
        self.scale = self.pos0["hips"][1]
        trunk = ["hips"]+self.spine+[b for b in ("neck", "head") if b in self.off]; leg = ("UpperLeg", "LowerLeg", "Foot", "Toes")
        self.parts = {"trunk": trunk}
        for s, _ in SIDES:
            self.parts[s+"Foot"] = ["hips"]+[s+b for b in leg if s+b in self.off]
            self.parts[s+"Hand"] = ["hips"]+self.spine+[b for b in self.bones if b.startswith(s) and b[len(s):] not in leg+("Eye",)]
        self._skins()

    def world(self, local, hips=None):
        """Matrices of all nodes. local maps a node index to its rotation matrix in solver space."""
        W = [None]*len(self.nodes)
        for i in self.order:
            M = self.local[i]
            if i in local or (hips is not None and i == self.node["hips"]):
                M = M.copy()
                if i in local: M[:3, :3] = local[i]
                if hips is not None and i == self.node["hips"]: M[:3, 3] = hips
            W[i] = W[self.parent[i]]@M if i in self.parent else M
        return np.array(W)

    def read(self, i):
        a = self.doc["accessors"][i]; v = self.doc["bufferViews"][a["bufferView"]]
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        s = v.get("byteOffset", 0)+a.get("byteOffset", 0)
        size = np.dtype(t).itemsize*n; step = v.get("byteStride") or size
        if step == size:
            return np.frombuffer(self.bin, t, a["count"]*n, s).reshape(-1, n)
        return np.array([np.frombuffer(self.bin, t, n, s+k*step) for k in range(a["count"])])

    def _skins(self):
        self.meshes, F = [], self.flip
        for m in self.nodes:
            if "mesh" not in m or "skin" not in m: continue
            sk = self.doc["skins"][m["skin"]]; joints = np.array(sk["joints"])
            inv = self.read(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
            H = np.eye(4); H[:3, :3] = F
            inv = H@inv@H
            for p in self.doc["meshes"][m["mesh"]]["primitives"]:
                at = p["attributes"]
                self.meshes.append(dict(P=self.read(at["POSITION"]).astype(float)@F, N=self.read(at["NORMAL"]).astype(float)@F,
                    J=self.read(at["JOINTS_0"]).astype(int), W=self.read(at["WEIGHTS_0"]).astype(float), joints=joints, inv=inv,
                    prim=p, used=np.unique(self.read(p["indices"]))))
        self.patch = {}
        for s, _ in SIDES:
            for limb, parts in (("Foot", ("Foot", "Toes")), ("Hand", ("Hand", "Thumb", "Index", "Middle", "Ring", "Little"))):
                P, O, W = [], [], []
                for m in self.meshes:
                    own = np.array([self.owner[j] for j in m["joints"]])
                    top = own[m["J"][np.arange(len(m["J"])), m["W"].argmax(1)]]
                    keep = m["used"][[t.startswith(s) and any(k in t for k in parts) for t in top[m["used"]]]]
                    if len(keep):
                        A = np.einsum("vk,vkij->vij", m["W"][keep], (self.rest[m["joints"]]@m["inv"])[m["J"][keep]])
                        P.append(np.einsum("vij,vj->vi", A[:, :3, :3], m["P"][keep])+A[:, :3, 3]); O.append(own[m["J"][keep]]); W.append(m["W"][keep])
                P, O, W = np.vstack(P), np.vstack(O), np.vstack(W)
                P, i = np.unique(np.round(P, 5), axis=0, return_index=True)
                self.patch[s+limb] = (P, O[i], W[i])

    def pose(self, turn, hips, part=None):
        """turn: change of each bone relative to its parent, as Rotation. Returns world changes and joint positions.
        part limits the work to one limb and what it hangs from."""
        D, X = {}, {}
        for b in self.parts[part] if part else self.bones:
            up = self.up_bone[b]
            D[b] = (D[up]*turn[b] if b in turn else D[up]) if up else turn.get(b, R.identity())
            X[b] = X[up]+D[up].apply(self.off[b]) if up else np.array(hips, float)
        return D, X

    def contact(self, limb, D, X):
        """Skinned vertices of a hand or foot in solver space."""
        P, O, W = self.patch[limb]
        out = np.zeros_like(P)
        for b in np.unique(O):
            w = (W*(O == b)).sum(1)
            out += w[:, None]*(D[b].apply(P-self.pos0[b])+X[b])
        return out

    def mass(self, D, X):
        """Center of mass from tables/segment-mass.csv, average of both columns."""
        T = self.__dict__.setdefault("_mass", {k: ((float(r["mass_female"])+float(r["mass_male"]))/2, (float(r["com_female"])+float(r["com_male"]))/2)
                                               for k, r in table("segment-mass.csv", "segment").items()})
        neck = X.get("neck", X["head"])
        S = [("head", X["head"], X["head"]+D["head"].apply(V(0, .18*self.scale, 0))), ("trunk", neck, X["hips"])]
        for s, _ in SIDES:
            S += [("upper_arm", X[s+"UpperArm"], X[s+"LowerArm"]), ("forearm", X[s+"LowerArm"], X[s+"Hand"]),
                  ("hand", X[s+"Hand"], X[s+"Hand"]+D[s+"Hand"].apply(unit(self.off[s+"Hand"])*.09*self.scale)),
                  ("thigh", X[s+"UpperLeg"], X[s+"LowerLeg"]), ("shank", X[s+"LowerLeg"], X[s+"Foot"]),
                  ("foot", X[s+"Foot"], X[s+"Foot"]+D[s+"Foot"].apply(V(0, -.06, -.14)*self.scale))]
        m = np.array([T[k][0] for k, *_ in S]); c = np.array([a+(b-a)*T[k][1] for k, a, b in S])
        return (m[:, None]*c).sum(0)/m.sum()

    def quats(self, turn):
        """Parent-relative changes to local rotations of the file."""
        out = {}
        for b, q in turn.items():
            i = self.node[b]
            Rp = self.rest[self.parent[i]][:3, :3] if i in self.parent else np.eye(3)
            M = Rp.T@q.as_matrix()@self.rest[i][:3, :3]
            out[b] = R.from_matrix(self.flip@M@self.flip).as_quat()
        return out

    def hips_local(self, p):
        i = self.node["hips"]
        if i in self.parent:
            M = self.rest[self.parent[i]]; p = np.linalg.solve(M[:3, :3], p-M[:3, 3])
        return self.flip@p

    def frames(self, clip):
        """World matrices of all nodes for every frame of a saved clip."""
        F = self.flip
        return [self.world({self.node[b]: F@R.from_quat(q).as_matrix()@F for b, q in f["rotations"].items() if b in self.node}, F@np.array(f["hips"])) for f in clip["frames"]]

    def skin(self, m, W, idx=None):
        idx = np.arange(len(m["P"])) if idx is None else idx
        A = np.einsum("vk,vkij->vij", m["W"][idx], (W[m["joints"]]@m["inv"])[m["J"][idx]])
        return np.einsum("vij,vj->vi", A[:, :3, :3], m["P"][idx])+A[:, :3, 3], A


# ---- inverse kinematics
def basis(v, n):
    y = -unit(v); z = unit(np.cross(n, y))
    return R.from_matrix(np.column_stack((np.cross(y, z), y, z)))


def two_bone(a, c, root, target, pole, most, bind, sign):
    """Two segments a, c at rest. Returns both world changes, what is missing to the target, and the bend."""
    A, B = np.linalg.norm(a), np.linalg.norm(c)
    v = target-root; d0 = np.linalg.norm(v)
    d = np.clip(d0, np.sqrt(A*A+B*B+2*A*B*np.cos(np.radians(most))), (A+B)*.997)
    u = unit(v); w = unit(pole-u*np.dot(pole, u)); along = (A*A-B*B+d*d)/(2*d)
    first = u*along+w*np.sqrt(max(A*A-along*along, 0)); second = u*d-first
    ax, ref = np.cross(u, w)*sign, np.cross(unit(a), bind)*sign
    return basis(first, ax)*basis(a, ref).inv(), basis(second, ax)*basis(c, ref).inv(), d0-d


def swing_twist(q, axis):
    x = q.as_quat(); a = unit(axis)
    t = R.from_quat(unit(np.r_[a*np.dot(x[:3], a), x[3]+1e-12]))
    return q*t.inv(), t


def limit(q, most):
    v = q.as_rotvec(); m = np.degrees(np.linalg.norm(v))
    return R.from_rotvec(v*min(1, most/max(m, 1e-9)))


def arc(a, b):
    ax = np.cross(a, b)
    return R.from_rotvec(unit(ax)*np.arctan2(np.linalg.norm(ax), np.dot(a, b)))


def outward(chest, up, a0):
    """Shoulder rotation as in pose_audit, both sides mirrored to the right by the caller."""
    H = chest.inv()*up*arc(unit(a0), -UP).inv()
    t = H.apply(-UP)
    if t[1] > .87: return 0.0
    v = (arc(-UP, t).inv()*H).apply(V(0, 0, -1))
    return np.degrees(np.arctan2(v[0], -v[2]))


# ---- plan
def _curve(keys, name, default):
    t = [k["t"] for k in keys]
    y = np.array([k.get(name, default) for k in keys], float)
    if len(t) == 1: return lambda x: y[0]
    f = PchipInterpolator(t, y)
    return lambda x: f(np.clip(x, t[0], t[-1]))


def _surface(plan, name):
    s = dict(plan.get("surfaces", {}).get(name, {}))
    n = unit(inner(s.get("normal", (0, 1, 0)))); h = inner(s.get("heading", (0, 0, 1)))
    if s.get("grip"): n = -unit(inner(s.get("palm", (0, 0, 1))))
    h = unit(h-n*np.dot(h, n))
    return dict(n=n, h=h, grip=bool(s.get("grip")), out=float(s.get("out", 8)))


def solve(rig, plan, report=True):
    fps, unit_s = plan.get("fps", 30), 60/plan["bpm"] if "bpm" in plan else 1.0
    N = int(round(plan["length"]*unit_s*fps)); loop = plan.get("loop", False)
    env, load = table("envelope.csv", "motion"), table("loaded.csv", "motion")
    ankle_max = float(load["ankle_dorsiflexion"]["max_deg"])-14            # stay well inside the loaded range
    knee_max, elbow_max = float(env["knee_flexion"]["max_deg"]), float(env["elbow_flexion"]["max_deg"])-8
    toe_max, rot_max = float(env["toe_extension"]["max_deg"])-10, float(env["shoulder_outward_rotation"]["max_deg"])-10
    rot_min = float(env["shoulder_outward_rotation"]["min_deg"])
    body = plan["body"]; T = [k["t"] for k in body]
    hipT = _curve(body, "hips", (0, rig.scale, 0))
    C = {k: _curve(body, k, d) for k, d in (("tilt", 0), ("turn", 0), ("roll", 0), ("bend", 4), ("twist", 0), ("side", 0), ("knees", .12))}
    looks = plan.get("look"); lookT = _curve(looks, "at", (0, 1.5, 3)) if looks else None
    limbs = {}
    for name, keys in plan["limbs"].items():
        limbs[name] = [dict(k, s=_surface(plan, k["on"]) if "on" in k else None) for k in sorted(keys, key=lambda k: k["t"])]
    share = {1: [1], 2: [.52, .48], 3: [.38, .34, .28]}[len(rig.spine)]
    flights = [tuple(f) for f in plan.get("flight", [])]

    def limb(name, t, free):
        K = limbs[name]; ts = [k["t"] for k in K]
        i = int(np.clip(np.searchsorted(ts, t, "right")-1, 0, max(len(K)-2, 0))); a = K[i]; b = K[min(i+1, len(K)-1)]
        u = np.clip((t-a["t"])/max(b["t"]-a["t"], 1e-9), 0, 1); e = sm(u)
        at = lambda k: inner(k["at"]) if k["s"] else inner(k["world"]) if "world" in k else free(np.array(k["free"], float))
        pa, pb = at(a), at(b); p = pa*(1-e)+pb*e
        held = bool(a["s"] and b["s"] and a["on"] == b["on"] and np.allclose(a["at"], b["at"]))
        w = 1.0 if held else (1-e)*bool(a["s"])+e*bool(b["s"])
        if not held:
            d = np.linalg.norm(pa-pb); lift = V(0, 0, 0)
            for k in (a, b):
                if k["s"]: lift = lift+k["s"]["n"]
            if a["s"] and b["s"]: lift = lift+V(0, 0, 1)*(name.endswith("Foot"))*.5      # a stepping foot also leaves the wall
            p = p+unit(lift)*min(.10, .35*d)*np.sin(np.pi*e)*bool(lift.any())
        sa, sb = a["s"] or b["s"], b["s"] or a["s"]
        return p, held, w, sa, sb, e, not a["s"] and not b["s"], pa-pb

    def frame_of(s, sb, e, sg, hand):
        def one(s):
            h = R.from_rotvec(-s["n"]*np.radians(sg*s["out"])).apply(s["h"]) if not s["grip"] else s["h"]
            x = h*sg if hand else np.cross(h, s["n"])
            return R.from_matrix(np.column_stack((x, s["n"], np.cross(x, s["n"]))))
        A, B = one(s), one(sb)
        return A*R.from_rotvec((A.inv()*B).as_rotvec()*e)

    def one_frame(t, hips, quick=False):
        root = rot("y", -float(C["turn"](t)))*rot("x", -float(C["tilt"](t)))*rot("z", -float(C["roll"](t)))
        asked, who = hips, ""
        for again in range(3):
            info = {"held": [], "miss": {}, "at": {}}
            turn = {"hips": root}
            for b, k in zip(rig.spine, share):
                turn[b] = rot("y", -float(C["twist"](t))*k)*rot("z", -float(C["side"](t))*k)*rot("x", -float(C["bend"](t))*k)
            D, X = rig.pose(turn, hips, "trunk")
            chest = D[rig.chest]
            if lookT is not None:
                fwd = chest.apply(V(0, 0, -1)); want = unit(inner(lookT(t))-X["head"])
                g = arc(fwd, want); g = chest.inv()*limit(g, 48)*chest
                names = [b for b in ("neck", "head") if b in rig.off]
                for b in names: turn[b] = R.from_rotvec(g.as_rotvec()/len(names))
            short, cnt = V(0, 0, 0), 0
            low = np.clip((.80*rig.scale-hips[1])/(.25*rig.scale), 0, 1)
            for s, sg in SIDES:
                # ---- leg
                U, L, Ft, To = (s+x for x in ("UpperLeg", "LowerLeg", "Foot", "Toes"))
                D, X = rig.pose(turn, hips, s+"Foot"); h = X[U]
                p, held, w, sa, sb, e, _, _ = limb(s+"Foot", t, lambda o: h+root.apply(V(sg*o[0], o[1], -o[2])))
                pole = root.apply(unit(V(sg*max(float(C["knees"](t)), .5*low), 0, -1)))
                ball = rig.off[To] if To in rig.off else V(0, -.075, -.135)*rig.scale
                pitch = 0.0; flat = R.identity(); n = UP
                target = p.copy()
                if w > 0:
                    flat = frame_of(sa, sb, e, sg, False); n = flat.apply(UP)
                    on = p+n*.03*rig.scale-flat.apply(ball)
                    target = p*(1-w)+on*w
                    for _ in range(4):
                        th, sh, _ = two_bone(rig.off[L], rig.off[Ft], h, target, pole, knee_max, V(0, 0, -1), -1)
                        k = flat.inv().apply(sh.apply(UP)); lean = np.degrees(np.arctan2(-k[2], k[1]))
                        pitch = min(toe_max, pitch+w*4*np.log1p(np.exp(np.clip((lean-pitch-ankle_max)/4, -30, 30))))
                        on2 = p+n*.03*rig.scale-(flat*rot("x", -pitch)).apply(ball); target = p*(1-w)+on2*w
                for _ in range(3):
                    th, sh, miss = two_bone(rig.off[L], rig.off[Ft], h, target, pole, knee_max, V(0, 0, -1), -1)
                    want = flat*rot("x", -pitch); point = sh*rot("x", -14)          # a free foot hangs a little pointed
                    foot = point*R.from_rotvec((point.inv()*want).as_rotvec()*w)
                    turn[U] = root.inv()*th; turn[L] = th.inv()*sh; turn[Ft] = sh.inv()*foot
                    if To in rig.off: turn[To] = rot("x", pitch*w)
                    if quick: break
                    D, X = rig.pose(turn, hips, s+"Foot"); q = rig.contact(s+"Foot", D, X)
                    if held:
                        target = target-n*((q-p)@n).min()
                    else:
                        gap = q[:, 1].min()-.004
                        if gap < 0 and plan.get("ground", True): target = target-UP*gap
                        else: break
                info["miss"][s+"Foot"] = float(miss) if held else 0.0
                if held:
                    info["held"].append(s+"Foot"); info["at"][s+"Foot"] = p.tolist()
                    if abs(miss) > 1e-4: short = short+unit(target-h)*miss; cnt += 1; who = who or s+"Foot"
                # ---- arm
                Sh, Ua, La, Hd = (s+x for x in ("Shoulder", "UpperArm", "LowerArm", "Hand"))
                D, X = rig.pose(turn, hips, s+"Hand")
                mir = V(sg, 1, 1); sp = X[Ua]
                p, held, w, sa, sb, e, loose, way = limb(s+"Hand", t, lambda o: X[Ua]+chest.apply(V(sg*o[0], o[1], -o[2])))
                if loose: p = p+chest.apply(V(sg*.4, 0, -1))*.30*np.linalg.norm(way)*np.sin(np.pi*e)
                flat, n, grip = R.identity(), UP, 0.0
                if w > 0:
                    flat = frame_of(sa, sb, e, sg, True); n = flat.apply(UP); grip = sa["grip"]*(1-e)+sb["grip"]*e
                def seat(line=None):
                    q = flat
                    if grip > .5 and line is not None:
                        f0 = flat.apply(V(sg, 0, 0)); f1 = unit(line-n*np.dot(line, n)); q = limit(arc(f0, f1), 55)*flat
                    return q, p*(1-w)+(p+n*.03*rig.scale-q.apply(V(sg, 0, 0))*(.045+.045*grip)*rig.scale)*w
                base = flat; flat, wrist = seat(p-sp)
                elev = np.degrees(np.arccos(np.clip(chest.inv().apply(unit(wrist-sp))@V(0, -1, 0), -1, 1)))
                if Sh in rig.off:
                    turn[Sh] = rot("y", sg*7*w*(1-grip))*rot("z", sg*np.clip((elev-30)*.36, 0, 52))
                    D, X = rig.pose(turn, hips, s+"Hand"); sp = X[Ua]
                if grip > .5: q = flat; flat = base; _, wrist = seat(p-sp); flat = q
                near = w*sm((w-.55)/.4) if not held else 1.0
                pole = unit(chest.apply(V(sg*.6, -.3, 1))*(1-w*(1-grip))+unit(V(sg*.45, .25, 1))*w*(1-grip))
                a0 = rig.off[La]; bind = V(0, 0, 1)
                over = sm((elev-100)/50)                                     # overhead the elbow points forward and out
                pole = unit(pole*(1-over)+chest.apply(V(sg*.8, 0, -.7))*over)
                if w > 0:
                    u = unit(wrist-sp); angs = np.arange(-90, 91, 15) if not quick else np.array([0]); cost = []
                    for g in angs:
                        up, fo, _ = two_bone(a0, rig.off[Hd], sp, wrist, R.from_rotvec(u*np.radians(g)).apply(pole), elbow_max, bind, 1)
                        want = fo*R.from_rotvec((fo.inv()*flat).as_rotvec()*near)
                        sw, tw = swing_twist(fo.inv()*want, rig.off[Hd]); ey = sp+up.apply(a0)
                        D_ = np.diag([sg, 1., 1.]); m = lambda q: R.from_matrix(D_@q.as_matrix()@D_)
                        ro = outward(m(chest), m(up), a0*mir)
                        cost.append(max(0, deg(sw)-60)/12+max(0, deg(tw)-75)/12+(g/90)**2*.6+max(0, .07-ey[1])*40+(max(0, ro-rot_max)+max(0, rot_min-ro))/8
                                    + 40*max(0, .06-np.dot(ey-p, n))*(1-grip))
                    q = np.exp(-(np.array(cost)-min(cost))/.3); pole = R.from_rotvec(u*np.radians((q@angs)/q.sum())*w).apply(pole)
                for _ in range(3):
                    up, fo, miss = two_bone(a0, rig.off[Hd], sp, wrist, pole, elbow_max, bind, 1)
                    if grip > .5:
                        flat = base; flat, wrist = seat(fo.apply(rig.off[Hd])); up, fo, miss = two_bone(a0, rig.off[Hd], sp, wrist, pole, elbow_max, bind, 1)
                    want = fo*R.from_rotvec((fo.inv()*flat).as_rotvec()*near)
                    _, tw = swing_twist(fo.inv()*want, rig.off[Hd]); tw = limit(tw, 80); f2 = fo*tw
                    sw, _ = swing_twist(f2.inv()*want, rig.off[Hd]); sw = limit(sw, 55+33*w*(1-grip))
                    if not held:
                        v = sw.as_rotvec(); v[1] = np.clip(v[1], -np.radians(22), np.radians(22)); sw = R.from_rotvec(v)
                    turn[Ua] = ((chest*turn[Sh]) if Sh in rig.off else chest).inv()*up; turn[La] = up.inv()*f2; turn[Hd] = sw
                    curl = (14+4*np.arange(3))*(1-w)+np.array([62, 74, 38])*w*grip
                    for k, nm in enumerate(("Index", "Middle", "Ring", "Little")):
                        for j, part in enumerate(("Proximal", "Intermediate", "Distal")):
                            if s+nm+part in rig.off: turn[s+nm+part] = rot("z", -sg*curl[j]*(1+.05*k))
                    if quick: break
                    if grip > .5: continue
                    D, X = rig.pose(turn, hips, s+"Hand")
                    q = rig.contact(s+"Hand", D, X)
                    if held: wrist = wrist-n*((q-p)@n).min()
                    else:
                        gap = q[:, 1].min()-.004
                        if gap < 0 and plan.get("ground", True): wrist = wrist-UP*gap
                        else: break
                info["miss"][s+"Hand"] = float(miss) if held else 0.0
                if held:
                    info["held"].append(s+"Hand"); info["at"][s+"Hand"] = p.tolist()
                    if abs(miss) > 1e-4: short = short+unit(wrist-sp)*miss; cnt += 1; who = who or s+"Hand"
            if quick and not cnt: break
            if again < 2 and cnt:
                d = short/cnt*1.05; hips = hips+d*min(1, .05/max(np.linalg.norm(d), 1e-9))
        D, X = rig.pose(turn, hips)
        info["com"] = rig.mass(D, X); info["pull"] = [float(np.linalg.norm(hips-asked)), who]
        return turn, hips, info

    # ---- pelvis path: keys on the ground, gravity in flight, matching speeds at both ends
    path = [inner(hipT(i/fps/unit_s)) for i in range(N)]
    launches = []
    for t0, t1 in flights:
        a, b = t0*unit_s, t1*unit_s; F = b-a
        c0, c1 = (one_frame(t, inner(hipT(t)))[2]["com"] for t in (t0, t1))
        v0 = (c1-c0)/F+UP*G*F/2; v1 = v0-UP*G*F
        launches.append((a, b, c0, v0))
        before = max([k for k in T if k < t0-1e-6], default=t0); after = min([k for k in T if k > t1+1e-6], default=t1)
        for i in range(N):
            x = i/fps
            for (ta, tb, pa, pb, va, vb) in ((before*unit_s, a, inner(hipT(before)), inner(hipT(t0)), V(0, 0, 0), v0), (b, after*unit_s, inner(hipT(t1)), inner(hipT(after)), v1, V(0, 0, 0))):
                if ta < x < tb:
                    h = tb-ta; u = (x-ta)/h
                    va_, vb_ = (np.clip(v, -2.6*np.abs(pb-pa)/h-.35, 2.6*np.abs(pb-pa)/h+.35) for v in (va, vb))   # no overshoot past the key
                    path[i] = (2*u**3-3*u*u+1)*pa+(u**3-2*u*u+u)*h*va_+(-2*u**3+3*u*u)*pb+(u**3-u*u)*h*vb_
    # holds that are out of reach pull the pelvis. Spread that pull over neighboring frames, or it would jerk.
    grounded = np.array([not any(f[0] <= i/fps <= f[1] for f in launches) for i in range(N)])
    for _ in range(2):
        pull_ = np.array([one_frame(i/fps/unit_s, path[i], True)[1]-path[i] if grounded[i] else V(0, 0, 0) for i in range(N)])
        if np.abs(pull_).max() < 2e-4: break
        k = np.exp(-np.arange(-9, 10)**2/32); k /= k.sum()
        for ax in range(3):
            v = np.convolve(np.pad(pull_[:, ax], 9, "wrap" if loop else "edge"), k, "valid")
            for i in range(N): path[i][ax] += v[i]*grounded[i]
    out = []
    for i in range(N):
        x = i/fps; t = x/unit_s; fly = next((f for f in launches if f[0] <= x <= f[1]), None)
        turn, hips, info = one_frame(t, path[i])
        if fly:
            want = fly[2]+fly[3]*(x-fly[0])-UP*G*(x-fly[0])**2/2
            for _ in range(3):
                path[i] = path[i]+want-info["com"]; turn, hips, info = one_frame(t, path[i])
        info["fly"] = bool(fly); out.append((turn, hips, info))
    names = [b for b in rig.bones if any(b in o[0] for o in out)]
    Q = np.array([[o[0].get(b, R.identity()).as_quat() for b in names] for o in out])
    held = {k: np.array([k in o[2]["held"] for o in out]) for k in limbs}
    pull = lambda A, d: np.roll(A, d, 0) if loop else A[np.clip(np.arange(N)-d, 0, N-1)]
    for k, chain in ((s+e, c) for s, _ in SIDES for e, c in (("Hand", ("Shoulder", "UpperArm", "LowerArm", "Hand")), ("Foot", ("UpperLeg", "LowerLeg", "Foot", "Toes")))):
        near = np.array([min([abs(d) for d in range(-4, 5) if (held[k][(i+d) % N] if loop else held[k][np.clip(i+d, 0, N-1)])]+[4]) for i in range(N)])/4
        side = "right" if k.startswith("right") else "left"
        for b in (side+c for c in chain):
            if b not in names: continue
            c = names.index(b); A = Q[:, c].copy(); S = np.zeros_like(A)
            for d in range(-4, 5):
                B = pull(A, d); S += np.exp(-d*d/8)*np.where((B*A).sum(1) < 0, -1, 1)[:, None]*B
            S /= np.linalg.norm(S, axis=1)[:, None]; M = A*(1-near)[:, None]+S*near[:, None]; Q[:, c] = M/np.linalg.norm(M, axis=1)[:, None]
    # smoothing the free limbs shifted the mass a little, so put it back on its parabola
    for i in range(N):
        fly = next((f for f in launches if f[0] <= i/fps <= f[1]), None)
        if fly and not out[i][2]["held"]:
            x = i/fps-fly[0]; D, X = rig.pose({b: R.from_quat(Q[i, c]) for c, b in enumerate(names)}, out[i][1])
            out[i] = (out[i][0], out[i][1]+fly[2]+fly[3]*x-UP*G*x*x/2-rig.mass(D, X), out[i][2])
    frames, prev = [], None
    for i in range(N):
        q = rig.quats({b: R.from_quat(Q[i, c]) for c, b in enumerate(names)})
        if prev: q = {b: -v if v@prev[b] < 0 else v for b, v in q.items()}
        prev = q
        frames.append({"hips": rig.hips_local(out[i][1]).tolist(), "rotations": {b: v.tolist() for b, v in q.items()}, "contacts": out[i][2]["held"],
                       "flight": out[i][2]["fly"], "miss": out[i][2]["miss"], "pull": out[i][2]["pull"], "at": out[i][2]["at"]})
    return {"fps": fps, "loop": loop, "frames": frames}


# ---- checks that a joint audit cannot see
def capsules(rig):
    P = {}
    for m in rig.meshes:
        own = np.array([rig.owner[j] for j in m["joints"]]); top = own[m["J"][np.arange(len(m["J"])), m["W"].argmax(1)]]
        q, _ = rig.skin(m, rig.rest, m["used"])
        for b in np.unique(top[m["used"]]): P.setdefault(b, []).append(q[top[m["used"]] == b])
    out = {}
    for s, _ in SIDES:
        for n, a, b in (("thigh", "UpperLeg", "LowerLeg"), ("shin", "LowerLeg", "Foot"), ("forearm", "LowerArm", "Hand")):
            A, B = rig.pos0[s+a], rig.pos0[s+b]; q = np.vstack(P.get(s+a, [A[None]+.05])); u = np.clip((q-A)@(B-A)/((B-A)@(B-A)), 0, 1)
            out[s+" "+n] = (s+a, s+b, float(np.percentile(np.linalg.norm(q-A-u[:, None]*(B-A), axis=1), 40)))
    A, B = rig.pos0["hips"], rig.pos0.get("neck", rig.pos0["head"]); q = np.vstack(P.get(rig.spine[0], [A[None]+.09])); u = np.clip((q-A)@(B-A)/((B-A)@(B-A)), 0, 1)
    out["torso"] = ("hips", "neck" if "neck" in rig.pos0 else "head", float(np.percentile(np.linalg.norm(q-A-u[:, None]*(B-A), axis=1), 40)))
    return out


PAIRS = [("left shin", "right shin"), ("left thigh", "right shin"), ("right thigh", "left shin"), ("left forearm", "right forearm")] + \
        [(s+" forearm", x) for s, _ in SIDES for x in ("torso", s+" thigh", s+" shin")] + [(s+" shin", "torso") for s, _ in SIDES]


def check(rig, clip, plan=None, show=True):
    """Contact drift, gaps, unreachable holds, flight, collisions, solids, pops and loop seam. Millimetres and degrees."""
    plan = plan or {}; fps = clip["fps"]; F = rig.flip; fr = clip["frames"]; N = len(fr); r = {}
    st = []
    for f in fr:
        turn = {}
        for b, q in f["rotations"].items():
            i = rig.node[b]; Rp = rig.rest[rig.parent[i]][:3, :3] if i in rig.parent else np.eye(3)
            turn[b] = R.from_matrix(Rp@F@R.from_quat(q).as_matrix()@F@rig.rest[i][:3, :3].T)
        i = rig.node["hips"]; h = F@np.array(f["hips"])
        if i in rig.parent: h = (rig.rest[rig.parent[i]]@np.r_[h, 1])[:3]
        st.append(rig.pose(turn, h))
    com = np.array([rig.mass(*s) for s in st]); worst = (0, None); start = {}
    for i, f in enumerate(fr):
        for k in f["contacts"]:
            b = k.replace("Foot", "Toes") if k.endswith("Foot") and k.replace("Foot", "Toes") in rig.off else k
            D, X = st[i]; at = np.array(f.get("at", {}).get(k, X[b]))              # the hold itself, the hand may turn around it
            if i and k in fr[i-1]["contacts"] and k in start and np.allclose(at, start[k][1], atol=1e-3 if "at" in f else 9):
                d = np.linalg.norm(X[b]+D[b].apply(start[k][0])-start[k][1])*1000; worst = max(worst, (d, "%s @%d" % (k, i)), key=lambda x: x[0])
            else: start[k] = (D[b].inv().apply(at-X[b]), at)
    r["contact drift mm"] = worst
    miss = max(((abs(v)*1000, "%s @%d" % (k, i)) for i, f in enumerate(fr) for k, v in f.get("miss", {}).items()), default=(0, None)); r["hold out of reach mm"] = miss
    tug = max(((f["pull"][0]*1000, "%s @%d" % (f["pull"][1], i)) for i, f in enumerate(fr) if "pull" in f), default=(0, ""), key=lambda x: x[0])
    r["pelvis pulled by a hold mm"] = tug if tug[0] > 1 else (0, "")            # above 10 the plan asks for more than the limb can give
    a = np.zeros((N, 3)); a[1:-1] = (com[2:]-2*com[1:-1]+com[:-2])*fps*fps
    fly = np.array([f.get("flight", False) for f in fr]); inside = fly.copy(); inside[1:] &= fly[:-1]; inside[:-1] &= fly[1:]
    if inside.any(): r["flight acceleration m/s2"] = (float(a[inside, 1].min()), float(a[inside, 1].max()))
    g = ~fly; g[1:] &= ~fly[:-1]; g[:-1] &= ~fly[1:]; g[[0, -1]] = False
    if g.any(): r["ground acceleration m/s2"] = ((float(a[g, 1].min()), "@%d" % np.where(g)[0][a[g, 1].argmin()]), (float(a[g, 1].max()), "@%d" % np.where(g)[0][a[g, 1].argmax()]))
    caps, hit = capsules(rig), {}
    u = np.linspace(0, 1, 21)[:, None]
    for i, (D, X) in enumerate(st):
        for x, y in PAIRS:
            A, B, r1 = X[caps[x][0]], X[caps[x][1]], caps[x][2]; E, H, r2 = X[caps[y][0]], X[caps[y][1]], caps[y][2]
            d = (np.sqrt((((A+(B-A)*u)[:, None]-(E+(H-E)*u)[None])**2).sum(2).min())-r1-r2)*1000
            if d < -5 and d < hit.get((x, y), (0,))[0]: hit[x, y] = (round(d), "@%d" % i)
    r["body collisions mm"] = {"%s / %s" % k: v for k, v in hit.items()}
    low = min(((float(rig.contact(k, *s)[:, 1].min())*1000, "%s @%d" % (k, i)) for i, s in enumerate(st) for k in rig.patch), key=lambda x: x[0]); r["lowest hand or foot mm"] = low
    if plan.get("solids"):
        W = rig.frames(clip); deep = {}
        for i in range(0, N, 2):
            for m in rig.meshes:
                own = np.array([rig.owner[j] for j in m["joints"]]); idx = m["used"][::5]; q, _ = rig.skin(m, W[i], idx)
                for lo, hi in plan["solids"]:
                    a_, b_ = inner(lo), inner(hi); lo_, hi_ = np.minimum(a_, b_), np.maximum(a_, b_)
                    d = np.minimum(q-lo_, hi_-q).min(1)
                    if d.max() > .01:
                        j = d.argmax(); b = str(own[m["J"][idx[j], m["W"][idx[j]].argmax()]]); deep[b] = max(deep.get(b, (0, "")), (round(float(d[j])*1000), "@%d" % i))
        r["inside solids mm"] = dict(sorted(deep.items(), key=lambda x: -x[1][0])[:8])
    step = [(np.degrees(2*np.arccos(np.clip(abs(np.dot(fr[i][ "rotations"][b], fr[i-1]["rotations"][b])), 0, 1))), "%s @%d" % (b, i)) for i in range(1, N) for b in fr[i]["rotations"]]
    r["largest turn per frame deg"] = max(step, key=lambda x: x[0])
    if clip.get("loop"):
        r["turn across the seam deg"] = max((np.degrees(2*np.arccos(np.clip(abs(np.dot(fr[0]["rotations"][b], q)), 0, 1))), b) for b, q in fr[-1]["rotations"].items())
    if show:
        for k, v in r.items(): print("%-28s %s" % (k, _tidy(v)))
    r["com"] = com
    return r


def _tidy(v):
    if isinstance(v, dict): return {k: _tidy(x) for k, x in v.items()} or "none"
    if isinstance(v, (tuple, list)): return tuple(_tidy(x) for x in v)
    return round(float(v), 1) if isinstance(v, (float, np.floating)) else v


def save(clip, path):
    with open(path, "w") as f:
        json.dump(clip["frames"], f)
