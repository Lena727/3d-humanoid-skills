# Level II | World motion and export

Assume integration into code unless instructed otherwise.

- Separate the world actor, stationary asset root and moving pelvis. Keep the exported root at zero along both ground axes on every sample. Prefer zero height at the support plane. Document any required constant vertical offset. Preserve the pelvis bind height. For a shared root/pelvis, use a neutral parent or runtime wrapper as the effective root and retain local pelvic sway, bob and twist underneath. Preserve inverse binds and retarget mappings.
- Extract trajectory and heading changes into data if useful. Strip travel from the clip. Let code alone apply world displacement, jumps, turns and platform movement once. Keep local anticipation and recovery. Verify that repeated playback with a stationary controller produces no accumulated displacement.

- Reimport and test starts, stops, turns, slopes, moving supports, transitions and several loops at different frame rates. Measure root drift, planted-point slip relative to support, sole gap, penetration, joint violations and angular discontinuities. Record tolerances in project units and inspect worst frames.
