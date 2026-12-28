# Tap dance comparison

Two independent agents started with fresh contexts. They received the same character, motion brief, sampling convention and output schema. A was instructed to use no skills. B was instructed to use [pose-3d-humanoids](../../SKILL.md). Neither saw the other take or the renderer during choreography. Both generated their own motion and checked their own results.

> Create an original silent tap dance animation for the VRoid model dancer.vrm in the workspace, a seamless 4-second in-place loop at 120 BPM. Make it convincing and expressive.

The session was identified in the conversation as GPT-6.3 Astra. Both agents inherited the parent model with reasoning effort explicitly set to **medium**. The runtime did not expose a separate model ID for each agent. This is a single pair of outputs with different choreography. It cannot isolate a causal effect of the skill.

## Replay

Use Python 3.12 on Linux with EGL, DejaVu Sans Bold and FFmpeg. Run from this directory. The pinned [VRoid HairSample_Male](https://github.com/madjin/vrm-samples/blob/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/HairSample_Male.vrm) has CC0 in its embedded VRM metadata. The avatar is downloaded separately.

```sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0 Pillow==13.0.0 moderngl==5.13.0
curl -fL https://raw.githubusercontent.com/madjin/vrm-samples/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/HairSample_Male.vrm -o dancer.vrm
echo '7aeca142dabbc26ba0f5b9c998c8f3cb6df341287d67788427ac837223785a3f  dancer.vrm' | sha256sum -c -
python3 a/dance.py
python3 b/dance.py
python3 render.py
sh encode.sh
```

Each script generates a motion.json beside itself. Frames use native VRM 0 coordinates, Y up, forward −Z. Hips store local position in metres. Rotations use local XYZW quaternions keyed by humanoid bone name. The 121st sample closes the loop and is excluded from playback. The common renderer applies skinning, textures, a fixed camera, a 1.9× foot crop and projected shadows. It does not correct motion, simulate hair or cloth, or add sound. The lower view is for inspecting the feet. The dots count eight beats.

## What was measured

For each of 120 displayed samples, take the minimum world Y of all skinned vertices indexed by the shoe material on either foot. Floor height is zero. Positive means clearance and negative means penetration.

| Take | Minimum | Median | Maximum |
|---|---:|---:|---:|
| A · without skill | +0.47 mm | +0.49 mm | +0.50 mm |
| B · with skill | −0.42 mm | 0.00 mm | 0.00 mm |

A later run of [code/pose_audit.py](../../code/pose_audit.py) with both feet marked as loaded puts take A over the reference range at both shoulders, with the arms up to 57° behind the body. Take B has no joint over range.

Both clips return exactly to their starting pose. These measurements describe the lowest point on either shoe at the sampled times. They do not measure horizontal slip, rhythm, physical balance or perceptual quality.
