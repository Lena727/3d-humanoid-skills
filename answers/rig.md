# Rig and axes | What am I holding

## which-way-is-forward

**Q:** Which way does the character face?

**A:** Measure it: in the rest pose the horizontal direction from ankle to toes is forward. Do not infer it from the file type. VRM 0 avatars face -Z and VRM 1 and plain glTF face +Z, so half of the common files surprise you.

- **Numbers:** axes.csv vrm0; axes.csv vrm1; axes.csv gltf
- **Check:** A small forward step moves the character toward its own toes.
- **More:** [asset](../references/asset.md)
- **Basis:** specification
- **Words:** facing direction front backwards axis orientation

## engine-axes

**Q:** I move data between Blender, Unity, Unreal, VRM or glTF. How do the axes map?

**A:** Read both rows of axes.csv and build one matrix M that sends right, up and forward of the source to those of the target. Positions become M p times the unit ratio, rotations M R transpose(M). Go through matrices when handedness changes, because guessing quaternion signs is where this breaks.

- **Numbers:** axes.csv blender; axes.csv unity; axes.csv unreal; axes.csv gltf
- **Check:** Raise the right arm in the source. The right arm rises in the target, on the same side of the body.
- **More:** [root](../references/root.md)
- **Basis:** specification
- **Words:** coordinate system convert handedness left-handed right-handed z-up y-up fbx

## left-and-right-swapped

**Q:** Left and right look swapped. How do I tell?

**A:** Raise only the bone named right and look at the character from behind: it must be on your right. In right-handed data the character's right is forward cross up. If the name is wrong, fix the map. If the picture is mirrored, fix the axis conversion.

- **More:** [body/frame](../references/body/frame.md)
- **Basis:** measured
- **Words:** mirrored mirror side opposite arm

## which-bone-is-which

**Q:** Bone names are unknown or in another language. How do I map them?

**A:** Map by position in the hierarchy and geometry: the hips own both legs and the spine, a limb is a chain of three, the head is the end of the spine chain. Confirm each guess by rotating the bone 20 degrees and seeing what moves.

- **Check:** Every row of blocking.csv has a bone or is listed as a gap.
- **More:** [asset](../references/asset.md)
- **Basis:** handbook method
- **Words:** mapping humanoid rename mixamo biped naming

## bone-axes-unknown

**Q:** I do not know which local axis bends the joint.

**A:** Avoid local axes. Work with the change from rest, D = R_now inverse(R_rest) in world space, and speak in character axes: right, up, forward. Convert to the bone's local rotation only when writing the key. If you must probe, turn each local axis by +10 degrees and record what happens on both sides.

- **Check:** The same request on both sides gives a mirror image.
- **More:** [body/frame](../references/body/frame.md), [asset](../references/asset.md)
- **Basis:** measured
- **Words:** bone roll local axis euler hinge rotate wrong direction

## rest-is-not-t-pose

**Q:** The rest pose is an A-pose or has rotated bones. Does that matter?

**A:** Not if you compute from deltas. Take each rotation relative to that rig's own rest and derive the hanging arm by the shortest turn from the rest arm to straight down. The audit does this and accepts T and A poses. VRM files must rest in a T-pose.

- **Check:** The audit of the rest pose shows zero everywhere except shoulder elevation.
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip)
- **Basis:** measured
- **Words:** apose a-pose bind pose neutral retarget

## quaternion-order

**Q:** Is the quaternion stored as xyzw or wxyz?

**A:** glTF, VRM, three.js, Unity, Unreal and SciPy use x y z w. Blender uses w x y z. Look at an unrotated bone: the 1 sits in w. A character folded in half after import usually means the order is wrong.

- **Check:** The identity rotation leaves the rest pose unchanged.
- **Basis:** specification
- **Words:** rotation order scrambled folded crumpled import

## model-is-huge-or-tiny

**Q:** The model arrives a hundred times too big or too small.

**A:** One side counts centimeters and the other meters. Set the unit on import and leave the bones alone. A standing adult has the hips near 0.9 to 1.0 in meters.

- **Numbers:** axes.csv unreal; axes.csv gltf
- **Check:** Hip height in the target matches the source in real units.
- **More:** [asset](../references/asset.md)
- **Basis:** specification
- **Words:** scale 100 100x hundred times bigger smaller units centimeters fbx size giant import

## bone-is-missing

**Q:** The rig has no upper chest, neck, shoulder or toe bone. What now?

**A:** Give its share of the motion to the nearest parent and list it as a gap. VRM only requires hips, spine, head and three bones per limb. Without a shoulder bone the arm has to stay under the glenohumeral range. Without toes the heel lifts by turning the foot about the ball.

- **Numbers:** envelope.csv glenohumeral_elevation
- **Check:** The audit prints NOT MEASURED for exactly the missing parts.
- **More:** [asset](../references/asset.md)
- **Basis:** specification
- **Words:** no toes no clavicle optional bones upperchest incomplete

## where-are-the-contact-points

**Q:** Where exactly is the sole or the palm?

**A:** Take the skinned vertices bound to the foot or hand and use the lowest ones, evaluated in the current pose. The ankle and wrist bones sit several centimeters above the skin and a thick sole changes that distance.

- **Check:** The lowest vertex of a planted shoe stays within a millimeter of the floor.
- **More:** [body/foot#sole-and-heel](../references/body/foot.md#sole-and-heel), [body/hand#palm](../references/body/hand.md#palm)
- **Basis:** measured
- **Words:** sole height ground offset vertices landmark

## which-bone-may-move

**Q:** Which bones may change position and not only rotate?

**A:** Only the hips, or the root for staging. Everything else rotates. If a limb does not reach, move the pelvis or change the pose, never the bone.

- **Check:** Every bone length equals its rest length on every frame.
- **More:** [pose](../references/pose.md), [root](../references/root.md)
- **Basis:** handbook method
- **Words:** translate stretch grab location length

## test-the-rig-first

**Q:** What should I test on a new rig before choreography?

**A:** Flex each hip to 90 and 120 degrees, raise each arm to 90 and 150 with the shoulder bone helping, bend elbow and knee to 120, then look from behind and below. Now you know which poses the mesh can show, before you build a dance on the ones it cannot.

- **Check:** You have pictures of the hip crease and armpit at those angles.
- **More:** [asset](../references/asset.md), [body/leg#hip](../references/body/leg.md#hip)
- **Basis:** measured
- **Words:** check new model quality preflight deformation
