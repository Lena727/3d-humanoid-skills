---
name: pose-3d-humanoids
description: Use when selecting, posing, rigging, animating, retargeting, exporting, or debugging 3D humanoid characters, statues, NPCs, hybrids, and armored figures. Cover anatomical limits, in-place locomotion, foot sliding, code-controlled movement, and physical skin, garments, hair, and equipment.
---

# Pose and animate 3D humanoids

## Choose the scope

Honor the requested level. Otherwise choose the lowest level that meets the shot or gameplay requirements. Apply every lower level in full.

| Level | Typical work | Required result |
| --- | --- | --- |
| I | Statue, still pose, nearly stationary NPC | Credible articulation and clean geometry throughout any subtle motion |
| II | Playable character, moving NPC, locomotion | I plus feasible motion, inertia, support and code-owned placement |
| III | Hero close-up, cinematic, cutscene, demanding AAA interaction | II plus coupled physical response of the body and everything worn |

For an optional Level III upgrade, explain the mesh, rig, texture, solver, memory and runtime costs once. Recommend II when the camera cannot resolve the difference. Respect an explicit III request. Identify unsupported effects and agree on any reduced scope before calling it complete.

## Inspect the asset before posing

1. Unless directed otherwise, use a ready-made textured model with a skeleton and tested skin weights or rigid bindings. Start with the designated asset, then compatible project assets, then assets licensed for the intended use. Verify actual texture loading, UVs and material assignments. If blocked, identify the missing asset and request it or permission to build a replacement. Never silently substitute primitives.
2. Keep the source intact. Record units, up and forward axes, handedness, bind matrices, neutral pose, rotation orders, bone roll, joint centers, constraints, drivers and export mapping. Test small rotations on both sides. Map controls by function even when names differ.
3. Classify each chain separately. Default to human anatomy. For a creature, prosthesis or manipulator, use its design, lore, joint axes, stops, coupling and load limits. Keep human rules on human segments. Permit linear articulation only on an explicitly designed sliding mechanism within its stroke, driven by its actuator parameter.

## Level I — Pose through rotations

Allow Grab (G) only on the functional root or pelvis, including a shared control. Use root for overall staging and pelvis for local weight shifts. Apply the stricter root rules below at II and III. Preserve bind offsets, segment lengths and scale. Never drag a hand, foot, pole, IK handle or deform bone, stretch a chain, or edit vertices to fake reach. Compute targets as data and solve for local rotations. Disable automatic stretch. Inspect evaluated transforms after constraints and baking.

| Region | How to move it |
| --- | --- |
| Pelvis and spine | Establish the pelvis first. Distribute flexion, lateral bend and twist across appropriate lumbar and thoracic joints. Avoid a single sharp waist bend. |
| Neck and head | Share gaze changes between eyes, neck and head. Recruit the chest for larger turns. Check chin, collar and hair clearance. |
| Shoulder girdle | Coordinate clavicle and scapula with upper-arm elevation. Check armpit volume, shoulder silhouette and armor clearance. |
| Elbow and forearm | Bend mainly about the elbow hinge. Route pronation and supination through forearm and twist bones. Keep the bend plane continuous near extension. |
| Wrist and fingers | Use wrist flexion and deviation, thumb opposition and individual knuckle curls. Close around the actual grip surface. Stop each contacting pad independently. |
| Hip and knee | Combine hip swing and twist. Track the knee with the thigh and foot. Allow only supported knee rotation at the current flexion. Avoid inversion and forced lockout. |
| Ankle and toes | Split ankle flexion, hindfoot tilt and toe roll across available joints. Check heel, sole and forefoot against the real support surface. |

### Calculate feasible motion

Work in anatomical coordinates relative to neutral. Convert degrees to radians for trigonometry. Use active motion for voluntary poses. Keep passive or assisted ranges separate. Use the character's calibrated limits first, then a matching anatomical reference. Never treat an unlocked rig axis as unlimited.

1. For each joint, side, direction and neighboring pose p, choose a reference endpoint R. If only population data exist, use a matched reference as an initial estimate. For a known sex and matching protocol, an optional statistical adjustment is R = R_pool + (mean_group - mean_pool) from the same dataset. Use it once, only for the measured movement. Otherwise use the pooled estimate. Never infer sex from appearance, use a universal multiplier, or treat a group mean as an individual hard stop.
2. Fit collision volumes to the actual build, including muscle bulges under contraction, adipose tissue, garments and gear. For two capsule centerlines use gap = distance(segment_A, segment_B) - radius_A(p) - radius_B(p). Sweep each direction from a valid pose until the first forbidden contact. Refine the crossing by bisection and confirm against the deformed mesh. Exclude shared joint seams. Allow intended surface contact. Use the physical contact solution at III.
3. Intersect the rig, calibrated anatomical and collision-free intervals for the current pose. Set lo = max(lower bounds), hi = min(upper bounds). If lo > hi, change the upstream pose or support. Otherwise use angle = clamp(request, lo, hi). For example, with upper bounds of 145°, 135° and 118°, a 130° request stops at 118°. Treat these as example inputs only.
4. For coupled swing axes u,v, approximate a calibrated envelope with s = sqrt((u/a)^2 + (v/b)^2). Divide both angles by max(1,s), using positive directional radii a,b and locking zero-radius axes separately. Recompute twist bounds at that swing. Recheck all constraints after solving. Prefer measured pose-dependent envelopes when available.
5. For a two-link reach with lengths A,B and target distance d, require abs(A-B) <= d <= A+B. With zero bend at full extension, use bend = acos(clamp((d*d-A*A-B*B)/(2*A*B), -1, 1)). Apply joint limits and remeasure the endpoint. If unreachable, recruit the shoulder, torso or pelvis, step, or report the residual. Never hide a missed contact by clamping.

Use [Soucie et al.](https://pubmed.ncbi.nlm.nih.gov/21070485/) for passive population context and [Akhter and Black](https://www.cv-foundation.org/openaccess/content_cvpr_2015/html/Akhter_Pose-Conditioned_Joint_Angle_2015_CVPR_paper.html) for pose dependence. Treat the formulas above as production approximations. Document assumptions where measurements are missing.

### Inspect the result

Check front, side, rear, intended camera and contact close-ups. Inspect the evaluated body, hair, clothing layers, straps, jewelry, weapons, props and environment for intersections, floating attachments, collapsed joints, flipped faces and texture distortion. Check between keys and across loop boundaries. Fix pose first, then repair weights or corrective shapes on a working copy if needed. Keep intended contact without visible penetration.

## Level II — Add motion and support

Assume integration into code unless instructed otherwise.

- Separate the world actor, stationary asset root and moving pelvis. Keep the exported root at zero along both ground axes on every sample. Prefer zero height at the support plane. Document any required constant vertical offset. Preserve the pelvis bind height. For a shared root/pelvis, use a neutral parent or runtime wrapper as the effective root and retain local pelvic sway, bob and twist underneath. Preserve inverse binds and retarget mappings.
- Extract trajectory and heading changes into data if useful. Strip travel from the clip. Let code alone apply world displacement, jumps, turns and platform movement once. Keep local anticipation and recovery. Verify that repeated playback with a stationary controller produces no accumulated displacement.
- Mark heel strike, load transfer, midstance, toe-off and swing. Capture the contacting patch in support-local coordinates. Each tick transform it back using the current support transform, then adjust the local pelvis offset and solve leg rotations against the predicted actor pose. Pivot from heel to forefoot, release on lift and clear obstacles during swing. Apply the same rule to hands on rails and seated contacts.
- Match playback to travel. For stride length L per full cycle and speed v, use cycles per second = abs(v)/L for L > 0. Transition to idle at rest. Shorten or replan steps when contact is unreachable. Measure drift after applying controller motion. A stationary in-place preview alone cannot verify planting.
- Estimate center of mass as sum(m_i * position_i)/sum(m_i). For quiet unsupported standing on level ground, keep its gravity projection within the support polygon. Include props and load-bearing contacts. For running, leaning, jumping or falling, check momentum, contact forces, friction, takeoff and recovery. Allow genuine flight phases and documented fictional forces.
- Account for acceleration, braking, follow-through and carried mass. For a single fixed axis, estimate required torque as I*alpha minus signed external torques including gravity. Compare with calibrated available torque at that pose and speed. For a muscle model estimate capacity from the sum of contributing signed moment arms times muscle forces. Use coupled inverse dynamics for linked high-load actions. Slow the action, reduce leverage or add support when capacity is exceeded. Never estimate strength from sex alone.
- Reimport and test starts, stops, turns, slopes, moving supports, transitions and several loops at different frame rates. Measure root drift, planted-point slip relative to support, sole gap, penetration, joint violations and angular discontinuities. Record tolerances in project units and inspect worst frames.

## Level III — Simulate contact and materials

Run coupled physical simulation for the requested interactions. Set real scale, gravity, masses, friction, compliance, damping, collision thickness and solver timestep. Define which results must respond live to code. Use offline caches only for predetermined motion.

1. **Prepare geometry.** Increase render density substantially where contact folds or dents require it. Add edge loops and volume elements around loaded regions. Use a separate simulation mesh with validated surface binding. Refine until another refinement changes the visible response less than the shot tolerance. Preserve UVs, weights and seams. Rebuild normals, displacement and material masks where needed.
2. **Model soft tissue.** Anchor deeper tissue to the animated skeleton. Solve muscle, fat and skin with volumetric elasticity or compliant constraints, volume preservation, sliding and damped recovery. Make pressure indent the surface and displace tissue laterally. For a simple unilateral contact estimate use F_n = max(0, k*x + c*dx/dt) during contact, with compression x in meters, stiffness k in N/m and damping c in N·s/m. Remove force on separation. Check squeeze, release and repeated loading.
3. **Fit clothing.** Build panels in their relaxed shape. Set seams, ease, stretch along warp and weft, shear, bending, density and friction. Simulate dressing and settling under gravity. Keep fitted regions close through cut and tension. Let loose fabric bridge gaps, slide, wrinkle and hang. Resolve body, self, layer and equipment collisions. Simulate hair guides, straps, chains and dangling accessories with appropriate constraints and mass.
4. **Separate rigid and soft parts.** Keep steel plates rigid under ordinary contact. Articulate overlaps, compress padding and transmit reactions to the wearer. Let code enable damage and supply material parameters. For an impact estimate normal energy as 0.5*m_eff*v_n^2 using effective contact mass and relative closing speed. Use energy only for screening. Require a calibrated yield or failure criterion accounting for contact area, geometry, thickness and support before permanent deformation. Default to no permanent damage without such data.
5. **Integrate and verify.** Expose contact inputs, material presets, forces, damage state, simulation quality and reset behavior to code. Exchange reactions between interacting bodies. Use substeps and continuous collision detection for fast impacts. Test sustained pressure, release, cloth trapped under armor, a light sword tap, a hard impact and rapid direction changes. Repeat with a smaller timestep. Check tunneling, jitter, energy gain, volume loss, persistent dents and clipping. Profile frame time and memory on the target when available.

## Hand off

Deliver the requested asset, clips or code with the selected level, asset provenance, axis and root mapping, contact events, controller assumptions and simulation dependencies as applicable. Report measured results, remaining defects and untested cases. Distinguish live simulation, cached simulation and visual approximations. Never claim a level passed solely from a still render or an unexecuted setup.
