# Trunk and legs | Squat, knee, foot

## squat-looks-broken

**Q:** The squat looks wrong: knees above the back, a hole or collapse behind the hip, the hem turned out.

**A:** The hip is folded past its range because the pelvis tips forward while the spine stays straight. Round the spine, lift the heels, set the hands or feet further apart, and tilt the pelvis only for what is still missing. Do this before touching weights or adding polygons.

- **Numbers:** support-poses.csv squat_hands_down; envelope.csv hip_flexion
- **Check:** hip_flexion is not OVER, and the side view shows the knees below the back.
- **More:** [body/leg#hip](../references/body/leg.md#hip), [body/core#spine-and-abdomen](../references/body/core.md#spine-and-abdomen)
- **Basis:** measured
- **Words:** crouch frog butt groin crease impossible pose sit deep

## squat-hands-on-floor

**Q:** Which angles do I start from for a deep squat with the hands on the floor?

**A:** Use the row below: a round back, heels up, hips about 110. With arms of normal length the palms land well ahead of the toes, not beside them. Solve pelvis height last, from arm reach and heel height.

- **Numbers:** support-poses.csv squat_hands_down
- **Check:** Arm reach below 97 percent, knee and ankle inside range.
- **More:** [body/leg#hip](../references/body/leg.md#hip), [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** crouch floorwork six step base numbers start values

## squat-heels-down

**Q:** The squat should stay flat-footed, but the character tips back or the ankle bends too far.

**A:** The loaded ankle runs out first. Turn the feet out, widen the stance and lean the trunk forward until the mass is over the feet. If the ankle still exceeds its loaded range, raise the hips or lift the heels.

- **Numbers:** loaded.csv ankle_dorsiflexion
- **Check:** Center of mass over the soles with the ankle in range.
- **More:** [body/leg#ankle](../references/body/leg.md#ankle), [support](../references/support.md)
- **Basis:** sourced
- **Words:** asian squat slav squat flat feet heel balance backwards

## pelvis-or-root

**Q:** Do I move the root or the pelvis?

**A:** Root for where the character is on stage, pelvis for weight shift, bob and twist. In a game clip the root stays at zero and code moves the actor.

- **Check:** Playing the clip ten times on the spot leaves the character on the spot.
- **More:** [root](../references/root.md), [body/core#pelvis](../references/body/core.md#pelvis)
- **Basis:** handbook method
- **Words:** hips translation in place travel

## spine-bends-in-one-place

**Q:** The back folds like a hinge at the waist.

**A:** Split the bend over the spine bones. Shares of 0.38, 0.34 and 0.28 from the lowest to the highest bone work on a three-bone spine, and the neck adds a little. Twist and side bend use the same split.

- **Numbers:** blocking.csv trunk_flexion_total
- **Check:** No single spine bone carries more than half of the bend.
- **More:** [body/core#spine-and-abdomen](../references/body/core.md#spine-and-abdomen), [pose](../references/pose.md)
- **Basis:** measured
- **Words:** spine distribution waist sharp hunch

## trunk-moves-as-a-block

**Q:** The torso moves like a block of wood.

**A:** Turn the chest against the pelvis. If the pelvis turns 18 degrees to one side, turn the chest about as much back, and add a few degrees of side bend toward the loaded leg. Let the head keep its own target.

- **Numbers:** blocking.csv trunk_twist_total; blocking.csv trunk_side_total
- **Check:** From above, shoulder line and hip line cross.
- **More:** [body/core#rib-cage-and-chest](../references/body/core.md#rib-cage-and-chest)
- **Basis:** measured
- **Words:** stiff rigid contrapposto counter rotation twist sway dance

## weight-on-one-leg

**Q:** How do I show that the weight is on one leg?

**A:** Move the pelvis over that foot, let it drop on the free side, straighten the loaded knee more than the free one and tilt the shoulders the other way. Move the pelvis before the free foot leaves the floor.

- **Check:** The center of mass projects into the loaded sole when the other foot lifts.
- **More:** [body/core#pelvis](../references/body/core.md#pelvis), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** contrapposto idle stand lean shift

## kick-from-the-floor

**Q:** The character is on hands and one foot. Where can the free leg go?

**A:** Back and diagonally out. With the pelvis tipped steeply the hanging leg already points backward, so a back kick costs little, a sideways kick runs out of abduction and a forward kick runs out of flexion. For a forward leg, sit the pelvis back first.

- **Numbers:** envelope.csv hip_abduction; envelope.csv hip_flexion
- **Check:** Hip rows of the free leg stay in range at full extension.
- **More:** [body/leg#hip](../references/body/leg.md#hip)
- **Basis:** measured
- **Words:** footwork sweep coffee grinder leg direction breakdance

## knee-flips

**Q:** The knee or elbow jumps to the other side for one frame.

**A:** The pole direction has become nearly parallel to the limb. Define the pole in the pelvis frame for legs and in the chest frame for arms, so it travels with the body, and turn between two poles as a rotation, not by blending points. When the limb is straight keep the last bend plane.

- **Check:** No joint turns more than its neighbors in time by a factor of two. A flip shows as 100 to 180 degrees in one frame.
- **More:** [body/leg#knee](../references/body/leg.md#knee), [body/arm#elbow](../references/body/arm.md#elbow), [body/frame](../references/body/frame.md)
- **Basis:** measured
- **Words:** pop flick snap teleport pole vector ik sudden jump twist bends backwards wrong side leg arm moment

## knee-points-wrong-way

**Q:** Which way should the knee point?

**A:** Along the foot. Turn the whole leg at the hip and let the kneecap and toes follow the same line, within the measured turnout. In a crouch the knees open a little outward to make room for the trunk.

- **Numbers:** envelope.csv hip_outward_rotation
- **Check:** Seen from the front, the knee stays over the foot line under load.
- **More:** [body/leg#knee](../references/body/leg.md#knee), [body/leg#thigh](../references/body/leg.md#thigh)
- **Basis:** handbook method
- **Words:** knock-kneed valgus bowlegged caving inward direction

## leg-snaps-straight

**Q:** The leg locks or snaps when it straightens.

**A:** The IK target is out of reach. Cap the reach at 99.7 percent of the limb length and move the pelvis toward the foot by what is missing. Do not hide the gap by stretching.

- **Check:** Reach residual is zero on every planted frame.
- **More:** [limits](../references/limits.md), [body/leg#leg](../references/body/leg.md#leg)
- **Basis:** measured
- **Words:** hyperextend lock knee pop ik reach stretched

## foot-slides

**Q:** The planted foot slides.

**A:** Store the contact point once at touchdown and solve the leg to it on every frame until release. Pivot about the ball, not the ankle, when the heel lifts. Recheck after smoothing and export, because both move feet.

- **Check:** Drift of the contact vertex below 1 mm, measured after the runtime applies motion.
- **More:** [support](../references/support.md), [body/foot#sole-and-heel](../references/body/foot.md#sole-and-heel)
- **Basis:** measured
- **Words:** skating sliding drift moonwalk ice plant

## foot-sinks-or-floats

**Q:** The foot sinks into the floor or hovers above it.

**A:** Evaluate the skinned sole, take the lowest vertex and correct the ankle by that height. Repeat two or three times, since the leg changes when the ankle moves. Lift the free foot by at least 5 mm.

- **Check:** The lowest shoe vertex is between 0 and 1 mm on planted frames.
- **More:** [body/foot#sole-and-heel](../references/body/foot.md#sole-and-heel), [body/foot#instep-and-arch](../references/body/foot.md#instep-and-arch)
- **Basis:** measured
- **Words:** penetration ground clip gap hover height

## heel-lift

**Q:** When does the heel leave the floor?

**A:** When the shin leans further than the loaded ankle allows. Lift by the excess, turning the foot about the ball, and let the toes stay flat. Use a soft limit so the lift starts gradually.

- **Numbers:** loaded.csv ankle_dorsiflexion; envelope.csv toe_extension
- **Check:** Ankle and toe rows stay in range during the whole descent.
- **More:** [body/foot#forefoot-and-toes](../references/body/foot.md#forefoot-and-toes), [body/leg#ankle](../references/body/leg.md#ankle)
- **Basis:** measured
- **Words:** tiptoe heels up ball of foot ankle dorsiflexion raise come off squat

## foot-points-backward

**Q:** The foot is turned the wrong way, or its heading jumps around.

**A:** Compare heel to ball with the intended direction on the floor. An error near 180 comes from mapping, so fix the earliest wrong transform and not the foot key. When the foot stands on its toes heel to ball has no heading, so use the foot's sideways axis instead.

- **Check:** Heading error under tolerance on every planted frame.
- **More:** [body/foot#half-turn-diagnostic](../references/body/foot.md#half-turn-diagnostic), [body/foot#foot](../references/body/foot.md#foot), [body/leg#shin-and-calf](../references/body/leg.md#shin-and-calf)
- **Basis:** measured
- **Words:** reversed rotated 180 foot direction heading

## legs-pass-through-each-other

**Q:** The legs pass through each other in a cross step or sweep.

**A:** Send the moving foot around the standing ankle, in front or behind, with a lifted path, and shift the pelvis about 4 cm away from the moving leg. Check shin against shin and thigh against shin with capsules between keys, not only on keys.

- **Check:** No capsule overlap deeper than 5 mm on any frame.
- **More:** [body/leg#thigh](../references/body/leg.md#thigh), [limits](../references/limits.md)
- **Basis:** measured
- **Words:** cross step intersect collision clipping sweep

## standing-looks-crouched

**Q:** The neutral stance looks half-seated.

**A:** The pelvis is too low. Raise it until the knees keep 5 to 15 degrees of bend, and take the dance bounce from there, not from a lower base.

- **Check:** Knee flexion of the idle frame.
- **More:** [body/leg#leg](../references/body/leg.md#leg)
- **Basis:** default choice
- **Words:** idle stance bent knees low hips

## toes-stay-stiff

**Q:** The shoe bends at the ankle but the front of the foot stays rigid.

**A:** Turn the toe bone by the same angle the foot pitches so that the toes stay flat, up to the toe range. If the sole is stiff by design, pivot at its front edge and leave the toes alone.

- **Numbers:** envelope.csv toe_extension
- **More:** [body/foot#forefoot-and-toes](../references/body/foot.md#forefoot-and-toes)
- **Basis:** measured
- **Words:** toe roll ball bend shoe
