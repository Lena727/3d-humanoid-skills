---
name: pose-3d-humanoids
description: A library of ready answers and tools for posing and animating 3D characters. Use it for any request to animate, pose, rig, retarget, export or repair a humanoid, creature or robot, for example "make a jump and climb animation", "she should dance", "the squat looks wrong", "the foot slides", "export this to VRMA". Covers walking, jumping, climbing, floor work, dance, sitting, grips, props, faces, gaze, lip sync, makeup, hair, cloth, armor, joint limits, balance, contacts, loops, VRM, VRoid, glTF, Blender, Unity and Unreal, in anime and realistic styles. Use it even if the request only says that something looks off.
---

# What to do if X

This is a library. The questions that come up while animating a character are already asked, and each has one answer with its number and its check. Look the answer up instead of deriving it, because most broken poses come from a question nobody asked in time.

Commands run from the folder of this file.

## 1. Name the job, read its questions

```sh
python3 code/ask.py --tasks              # known jobs
python3 code/ask.py --task jump climb    # every question of these jobs, answered, in working order
```

Combine jobs as the request does. A move without its own job starts from the closest one and from `move-i-half-know`. Read the whole list once before the first key: it holds the mistakes that later cost a rebuild.

## 2. Build from supports

For VRM avatars write a support plan and let the solver do arms, legs, contacts and flight. [examples/climb/climb.py](examples/climb/climb.py) is a complete plan for a jump, a grab, a climb and standing up on top. Copy it and change the tables.

```sh
python3 my_plan.py actor.vrm                                         # code/vrm_motion.py inside: solve, check, save
python3 code/pose_audit.py --vrm actor.vrm motion.json               # every joint on every frame against the ranges
python3 code/vrm_preview.py actor.vrm motion.json --sheet sheet.png  # then look at it, also from the side and rear
python3 code/vrm_export.py actor.vrm motion.json out.vrma
```

For other rigs use the same plan and order with the engine's own IK, and feed evaluated transforms to the audit. The plan format is at the top of [code/vrm_motion.py](code/vrm_motion.py).

## 3. Ask while working

```sh
python3 code/ask.py knee jumps to the other side for one frame
```

Use the words of the problem, in English. The answer comes with the current rows of tables/, a check and a link to the longer guide. Without a shell open [answers/INDEX.md](answers/INDEX.md), find the question and follow its link.

If nothing fits, solve it with the guides below and add the entry, see `answer-is-missing`. A question asked twice belongs in the library.

## 4. Before delivering

The audit has no unexplained OVER and names no unmeasured joint, contacts hold, and you have looked at the worst frames. Numbers and eyes catch different faults, and if the user says it looks wrong while every check passes, the user is right and a check is missing. Say what was measured, what was not, and what is still imperfect.

## Longer guides

Answers point here. Open a guide when an answer is too short for the case.

| Need | Read in references/ |
|---|---|
| Asset and rig mapping | asset.md |
| Nonhuman or hybrid chain, visual style | species.md, style.md |
| Limb orientation or deformation | body/frame.md plus the affected rows below |
| Pelvis through head | body/core.md |
| Shoulder through wrist, hand | body/arm.md, body/hand.md |
| Hip through ankle, foot | body/leg.md, body/foot.md |
| Reach, limits, clip audit, sources of the numbers | limits.md |
| Contact, balance, weight on hands | support.md |
| Face: rig, expression, eyes, nose, mouth, speech, makeup, anime, papers | face/*.md |
| Level I · still pose | pose.md |
| Level II · clip for an engine | root.md, support.md, loads.md |
| Level III · physical simulation | simulation.md, then materials.md, tissue.md, cloth.md, accessories.md, armor.md |
| Code in other languages | integration.md |

Take the lowest level that serves the shot. Keep bone lengths and bind data, move only the pelvis or root, rotate everything else. The numbers live in tables/ and nowhere else, so a corrected row corrects every answer.
