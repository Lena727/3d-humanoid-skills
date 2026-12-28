---
name: pose-3d-humanoids
description: Use for rigging, posing, animating, retargeting, exporting and debugging 3D humanoids, hybrids and mechanical characters, including VRM and VRoid avatars. Use it whenever a character has to stand, squat, dance, fight, grip, speak or carry weight on hands or head, even if the request only says the pose looks wrong. Covers joint limits with a clip audit, facial expressions, gaze, blinks, lip sync, anime makeup, palm and foot orientation, locomotion, clothing, accessories and coupled physics in realistic and anime styles.
---

# Route the task

Open only relevant files under references/. For a local fix select the affected chain and symptom. For a full asset cover all present chains and apply levels cumulatively. Skip unrelated languages and modules.

Default to a ready-made textured rig. Preserve bind offsets and lengths. Allow Grab only on functional root or pelvis including a shared control. Use bounded local rotations for human limbs. Follow designed mechanics elsewhere.

| Need | Read |
|---|---|
| Asset and rig mapping | asset.md |
| Nonhuman or hybrid chain, visual style | species.md and/or style.md |
| Limb orientation or deformation | body/frame.md plus affected rows below |
| Pelvis through head | body/core.md |
| Facial rig, capture, export, nonhuman faces | face/rig.md |
| Acting, brows, cheeks, chin | face/expression.md |
| Eyes, gaze, lashes, blinks | face/eyes.md |
| Nose and nostrils | face/nose.md |
| Jaw, teeth, tongue, lip contact | face/mouth.md |
| Visemes and lip sync | face/speech.md |
| Cosmetics, liner, blush, lipstick | face/makeup.md |
| Anime face, view corrections, toon lighting | face/anime.md |
| Facial research on request | face/sources.md |
| Shoulder through wrist | body/arm.md |
| Palm, dorsum, digits, hand-to-mouth grip | body/hand.md |
| Hip through ankle | body/leg.md |
| Sole, instep, toes, reversed foot | body/foot.md |
| Reach, limits, build, clip audit | limits.md |
| Deep squat, floorwork, headstand, weight on hands | support.md plus body/leg.md and body/arm.md |
| I · pose and clearance | pose.md |
| II · controller/export, plants, inertia | root.md, support.md, loads.md respectively |
| III · coupled workflow | simulation.md then every applicable module it specifies |
| Physical components at any level | materials.md, tissue.md, cloth.md, accessories.md, armor.md as applicable |
| Implementation | integration.md or ../code/frames.py for orientation |

Honor the requested level or choose the lowest sufficient. For optional III warn once about mesh, rig, texture, solver, memory and runtime cost. Recommend II when invisible. Respect explicit III and agree on any reduced scope.

The references say how to work, tables/ at skill root holds the numbers. Load only matching rows.

| Table | Holds |
|---|---|
| blocking.csv | Artistic starting range per joint |
| envelope.csv, loaded.csv | Reference end range with spread and source key, free and under body weight |
| passive.csv | Population means by age and sex, only with limits.md |
| shoulder-rhythm.csv | Share of arm elevation taken by clavicle and scapula |
| support-poses.csv | Joint angles of solved squat and inverted poses |
| stride.csv, playback.csv | Example full cycles, fixed steps |
| face-actions.csv, speech.csv | Facial action and viseme routing |

Prefer calibrated data. Copy only relevant code.

## Close the loop

A pose can satisfy every joint you thought to check and still be impossible at the one you did not. Before delivering human motion run code/pose_audit.py over the whole clip as limits.md describes. It reads the tables above, names the worst frame per joint and side, and lists joints it could not measure. Then look at those frames from the side and rear.

Report level, provenance, mappings, contacts, dependencies, measured checks and gaps as applicable. Name every unmeasured joint as a gap. Separate live, cached and approximate results. Never certify from a still or unexecuted setup.
