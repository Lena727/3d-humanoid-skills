# Pose 3D Humanoids

An AI skill that guides coding agents through posing, animating, and debugging rigged 3D characters. Start with a character and a shot, or describe a specific problem like a foot sliding during a turn.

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

[SKILL.md](SKILL.md) is a short router. It sends the agent to the one or two guides in [references](references/) that fit the task, and those point to the numbers in [tables](tables/). Change a number in one CSV and both the guides and the audit follow it.

## Check a clip

```sh
python3 code/pose_audit.py --vrm actor.vrm motion.json
```

Any rig works through exported world transforms. The format is described at the top of [the script](code/pose_audit.py), and [limits.md](references/limits.md#audit-the-clip) explains the result and where each range comes from. Python 3.8 or newer, no packages. Run the tests with `python3 -m unittest discover tests`.

## License

[CC0 1.0](LICENSE). Use, change and sell it without asking or crediting. Linked papers, downloaded VRoid models and brand names shown in the example renders belong to their owners.
