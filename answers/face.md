# Face | Eyes, mouth, expression

## which-expression

**Q:** Which expression fits the scene?

**A:** Decide what the character looks at and what changes for them, then pick visible actions and not an emotion name. One region leads, the others follow. A strong face on a strong pose is enough once per phrase.

- **Numbers:** face-actions.csv
- **Check:** Eyes only and mouth only both read as intended with the sound off.
- **More:** [face/expression#direct-a-performance](../references/face/expression.md#direct-a-performance), [face/expression#forehead-and-brows](../references/face/expression.md#forehead-and-brows)
- **Basis:** handbook method
- **Words:** emotion smile angry sad acting feeling brows

## when-to-blink

**Q:** When and how fast does the character blink?

**A:** Blink on changes: a new gaze target, the end of a thought, a landing. Close quickly, open slower, for example 2 frames down and 5 up at 30 fps. Irregular gaps of 2 to 6 seconds look alive, a fixed interval does not.

- **Numbers:** face-actions.csv AU45
- **Check:** Full closure is reached, no sliver of white.
- **More:** [face/eyes#time-the-look](../references/face/eyes.md#time-the-look), [face/eyes#lid-margins-lashes-and-tear-line](../references/face/eyes.md#lid-margins-lashes-and-tear-line)
- **Basis:** default choice
- **Words:** blinking eyelid timing

## eyes-look-dead

**Q:** The eyes stare or look in two directions.

**A:** Aim each eye at the same point in space from its own pivot, so near targets converge. Hold a target, then move quickly to the next one. No random jitter. When eyes reach their limit the head takes over.

- **Check:** Aim error per eye toward the target.
- **More:** [face/eyes#globe-and-visual-axis](../references/face/eyes.md#globe-and-visual-axis), [face/eyes#iris-pupil-and-highlights](../references/face/eyes.md#iris-pupil-and-highlights), [face/eyes#test](../references/face/eyes.md#test)
- **Basis:** handbook method
- **Words:** gaze cross-eyed wall-eyed stare iris pupil

## lip-sync

**Q:** How do I start lip sync?

**A:** Get the timing from the audio, mark lip closures first (p b m), then teeth on lip (f v), then the stressed vowels. Everything between is a transition. Jaw and lips are separate channels. Fewer clear shapes beat one shape per letter.

- **Numbers:** speech.csv
- **Check:** Muted playback shows every closure on time.
- **More:** [face/speech](../references/face/speech.md)
- **Basis:** handbook method
- **Words:** speech talk mouth phoneme viseme dialogue voice

## mouth-does-not-close

**Q:** The lips do not meet, or teeth show through.

**A:** Close the lips against a shared seam from corner to corner and let the jaw stay partly open behind it. Upper teeth belong to the skull, lower teeth to the jaw. Suppress only the opening shape during the seal, and keep the smile.

- **Check:** Samples at the center and both sides of the lips.
- **More:** [face/mouth#lips-and-corners](../references/face/mouth.md#lips-and-corners), [face/mouth#mandible-and-teeth](../references/face/mouth.md#mandible-and-teeth), [face/mouth#tongue-and-cavity](../references/face/mouth.md#tongue-and-cavity)
- **Basis:** handbook method
- **Words:** seal gap tongue teeth jaw open

## smile-closes-the-eyes

**Q:** Combined expressions break the face, for example smile plus blink.

**A:** Two shapes move the same vertices. Test each alone, both at half and both full, then store a correction that fades in only when both are on. In VRM 1.0 use the override settings of the expression.

- **Check:** Half and full combination look like one face.
- **More:** [face/rig#inventory-and-calibrate](../references/face/rig.md#inventory-and-calibrate), [face/expression#cheeks-and-lower-lids](../references/face/expression.md#cheeks-and-lower-lids), [face/expression#corners-chin-and-tension](../references/face/expression.md#corners-chin-and-tension)
- **Basis:** handbook method
- **Words:** blendshape morph combination corrective override conflict

## face-wrong-from-the-side

**Q:** An anime face looks right from the front and wrong from the side.

**A:** It was drawn for one view. Compare front, three-quarter and profile with the model sheet and correct mouth, nose mark and far eye per view with small shapes that depend on the head to camera angle. Keep the base usable from any angle.

- **Check:** A slow turn without jumps.
- **More:** [face/anime#design-the-required-views](../references/face/anime.md#design-the-required-views), [face/anime#build-and-evaluate](../references/face/anime.md#build-and-evaluate), [face/nose#anime-variant](../references/face/nose.md#anime-variant), [face/mouth#graphic-mouths](../references/face/mouth.md#graphic-mouths)
- **Basis:** handbook method
- **Words:** profile three-quarter toon 2d nose mouth

## no-face-controls

**Q:** The model has no blend shapes or face bones.

**A:** Say so, use head, neck and eyes for acting, and offer to build shapes as a separate job. If eye bones exist, gaze alone carries a lot.

- **More:** [face/rig](../references/face/rig.md), [face/rig#deliver-by-level](../references/face/rig.md#deliver-by-level)
- **Basis:** handbook method
- **Words:** missing morph targets expression none

## face-shadow-flickers

**Q:** The shadow on an anime face flickers or cuts across it.

**A:** The normals of the face are too detailed for toon light. Use smoothed or authored normals or a shadow mask keyed to the light direction in head space, and give it a stable answer when the light is straight above.

- **Check:** Light sweep with the head fixed, head turn with the light fixed.
- **More:** [face/anime#isolate-artifacts](../references/face/anime.md#isolate-artifacts), [face/anime#build-and-evaluate](../references/face/anime.md#build-and-evaluate)
- **Basis:** handbook method
- **Words:** toon shading cel lighting shadow terminator

## makeup-moves

**Q:** Makeup or face paint slides or breaks when the face moves.

**A:** Bind each layer to the part it sits on: liner to the lash line, shadow to the upper lid, blush to the cheek, lipstick to the lip border. Check it on a blink, a wink, a smile and a wide vowel.

- **Check:** The same mark on the same skin point through the expressions.
- **More:** [face/makeup#build-the-stack](../references/face/makeup.md#build-the-stack), [face/makeup#anime-close-up--winged-liner-and-blush-through-a-wink](../references/face/makeup.md#anime-close-up--winged-liner-and-blush-through-a-wink)
- **Basis:** handbook method
- **Words:** cosmetics eyeliner lipstick blush tattoo texture

## nose-in-expressions

**Q:** Does the nose move?

**A:** A little: wings lift with the upper lip, the root wrinkles with a frown or disgust, the tip follows softly. The bridge stays with the skull. Do not scale the nose for breathing.

- **Numbers:** face-actions.csv AU9; face-actions.csv AU38
- **More:** [face/nose#bridge-and-root](../references/face/nose.md#bridge-and-root), [face/nose#tip-columella-and-wings](../references/face/nose.md#tip-columella-and-wings), [face/nose#apertures-and-nearby-contact](../references/face/nose.md#apertures-and-nearby-contact)
- **Basis:** handbook method
- **Words:** nostril sneer wrinkle breath

## face-capture-looks-off

**Q:** Face capture data looks wrong on this character.

**A:** Do not copy coefficients. Set both neutrals, map how far each feature travels relative to its own size, and give each region one writer. Then fix sealed lips and closed eyes by hand.

- **Check:** Neutral capture gives the neutral face.
- **More:** [face/rig#inventory-and-calibrate](../references/face/rig.md#inventory-and-calibrate), [face/sources#performance-and-anatomy](../references/face/sources.md#performance-and-anatomy), [face/sources#rigging-eye-motion-and-speech](../references/face/sources.md#rigging-eye-motion-and-speech), [face/sources#graphic-design-and-makeup](../references/face/sources.md#graphic-design-and-makeup)
- **Basis:** handbook method
- **Words:** arkit facial mocap retarget tracking
