# Files, formats and engines

## which-format

**Q:** Which file format do I deliver?

**A:** The one the user's tool reads. VRMA for motion that should fit any VRM avatar, glTF or GLB for one model with its animation, FBX for Unity, Unreal and Maya pipelines, MP4 for looking at it. Send the motion and a video, since a video alone cannot be reused.

- **Check:** The file opens in a program other than the one that wrote it.
- **More:** [root](../references/root.md)
- **Basis:** default choice
- **Words:** deliver export gltf glb fbx vrma bvh mp4

## export-vrma

**Q:** How do I write a VRM Animation file?

**A:** A GLB with the extension VRMC_vrm_animation: a skeleton in T-pose without scale, rotation tracks for humanoid bones, translation for the hips only, +Z forward. Expression weights sit in the x translation of helper nodes. Eye bones may not be animated, gaze goes through lookAt. code/vrm_export.py writes it.

- **Numbers:** axes.csv vrm1
- **Check:** Load it with three-vrm on the same avatar and compare every bone with the source.
- **More:** [root](../references/root.md), [integration](../references/integration.md)
- **Basis:** specification
- **Words:** vrm animation file create glb

## vrm0-to-vrm1

**Q:** How do I convert poses from VRM 0 to VRM 1?

**A:** Turn everything by 180 degrees about the up axis. A position (x, y, z) becomes (-x, y, -z), a quaternion (x, y, z, w) becomes (-x, y, -z, w). The thumb bones are renamed: Proximal becomes Metacarpal, Intermediate becomes Proximal.

- **Numbers:** axes.csv vrm0; axes.csv vrm1
- **Check:** Bones match within 0.01 mm after the round trip.
- **Basis:** measured
- **Words:** version upgrade convert facing backwards thumb

## clip-on-another-body

**Q:** The clip should play on a character with other proportions.

**A:** Copy rotations, scale the hip height by the ratio of leg lengths and solve hands and feet again to the original contacts. Rotations alone carry the style but not the contacts.

- **Check:** Contact drift and audit on the new body, not on the old one.
- **More:** [asset](../references/asset.md), [support](../references/support.md), [face/rig#nonhuman-forks](../references/face/rig.md#nonhuman-forks)
- **Basis:** handbook method
- **Words:** retarget transfer proportions chibi tall child other model

## check-the-exported-file

**Q:** How do I know the exported file is right?

**A:** Load it with a different library than the one that wrote it, play every frame and compare world positions of all bones with the source. Then look at one frame with a raised right arm.

- **Check:** Largest bone error below 0.1 mm, expressions reach their values.
- **More:** [root](../references/root.md), [integration](../references/integration.md)
- **Basis:** measured
- **Words:** verify reimport validate broken export test

## travel-after-export

**Q:** After export the character stands somewhere else or walks away.

**A:** Travel went into the wrong node. Put the actor's path on the root or into code, keep sway on the hips and zero the root on both ground axes.

- **Check:** Root track is constant, hips track returns to its start.
- **More:** [root](../references/root.md)
- **Basis:** handbook method
- **Words:** offset position root motion origin

## engine-looks-different

**Q:** It looks right here and wrong in the engine.

**A:** Compare one frame, bone by bone. Same error everywhere: axes or units. Error grows along a limb: bind pose or missing bone. Only at contacts: the engine adds its own IK or root motion. Only between keys: interpolation or compression.

- **More:** [root](../references/root.md), [integration](../references/integration.md)
- **Basis:** handbook method
- **Words:** unity unreal godot mismatch import export broken different runtime

## language-port

**Q:** I need the math in JavaScript, TypeScript, C# or C++.

**A:** Take the small helpers from code/ in that language, they return the same values. The audit and the solver are Python and run offline.

- **Check:** The examples in integration.md give the listed values.
- **More:** [integration](../references/integration.md)
- **Basis:** handbook method
- **Words:** helper code library port csharp typescript
