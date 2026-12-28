# Balance and floor work | Weight, headstand, freeze

## is-it-balanced

**Q:** Is this pose balanced?

**A:** Compute the center of mass from segment masses and project it down. For a hold it has to fall inside the outline of everything that carries weight, taken from the deformed contact patches. While the body moves fast this test does not apply. Use the vertical acceleration check instead.

- **Numbers:** segment-mass.csv
- **Check:** Distance outside the outline is zero for the whole hold.
- **More:** [support](../references/support.md)
- **Basis:** measured
- **Words:** falls over tipping stable center of gravity com lean

## where-is-the-center-of-mass

**Q:** How do I compute the center of mass without a physics engine?

**A:** Sum the segment masses in segment-mass.csv times their positions along each bone, divide by the sum. Split the trunk over hips, spine and chest. Add held props with their own mass. Fractions are good enough, the total weight cancels out.

- **Numbers:** segment-mass.csv trunk; segment-mass.csv thigh
- **Check:** The rest pose gives a point near the pelvis, a little in front of the spine line or on it.
- **More:** [support](../references/support.md), [loads](../references/loads.md)
- **Basis:** sourced
- **Words:** com gravity mass weight segment fraction

## lift-a-foot-without-falling

**Q:** The character lifts a foot or hand and visibly should fall.

**A:** Shift the mass first, lift second. Move the pelvis over the remaining supports in the frames before release, then unload. With three supports keep the mass inside their triangle before the fourth leaves.

- **Check:** The center of mass is already inside the new outline on the release frame.
- **More:** [support](../references/support.md), [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** handbook method
- **Words:** step unload shift anticipation support change

## headstand-setup

**Q:** How do I set up a headstand or tripod?

**A:** Put the palms on the floor in front of the face so head and hands form a triangle, upper arms near horizontal, forearms near vertical. Hands beside the ears push the elbows out and wring the shoulders. Anchor the crown, then balance the trunk over the triangle, then place the legs.

- **Numbers:** support-poses.csv tripod_headstand
- **Check:** Mass inside the triangle, arm rows in range, hair and head at or above the floor.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** headspin handstand inverted upside down tripod

## headstand-exit

**Q:** How does the character get down from a headstand, handstand or freeze?

**A:** Play the tested entry backwards as a first draft. Return to a stable three-point support, replant every hand that stands wide, then tip the pelvis and bring the feet down. Do not tip while a hand is still in its old place.

- **Check:** Shoulder rotation and forearm-thigh clearance over the whole exit.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** come down descend leave inverted dismount

## legs-into-inversion

**Q:** How do the feet leave the floor on the way into an inverted pose?

**A:** Move the pelvis over the hands first until the feet are light, then lift them with bent knees through a path in front of the trunk, then open the legs. Lift the feet before the pelvis moves out of their reach, or the legs snap.

- **Check:** Leg reach residual zero until release, hip in range during the tuck.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head), [body/leg#hip](../references/body/leg.md#hip)
- **Basis:** measured
- **Words:** kick up entry handstand headstand feet

## freeze-on-one-hand

**Q:** How do I hold a freeze or a one-hand pose?

**A:** Head and one hand carry the body, so lean the trunk toward that hand until the mass lies between the two. Use the legs as counterweights, one bent, one long. Hold for at least one beat, and longer on an accent.

- **Numbers:** support-poses.csv head_and_hand_freeze_support_side
- **Check:** Mass between the contacts, support arm in range.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** breakdance baby freeze chair airflare balance hand

## spin-speed

**Q:** How fast should a spin be, and how do I make it look physical?

**A:** Keep angular momentum nearly constant: rate = L / I. Compute I about the spin axis from segment masses on every frame and let the rate follow. Legs drawn in then speed the turn up without a key. Friction takes off a few percent per beat. Around 1.5 turns per second at the peak is lively and still readable at 30 fps.

- **Numbers:** segment-mass.csv
- **Check:** Rate times I changes smoothly, without steps.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head), [loads](../references/loads.md)
- **Basis:** measured
- **Words:** headspin head spin pirouette rotation rpm velocity turns angular momentum breakdance

## head-sinks-into-floor

**Q:** The head or hair goes through the floor.

**A:** Anchor the head by its lowest skinned vertices, face and hair cap together, not by the head bone. For loose strands add a floor plane to the hair physics.

- **Check:** The lowest vertex of every mesh, hair included, on every frame.
- **More:** [accessories](../references/accessories.md), [body/core#neck-and-head](../references/body/core.md#neck-and-head)
- **Basis:** measured
- **Words:** hair clip ground penetration crown

## sit-down

**Q:** How does a character sit down on a chair or the floor?

**A:** Lean the trunk forward so the mass stays over the feet, send the pelvis back and down, touch, then lean back. Until contact the feet carry everything. After contact fix the pelvis to the seat and let the legs relax.

- **Numbers:** blocking.csv hip_flexion; blocking.csv knee_flexion
- **Check:** Mass over the feet until the seat takes over, no drift of the pelvis afterwards.
- **More:** [body/leg#hip](../references/body/leg.md#hip), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** sitting chair seat bench stand up getting up

## get-up-from-the-floor

**Q:** How does a character stand up from lying or kneeling?

**A:** Go through supports, not through angles: side, forearm, hand and knee, one foot planted, both feet, stand. Every stage must hold as a still pose. The free hand often pushes on the front knee.

- **Check:** Each stage passes the balance check on its own.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** handbook method
- **Words:** stand up lying kneel prone supine rise ground

## carry-something-heavy

**Q:** How do I show weight in the hands?

**A:** Move the mass: add the object to the center of mass and lean the body against it, bend knees and hips, keep the object close, take shorter and slower steps. Arms hang long under load, and starts and stops take more frames.

- **Check:** Balance holds with the object's mass included.
- **More:** [loads](../references/loads.md), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** heavy box lift backpack load strain

## push-or-pull

**Q:** The character pushes or pulls something, and it looks like mime.

**A:** Lean the body so that the line from the feet to the hands points along the force, lower the pelvis, and set the rear foot far back for a push or the front foot forward for a pull. Move the object only while a foot is planted.

- **Check:** Hands do not slide on the object, and the lean grows before the object moves.
- **More:** [loads](../references/loads.md), [support](../references/support.md)
- **Basis:** handbook method
- **Words:** door cart rope drag shove force
