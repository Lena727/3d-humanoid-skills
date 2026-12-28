# Level III | Cloth

- **Fit clothing.** Build panels in their relaxed shape. Set seams, ease, stretch along warp and weft, shear, bending, density and friction. Simulate dressing and settling under gravity. Keep fitted regions close through cut and tension. Let loose fabric bridge gaps, slide, wrinkle and hang. Resolve body, self, layer and equipment collisions. Simulate hair guides, straps, chains and dangling accessories with appropriate constraints and mass.

## Dressing sequence

1. Extract seam lines, grain, hems and closures from the garment. Build a relaxed simulation surface with consistent normals, sewn pairs and enough elements across narrow straps. Bind the detailed render mesh with stored triangle coordinates and normal offsets. Keep decorative thickness downstream of simulation unless represented by a solid.
2. Measure ease as relaxed garment circumference minus body circumference at the same section. Use negative ease only for material with verified recoverable stretch. Start clear of the body, ramp closure and elastic rest lengths while settling. Use actual fasteners and narrow attachment zones. Avoid pinning a full fitted shirt to the body.
3. Create collision pairs from skin outward through underwear, shirt, lining, outerwear, straps and armor. Set the required mid-surface gap from both half-thicknesses plus a small tested margin, accounting for margins already supplied by the solver. Exclude immediate mesh neighbors from self-contact while retaining distant folds. Check the narrowest gap before running.
4. Settle the inner layer first, introduce the next and then solve all active layers together. Test shoulder raise, sitting, deep knee bend and quick turn. Confirm sliding at cuffs, compression under straps, free hems and no seam drift. Include actual prop contact.
5. If fabric floats inspect duplicate margins and scale. For sticking inspect friction and oversized pin masks. For explosions inspect starting intersections, crossed seam pairs and incompatible rest lengths. For tunneling shorten the step, use swept collisions and refine locally. Recheck the rendered lining after smoothing.

At I inspect folds and clearance in the final pose. At II use bounded secondary rigs where adequate. At III retain two-way interaction between affected layers.
