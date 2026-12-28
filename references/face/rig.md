# Facial rig | Establish the character

Work in head space. Identify actor left and right with a one-sided test, including mirrored input. Preserve the authored neutral, resting asymmetry, bite, lip gap, iris placement, brow height and profile. Save front, both three-quarter and profile views with fixed camera and flat light. Use a separate expression sheet for intentional departures from neutral.

## Inventory and calibrate

1. Trace the evaluated path for joints, morph targets, material swaps, curves, masks and procedural drivers. Record which controls affect the same vertices or texture channels. Check the target runtime early for driver, shader and corrective support.
2. Mark inner and outer eye corners, lid margins, pupil centers, brow ends, nasal root, tip and wings, cheek peaks, upper and lower lip borders, corners, incisors and chin. Define head axes from stable skull landmarks. Keep moving features out of the tracking reference.
3. Sweep each available channel from rest through midpoint to the authored extreme and back. Record sign, neutral, limits, symmetry partner, driven parts and unintended motion. Calibrate capture to the performer’s neutral and useful excursion. Retarget observable displacement relative to the character's own features. Avoid copying coefficients blindly.
4. Choose one writer for each effect. Resolve gameplay, capture, expression, speech, gaze and blink into semantic requests before setting rig values. Preserve intentional closures, winks and prop contacts. Apply jaw motion once. Evaluate the actual deformation stack, then fix combination errors in the correct space.
5. For a corrective pose compare the approved sculpt and evaluated base combination in identical topology and space. Store only their residual, converted to the deformer’s input space. Fade it with both controls. Test each alone, their midpoint, peak and release. Avoid stacking the same residual on a baked result.

## Deliver by level

- I. Test silhouette, orientation, occlusion, expression and cosmetics under the final light and camera.
- II. Add speech, gaze and expression transitions where present. Check interpolation, latency, tracking loss, loop boundaries and reset. Reimport a short clip and compare sample frames with the source.
- III. Run simulation.md and tissue.md for participating tissue. Drive the unloaded expression as a moving target, bind deep regions, include teeth and jaw obstacles, and allow lip self-contact. Compare against an unloaded replay at identical controls. Keep graphic decals outside the physical solve. Test press, slide, release and residual shape.

For VRM 1.0 inspect overrideBlink, overrideLookAt, overrideMouth and isBinary per expression. Test the actual runtime at partial and full weights before adding another override layer. For other systems map equivalent behavior by semantics. Record missing mappings and bake supported outputs where needed.

## Nonhuman forks

For a muzzle track nose and lip arc in the muzzle frame, check fang clearance and jaw travel. For a beak use shell pivots and edge contact instead of a human lip seal. For multiple eyes define gaze groups and independent lid axes. For an emissive display map actions to graphic states and test transitions at display resolution. Never invent absent anatomy.
