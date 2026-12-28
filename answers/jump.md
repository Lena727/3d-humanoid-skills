# Jump, fall and landing

## jump-plan

**Q:** How do I build a jump from start to finish?

**A:** Six stages: stand, crouch, push, flight, touch, absorb. Decide the height first, it fixes the flight time. Pose the last ground contact and the first landing contact, let gravity draw the pelvis between them, then add crouch and recovery. Arms swing back in the crouch, at most about 40 degrees behind the trunk, and up in the push.

- **Numbers:** jump.csv; envelope.csv shoulder_flexion_total
- **Check:** Center of mass follows a parabola from the last contact to the first.
- **More:** [support](../references/support.md), [loads](../references/loads.md), [root](../references/root.md)
- **Basis:** physics
- **Words:** leap hop vertical jumping stages phases

## jump-height-and-time

**Q:** How long is the character in the air?

**A:** For the same takeoff and landing height, height = g t^2 / 8. A flight of 0.4 s is 20 cm, 0.5 s is 31 cm, 0.6 s is 44 cm. Pick the height and read the frames. If the landing is higher or lower, solve rise and fall separately with t = sqrt(2 h / g).

- **Numbers:** jump.csv 0.3; jump.csv 0.45; jump.csv 0.6
- **Check:** Fit the center of mass in flight: the acceleration is 9.8 down.
- **Basis:** physics
- **Words:** airtime hang time duration flight frames gravity

## crouch-before-jump

**Q:** How deep and how long is the crouch before a jump?

**A:** Lower the pelvis by about the height of the jump for ordinary jumps, over 0.25 to 0.4 s, and push off in roughly half that time. Push acceleration equals jump height divided by push distance times g, so a high jump from a shallow crouch needs impossible legs.

- **Check:** Peak upward acceleration of the mass during the push below about 1.5 g for ordinary people.
- **More:** [loads](../references/loads.md)
- **Basis:** physics
- **Words:** anticipation windup squat prepare takeoff push leap low bend knees

## pose-in-the-air

**Q:** What does the body do in flight?

**A:** The path of the mass is fixed, only the shape around it changes. Toes point down as they leave, knees and arms may tuck, and the pelvis moves opposite to raised legs. Open the legs toward the floor before landing.

- **Check:** The mass keeps its parabola while the limbs move.
- **More:** [loads](../references/loads.md), [body/leg#hip](../references/body/leg.md#hip)
- **Basis:** physics
- **Words:** tuck flight airborne midair legs arms

## landing

**Q:** How does a landing look soft and real?

**A:** Touch with the front of the feet and nearly straight knees, then heels, then bend ankles, knees and hips together while the trunk leans forward. The deepest point comes 0.1 to 0.2 s after touch, deeper for higher drops. Rise slower than you sank.

- **Numbers:** loaded.csv ankle_dorsiflexion
- **Check:** Feet stay fixed from touch on, the pelvis keeps falling after contact.
- **More:** [support](../references/support.md), [body/foot#forefoot-and-toes](../references/body/foot.md#forefoot-and-toes), [loads](../references/loads.md)
- **Basis:** handbook method
- **Words:** land touchdown absorb impact crouch hard stiff soft

## jump-looks-floaty

**Q:** The jump or fall floats, or snaps down.

**A:** The pelvis was eased with a spline. In flight use p + v t - g t^2 / 2 for the center of mass and nothing else. Shift the pelvis by the difference between the wanted and the actual mass on every flight frame. Easing belongs to ground frames.

- **Check:** Vertical acceleration of the mass is near -9.8 in flight and never below that elsewhere.
- **More:** [loads](../references/loads.md), [support](../references/support.md)
- **Basis:** physics
- **Words:** float hang slow moon gravity weightless

## jump-forward-or-running

**Q:** How do I jump forward, over a gap or from a run?

**A:** Horizontal speed stays constant in flight: distance = speed times air time. Take off from one foot when running, two when standing. Plant the takeoff foot ahead of the mass, land with the feet ahead of it, and let the body travel over them.

- **Numbers:** jump.csv
- **Check:** The horizontal speed of the mass has no jump at takeoff or touch.
- **More:** [support](../references/support.md), [root](../references/root.md)
- **Basis:** physics
- **Words:** long jump gap running leap obstacle parkour distance

## jump-in-a-game-clip

**Q:** Who moves the character up, the clip or the code?

**A:** The code owns the world path. Keep crouch, stretch, tuck and absorption in the clip, remove the parabola from the root and export it as data. Split into takeoff, loop in air and landing when the air time varies.

- **Check:** Played in place, the pelvis shows only local motion.
- **More:** [root](../references/root.md)
- **Basis:** handbook method
- **Words:** root motion controller state machine unity unreal
