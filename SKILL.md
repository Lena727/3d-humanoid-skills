---
name: pose-3d-humanoids
description: Use for rigging, posing, animating, retargeting, exporting and debugging 3D humanoids, hybrids and mechanical characters. Covers facial expressions, gaze, blinks, lip sync, anime makeup, anatomy, palm and foot orientation, grips, locomotion, clothing, accessories and coupled physics in realistic and anime styles.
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
| Reach, limits, build | limits.md |
| I · pose and clearance | pose.md |
| II · controller/export, plants, inertia | root.md, support.md, loads.md respectively |
| III · coupled workflow | simulation.md then every applicable module it specifies |
| Physical components at any level | materials.md, tissue.md, cloth.md, accessories.md, armor.md as applicable |
| Implementation | integration.md or ../code/frames.py for orientation |

Honor the requested level or choose the lowest sufficient. For optional III warn once about mesh, rig, texture, solver, memory and runtime cost. Recommend II when invisible. Respect explicit III and agree on any reduced scope.

Select matching rows in tables/ at skill root. Use blocking.csv for artistic starting angles, passive.csv only with limits.md for population context, stride.csv for example full cycles and playback.csv for fixed steps. Prefer calibrated data. Copy only relevant code.

Report level, provenance, mappings, contacts, dependencies, measured checks and gaps as applicable. Separate live, cached and approximate results. Never certify from a still or unexecuted setup.
