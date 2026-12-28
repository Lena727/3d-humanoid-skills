# Use a single implementation

Copy the selected file from code/ into the target project. Keep its existing engine solver for joint orientation, twist, pole continuity, collision and platform transforms. Use the helpers for scalar calculations and validation. If an equivalent project function exists, check it against the examples before adding duplicate code.

| Target | File | Example |
|---|---|---|
| JavaScript ESM | humanoid.mjs | `import * as h from "./humanoid.mjs"; h.cycleHz(1.5, 1.2)` |
| TypeScript | humanoid.ts | `import * as h from "./humanoid"; h.cycleHz(1.5, 1.2)` (bundler resolution) |
| Python 3 | humanoid.py | `import humanoid as h; h.cycleHz(1.5, 1.2)` |
| C# (.NET 6+) | Humanoid.cs | `double hz = Humanoid.cycleHz(1.5, 1.2);` |
| C++17 with exceptions | humanoid.hpp | Include "humanoid.hpp" and call `humanoid::cycleHz(1.5, 1.2)` |

Use finite character-scale SI inputs, angles in degrees. Handle exceptions at the caller. Reject incompatible bounds and invalid lengths before a frame loop. Keep the last valid pose while replanning.

- Intersect intervals first. With two lengths 0.3 and 0.4 m and distance 0.5 m, bendDeg(0.3,0.4,0.5) gives 90°. limitDeg(90,0,60) gives 60°. reachError(0.3,0.4,0.5,60) gives about 0.1083 m radial mismatch. Measure actual 3D error after solving. bendDeg throws outside geometric reach apart from roundoff. At coincident endpoints preserve the previous bend plane.
- cycleHz takes signed support-relative speed and positive full stride length. The examples give 1.25 Hz. Handle direction separately.
- contactN(0.01,0.1,1000,20) gives 12 N for depth in m, compression rate in m/s, stiffness in N/m and damping in N·s/m. Return zero at separation. impactJ(2,3) gives 9 J for effective kg and positive closing m/s. Neither helper predicts damage or substitutes for coupled simulation.

For VRM avatars code/vrm_motion.py solves a support plan and checks contacts, flight and collisions, code/vrm_preview.py draws frames without a graphics card, code/vrm_export.py writes VRMA. They need numpy and scipy, the preview also pillow and moderngl.

For a whole clip use code/pose_audit.py as described in limits.md. It needs Python 3.8+ and the tables folder beside code/, nothing else. For single directions use code/frames.py. Pass evaluated coordinates in the same space. For example, heading_deg((0,0,0), (0,-1,0), (0,1,0), (0,0,1)) returns 180. A ValueError means an invalid or unresolved input. Log that frame and inspect landmarks.

For a material check keep code/contact_probe.py alongside code/humanoid.py. Run `python3 code/contact_probe.py 1 1000 20 10` from the skill root. Compare hold_m to static_m and inspect peak and separation as the step shrinks. The first quarter second ramps the load and unloading begins at one second. A null separation indicates no observed separation during the following second. For stiffer systems increase all trial frequencies together. This one-dimensional test has no friction, gravity, garment geometry or shear.
