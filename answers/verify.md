# Checking and finishing

## how-do-i-know-it-is-right

**Q:** How do I know the motion is right?

**A:** Three separate looks. The audit for every joint, contact and balance numbers for what touches the floor, and your own eyes on the worst frames from the side and rear. Each one misses what another catches.

- **Check:** All three were done on the final file, not on an earlier version.
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip), [pose#inspect-the-result](../references/pose.md#inspect-the-result)
- **Basis:** measured
- **Words:** validate quality done correct test finish

## which-frames-to-look-at

**Q:** Which frames and views do I check?

**A:** A contact sheet of about 48 evenly spaced frames, then every frame the audit names, then all frames of every support change. Always include the rear and the side: a broken hip or shoulder hides from the front camera. Finish with close-ups of hands, feet and crease.

- **More:** [pose#inspect-the-result](../references/pose.md#inspect-the-result)
- **Basis:** measured
- **Words:** preview render contact sheet angles camera

## numbers-fine-eye-says-no

**Q:** The numbers are fine, but it still looks wrong, to me or to the user.

**A:** Believe the eye and look for the joint or pair that is not measured. Twice in one project the user saw a defect that every check had passed: the hip and then the shoulder rotation were simply not on the list. Measure it, fix it, and add the check.

- **Check:** The new check fails on the old version and passes on the new one.
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip)
- **Basis:** measured
- **Words:** still wrong passes checks user complains metric

## audit-says-over

**Q:** The audit says OVER, but the pose looks good.

**A:** Check the reference first: does its protocol fit, is the limb loaded, is it a trained performer? If so, pass an override with the reason. If not, the pose is wrong and the camera hides it.

- **Numbers:** envelope.csv; loaded.csv
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip)
- **Basis:** handbook method
- **Words:** false alarm exceed limit override exception

## suspicious-number

**Q:** A measurement says something surprising. Is it the motion or the measurement?

**A:** Test the measurement on poses with a known answer: rest pose, one joint at 90 degrees, left mirrored to right. Angles split into axes inflate near their poles, for example hip flexion while the knees are wide open. Do not report or fix anything before the measurement passes.

- **Check:** Known poses give known values on both sides.
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip), [body/frame](../references/body/frame.md)
- **Basis:** measured
- **Words:** wrong angle euler gimbal artifact metric calibrate false

## what-did-i-not-check

**Q:** What did I forget to check?

**A:** Read the NOT MEASURED lines, then ask for each moving part: range, contact, collision, balance, speed, loop, export. Name every item that was not checked in the report. An unnamed gap looks like a pass.

- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip), [body/frame](../references/body/frame.md)
- **Basis:** measured
- **Words:** gap missing coverage unmeasured forgot

## fix-broke-something

**Q:** My fix broke something else.

**A:** Rerun every check over the whole clip after each fix, not only the one that failed. Change one cause at a time and keep the last good version, so a trade can be undone.

- **Check:** The table of checks for the old and the new version, side by side.
- **Basis:** measured
- **Words:** regression side effect worse again

## when-to-stop

**Q:** When is it good enough?

**A:** When the audit has no unexplained OVER, contacts hold within a millimeter or two, the loop closes and nothing catches the eye at normal speed. Remaining errors that only a ruler finds go into the report and not into another round.

- **Basis:** default choice
- **Words:** finish iterate polish perfect done tolerance

## compare-two-versions

**Q:** How do I compare two versions or two tools fairly?

**A:** Same model, brief, camera and length, and nobody sees the other version while working. Measure both with the same script and show them side by side. One pair shows a difference, not a cause.

- **More:** [integration](../references/integration.md)
- **Basis:** handbook method
- **Words:** a/b test benchmark with without evaluation

## render-without-software

**Q:** There is no Blender or graphics card. How do I see anything?

**A:** code/vrm_preview.py draws the avatar with textures through EGL on the processor and writes contact sheets and frames. For joints only, a stick figure from the bone positions is enough.

- **Check:** The picture shows the final evaluated mesh, not the solver's plan.
- **More:** [integration](../references/integration.md)
- **Basis:** measured
- **Words:** preview headless opengl no gpu image video ffmpeg

## keep-the-scripts

**Q:** What do I have to save besides the result?

**A:** The script that makes the motion, the motion data and the check results. Without the script each later wish starts from zero, and workspaces do get wiped.

- **Check:** A clean folder reproduces the delivered file.
- **Basis:** measured
- **Words:** reproduce lost files source backup session

## how-to-report

**Q:** What do I tell the user at the end?

**A:** First what they get, then what was checked with the worst value, then what is still imperfect, then one next step. Say which numbers are measured, which come from a source and which are taste.

- **More:** [face/sources](../references/face/sources.md)
- **Basis:** handbook method
- **Words:** summary answer final message communicate

## number-is-missing

**Q:** The tables have no number for what I need.

**A:** Look for a measured source, note group and protocol, and add a row with its source key. If nothing turns up, pick a value, mark it as a choice and keep it out of envelope.csv.

- **Check:** The key is explained in limits.md.
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip)
- **Basis:** handbook method
- **Words:** missing data no value source research

## answer-is-missing

**Q:** My question is not in this library.

**A:** Solve it with the references, then add the entry in the same form: question, answer, check, basis. If you cannot edit the skill, put the question and the answer into your report so that the owner can add it.

- **More:** [body/frame](../references/body/frame.md)
- **Basis:** handbook method
- **Words:** not found unknown new question extend
