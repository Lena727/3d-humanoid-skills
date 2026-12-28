# Map the source rig

1. Unless directed otherwise, use a ready-made textured model with a skeleton and tested skin weights or rigid bindings. Start with the designated asset, then compatible project assets, then assets licensed for the intended use. Verify actual texture loading, UVs and material assignments. If blocked, identify the missing asset and request it or permission to build a replacement. Never silently substitute primitives.
2. Keep the source intact. Record units, up and forward axes, handedness, bind matrices, neutral pose, rotation orders, bone roll, joint centers, constraints, drivers and export mapping. Test small rotations on both sides. Map controls by function even when names differ.
3. Classify each chain separately. Default to human anatomy. For a creature, prosthesis or manipulator, use its design, lore, joint axes, stops, coupling and load limits. Keep human rules on human segments. For limb chains permit linear articulation only on an explicitly designed sliding mechanism within its stroke, driven by its actuator parameter.

4. For faces allow authored morphs, surface controls and coupled jaw rotation and glide. Record jaw motion already baked into shapes. Keep free Grab restricted to root or pelvis.
