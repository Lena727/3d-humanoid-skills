"""Look at a VRM motion without Blender or a graphics card. Needs numpy, scipy, pillow, moderngl with EGL.

  python3 code/vrm_preview.py actor.vrm motion.json --sheet sheet.png [--every 12] [--view 35] [--only 40,41,42]
  python3 code/vrm_preview.py actor.vrm motion.json --frames folder [--size 960] [--from 0 --to 300]
  --plan plan.json draws solids and props of the plan   --zoom 1.0   --center 0,1,0   --fps 30   --loop
view is the camera angle around the character: 0 front, 90 its left side, 180 rear. Hair and strings are simulated.
"""
import io
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vrm_motion import Rig, inner, unit  # noqa: E402


# ---- hair, hood and strings from the settings stored in the file
def springs(rig):
    ext, F, kids, out = rig.doc["extensions"], rig.flip, {}, []
    for c, p in rig.parent.items(): kids.setdefault(p, []).append(c)
    vec = lambda d, k: np.array([d.get(x, 0) for x in "xyz"], float)*k if isinstance(d, dict) else np.array(d, float)

    def joint(i, k, g, d, r, col):
        ax = rig.local[kids[i][0]][:3, 3] if i in kids else unit(rig.local[i][:3, 3])*.07
        L = np.linalg.norm(ax)
        if L > 1e-5: out.append(dict(n=i, a=ax/L, L=L, k=k, g=g, d=d, r=r, c=col, x=None))
    if rig.version == 0:
        S = ext["VRM"].get("secondaryAnimation", {})
        G = [[(g["node"], vec(c["offset"], [1, 1, -1]), None, c["radius"]) for c in g["colliders"]] for g in S.get("colliderGroups", [])]
        for g in S.get("boneGroups", []):
            col = [c for j in g["colliderGroups"] for c in G[j]]; pull = vec(g.get("gravityDir", {"y": -1}), 1)*g["gravityPower"]

            def walk(i):
                joint(i, g["stiffiness"], pull, g["dragForce"], g["hitRadius"], col)
                for c in kids.get(i, []): walk(c)
            for i in g["bones"]: walk(i)
    elif "VRMC_springBone" in ext:
        S = ext["VRMC_springBone"]; C = []
        for c in S.get("colliders", []):
            (kind, s), = [x for x in c["shape"].items()][:1]
            C.append((c["node"], F@np.array(s.get("offset", (0, 0, 0)), float), F@np.array(s["tail"], float) if kind == "capsule" else None, s.get("radius", 0)))
        for sp in S.get("springs", []):
            col = [C[i] for g in sp.get("colliderGroups", []) for i in S["colliderGroups"][g]["colliders"]]
            for j in sp["joints"][:-1]:
                joint(j["node"], j.get("stiffness", 1), F@np.array(j.get("gravityDir", (0, -1, 0)), float)*j.get("gravityPower", 0), j.get("dragForce", .5), j.get("hitRadius", 0), col)
    return out, kids


def swing(rig, worlds, fps, floor=True):
    J, kids = springs(rig)
    n = max(1, round(120/fps)); h = 1/fps/n; out = []
    for W0 in worlds:
        W = W0.copy()
        for _ in range(n):
            for j in J:
                i = j["n"]; P = W[rig.parent[i]]; M = P@rig.local[i]; head, base = M[:3, 3], M[:3, :3]; rest = base@j["a"]
                if j["x"] is None: j["x"] = j["o"] = head+rest*j["L"]
                keep = lambda x: head+unit(x-head)*j["L"]
                x = keep(j["x"]+(j["x"]-j["o"])*(1-j["d"])+rest*j["k"]*h+j["g"]*h)
                for node, a, b, r in j["c"]:
                    A = (W[node]@np.r_[a, 1])[:3]
                    if b is not None:
                        B = (W[node]@np.r_[b, 1])[:3]; A = A+(B-A)*np.clip((x-A)@(B-A)/max((B-A)@(B-A), 1e-9), 0, 1)
                    v = x-A; l = np.linalg.norm(v)
                    if l < r+j["r"]: x = keep(A+v/max(l, 1e-9)*(r+j["r"]))
                if floor and x[1] < j["r"]+.004: x = keep(np.array([x[0], j["r"]+.004, x[2]])); x[1] = max(x[1], j["r"]+.004)
                j["o"], j["x"] = j["x"], x
                to = unit(x-head); ax = np.cross(rest, to); s = np.linalg.norm(ax)
                q = np.eye(3) if s < 1e-8 else R.from_rotvec(ax/s*np.arctan2(s, rest@to)).as_matrix()
                W[i] = np.r_[np.c_[q@base, head], [[0, 0, 0, 1]]]
                for c in kids.get(i, []): W[c] = W[i]@rig.local[c]
        out.append(W)
    return out


class Stage:
    def __init__(self, rig, boxes=()):
        import moderngl as gl
        self.rig, self.boxes, self.gl = rig, boxes, gl
        self.ctx = c = gl.create_standalone_context(backend="egl")
        self.prog = c.program(vertex_shader="""#version 330
in vec3 p,n; in vec2 uv; uniform vec3 side,fwd; uniform vec4 cam; uniform float shadow; out vec2 tex; out vec3 norm;
void main(){ vec3 a=p; if(shadow>=0.) a=vec3(p.x-.35*(p.y-shadow),shadow+.002,p.z+.30*(p.y-shadow));
 float d=dot(a,fwd); float y=a.y*.970-d*.242;
 gl_Position=vec4((dot(a,side)-cam.x)*cam.z,(y-cam.y)*cam.w,-.12*(d*.970+a.y*.242),1.); tex=uv; norm=n; }""", fragment_shader="""#version 330
in vec2 tex; in vec3 norm; uniform sampler2D diffuse; uniform vec3 fwd; uniform vec4 flatc; uniform float cut; out vec4 color;
void main(){ vec4 c=flatc.a>0.?vec4(flatc.rgb,1.):texture(diffuse,tex); if(c.a<cut) discard; vec3 N=normalize(norm);
 float d=dot(N,normalize(vec3(.5,.9,-.5))); float rim=1.-abs(dot(N,fwd));
 color=vec4(c.rgb*mix(vec3(.74,.76,.85),vec3(1.05,1.03,1.),smoothstep(-.3,.35,d))+(flatc.a>0.?0.:.07*rim*rim+.008),1.); }""")
        self.draw, seen, doc = [], {}, rig.doc
        for m in rig.meshes:
            mat = doc["materials"][m["prim"]["material"]]; t = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture", {}).get("index")
            tint = mat.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1, 1))
            if rig.version == 0:
                tint = doc["extensions"]["VRM"]["materialProperties"][m["prim"]["material"]]["vectorProperties"].get("_Color", tint)
            key = (t, tuple(tint))
            if key not in seen:
                if t is None: im = Image.new("RGBA", (4, 4), (255,)*4)
                else:
                    v = doc["bufferViews"][doc["images"][doc["textures"][t]["source"]]["bufferView"]]; s = v.get("byteOffset", 0)
                    im = Image.open(io.BytesIO(rig.bin[s:s+v["byteLength"]])).convert("RGBA")
                a = np.array(im).astype(float); a[..., :3] *= np.array(tint[:3]); seen[key] = c.texture(im.size, 4, a.clip(0, 255).astype("u1").tobytes()); seen[key].build_mipmaps()
            uv = rig.read(m["prim"]["attributes"]["TEXCOORD_0"]).astype("f4"); vb = c.buffer(reserve=len(uv)*32, dynamic=True)
            ib = c.buffer(rig.read(m["prim"]["indices"]).ravel().astype("u4").tobytes())
            self.draw.append((m, uv, vb, c.vertex_array(self.prog, [(vb, "3f 3f 2f", "p", "n", "uv")], ib), seen[key]))
        P = []
        for lo, hi, col in boxes:
            a, b = inner(lo), inner(hi); lo, hi = np.minimum(a, b), np.maximum(a, b)
            for ax in range(3):
                for s in (0, 1):
                    q = []; i, j = [k for k in range(3) if k != ax]
                    for u, v in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)):
                        x = np.zeros(3); x[ax] = (lo, hi)[s][ax]; x[i] = (lo, hi)[u][i]; x[j] = (lo, hi)[v][j]; q.append(x)
                    n = np.zeros(3); n[ax] = 2*s-1; P.append((np.array(q), n, col))
        self.faces = [(c.vertex_array(self.prog, [(c.buffer(np.hstack([q, np.tile(n, (6, 1)), np.zeros((6, 2))]).astype("f4").tobytes()), "3f 3f 2f", "p", "n", "uv")]), col) for q, n, col in P]
        c.enable(gl.DEPTH_TEST); self.fb = {}

    def frame(self, W, view=35, size=640, zoom=1.0, center=(0, .85, 0)):
        a = np.radians(view); fwd = np.array([np.sin(a), 0, -np.cos(a)]); side = np.array([fwd[2], 0, -fwd[0]])
        c = inner(center); ppm = 255*zoom*size/640; up = lambda p: p[1]*.970-np.dot(p, fwd)*.242
        cx, cy, S = np.dot(c, side), up(c), size*2
        if S not in self.fb: self.fb[S] = self.ctx.simple_framebuffer((S, S), components=4)
        for m, uv, vb, _, _ in self.draw:
            q, A = self.rig.skin(m, W); n = np.einsum("vij,vj->vi", A[:, :3, :3], m["N"]); vb.write(np.hstack([q, n, uv]).astype("f4").tobytes())
        P = self.prog; P["side"].value = tuple(side); P["fwd"].value = tuple(fwd); P["cam"].value = (cx, cy, ppm*2/size, ppm*2/size)

        def shot(who, shadow=-1.0):
            self.fb[S].use(); self.ctx.clear(0, 0, 0, 0); P["shadow"].value = shadow
            if who != "body":
                P["cut"].value = 0
                for va, col in self.faces: P["flatc"].value = (*col, 1.0); va.render()
            if who != "scene":
                P["cut"].value = .45; P["flatc"].value = (0, 0, 0, 0)
                for *_, va, tex in self.draw: tex.use(); va.render()
            return Image.frombytes("RGBA", (S, S), self.fb[S].read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((size, size), Image.Resampling.LANCZOS)
        scr = lambda p: (size/2+(np.dot(p, side)-cx)*ppm, size/2-(up(p)-cy)*ppm)
        bg = Image.new("RGB", (size, size), (236, 239, 243)); d = ImageDraw.Draw(bg); mid = inner((center[0], 0, center[2]))
        d.polygon([scr(mid+np.array([np.cos(x)*1.7, 0, np.sin(x)*1.7])) for x in np.linspace(0, 6.29, 90)], fill=(214, 221, 229))
        for g in np.arange(-1.5, 1.6, .3):
            h = np.sqrt(1.7**2-g*g)
            for p, q in (((g, 0, -h), (g, 0, h)), ((-h, 0, g), (h, 0, g))): d.line([scr(mid+np.array(p)), scr(mid+np.array(q))], fill=(196, 206, 218))
        bg.paste((45, 60, 82), (0, 0, size, size), shot("body", 0.0).getchannel("A").point(lambda v: v*.24))
        fg = shot("all" if self.faces else "body"); bg.paste(fg, mask=fg.getchannel("A")); return bg


def main(argv):
    opt, files = {}, []
    while argv:
        a = argv.pop(0)
        if a == "--loop": opt["loop"] = True
        elif a.startswith("--"): opt[a[2:]] = argv.pop(0)
        else: files.append(a)
    if len(files) != 2 or not ({"sheet", "frames"} & set(opt)): raise SystemExit(__doc__)
    rig = Rig(files[0])
    with open(files[1]) as f: clip = {"frames": json.load(f)}
    boxes, plan = [], {}
    if "plan" in opt:
        with open(opt["plan"]) as f: plan = json.load(f)
        boxes = [(lo, hi, (.70, .74, .80)) for lo, hi in plan.get("solids", [])]+[(lo, hi, (.88, .55, .32)) for lo, hi in plan.get("props", [])]
    fps = float(opt.get("fps", plan.get("fps", 30))); W = rig.frames(clip)
    if opt.get("loop"): swing(rig, W, fps)          # the first pass only settles the hair, so the seam closes
    W = swing(rig, W, fps); stage = Stage(rig, boxes)
    cam = dict(view=float(opt.get("view", 35)), zoom=float(opt.get("zoom", 1)))
    mid = [float(x) for x in opt["center"].split(",")] if "center" in opt else None
    H = np.array([w[rig.node["hips"]][:3, 3] for w in W]); K = np.exp(-np.arange(-20, 21)**2/160); K /= K.sum()
    track = np.column_stack([np.convolve(np.pad(H[:, k], 20, "edge"), K, "valid") for k in range(3)])
    follow = lambda i: mid or (track[i, 0], track[i, 1]-.12, -track[i, 2])
    if "sheet" in opt:
        ids = [int(x) for x in opt["only"].split(",")] if "only" in opt else list(range(0, len(W), int(opt.get("every", max(1, len(W)//48)))))
        s = int(opt.get("size", 300)); out = Image.new("RGB", (8*s, s*((len(ids)+7)//8)), "white")
        for n, i in enumerate(ids):
            im = stage.frame(W[i], size=s, center=follow(i), **cam); ImageDraw.Draw(im).text((6, 6), str(i), fill="black"); out.paste(im, (n % 8*s, n//8*s))
        out.save(opt["sheet"])
    if "frames" in opt:
        os.makedirs(opt["frames"], exist_ok=True)
        for i in range(int(opt.get("from", 0)), min(int(opt.get("to", len(W))), len(W))):
            stage.frame(W[i], size=int(opt.get("size", 960)), center=follow(i), **cam).save(os.path.join(opt["frames"], "%04d.png" % i), compress_level=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
