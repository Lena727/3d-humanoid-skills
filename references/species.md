# Design a humanoid by chain

Record for each chain its sockets, count, landmark frames, degrees of freedom, stops, coupling, resting shape, permitted length change, contact patches and force source. Derive these from the design, rig tests and movement references. If unspecified, use conservative tested movement and flag unknowns. Keep ordinary human constraints on unchanged regions. Ignore human population tables for substituted chains.

| Design | Build and solve | Failure check |
|---|---|---|
| Digitigrade biped | Map hip, true knee, elevated hock (ankle), metatarsal segment and digits. Solve the extra segment with a calibrated resting bias and separate poles. Plant the toe pads. | Reject a human heel lock or treating the hock as a backward knee. |
| Hoof | Track hoof wall, bearing edge and toe breakover. Use the actual contact footprint. | Reject a human arch or a forced flat toe bend. |
| Paw, talon or pincer | Define pad, inner claw or jaw normals. Close opposing patches in sequence around the actual object. | Check tips against neighboring digits and distinguish deliberate hooking from clipping. |
| Extra arms | Assign independent shoulder sockets, poles, reach envelopes and prop owners. Solve shared torso and competing contacts together. | Check underarm clearance, conflicting grips and combined load. |
| Tail or tentacle | Anchor the base. Distribute curvature and twist over segments with a transported frame. Preserve length unless extensibility is specified. | Check self-collision, ground drag and sudden twist at inflections. Count as support only under load. |
| Wings | Establish the articulated leading edge, fold order and membrane rest area or overlapping feather groups. | Check folding clearance, span tension and documented lift or fictional support in flight. |
| Mechanical limb | Model hinges, ball sockets, designed sliders, mechanical stops, cables and torque limits. Drive linear stroke via its actuator. | Check hard stops, cable slack, housing collision and back-driving. |
| Exoskeleton or segmented shell | Bind rigid segments, allow sliding overlaps and fold flexible membranes at gaps. | Verify seal continuity without bending plates. |

For a novel chain add a named section following the same contract. Test neutral, reach, maximum bend, load, release and recovery on every instance. Refit clothing and solver proxies after changing proportions.

[Example of knee and hock landmarks](https://co4h.colostate.edu/projects/manuals/Cats-WashingtonState-U1.pdf)
