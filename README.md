# Pose 3D Humanoids

A library for AI agents that pose, animate and debug rigged 3D characters. Every entry reads "what to do if X", with one answer, the current number and a way to check it. The agent names the job, reads the questions that belong to it before the first key, and looks up the rest while working.

```sh
python3 code/ask.py --task jump climb                     # all questions of the job, answered, in working order
python3 code/ask.py knee jumps to the other side          # one problem, one answer
```

**171 questions** in [the index](answers/INDEX.md): rigs and axes, legs, arms, balance, floor work, jumps, climbing, rhythm, clothing, faces, physics, creatures, export and checking.

## "Make an animation of jumping and climbing"

One request, one plan written from the library's answers, solved and checked by its own tools. No motion capture and no 3D program.

![Contact sheet. The character crouches, jumps to a hold, climbs a wall and stands up on top.](examples/climb/climb.webp)

[Watch MP4](examples/climb/climb.mp4) · [Plan, measurements and what is still imperfect](examples/climb/NOTES.md)

## A deep squat and a lighter · with and without the skill

Two independent agents animated an adult woman settling into a squat, lighting a cigarette and exhaling. **A** worked without the skill. **B** used it. Both used the same **VRoid HairSample_Female** base, adidas tracksuit and camera. Each agent controlled the hands, face and props.

![Side-by-side animation. Both characters squat, then a close-up shows the cigarette and lighter meeting before the exhale.](examples/squat/squat.webp)

Watch the lighter at **2.75 seconds**. A ignites it while still moving into position. B lines it up first. Both keep their ankles planted.

**AI session** · GPT-6.3 Astra (conversation label, individual model IDs unavailable) · **Reasoning** · Medium for both · **Clip** · 6 seconds at 24 fps, silent

[Watch MP4](examples/squat/squat.mp4) · [Scripts, contact measurements and replay instructions](examples/squat/NOTES.md)

<details>
<summary>Earlier comparison · VRoid tap dance</summary>

## Tap dance · with and without the skill

Two independent agents animated the same **VRoid HairSample_Male** rig. Both used the same camera and a silent eight-count loop at 120 BPM (4 seconds, 30 fps). The session label was **GPT-6.3 Astra** with **medium** reasoning set for both agents. Separate agent model IDs were unavailable.

![Synchronized tap dance with full-body and close-up views. A on the left dances without the skill. B on the right uses it.](examples/tap/tap.webp)

Watch the last two beats. **A** kicks forward while **B** taps sideways and closes with a stomp. Each agent chose its own choreography, so this single run illustrates the difference without establishing a winner.

[Play or download MP4](examples/tap/tap.mp4) · [Motion scripts, measurements and replay instructions](examples/tap/NOTES.md)

</details>

## Why use it?

- **Catch subtle pose errors.** Check which way a palm faces, whether a knee bends correctly, and where a foot should stay planted.
- **Match the work to the shot.** Choose a static pose, a game-ready motion workflow, or detailed simulation of skin, clothing, and gear.
- **Adapt to the character.** Use different rules for anime faces, realistic expressions, animal-like legs, and mechanical limbs on the same rig.
- **Audit the whole clip.** [One command](code/pose_audit.py) checks every joint on every frame against published ranges, names the worst frame and lists what it could not measure.
- **Reuse the math.** Get [reference tables](tables/) and [code](code/) for joint limits, reach, and stride timing in JavaScript, TypeScript, Python, C#, and C++.

## Try it

Point your agent to [SKILL.md](SKILL.md) and give it the rig and animation clip.

> Fix the foot slide in this walk cycle. Keep world movement in code and measure how far each planted foot drifts before and after the fix.

## How it is built

| Part | Holds |
|---|---|
| [SKILL.md](SKILL.md) | The way in: name the job, read its questions, build, check |
| [answers](answers/INDEX.md) | Question, answer, number, check and the basis of each claim |
| [tables](tables/) | Every number, with its source. Change a row and all answers and tools follow |
| [references](references/) | Longer guides behind the answers |
| [code](code/) | Search, joint audit, and for VRM avatars a motion solver, preview and VRMA export |

To add an answer copy the form of any entry in [answers](answers/), then run `python3 code/ask.py --index` and the tests. The tests fail when a number, link or guide section is orphaned.

## Check a clip

```sh
python3 code/pose_audit.py --vrm actor.vrm motion.json
```

Any rig works through exported world transforms. The solver, preview and export are for VRM 0 and VRM 1.0 files and need numpy, scipy, pillow and moderngl. The format is described at the top of [the script](code/pose_audit.py), and [limits.md](references/limits.md#audit-the-clip) explains the result and where each range comes from. Search and audit need Python 3.8 or newer and no packages. Run the tests with `python3 -m unittest discover tests`.

## License

[CC0 1.0](LICENSE). Use, change and sell it without asking or crediting. Linked papers, downloaded VRoid models and brand names shown in the example renders belong to their owners.
