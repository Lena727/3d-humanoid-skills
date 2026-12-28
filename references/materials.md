# Material assignment and calibration

Split by physical behavior, including linings, seams, fasteners, padding and rigid inserts. A shared shader does not imply a shared solver. For I preserve the loaded shape and contact visually. For II add motion and secondary lag. For III calibrate the actual response below.

| Part | Start with | Fit against |
|---|---|---|
| Plain woven shirt | Directional shell with separate warp, weft and shear | Bias drape, elbow wrinkles, seam lengths |
| Knit or elastic cuff | Recoverable directional stretch and relaxed opening | Load and unload loop, cuff pressure, residual stretch |
| Heavy denim or canvas | Resistant bending and broad folds | Overhang, crease radius and hem swing |
| Thin lining or satin | Low bending resistance, measured layer friction | Sliding onset, fine folds, trapped layers |
| Leather boot or belt | Thick bending shell, reinforced edges and buckle | Bend radius, fit, hole position and strap tension |
| Foam or quilted padding | Compressible thickness with recovery and bottoming out | Force versus depth and rebound under a plate |
| Rubber or soft flesh | Volumetric deformation with measured volume response | Lateral bulge, shear and delayed recovery |
| Steel, horn, rigid plastic | Rigid pieces under ordinary loads | Pivot travel, impact reaction and clearance |
| Fur or hair | Guide strands or bundles with root frames | Sag, clumping, collisions and settling time |

## Fit in this order

1. Record units, solver version, thickness, rest dimensions and sample orientation. Measure areal mass as kg/m² for shells and volumetric density as kg/m³ for solids. Distribute element mass to nodes by rest area or volume. Split mixed materials into zones.
2. Hang a strip in each principal direction. Record strain (loaded length minus rest length) divided by rest length versus force per width. Use a bias strip for shear and cantilever sag for bend. Match the specimen dimensions in the solver. Avoid copying a spring constant unchanged to a different mesh.
3. Slide one sample over its actual partner. For a rigid coupon on an incline with no other restraints estimate static friction as tan(angle at slip). Fit sliding friction separately. For soft objects press with a known shape and plot force against depth for loading, hold and release.
4. Tune damping from free decay. Retest a second load and mesh resolution. Store the fitted curves, orientation, pair friction, source, scale, solver settings and uncertainty. If only visual references exist, label the result an artistic fit.
5. For a linear normal spring only, run code/contact_probe.py from the skill root to inspect compression, release and step sensitivity. Its example values are synthetic. Replace with measured effective mass, stiffness, damping and load. A patch fit cannot certify a whole garment.

[Cloth parameter terminology](https://docs.blender.org/manual/en/latest/physics/cloth/settings/physical_properties.html)
