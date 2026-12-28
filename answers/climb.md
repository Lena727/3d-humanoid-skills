# Climbing | Ladder, wall, ledge, rope

## climb-plan

**Q:** How do I build a climb?

**A:** Write a table of holds: time, limb, hold position, taken or released. Move one limb at a time and keep the other three on their holds. Each cycle is reach, load, push with the legs, repeat. The pelvis rises between hand moves, driven by the legs. Then solve the limbs to the holds.

- **Numbers:** climb.csv overhead_grip_of_body_height
- **Check:** On every frame at least three contacts on a ladder or wall, at least one on a dynamic move.
- **More:** [support](../references/support.md), [body/arm#arm](../references/body/arm.md#arm), [body/leg#leg](../references/body/leg.md#leg)
- **Basis:** handbook method
- **Words:** climbing scramble wall ladder rock clamber holds sequence карабкаться

## which-limb-moves-next

**Q:** Which hand or foot moves next?

**A:** The one with the least weight on it. On a ladder use opposite pairs: right hand with left foot, then the other two. On a wall raise the feet first, because high feet let the legs lift the body, then reach with the hand. Shift the pelvis over the staying foot before a foot leaves.

- **Check:** The moving limb carries nothing: the mass lies between the other contacts.
- **More:** [support](../references/support.md)
- **Basis:** handbook method
- **Words:** order gait alternating contralateral ladder sequence

## how-far-can-it-reach

**Q:** How far apart can holds be?

**A:** Measure this character: shoulder to palm for the arms, hip to sole for the legs, and use up to 95 percent. A comfortable overhead hold is about half a forearm above the head. Rungs about 0.3 m apart fit an adult. Scale holds to the body, not the body to the holds.

- **Numbers:** climb.csv overhead_grip_of_body_height; climb.csv rung_spacing_m
- **Check:** Reach stays under 97 percent of limb length on every contact.
- **More:** [limits](../references/limits.md)
- **Basis:** measured
- **Words:** distance spacing rungs hold length

## body-distance-to-wall

**Q:** How far is the body from the wall or ladder?

**A:** Hips close to the wall, arms long. The mass outside the feet pulls on the hands, so distance costs strength. Leave a thigh's thickness when a knee has to pass, turn the hip sideways to the wall to bring it closer, and lean out only to look or rest on straight arms.

- **Check:** No contact of knees, chest or face with the wall apart from planned holds.
- **More:** [support](../references/support.md), [body/leg#hip](../references/body/leg.md#hip)
- **Basis:** handbook method
- **Words:** hips wall gap lean clearance vertical surface

## hang-from-hands

**Q:** The character hangs from a ledge or bar. How does the body look?

**A:** Arms nearly straight, shoulder bones pulled up toward the ears, head between the arms, mass directly below the hands, legs slack and slightly bent. An active hang lowers the shoulder bones again and bends the elbows a little. Let the body swing like a pendulum after a jump to the hold and damp it over two or three swings.

- **Numbers:** envelope.csv shoulder_flexion_total; envelope.csv glenohumeral_elevation; pendulum.csv
- **Check:** Mass under the hands at rest, girdle bone raised.
- **More:** [body/arm#shoulder-girdle](../references/body/arm.md#shoulder-girdle), [support](../references/support.md)
- **Basis:** physics
- **Words:** ledge bar dangling hanging monkey bars swing

## pull-up-on-a-ledge

**Q:** How does the character get on top of a ledge?

**A:** Turn the palms while the shoulders are level with the edge, one hand after the other, each on an arc around the edge and down about 0.3 m behind it. Press and lean the trunk over. Put one knee on the ledge, the shin hanging over the edge, because a foot under the chest would need far more hip flexion than a body has. Then step forward with the other foot, let go with the hands, stand up. A worked plan is in examples/climb/climb.py.

- **Numbers:** envelope.csv hip_flexion; loaded.csv wrist_flexion
- **Check:** Hip flexion and shoulder rotation from the first palm to the standing pose, and no forearm inside the edge.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head), [body/arm#upper-arm](../references/body/arm.md#upper-arm)
- **Basis:** measured
- **Words:** mantle climb up top out ledge pull platform vault roof edge onto over fence

## hand-on-a-hold

**Q:** How does the hand sit on an edge, rung or rope?

**A:** Edge: finger pads on top, palm toward the wall, wrist straight. Rung or bar: palm in front, fingers around, thumb closing from the other side. Rope: both hands stacked, thumbs up. The wrist stays in line with the forearm, which points to the shoulder.

- **Check:** Pads on the surface, wrist within the free range.
- **More:** [body/hand#fingers](../references/body/hand.md#fingers), [body/hand#palm](../references/body/hand.md#palm), [body/arm#wrist](../references/body/arm.md#wrist)
- **Basis:** handbook method
- **Words:** grip grab rung edge crimp rope hold fingers

## foot-on-a-hold

**Q:** How does the foot sit on a rung, edge or bare wall?

**A:** Rung: ball or arch of the foot, heel slightly lower. Small edge: inner front edge of the shoe, heel up. Bare wall: ball of the foot flat against it, leg pushing into the wall, hips out so friction holds. Solve the sole to the plane of that surface, not to the floor.

- **Numbers:** loaded.csv ankle_dorsiflexion; envelope.csv toe_extension
- **Check:** The sole normal faces the surface, no drift while loaded.
- **More:** [body/foot#sole-and-heel](../references/body/foot.md#sole-and-heel), [body/foot#forefoot-and-toes](../references/body/foot.md#forefoot-and-toes)
- **Basis:** handbook method
- **Words:** wall run smear edge ladder rung step toe

## climb-looks-weightless

**Q:** The climb looks like swimming or like crawling on the floor.

**A:** The body rises without a push. Hold the pelvis still while a limb reaches, then raise it while all holds are fixed, with legs straightening. Add a small drop at each new grip, let the shoulder bone rise on the loaded side and give the reach a clear start and stop.

- **Check:** Pelvis height is a staircase, not a ramp.
- **More:** [loads](../references/loads.md), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** floating weight effort crawl stiff heavy

## climb-as-a-loop

**Q:** How do I loop a climb in a game?

**A:** Make one cycle equal to a whole number of rungs, usually two, start and end on the same limbs, and remove the constant rise from the clip. Code moves the actor by rise per cycle. Holds stay fixed in the world, so solve hands and feet after the actor moves.

- **Numbers:** climb.csv rung_spacing_m
- **Check:** Contact drift below 1 mm with the controller running, several cycles in a row.
- **More:** [root](../references/root.md), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** ladder cycle endless repeat game in place

## jump-to-a-grab

**Q:** How do I connect a jump to grabbing a ledge?

**A:** Plan backward from the grab: hands reach the edge at or just after the top of the jump, when vertical speed is near zero. Arms are up before takeoff ends, eyes on the hold. After the grab the body keeps moving, swings toward the wall, and the feet or knees meet it.

- **Numbers:** jump.csv; pendulum.csv
- **Check:** Hand position and speed match the hold on the grab frame, the mass has no sudden stop.
- **More:** [loads](../references/loads.md), [support](../references/support.md)
- **Basis:** physics
- **Words:** catch ledge leap wall jump and climb transition

## pelvis-cannot-follow

**Q:** A foot slips off its hold or the pelvis jerks while climbing.

**A:** The pelvis is asked to rise above what the lowest loaded leg can give. Its height limit is that foot plus 0.95 of the hip height in standing. Move the lower foot up first, then push, then reach with the hand. The solver names the hold that pulls the pelvis and the frame.

- **Check:** pelvis pulled by a hold stays below 10 mm.
- **More:** [body/leg#leg](../references/body/leg.md#leg), [limits](../references/limits.md)
- **Basis:** measured
- **Words:** leg too short stretch jerk slip rise unreachable foothold

## knees-hit-the-wall

**Q:** The knees or thighs go through the wall on a high step.

**A:** Open the knees about 25 to 30 degrees and move the pelvis 5 to 15 cm away from the wall while a foot is high, then come back in as the legs straighten.

- **Numbers:** envelope.csv hip_abduction
- **Check:** inside solids below 20 mm at thigh and shin, hip abduction in range.
- **More:** [body/leg#thigh](../references/body/leg.md#thigh), [support](../references/support.md)
- **Basis:** measured
- **Words:** clipping wall ladder thigh knee penetrate

## climb-timing

**Q:** How long do the parts of a climb take?

**A:** Moving a foot 0.3 s, a hand 0.35 s, pushing up 0.35 to 0.45 s, a short wait of 0.05 to 0.1 s between them. Turning a palm over the edge 0.35 s each, knee to standing about 2 s. Tired or careful climbers take half as long again, a trained one two thirds.

- **Numbers:** climb.csv foot_move_s; climb.csv hand_move_s; climb.csv push_s
- **Basis:** default choice
- **Words:** duration speed seconds frames tempo rhythm ladder

## hand-goes-through-the-edge

**Q:** The hand or forearm cuts through the edge when it changes from hanging to pressing.

**A:** Give it a waypoint outside and above: about 15 cm over the edge, 10 cm in front of it and a little wider than the shoulder. The elbow follows on the outside. Same idea for a foot that comes over an edge.

- **Check:** inside solids at hand and forearm.
- **More:** [body/arm#arm](../references/body/arm.md#arm)
- **Basis:** measured
- **Words:** ledge mantle regrip corner clipping waypoint

## slide-or-drop-down

**Q:** How does the character climb down or let go?

**A:** Down: feet lead, hands follow, hips a little further out so the character can look. Drop: hang on long arms first to lose height, push off slightly with the feet, then fall and land as in a jump.

- **Numbers:** jump.csv
- **Check:** The fall starts from the lowest hanging position.
- **More:** [support](../references/support.md)
- **Basis:** handbook method
- **Words:** descend down climb release fall let go
