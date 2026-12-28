# Hair, cloth and simulation

## is-simulation-worth-it

**Q:** Should I simulate cloth or flesh?

**A:** Only if contact between layers is visible in the shot and was asked for. Otherwise secondary bones with a spring look right and cost nothing. Warn once about mesh, solver, memory and time, then do what was asked.

- **More:** [simulation](../references/simulation.md), [cloth](../references/cloth.md), [tissue](../references/tissue.md)
- **Basis:** handbook method
- **Words:** cloth sim soft body muscle fat realism level III

## hair-physics

**Q:** How do I move hair, strings, ears or a hood?

**A:** Read the model's own spring settings (stiffness, gravity, drag, radius, colliders) and step them at 120 Hz: keep momentum, pull toward the rest direction, restore the bone length, push out of head, neck, shoulders and floor. VRM files carry these settings, so an app that supports them computes the hair itself.

- **Numbers:** playback.csv 30
- **Check:** Strands keep their length and stay out of head and floor.
- **More:** [accessories](../references/accessories.md)
- **Basis:** measured
- **Words:** spring bone jiggle strands ponytail tail secondary motion

## hair-jumps-at-loop

**Q:** Hair or cloth jumps when the loop restarts.

**A:** Run the whole clip once without recording and start the recording from that state. If the ends still differ, run it a second time.

- **Check:** Tip positions of the last and first frame differ by no more than one normal step.
- **More:** [accessories](../references/accessories.md)
- **Basis:** measured
- **Words:** preroll warm up settle seam simulation loop

## hair-missing-in-clip

**Q:** Hair moves in my video but not in the exported clip.

**A:** A humanoid clip holds only humanoid bones. Let the target app run the springs, or export a full glTF animation with the hair bones baked, which then fits this one model only.

- **More:** [accessories](../references/accessories.md), [root](../references/root.md)
- **Basis:** measured
- **Words:** vrma export secondary bones lost

## cloth-explodes

**Q:** The cloth explodes or flies away.

**A:** It starts inside something, or the seams disagree about their rest length. Start from a pose without contact, ramp gravity and seams up slowly, check crossed pairs, then shorten the time step.

- **Numbers:** playback.csv 30
- **Check:** It rests still for a second before the action starts.
- **More:** [cloth](../references/cloth.md), [simulation#execution-order-for-level-iii](../references/simulation.md#execution-order-for-level-iii)
- **Basis:** handbook method
- **Words:** unstable blow up jitter simulation crash

## cloth-sticks-or-floats

**Q:** The cloth hovers over the body or sticks to it.

**A:** Hovering means the collision margin is counted twice or the scale is wrong. Sticking means too much friction or too large a pinned area. Pin only where the garment is really held.

- **More:** [cloth#dressing-sequence](../references/cloth.md#dressing-sequence), [materials](../references/materials.md)
- **Basis:** handbook method
- **Words:** gap offset thickness friction pin

## what-material-numbers

**Q:** Which stiffness, weight and friction do I use for this material?

**A:** Fit them, because numbers do not carry over between meshes or solvers. Hang a strip and match its length, slide a sample down a slope for friction, press a known shape for softness. If only a picture is available, call the result an artistic fit.

- **Check:** The fitted sample repeats the reference at a second load.
- **More:** [materials](../references/materials.md), [materials#fit-in-this-order](../references/materials.md#fit-in-this-order)
- **Basis:** handbook method
- **Words:** denim silk leather rubber stiffness density parameter fabric

## soft-body-press

**Q:** Skin or flesh should give way under a finger, strap or seat.

**A:** Press along the contact normal, move the volume sideways instead of removing it and let it come back on release. For a still or a game a corrective shape driven by contact depth is enough.

- **Check:** Volume before and during the press, full recovery after it.
- **More:** [tissue](../references/tissue.md), [tissue#build-a-loaded-patch](../references/tissue.md#build-a-loaded-patch)
- **Basis:** handbook method
- **Words:** squish dent indent squeeze belly thigh

## armor-and-hard-parts

**Q:** Armor plates bend with the body or cut into it.

**A:** Bind each plate to one bone or to its own pivot and let neighbors slide over each other. Fit padding under them and stop the joint before a hard edge enters the body.

- **Check:** Plate shape is constant, clearance positive over the whole range.
- **More:** [armor](../references/armor.md), [armor#assemble-a-joint](../references/armor.md#assemble-a-joint), [simulation#worked-shot--armored-elbow-against-a-table](../references/simulation.md#worked-shot--armored-elbow-against-a-table)
- **Basis:** handbook method
- **Words:** knight plate metal helmet rigid shoulder pad

## jewelry-straps-bags

**Q:** Earrings, chains, belts or a backpack float or swing wrongly.

**A:** Hang each from its real attachment point, let it swing under gravity with a limit and collide with the nearest body part. A backpack is a rigid load on two soft straps. It lags behind the body and pulls it back.

- **More:** [accessories](../references/accessories.md)
- **Basis:** handbook method
- **Words:** necklace pendant belt glasses sword scabbard swing

## time-step

**Q:** Which physics rate and how many substeps?

**A:** 120 Hz is the usual start, 240 Hz for fast hits or thin cloth. Keep the step fixed and never tie it to the display rate.

- **Numbers:** playback.csv 30; playback.csv 60
- **Check:** Halving the step changes the picture less than the shot can show.
- **More:** [simulation#execution-order-for-level-iii](../references/simulation.md#execution-order-for-level-iii), [integration](../references/integration.md)
- **Basis:** handbook method
- **Words:** substep solver dt iterations xpbd frequency

## write-my-own-solver

**Q:** Should I write my own physics solver?

**A:** Use the engine's solver if there is one. For springs on hair a few lines are enough. For layered cloth write constraints only if nothing else is available, and follow the XPBD kernel.

- **More:** [simulation#optional-xpbd-kernel](../references/simulation.md#optional-xpbd-kernel), [integration](../references/integration.md)
- **Basis:** handbook method
- **Words:** custom implementation xpbd pbd code

## hit-and-impact

**Q:** Something hits the body or armor. How strong is the reaction?

**A:** Decide the momentum, move the hit part first and let the wave run to the pelvis and feet over the next frames, with a recovery step if the mass leaves the feet. Do not add permanent damage without a rule that says when.

- **Check:** The reaction starts on the contact frame, not before.
- **More:** [armor](../references/armor.md), [loads](../references/loads.md)
- **Basis:** handbook method
- **Words:** punch kick stagger recoil knockback damage force
