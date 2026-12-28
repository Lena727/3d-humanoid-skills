# Shoulders, arms and hands

## shoulder-looks-wrung

**Q:** The shoulder looks twisted or dislocated, often while coming down from the hands or rolling over an arm.

**A:** A planted hand holds the arm still while the trunk turns around it, so the upper arm rotates past its range although hand and elbow look fine. Replant the hand before the trunk moves past it, or keep it closer to the body. Watch the rotation through the whole transfer, not on the keys.

- **Numbers:** envelope.csv shoulder_outward_rotation
- **Check:** shoulder_outward_rotation is not OVER on any frame of the transfer.
- **More:** [body/arm#upper-arm](../references/body/arm.md#upper-arm), [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** dislocated twisted handstand headstand descend roll cartwheel rotation

## raise-the-arm

**Q:** The raised arm tears the shoulder or the armpit collapses.

**A:** Let the shoulder bone carry about a third of the rise above 30 degrees, which is some 50 degrees with the arm straight up. The arm alone ends near 120 degrees, so a still shoulder bone breaks every overhead reach.

- **Numbers:** envelope.csv glenohumeral_elevation; shoulder-rhythm.csv scapula_upward_rotation
- **Check:** glenohumeral_elevation is not OVER.
- **More:** [body/arm#shoulder-girdle](../references/body/arm.md#shoulder-girdle)
- **Basis:** sourced
- **Words:** overhead reach up clavicle scapula armpit deltoid lift

## arms-look-stiff

**Q:** The arms look like a T-pose or a mannequin.

**A:** Bend the elbows 40 to 50 degrees, raise one hand higher than the other, bring them a little in front of the body and swap sides on the next accent. Straight symmetric arms read as unfinished.

- **Check:** From the front no arm is a straight horizontal line unless the move asks for it.
- **More:** [body/arm#arm](../references/body/arm.md#arm), [style](../references/style.md)
- **Basis:** measured
- **Words:** tpose robotic symmetrical wooden dance pose

## arm-passes-through-body

**Q:** The hand takes a straight line through the chest, thigh or knee.

**A:** Give free hand moves an arc in front of the body with a height of about 0.3 of the distance traveled, or add one waypoint outside the obstacle. On the way down to the floor the hands go around the outside of the knees.

- **Check:** Forearm against torso, thigh and shin shows no overlap between keys.
- **More:** [body/arm#arm](../references/body/arm.md#arm), [pose](../references/pose.md)
- **Basis:** measured
- **Words:** clipping intersect path arc hands knees drop down

## elbow-when-hand-is-planted

**Q:** Where does the elbow go when the hand is fixed on the floor or a rail?

**A:** Swing it around the shoulder to wrist line, try -90 to 90 degrees in steps of 15, and score each option by wrist, forearm and shoulder limits, floor clearance and distance from the natural pole. Blend the good options with soft weights so the elbow does not jump between frames.

- **Numbers:** envelope.csv shoulder_outward_rotation; loaded.csv wrist_flexion
- **Check:** All arm rows in range while the hand does not move.
- **More:** [body/arm#elbow](../references/body/arm.md#elbow), [limits](../references/limits.md)
- **Basis:** measured
- **Words:** swivel ik pole elbow direction handstand push-up

## hand-does-not-reach

**Q:** The hand does not reach the target.

**A:** Recruit in this order: shoulder bone, spine, pelvis, then a step. Move the pelvis along the missing distance, a few centimeters per pass, and solve again. If it still misses, move the target or report the residual.

- **Check:** Residual below 1 mm, no joint over range.
- **More:** [body/arm#arm](../references/body/arm.md#arm), [limits](../references/limits.md)
- **Basis:** measured
- **Words:** too short reach ik target grab distance

## wrist-on-the-floor

**Q:** The wrist bends too far when the palm is on the floor.

**A:** A flat palm under a vertical forearm needs 90 degrees. Move the hand further from the shoulder so the forearm leans back, or put the weight on fist or fingers. Mark the hand as a contact, otherwise the audit applies the free range.

- **Numbers:** loaded.csv wrist_flexion; envelope.csv wrist_flexion
- **Check:** wrist_flexion loaded is not OVER.
- **More:** [body/arm#wrist](../references/body/arm.md#wrist), [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** push-up handstand crawl palm flat hyperextension

## palm-turns-too-early

**Q:** The hand flattens in the air long before it touches, or stays flat after it leaves.

**A:** Blend to the flat palm only within the last 20 cm above the floor and release it in the same zone. Above that the hand follows the forearm, with sideways bend limited to about 22 degrees.

- **Numbers:** envelope.csv wrist_ulnar_deviation
- **Check:** Wrist rows stay in range on the frames next to a contact.
- **More:** [body/hand#palm](../references/body/hand.md#palm)
- **Basis:** measured
- **Words:** landing approach hand orientation hover

## palm-faces-wrong-way

**Q:** The palm or the back of the hand faces the wrong way.

**A:** Fix it upstream: shoulder rotation first, then forearm roll, and the wrist only for the last few degrees. Check with two marks, palm normal and thumb side, because one direction alone leaves the roll open.

- **Numbers:** envelope.csv forearm_pronation
- **Check:** Palm normal within tolerance and the thumb on the intended side.
- **More:** [body/hand#hand](../references/body/hand.md#hand), [body/hand#dorsum](../references/body/hand.md#dorsum), [body/arm#forearm](../references/body/arm.md#forearm)
- **Basis:** handbook method
- **Words:** hand rotation reversed supination pronation backhand

## forearm-twists-like-candy

**Q:** The forearm or wrist collapses like a candy wrapper when the hand turns.

**A:** Spread the roll along the forearm. Give twist bones their share, or without them turn the forearm bone by about half of the roll and the hand by the rest. Apply the roll once: a twist bone plus a rotated parent doubles it.

- **Check:** The cuff ring stays round at full pronation.
- **More:** [body/arm#forearm](../references/body/arm.md#forearm)
- **Basis:** handbook method
- **Words:** twist bone candy wrapper roll collapse sleeve

## relaxed-fingers

**Q:** How do idle fingers look natural?

**A:** Curl them more toward the little finger and more at the tips: about 14, 18 and 22 degrees along each finger as a start, a little more for ring and little finger. Keep the thumb off the plane of the fingers. Straight fingers are for a planted palm.

- **More:** [body/hand#fingers](../references/body/hand.md#fingers), [body/hand#thumb](../references/body/hand.md#thumb)
- **Basis:** default choice
- **Words:** hand pose stiff fingers claw idle

## grip-an-object

**Q:** How do I make a hand hold something?

**A:** Place the palm against the handle, wrap the fingers until each pad touches, then oppose the thumb. Stop every finger on its own contact. Let the prop follow the hand, with one owner at a time.

- **Check:** Pad gaps near zero, no finger inside the prop, no slip during motion.
- **More:** [body/hand#fingers](../references/body/hand.md#fingers), [body/hand#thumb](../references/body/hand.md#thumb), [accessories](../references/accessories.md)
- **Basis:** handbook method
- **Words:** sword cup phone weapon hold grab prop handle

## hand-to-face

**Q:** A hand brings something to the mouth, ear or eye.

**A:** Solve from the face outward: contact point on the face, direction of the prop, grip on the prop, then hand, forearm and elbow. Bend the head a little toward the hand. Check nose, cheek and hair clearance from front and profile.

- **Check:** Contact within 1 mm on the frames that need it.
- **More:** [body/hand#worked-action--cigarette-between-index-and-middle-fingers](../references/body/hand.md#worked-action--cigarette-between-index-and-middle-fingers), [face/mouth#lips-and-corners](../references/face/mouth.md#lips-and-corners)
- **Basis:** handbook method
- **Words:** smoke drink eat phone glasses kiss food cup

## two-hands-one-prop

**Q:** Both hands hold one object and one of them slides.

**A:** Let one hand own the prop and solve the other hand to a point stored in the prop's space. Move the trunk so both reach. For a handoff keep the world pose of the prop when its parent changes.

- **Check:** The second hand stays within 1 mm of its point on the prop.
- **More:** [accessories](../references/accessories.md)
- **Basis:** handbook method
- **Words:** rifle guitar box two-handed pass handoff staff

## which-way-do-fingers-point

**Q:** Which way do the fingers point when the hand is planted?

**A:** Forward and slightly outward, 10 to 25 degrees. Turn the hand further out when it stands wide of the shoulder, because that saves the wrist from bending sideways. Hold the heading while the hand is planted.

- **Numbers:** envelope.csv wrist_ulnar_deviation
- **Check:** wrist_ulnar_deviation in range, palm heading constant during contact.
- **More:** [body/hand#palm](../references/body/hand.md#palm)
- **Basis:** measured
- **Words:** planted palm heading floor direction handstand
