# Reading map

Consult the relevant entry for rationale or deeper implementation. The workflow, shot examples and tests are production recommendations. Calibrate them to the rig. The action and speech tables are selective prompts, not exhaustive standards.

## Performance and anatomy

- [FACS overview](https://www.paulekman.com/facial-action-coding-system/) for action units and combinations. Use the actual manual for formal coding.
- [Viegas, tables 2.1 and 2.2](https://www.lti.cs.cmu.edu/research/dissertations/cviegas_phd_lti_2024.pdf#page=38) for action number cross-checks.
- [Barrett et al., Emotional Expressions Reconsidered](https://pubmed.ncbi.nlm.nih.gov/31313636/) for variation across contexts and limits of emotion inference.
- [Clinical Methods, Temporomandibular Joint](https://www.ncbi.nlm.nih.gov/books/NBK271/) for coupled mandibular motion. Avoid applying clinical measurements as animation presets.
- [StatPearls, Nasal Cavity](https://www.ncbi.nlm.nih.gov/books/NBK544232/) for nasal muscles and neighboring structures.
- [Blinking characterization from high speed video records](https://pmc.ncbi.nlm.nih.gov/articles/PMC5937736/) and [spontaneous blink study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6449783/) for timing and protocol dependence.

## Rigging, eye motion and speech

- [Disney, A Hybrid Approach to Facial Rigging](https://media.disneyanimation.com/uploads/production/publication_asset/52/asset/hybridFacialTalk.pdf) for pose-space control of mixed deformers.
- [Disney, Realistic Eye Motion Using Procedural Geometric Methods](https://media.disneyanimation.com/uploads/production/publication_asset/66/asset/realisticEyeMotion.pdf) for gaze-dependent eyelid and skin deformation.
- [Kozlov et al., Enriching Facial Blendshape Rigs with Physical Simulation](https://la.disneyresearch.com/wp-content/uploads/Enriching-Facial-Blendshape-Rigs-with-Physical-Simulation-Paper2.pdf) for moving facial targets and contact.
- [JALI](https://dgp.toronto.edu/~elf/JALISIG16.pdf) for independent jaw and lip activity and contextual articulation.
- [Microsoft, viseme mapping](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis-viseme) for locale-specific mappings and event timing.
- [VRM 1.0 expression schema](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/schema/VRMC_vrm.expressions.expression.schema.json) for expression override fields.

## Graphic design and makeup

- [View-Dependent Deformation for 2.5-D Cartoon Models](https://pubmed.ncbi.nlm.nih.gov/35544514/) for blending artist-defined views. The 3D workflow here adapts the idea.
- [Anime expression conversion study](https://www.jstage.jst.go.jp/article/wiieej/17.04/0/17.04_210/_article/-char/en) for exaggerated expression transfer.
- [Motomura, GDC production presentation](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) for controlling toon normals and shadow thresholds.
- [Digital Face Makeup by Example](https://www.cse.iitd.ac.in/~%20pkalra/col783/OLD/assignment2/face_makeup_cvpr09_lowres.pdf) for separation of structure, detail and color in images.
- [Practical Appearance Model for Foundation Cosmetics](https://people.compute.dtu.dk/jerf/papers/cosmetics.pdf) for layered optical response. Eyeliner, lashes and wink procedures are art-direction guidance.
