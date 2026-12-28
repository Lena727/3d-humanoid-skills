# Motion and timing | Walk, rhythm, loops

## in-which-order

**Q:** In which order do I build a motion?

**A:** Supports and their times, then pelvis, trunk, feet and hands on contacts, free limbs, head and eyes, fingers, face. Later stages must not move earlier ones. When a late stage needs a change below it, go back and rerun everything after it.

- **Check:** Each stage can be shown on its own without looking broken.
- **More:** [pose](../references/pose.md), [support](../references/support.md)
- **Basis:** measured
- **Words:** workflow steps process start blocking pipeline

## from-plan-to-keys

**Q:** Do I have to write inverse kinematics and contact locking myself?

**A:** No, for VRM avatars. Write a support plan: where the pelvis and trunk are, which hand or foot is on which surface and when, and which parts fly. code/vrm_motion.py places arms and legs, locks contacts, lifts heels, turns palms, shares the shoulder and applies gravity in flight. Its check names what does not fit. For other rigs use the same plan with the engine's own IK.

- **Check:** hold out of reach and pelvis pulled by a hold are near zero before you polish anything.
- **More:** [integration](../references/integration.md), [support](../references/support.md)
- **Basis:** measured
- **Words:** ik solver script code generate tool automatic vrm how to start

## motion-is-robotic

**Q:** All parts start and stop together. How do I make it alive?

**A:** Offset them. The pelvis leads, chest, arm and hand follow a few frames apart, and the head starts early when the character looks first. Vary the length of holds and let one part keep moving slightly while the rest stands.

- **Check:** Speed peaks of pelvis, chest and hand fall on different frames.
- **More:** [style](../references/style.md), [body/core](../references/body/core.md)
- **Basis:** handbook method
- **Words:** stiff mechanical robot overlap follow through lifeless dance

## linear-or-eased

**Q:** Which interpolation goes between keys?

**A:** Ease in and out when the part really stops at both keys. Go through a passing key without stopping, with a monotone curve such as PCHIP that does not overshoot. Free flight follows gravity and a spin follows momentum. Stops at every key make a dance stutter.

- **Check:** Speed is not zero on passing keys and contacts do not overshoot.
- **More:** [loads](../references/loads.md)
- **Basis:** measured
- **Words:** spline bezier curve ease in out overshoot stutter

## beats-to-frames

**Q:** How do I lock moves to music?

**A:** Frames per beat = fps x 60 / BPM. Keep key times in beats or seconds and convert once at the end. At 30 fps, 120 BPM gives exactly 15 and 128 BPM gives 14.06, so rounding each beat would drift.

- **Numbers:** playback.csv 30
- **Check:** The last accent of the clip still lands on its beat.
- **Basis:** physics
- **Words:** bpm rhythm dance music sync tempo

## walk-speed

**Q:** How long is a step at a given speed?

**A:** Read a row in stride.csv: cycle length and cycles per second for a speed. Playback rate is speed divided by cycle length. Two steps make a cycle.

- **Numbers:** stride.csv
- **Check:** Foot drift is zero at the speed the controller really uses.
- **More:** [support](../references/support.md)
- **Basis:** handbook method
- **Words:** stride walking cadence pace cycle locomotion

## walk-looks-wrong

**Q:** The walk works technically but looks wrong. What do I check?

**A:** Pelvis highest over the straight leg and lowest with both feet down, pelvis shifted toward the standing foot, chest turned against the pelvis, opposite arm forward, heel first, toe last. Then the head, which stays level.

- **Check:** One full cycle from the side and from the front.
- **More:** [body/core#pelvis](../references/body/core.md#pelvis), [body/leg#leg](../references/body/leg.md#leg), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** gait cycle walking character

## run-or-fast-walk

**Q:** When does a walk become a run?

**A:** A run has a moment with no foot on the floor. Above about 2 m/s people run. Lean the trunk forward, land with the foot under the body, bend the elbows near 90 and shorten the contact time.

- **Numbers:** stride.csv 3
- **Check:** Frames without contact exist, and the mass falls freely in them.
- **More:** [support](../references/support.md), [loads](../references/loads.md)
- **Basis:** handbook method
- **Words:** jog sprint running flight

## start-stop-turn

**Q:** Starts, stops and turns look like a switch.

**A:** To start, lean and unload the first foot before moving. To stop, take one or two shorter steps and let the trunk swing past and settle. To turn, eyes and head first, then chest, then a pivot on the ball of the loaded foot.

- **Check:** Mass moves ahead of the feet on start and behind them on stop.
- **More:** [support](../references/support.md), [body/core](../references/body/core.md), [root](../references/root.md)
- **Basis:** handbook method
- **Words:** transition begin halt turning pivot acceleration

## loop-pops

**Q:** The loop jumps at the seam.

**A:** Make the first and the frame after the last identical and leave that extra frame out of playback. Match speed as well as pose, wrap every filter around the ends and run hair physics once through before recording.

- **Check:** The step across the seam is no larger than the steps beside it.
- **More:** [root](../references/root.md)
- **Basis:** measured
- **Words:** seamless cycle seam jump repeat hitch

## loop-drifts

**Q:** The character wanders away while the clip repeats.

**A:** Remove the net travel from the root and keep only the sway of the pelvis. If the travel is wanted, code applies it.

- **Check:** Root position after ten loops equals the start.
- **More:** [root](../references/root.md)
- **Basis:** handbook method
- **Words:** root motion offset accumulate walk away

## jitter

**Q:** The motion trembles.

**A:** Find the source before filtering: a solver switching between two solutions, a contact toggling, noise in capture. Then filter only the joints of limbs that are free, and fade the filter out near contacts. Smoothing a planted limb brings back foot sliding.

- **Check:** Contact drift is unchanged after filtering.
- **More:** [support](../references/support.md), [face/rig#inventory-and-calibrate](../references/face/rig.md#inventory-and-calibrate)
- **Basis:** measured
- **Words:** shake noise vibrate tremble filter smooth flicker

## rotation-goes-the-long-way

**Q:** A joint turns the long way round between two keys.

**A:** Flip the sign of a quaternion when its dot product with the previous one is negative. Do this after every operation that rebuilds quaternions, and before export.

- **Check:** No joint turns more than 180 degrees between keys.
- **More:** [body/frame](../references/body/frame.md)
- **Basis:** measured
- **Words:** slerp spin around 360 interpolation quaternion sign

## find-the-pop

**Q:** Something jumps but I cannot see where.

**A:** List the largest rotation per frame for each bone and look at isolated peaks. In a fast dance at 30 fps 25 degrees per frame is normal in arms. A single frame far above its neighbors is a fault, and a value near 180 is a flipped pole or quaternion.

- **Check:** No isolated peak above twice its neighbors.
- **More:** [root](../references/root.md), [body/frame](../references/body/frame.md)
- **Basis:** measured
- **Words:** glitch snap discontinuity spike detect

## slope-stairs-moving-floor

**Q:** The floor is a slope, a staircase or a moving platform.

**A:** Store the contact in the space of the surface and convert it back on every frame with the surface's current transform. The sole follows the surface normal, the trunk stays near vertical. On stairs the foot path must clear the edge.

- **Check:** Drift measured relative to the surface, not to the world.
- **More:** [support](../references/support.md), [root](../references/root.md)
- **Basis:** handbook method
- **Words:** uneven terrain stair elevator boat platform hill

## other-frame-rate

**Q:** The clip plays at 60 fps or at a variable rate. Do contacts survive?

**A:** Rotations blend along arcs, so a planted foot wanders a little between solved frames. A few millimeters are invisible. If you see more, bake at the playback rate or solve feet at runtime.

- **Numbers:** playback.csv 60
- **Check:** Contact error halfway between frames, measured, not assumed.
- **More:** [root](../references/root.md), [support](../references/support.md)
- **Basis:** measured
- **Words:** 60fps interpolation subframe resample

## hold-looks-dead

**Q:** A held pose looks frozen.

**A:** Keep breathing in the chest, a small sway of the mass, a settling of free limbs into the pose and the eyes alive. Contacts stay fixed. In stylized work a true freeze is fine if it is short and strong.

- **Check:** Something moves by a visible amount in every second of a hold.
- **More:** [body/core#rib-cage-and-chest](../references/body/core.md#rib-cage-and-chest), [style](../references/style.md)
- **Basis:** handbook method
- **Words:** idle still pause breathing statue

## move-too-fast

**Q:** Can a body move that fast?

**A:** Check the acceleration of the mass: on the ground it needs force, about 1 g extra is a strong push for ordinary people, and downward it can never exceed 9.8 without something pulling. If it does, take more frames or a smaller move.

- **Check:** Vertical acceleration of the mass stays between -9.8 and about +20 m/s2.
- **More:** [loads](../references/loads.md)
- **Basis:** physics
- **Words:** speed impossible quick strength force realistic

## which-way-to-look

**Q:** Where do head and eyes go?

**A:** Give the character a target at each moment: the hold it reaches for, the landing spot, the partner, the camera on an accent. Eyes go first, head follows with part of the turn, chest joins for large turns. In floor work the neck lifts the gaze by about 25 degrees and no more.

- **Numbers:** blocking.csv neck_turn_toward_side; blocking.csv neck_flexion_total
- **Check:** Neck rows in range.
- **More:** [body/core#neck-and-head](../references/body/core.md#neck-and-head), [face/eyes#globe-and-visual-axis](../references/face/eyes.md#globe-and-visual-axis)
- **Basis:** handbook method
- **Words:** gaze look head direction camera eye line
