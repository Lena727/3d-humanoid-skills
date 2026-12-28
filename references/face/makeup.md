# Makeup | Treat the look as editable layers

Preserve the designated look and identity. Determine what is skin coloration, deliberate cosmetics, a graphic symbol or lighting. Inspect an unlit base-color pass, masks, normals, specular response and the final composite before repainting. Keep a clean reversible base. Record which details are already baked. Do not silently add cosmetics from gender or style assumptions.

## Build the stack

1. Set a neutral light and save the approved front, three-quarter, profile and closed-eye appearance. Mark the lip border, lid margin, crease, brow tail, cheek peak and hairline. Keep independent left/right masks for asymmetric designs. Split mirrored UVs or use a side selector where required.
2. Use stable skin UVs, local curves or barycentric attachments on the evaluated mesh. Treat color textures with their intended transfer function and masks, roughness and normal data as data. For simple tinting mix colors in a linear working space with mask × opacity. Use a layered material for physical coverage and finish. Keep the shader’s alpha convention consistent at transparent edges.
3. Apply each layer below only when present. Separate pigment, coverage, surface finish and style illustration. Preserve controls for removal and intensity. Check seams, texel density, texture dilation, mipmaps, transparency order and export.
4. Test neutral, raised brow, half blink, closed lid, squint, smile, pucker, wide vowel and head turn. Compare moving and frozen lighting. Inspect the smallest delivered face size and a close-up. Recheck after compression.

| Layer | Attachment and response | Reject |
|---|---|---|
| Foundation and concealer | Follow skin. Fit coverage and matte or luminous finish separately. Preserve chosen pores, freckles and contours. | A flat opaque shell or baked directional highlight |
| Contour and highlighter | Place on designated planes. Separate painted value from view-dependent sheen. | A second unintended nose shadow |
| Blush | Anchor to cheek mass. Separate permanent rouge from animated flush and graphic hatching. | A patch stuck to the screen or doubled saturation |
| Brows | Follow brow surface and hair direction. Keep individual tail and inner-edge masks. | Detached arches during asymmetric raises |
| Eye shadow | Weight the mobile lid and upper orbital area independently. Provide closed-lid coverage. | Color sliding across the eyeball or a blank stripe on closure |
| Eyeliner and wing | Bind the line to lash roots. Blend the wing to the outer corner and temple. Check eye-open and closed drawings. | A floating wing, doubled contour or ink crossing the iris |
| Mascara and lashes | Attach roots to the lid margin. Shape clumps and tip spread with the lid. | Roots left behind or tips penetrating the cheek |
| Lip pigment and gloss | Track the deforming vermilion and selected inner falloff. Keep the wet line and specular response distinct. | Color leaking to teeth, tongue or the opposite lip |
| Marks and glitter | Use independent masks and filtered highlights. Respect intentional asymmetry. | Mirrored beauty marks or flashing subpixel specks |

## Anime close-up | Winged liner and blush through a wink

- Draw the approved open, half and closed contours on the same eye. Parameterize each from inner to outer corner. Match sample order before interpolation. Keep the wing root at the moving outer corner with a separate control for its tip. Fade redundant lower strokes into the closed design.
- Move the shadow with the folding upper lid. Clip eye white, iris and iris highlights by the aperture. Keep the liner and lash art outside that clip. Use an authored depth order for overlapping hair and brows. Test the opposite eye for accidental mirroring.
- Attach blush to the rising cheek. Add expression-driven warmth or hatch marks only where directed. Check the graphic under both lit and shadow bands. Preserve its hue under the chosen color transform.
- At distance use an approved simpler stroke or texture variant if the wing breaks up. Crossfade or use a stable switch. Inspect a slow push-in for popping and verify both eyes after runtime export.
