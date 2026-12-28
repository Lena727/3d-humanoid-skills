# A squat, a lighter and a cigarette

Two independent agents animated the same adult character from the same brief. A worked without skills. B used [pose-3d-humanoids](../../SKILL.md). Both started with fresh contexts and inherited the same parent model. The conversation label was GPT-6.3 Astra. The reasoning setting was explicitly **medium** for both. Separate model identifiers were unavailable.

> Stand, sink into a deep street squat, stay squatting, light a cigarette with a lighter, take a drag, then move it away and exhale.

Each agent authored body and finger poses, timing, face controls and prop tracks. Both received the same rig, head scale, mouth marker, prop dimensions, coordinate system and output format. Neither saw the other take. The shared renderer supplies the wardrobe, lighting, cut to the close-up, props, glow and smoke. It reads both sets of keyframes without correcting either performance. The skill was tested on motion and prop staging. Wardrobe design was shared.

## Check the contact

Both takes are silent and last six seconds at 24 fps. Inspect the wide view for foot movement and the close-up for wrist orientation and the space between the hands.

| Measurement | A · without skill | B · with skill |
|---|---:|---:|
| Lowest hips joint above ground | 39.2 cm | 38.6 cm |
| Largest displacement of either ankle from its starting point | <0.01 mm | <0.01 mm |
| Filter within 1 mm of the lip marker, zero-based frames | 59–101 | 55–98 |
| Median alignment of hand back with face forward during contact | 0.91 | 0.99 |
| Largest horizontal offset between lighter nozzle and cigarette tip at flame strength above 0.9 | 7.6 mm | <0.01 mm |

Alignment is the dot product of the right hand's local up axis in this rig and the head's forward direction after posing. A value of 1 means they point the same way. The lighter measurement includes ignition and release. A starts the flame as the lighter approaches, while B aligns the nozzle first. Timing and gesture are creative choices. These are marker checks for one pair of takes. They do not measure pressure, balance, mesh penetration or overall artistic quality.

A later run of [code/pose_audit.py](../../code/pose_audit.py) with both feet marked as loaded finds one joint over the reference range in each take, the right forearm at 104° (A) and 105° (B) of supination. Hips peak at 131° in both, just inside the range.

## Replay

Run here with Python 3.12, EGL, DejaVu Sans Bold and FFmpeg. The [VRoid HairSample_Female base](https://github.com/madjin/vrm-samples/blob/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/HairSample_Female.vrm) is marked CC0 in its embedded metadata. Download it separately.

```sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0 Pillow==13.0.0 moderngl==5.13.0
curl -fL https://raw.githubusercontent.com/madjin/vrm-samples/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/HairSample_Female.vrm -o actor.vrm
echo 'adfd242317aaabc773f31f7fff7b013979fbb5baa47e97427a78913d9cb4e979  actor.vrm' | sha256sum -c -
python3 a/pose.py
python3 b/pose.py
python3 check.py
python3 render.py
sh encode.sh
```

The two scripts generate motion.json files using native VRM 0 coordinates, Y up, forward −Z, local XYZW quaternions and world-space prop points in metres. The renderer replaces the dress and heeled boots with a procedural adidas tracksuit and sneakers, changes the hairstyle and scales the head to 86% around its pivot. The original VRM stays unchanged. Garments follow the rig, and smoke uses projected particles. No cloth or fluid solver is involved. Expect occasional sleeve folds, finger overlap and small contact gaps at close range. The scene cuts back to standing when the preview repeats.
