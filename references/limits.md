# Calibrate limits and solve reach

Work in anatomical coordinates relative to neutral. Convert degrees to radians for trigonometry. Use active motion for voluntary poses. Keep passive or assisted ranges separate. Use the character's calibrated limits first, then a matching anatomical reference. Never treat an unlocked rig axis as unlimited.

1. For each joint, side, direction and neighboring pose p, choose a reference endpoint R. If only population data exist, use a matched reference as an initial estimate. For a known sex and matching protocol, an optional statistical adjustment is R = R_pool + (mean_group - mean_pool) from the same dataset. Use it once, only for the measured movement. Otherwise use the pooled estimate. Never infer sex from appearance, use a universal multiplier, or treat a group mean as an individual hard stop.
2. Fit collision volumes to the actual build, including muscle bulges under contraction, adipose tissue, garments and gear. For two capsule centerlines use gap = distance(segment_A, segment_B) - radius_A(p) - radius_B(p). Sweep each direction from a valid pose until the first forbidden contact. Refine the crossing by bisection and confirm against the deformed mesh. Exclude shared joint seams. Allow intended surface contact. Use the physical contact solution at III.
3. Intersect the rig, calibrated anatomical and collision-free intervals for the current pose. Set lo = max(lower bounds), hi = min(upper bounds). If lo > hi, change the upstream pose or support. Otherwise use angle = clamp(request, lo, hi). For example, with upper bounds of 145°, 135° and 118°, a 130° request stops at 118°. Treat these as example inputs only.
4. For coupled swing axes u,v, approximate a calibrated envelope with s = sqrt((u/a)^2 + (v/b)^2). Divide both angles by max(1,s), using positive directional radii a,b and locking zero-radius axes separately. Recompute twist bounds at that swing. Recheck all constraints after solving. Prefer measured pose-dependent envelopes when available.
5. For a two-link reach with lengths A,B and target distance d, require abs(A-B) <= d <= A+B. With zero bend at full extension, use bend = acos(clamp((d*d-A*A-B*B)/(2*A*B), -1, 1)). Apply joint limits and remeasure the endpoint. If unreachable, recruit the shoulder, torso or pelvis, step, or report the residual. Never hide a missed contact by clamping.

Use [Soucie et al.](https://pubmed.ncbi.nlm.nih.gov/21070485/) for passive population context and [Akhter and Black](https://www.cv-foundation.org/openaccess/content_cvpr_2015/html/Akhter_Pose-Conditioned_Joint_Angle_2015_CVPR_paper.html) for pose dependence. Treat the formulas above as production approximations. Document assumptions where measurements are missing.

Use the bundled passive means only with matching metadata and protocol ([CDC study tables](https://archive.cdc.gov/www_cdc_gov/ncbddd/jointrom/index_1715172647.html)). Preserve the reported extension sign. A negative extension means a shortfall from neutral. Do not feed these columns into an active clamp. Shoulder flexion includes girdle motion. Forearm rows correspond to CDC elbow pronation and supination.

## Audit the clip

Run the audit on evaluated transforms after constraints, smoothing and baking.

```sh
python3 code/pose_audit.py --vrm actor.vrm motion.json   # VRM skeleton with local rotations
python3 code/pose_audit.py clip.json                     # evaluated world transforms, any rig
```

The file header gives both schemas. For another format export world positions and rotations under VRM humanoid names. Mark limbs carrying weight as contacts so the ankle and wrist use loaded.csv.

| State | Meaning | Do |
|---|---|---|
| ok | Inside blocking.csv | Continue |
| review | Past the artistic range, inside the reference | Look at the named frame. Keep it if the action calls for it |
| OVER | Past envelope.csv by more than its margin | Fix the pose upstream |
| NOT MEASURED | A table row has no bone or landmark | Map the bone or report the gap |

Fix OVER at its cause. A joint usually exceeds its range because a neighbor did not contribute, so recruit the spine, girdle, heel or support placement first and leave the clamp for last. If a performer or design exceeds the reference, pass --override with the reason. It is printed with the result.

Hip and shoulder flexion are elevations from the trunk down axis, so they stay comparable as the limb opens sideways. Hip rotation follows flexion, abduction, then rotation about the thigh. Shoulder rotation is measured after the shortest swing from the hanging arm and is undefined near vertical. An audit covers single joints. It does not judge balance, collisions, coupled limits or style.

Source keys in the tables, joined by + when the two ends of a range differ: cdc_sd is the pooled mean and SD of 674 people ([CDC dataset description](https://stacks.cdc.gov/view/cdc/153156/cdc_153156_DS1.pdf)), passive and unloaded. dva is the average range list of the [Australian Department of Veterans' Affairs](https://clik.dva.gov.au/revocation-garp-4/medical-impairment/part-system-specific-assessment/chapter-3-impairment-spine-and-limbs/part-35-ranges-joint-movement/table-351-average-ranges-joint-movements), which gives no spread, so its margin of 10° is a project choice. rhythm is the 100 to 120° share of the arm joint in full elevation as summarized by [Physiopedia](https://www.physio-pedia.com/Scapulohumeral_Rhythm). Recordings with [bone pins](https://pmc.ncbi.nlm.nih.gov/articles/PMC2841046) reached 97° at 133° of arm elevation. lunge is [Konor et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3362988), 20 people, inclinometer. geometry follows from a flat palm under a vertical forearm and says nothing about comfort. osha is the ladder rule [29 CFR 1910.23](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.23). vroid means solved or measured on one VRoid body with these tools, and choice marks taste. Segment masses come from [de Leva's adjusted table](https://wiki.has-motion.com/Adjusted_Zatsiorsky-Seluyanov%27s_segment_inertia_parameters). uncited is a [teaching page](https://podiatry-anatomy-app.qut.edu.au/content/joints/1st-mtp-joint-rom.html) without a study behind its number. Replace weak rows first when better data turn up.

## Blocking ranges

For a first blocking pass use the bundled blocking intervals in degrees around anatomical neutral. Positive follows the named action on either side. Treat each as a single-axis animation preset. Refine against the actual rig and neighboring joints before approving. Cache validated bounds by rig revision, side, pose range, outfit and load. Invalidate affected entries on geometry, weights or constraint changes. Check live collisions even on a cache hit.
