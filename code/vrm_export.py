"""Write a VRM Animation (.vrma) from a VRM motion. Needs numpy and scipy.

  python3 code/vrm_export.py actor.vrm motion.json out.vrma [--fps 30] [--loop] [--faces faces.json]

The result fits any VRM avatar and holds humanoid bones, hips travel and expression weights.
faces.json: {"blink": [0, 0, 1, ..], "relaxed": [..]} with one weight per frame and VRM 1.0 preset names.
"""
import json
import os
import struct
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vrm_motion import Rig  # noqa: E402

THUMB = {"ThumbProximal": "ThumbMetacarpal", "ThumbIntermediate": "ThumbProximal"}      # VRM 0 name to VRM 1 name


def export(rig, frames, path, fps=30, loop=False, faces=None):
    F = np.diag([-1., 1, -1])                                                           # solver space to VRM 1.0, which faces +Z
    name = lambda b: next((b[:-len(a)]+c for a, c in THUMB.items() if b.endswith(a)), b) if rig.version == 0 else b
    B = [b for b in rig.bones if not b.endswith("Eye")]; ix = {b: i for i, b in enumerate(B)}
    nodes = [{"name": name(b), "translation": (F@rig.off[b] if b != "hips" else F@rig.pos0["hips"]).tolist(), "children": []} for b in B]
    for b in B:
        if rig.up_bone[b]: nodes[ix[rig.up_bone[b]]]["children"].append(ix[b])
    roots = [ix["hips"]]; faces = faces or {}; fx = {}
    for e in faces: fx[e] = len(nodes); roots.append(len(nodes)); nodes.append({"name": "expression_"+e, "translation": [0, 0, 0]})
    for n in nodes:
        if not n.get("children"): n.pop("children", None)
    seq = list(range(len(frames)))+([0] if loop else [])
    blob, views, acc, samplers, channels = bytearray(), [], [], [], []

    def put(a, kind):
        a = np.asarray(a, "<f4"); views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes}); blob.extend(a.tobytes())
        e = {"bufferView": len(views)-1, "componentType": 5126, "count": len(a), "type": kind}
        if kind == "SCALAR": e.update(min=[float(a.min())], max=[float(a.max())])
        acc.append(e); return len(acc)-1
    times = put(np.arange(len(seq))/fps, "SCALAR")

    def track(v, kind, node, path_):
        samplers.append({"input": times, "output": put(v, kind), "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers)-1, "target": {"node": node, "path": path_}})
    hips = []
    for i in seq:
        p = rig.flip@np.array(frames[i]["hips"], float); k = rig.node["hips"]
        if k in rig.parent: p = (rig.rest[rig.parent[k]]@np.r_[p, 1])[:3]
        hips.append(F@p)
    track(hips, "VEC3", ix["hips"], "translation")
    for b in B:
        if b not in frames[0]["rotations"]: continue
        i = rig.node[b]; Rp = rig.rest[rig.parent[i]][:3, :3] if i in rig.parent else np.eye(3); R0 = rig.rest[i][:3, :3]
        q = np.array([R.from_matrix(F@Rp@rig.flip@R.from_quat(frames[k]["rotations"][b]).as_matrix()@rig.flip@R0.T@F).as_quat() for k in seq])
        for k in range(1, len(q)):
            if q[k]@q[k-1] < 0: q[k] *= -1
        track(q, "VEC4", ix[b], "rotation")
    for e, w in faces.items(): track([[w[i], 0, 0] for i in seq], "VEC3", fx[e], "translation")
    ext = {"specVersion": "1.0", "humanoid": {"humanBones": {name(b): {"node": ix[b]} for b in B}}}
    if faces: ext["expressions"] = {"preset": {e: {"node": n} for e, n in fx.items()}}
    g = {"asset": {"version": "2.0", "generator": "pose-3d-humanoids"}, "extensionsUsed": ["VRMC_vrm_animation"], "scene": 0, "scenes": [{"nodes": roots}], "nodes": nodes,
         "animations": [{"samplers": samplers, "channels": channels}], "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(blob)}], "extensions": {"VRMC_vrm_animation": ext}}
    j = json.dumps(g, separators=(",", ":")).encode(); j += b" "*(-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28+len(j)+len(blob))+struct.pack("<II", len(j), 0x4E4F534A)+j+struct.pack("<II", len(blob), 0x004E4942)+bytes(blob))
    return len(channels)


def main(argv):
    opt, files = {}, []
    while argv:
        a = argv.pop(0)
        if a == "--loop": opt["loop"] = True
        elif a.startswith("--"): opt[a[2:]] = argv.pop(0)
        else: files.append(a)
    if len(files) != 3: raise SystemExit(__doc__)
    with open(files[1]) as f: frames = json.load(f)
    faces = None
    if "faces" in opt:
        with open(opt["faces"]) as f: faces = json.load(f)
    print("%d tracks" % export(Rig(files[0]), frames, files[2], float(opt.get("fps", 30)), "loop" in opt, faces))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
