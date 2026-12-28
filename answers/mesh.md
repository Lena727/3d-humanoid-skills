# Mesh, weights and clothing

## more-polygons-or-bones

**Q:** The joint collapses. Do I need more polygons or more bones?

**A:** First check whether the pose is in range, because most collapses are poses. If it is, add a helper bone that takes half of the joint's rotation, or a corrective shape. Linear skinning pulls evenly weighted vertices to the joint by cos(angle / 2), so more polygons only draw the same collapse more finely.

- **Check:** Distance of the crease vertices to the joint, compared with rest.
- **More:** [asset](../references/asset.md), [body/leg#hip](../references/body/leg.md#hip)
- **Basis:** measured
- **Words:** topology subdivision crease volume loss hip groin elbow

## pose-or-weights

**Q:** Is the pose wrong or are the weights wrong?

**A:** Pose the joint alone, inside its range. If it looks bad there, weights. If it looks good there and bad in the shot, the pose or a neighbor joint.

- **Check:** The single-joint test at 90 percent of the range.
- **More:** [pose](../references/pose.md), [asset](../references/asset.md)
- **Basis:** handbook method
- **Words:** skinning paint deform artifact cause

## skin-shows-through-clothes

**Q:** Skin pokes through the clothing.

**A:** Remove the skin triangles that the garment covers for good, and keep a margin at neck, wrists and ankles. This is safer than scaling the body down or pushing the cloth out.

- **Check:** Shoulder, hip and knee at their extreme angles.
- **More:** [cloth](../references/cloth.md), [asset](../references/asset.md)
- **Basis:** measured
- **Words:** poke through clip shirt hoodie body mesh hidden

## hem-follows-the-leg

**Q:** The hem of a jacket or hoodie flips or sticks to the thigh.

**A:** The hem vertices are weighted to the leg. Bring the hip back into range first. If it still flips, move part of those weights to the hips or give the hem its own secondary bones.

- **Check:** Rear view of the deepest crouch and the widest kick.
- **More:** [cloth](../references/cloth.md), [body/leg#hip](../references/body/leg.md#hip), [accessories](../references/accessories.md)
- **Basis:** measured
- **Words:** skirt coat jacket hoodie bottom edge

## find-clipping

**Q:** How do I find body parts that go through each other?

**A:** Put a capsule on each limb with a radius from its own vertices and measure the distance between capsules on every frame. Test forearms against torso, head, thighs and shins, and legs against each other. Pairs left out of the list are where it will clip.

- **Check:** No pair deeper than 5 mm, and a close look at the worst frame.
- **More:** [limits](../references/limits.md), [pose#inspect-the-result](../references/pose.md#inspect-the-result)
- **Basis:** measured
- **Words:** intersection collision detect penetration overlap

## false-clipping-alarm

**Q:** The check reports an overlap but the picture is fine.

**A:** Neighboring segments always overlap at their joint, so skip the first third of each. Wide sleeves inflate the radius, so use a middle percentile of the vertex distances and not the largest.

- **More:** [limits](../references/limits.md)
- **Basis:** measured
- **Words:** false positive capsule radius adjacent

## cuff-in-the-floor

**Q:** A sleeve or trouser cuff goes into the floor.

**A:** Raise the elbow so the forearm stands steeper. A few millimeters read as fabric being pressed, a centimeter does not.

- **Check:** The lowest vertex of the clothing over the clip.
- **More:** [cloth](../references/cloth.md), [body/arm#forearm](../references/body/arm.md#forearm)
- **Basis:** measured
- **Words:** sleeve clothing ground penetration wrist

## change-the-outfit-color

**Q:** How do I recolor or restyle clothing without a paint program?

**A:** Draw into the texture through the model's own UVs: render the garment triangles in UV space and choose the color from the 3D position or normal. Stripes along the outside of a leg are the points whose normal faces outward. Write the result to a copy of the file.

- **Check:** Seams and mirrored UVs, viewed from both sides.
- **More:** [asset](../references/asset.md), [materials](../references/materials.md)
- **Basis:** measured
- **Words:** texture tracksuit stripe repaint uv dress costume shoes
