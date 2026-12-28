# Anime face | Preserve the drawing in motion

## Design the required views

Collect the approved front, both three-quarter angles, profiles, high and low views. Mark eye aperture, iris exposure, brow–lash gap, cheek outline, nose mark, mouth center and chin contour. Work at the intended lens and crop. Separate identity, expression, view correction and lighting. Keep a viable base for unapproved angles.

## Build and evaluate

1. Block the facial performance in head space. Choose modeled forms, skinned curves, morphs, texture states or a hybrid per feature. Preserve a deterministic default when runtime support is limited.
2. For view-dependent design compute the head-to-camera direction in head space, using the opposite viewing ray for orthographic projection. Sample authored yaw and pitch corrections. Blend neighboring corrective deltas with normalized weights. Keep signed left and right keys if asymmetric. For discrete drawings add hysteresis at boundaries. Check crossing in both directions. Do not extrapolate extreme shapes behind the head.
3. Control near/far eye widths, apparent iris position, far cheek contour, nose mark and mouth offset independently. Let the far eye occlude at the designed angle. Use a deliberate choice for brows visible through bangs. Restrict any draw-through to intended surfaces. Preserve physical anchors for contacts and test their final projection.
4. Build a light pass separately. For a stylized face shadow use authored normals or face-local threshold masks keyed to light direction. Convert the light direction into head space, handle side changes and test light nearly overhead where horizontal direction vanishes. Keep a stable fallback. Check for normal discontinuities over eyelids and nose. Separate painted makeup from light bands.
5. For a blink keep ink above the eye fill and clip iris details under lids. For a smile test cheek rise against the lower lash. For symbolic closed eyes or a graphic mouth swap the complete dependent group. Prevent the base eye or teeth showing behind replacement art.
6. For a free camera, stereo, reflections or simultaneous views prefer stable geometry or bounded per-view shading. Avoid mutating one shared skeleton per camera. Bake a camera-specific correction only for a locked shot and identify the camera dependency.

## Isolate artifacts

Sweep camera with light fixed, light with camera fixed, then expression with both fixed. Look for an eyebrow jumping layers, duplicate nose marks, iris drift, lipstick sliding, mouth crossing the silhouette and shadow flicker. Test a combined turn, wink and line of dialogue. Review held frames and transitions at delivery resolution. Keep intentional departures from realism documented on the expression sheet.
