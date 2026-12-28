# Jump, grab, climb, stand on top

Request: make an animation of jumping and climbing with this skill. The plan in [climb.py](climb.py) was written from the answers of `python3 code/ask.py --task jump climb`. Five questions that came up on the way were not in the library and were added: `pelvis-cannot-follow`, `knees-hit-the-wall`, `climb-timing`, `hand-goes-through-the-edge` and `from-plan-to-keys`. The answer to `pull-up-on-a-ledge` was corrected, since a foot placed under the chest needs 148° of hip flexion and a knee on the ledge does not.

[Watch the clip](climb.mp4) · 12.8 seconds, 30 fps, silent

## What was measured

| Check | First plan | Final plan |
|---|---:|---:|
| Joints over the reference range | 14 | 0 |
| Joints beyond the relaxed range, inside the reference | 14 | 26 |
| Largest distance of a hold from the hand or foot that should be on it | 2473 mm | 0 mm |
| Hand turning on its hold while gripping | 841 mm | 15 mm |
| Limbs passing through the body | 4 pairs | none |
| Deepest point inside the wall | 312 mm | 69 mm, right sleeve at the edge, frame 240 |

In flight the center of mass accelerates at 9.8 m/s² downward. The exported VRMA was loaded with three-vrm 3 and matched every bone within 0.02 mm. Balance on the holds, grip strength, cloth and the friction of the shoes were not measured. The wall and holds were scaled to this avatar.

## Replay

The [VRoid HairSample_Male](https://github.com/madjin/vrm-samples/blob/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/HairSample_Male.vrm) base is marked CC0 in its metadata and downloaded separately. The clip shows it with recolored clothes.

```sh
python3 -m pip install numpy scipy pillow moderngl
curl -fL https://raw.githubusercontent.com/madjin/vrm-samples/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/HairSample_Male.vrm -o actor.vrm
echo '7aeca142dabbc26ba0f5b9c998c8f3cb6df341287d67788427ac837223785a3f  actor.vrm' | sha256sum -c -
python3 climb.py actor.vrm
python3 ../../code/pose_audit.py --vrm actor.vrm motion.json
python3 ../../code/vrm_preview.py actor.vrm motion.json --plan plan.json --view 128 --zoom 0.9 --size 720 --frames frames
ffmpeg -framerate 30 -i frames/%04d.png -pix_fmt yuv420p climb.mp4
```
