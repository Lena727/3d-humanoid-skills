# Level II | Contact and balance

- Mark heel strike, load transfer, midstance, toe-off and swing. Capture the contacting patch in support-local coordinates. Each tick transform it back using the current support transform, then adjust the local pelvis offset and solve leg rotations against the predicted actor pose. Pivot from heel to forefoot, release on lift and clear obstacles during swing. Apply the same rule to hands on rails and seated contacts.
- Match playback to travel. For stride length L per full cycle and speed v, use cycles per second = abs(v)/L for L > 0. Transition to idle at rest. Shorten or replan steps when contact is unreachable. Measure drift after applying controller motion. A stationary in-place preview alone cannot verify planting.
- Estimate center of mass as sum(m_i * position_i)/sum(m_i). For quiet unsupported standing on level ground, keep its gravity projection within the support polygon. Include props and load-bearing contacts. For running, leaning, jumping or falling, check momentum, contact forces, friction, takeoff and recovery. Allow genuine flight phases and documented fictional forces.

Use support-relative speed along travel. On a moving platform cache inverse(platform_at_plant) * patch_world. Reconstruct platform_now * cached_patch each tick including rotation. Compare with the evaluated foot patch after IK. If reach fails, shift the pelvis within limits and recheck all planted contacts. If still infeasible, schedule release and replant or report the residual. Keep the original anchor while planted. Preserve fractional playback phase across speed changes.

## Weight on hands or head

Build inverted and floor poses from the support upward. Fix the palms, crown or forearms first, then the trunk over them, then the legs.

- **Place.** In a tripod headstand set the palms in front of the face so that the three contacts form a triangle, upper arms near horizontal and forearms near vertical. Beside the ears the elbows splay and the shoulders over-rotate. Start from tripod_headstand in tables/support-poses.csv. Those rows were solved on one VRoid body with this workflow. They are a starting pose, not anatomical data.
- **Load.** A flat palm under a vertical forearm needs 90° of wrist extension. If the wrist runs out, shift the hand away from the shoulder or carry the load on fingers or fist. Stop the shoulder before it travels past the fingertips.
- **Transfer.** Treat entry and exit as a sequence of supports. Plant the new contact, move the weight, release the old one. Play a tested entry backwards as the first draft of an exit. Moving the trunk while a hand stays in its old, wide position is the usual way to break a shoulder on the way down.
- **Hold.** Keep the center of mass over the contact polygon during a hold and measure it against the deformed contact patches. Hair, hood and cuffs need floor contact as well.
- **Spin.** With little friction angular momentum stays roughly constant, so rate follows 1/I. Compute I about the spin axis from segment masses. Drawing the legs in should speed the turn up without a separate key.
