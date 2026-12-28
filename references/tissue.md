# Level III | Tissue

- **Model soft tissue.** Anchor deeper tissue to the animated skeleton. Solve muscle, fat and skin with volumetric elasticity or compliant constraints, volume preservation, sliding and damped recovery. Make pressure indent the surface and displace tissue laterally. For a simple unilateral contact estimate use F_n = max(0, k*x + c*dx/dt) during contact, with compression x in meters, stiffness k in N/m and damping c in N·s/m. Remove force on separation. Check squeeze, release and repeated loading.

## Build a loaded patch

1. Mark bone, deep fascia, mobile tissue and outer skin. Create a well-shaped tetrahedral volume or equivalent multilayer solver domain. Check positive rest volumes, surface correspondence and thickness under the entire contact footprint. Extend the patch beyond the loaded zone and blend its boundary into the surrounding body.
2. Drive deep attachments from the evaluated pose. Let superficial layers slide within calibrated constraints. Preserve the unloaded animated contour with a moving rest target. Keep contact displacement separate from muscle correctives to avoid double deformation.
3. Fit press, shear and release from materials.md. Start with a slow normal press, then hold, drag tangentially and unload. Measure indentation relative to the same animated pose without the load. Compare displaced volume, lateral bulge, pressure distribution and time to recovery. For a patch use average pressure F_n/contact_area only for positive measured area.
4. For a tight strap transfer its distributed tension through cloth and padding. Do not prescribe a permanent dent. On release allow recovery from solver state. If elements invert, stop and repair the mesh, attachments or stepping. If the surface looks glued, inspect tangential constraints and friction.
5. Transfer deformation to the render surface once, rebuild normals and tangents, and drive fine wrinkle or compression masks from filtered strain. Inspect the contact silhouette, including under grazing light. Keep rigid structures protected from implausible penetration.
