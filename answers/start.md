# Starting | What to settle before the first key

## which-level

**Q:** Do I need a still pose, a playable clip or a physical simulation?

**A:** Take the lowest level the viewer can tell apart from the next. A single image is level I. Anything that plays, loops or goes into an engine is level II. Level III is for visible contact between skin, cloth and armor that was asked for. Say the level in one line and start.

- **Check:** The report names the level.
- **More:** [pose](../references/pose.md), [root](../references/root.md), [simulation](../references/simulation.md)
- **Basis:** handbook method
- **Words:** scope quality game render cost I II III

## request-is-vague

**Q:** The user only says it looks wrong, strange or unnatural. What is the defect?

**A:** Render the moment they mean from the front, side and rear, run the audit on those frames and state the defect in one sentence before editing. People point near the cause, not at it. A strange squat was a hip out of range, and a strange descent was a hand that stayed planted. Ask only if neither pictures nor numbers show anything.

- **Check:** You can name the joint, the frame and the cause.
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip)
- **Basis:** measured
- **Words:** weird unnatural off broken ugly complaint feedback

## no-model-given

**Q:** The user gave no character. What do I animate?

**A:** Use a CC0 VRoid sample and say so. Links and checksums are in examples/tap/NOTES.md (male) and examples/squat/NOTES.md (female). Map bones by function so the user's own model can replace it later.

- **Check:** The license is read from the file's metadata, not assumed.
- **More:** [asset](../references/asset.md)
- **Basis:** measured
- **Words:** avatar character missing sample free vroid

## no-tempo-or-length

**Q:** No tempo, length or frame rate was given. What do I choose?

**A:** Take 120 BPM, 30 fps and a loop of whole bars, which gives 15 frames per beat. Eight counts last 4 seconds, forty counts 20 seconds. Name the choice in the reply.

- **Numbers:** playback.csv 30
- **Check:** Every accent lands on a whole frame.
- **Basis:** default choice
- **Words:** default bpm fps duration seconds unspecified music

## ask-or-decide

**Q:** Should I ask the user or decide myself?

**A:** Decide everything that is cheap to change: tempo, camera, timing, order of moves. Ask when a wrong guess throws work away: which character, which engine or file format, whether the original may be edited. Put all questions in one message and keep working on what does not depend on them.

- **Check:** No question asks something the request or the file already answers.
- **Basis:** default choice
- **Words:** clarify question permission unclear assume

## which-number-wins

**Q:** Two sources give different limits for the same joint. Which one counts?

**A:** The character's own calibrated limit first, then envelope.csv, then blocking.csv as a comfortable start. Do not average them. blocking.csv says what usually looks relaxed, envelope.csv says where a typical body ends. If the brief states sex and age, passive.csv has the means per group.

- **Numbers:** blocking.csv hip_flexion; envelope.csv hip_flexion; passive.csv hip_flexion
- **More:** [limits#audit-the-clip](../references/limits.md#audit-the-clip)
- **Basis:** handbook method
- **Words:** conflict range priority table

## move-i-half-know

**Q:** The user names a move I only half know. How do I build it?

**A:** Write it as a list of supports first: at each beat, which body parts carry the weight. Then place the trunk over them, then the free limbs. If you cannot write the support list, look the move up before posing. Angles come last.

- **Numbers:** support-poses.csv
- **Check:** Every beat has at least one support or is a planned flight.
- **More:** [support#weight-on-hands-or-head](../references/support.md#weight-on-hands-or-head)
- **Basis:** measured
- **Words:** choreography breakdance martial arts trick gymnastics unknown technique

## no-reference

**Q:** There is no video or mocap reference. Where do the numbers come from?

**A:** Start from support-poses.csv for loaded poses, stride.csv for travel and blocking.csv for the rest, then audit. Label the motion as invented, not observed.

- **Numbers:** support-poses.csv; stride.csv; blocking.csv
- **More:** [limits#blocking-ranges](../references/limits.md#blocking-ranges)
- **Basis:** handbook method
- **Words:** footage mocap source from scratch

## stylized-or-real

**Q:** The character is anime or cartoon. Which rules may I bend?

**A:** Bend timing, silhouette, held poses and proportions. Keep contacts, bend directions and joint limits, because those are what reads as broken. Refit reach and clearance around a large head, hands or shoes.

- **Check:** Contacts and the audit pass with the stylized timing in place.
- **More:** [style](../references/style.md)
- **Basis:** handbook method
- **Words:** anime toon exaggeration stepped realism

## may-i-edit-the-source

**Q:** May I change the user's model file?

**A:** Work on a copy, record what you changed, and hand back a new file name. Keep bind matrices, bone names and hierarchy as they are unless the task is about them.

- **Check:** The original file has the same checksum as before.
- **More:** [asset](../references/asset.md)
- **Basis:** handbook method
- **Words:** overwrite original safe copy
