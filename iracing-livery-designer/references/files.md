# Final files

## Livery (TGA and PSD)
`export_livery.py` puts the artwork in the **Paintable Area** group, above the base layer (named Base Paint or Base, depending on the car) and below the template's decals. It writes the TGA, then reopens the PSD and checks that it matches. If they differ, it stops.

- `--top top.png`: anything that must sit above the template's decals (windscreen banner, wing, pit board). The rest of it is transparent.
- `--hide "Layer name"`: hides a layer. The tool lists the template layers that stay above the design, which vary by car (such as Color Change Logos or IMSA Decals). Go through them with the client and hide what they don't want.
- Don't hide the **Car Mandatory** decals, and don't modify the client's original template.
- Template with different names: pass `--group` and `--above` according to `report.txt`.
- No PSD? Run it without `--psd` to get the TGA alone.
- The file must be **24-bit**. A 32-bit file can turn the car black, except on the few cars whose template asks for alpha.
- A blend or effects warning means a template layer may look different from Photoshop. Compare it by eye.

After exporting, render a preview from the final TGA itself and compare it with the approved image.

## Spec map
Each channel has a meaning:

| Channel | Meaning | 0 | 255 |
|---|---|---|---|
| Red | Metallic | not metal | metal |
| Green | Roughness | smooth, reflective | rough, matte |
| Blue | Clearcoat | keep the template's value | |
| Alpha | Spec mask | rarely used | |

Ready finishes in `make_spec.py`: `gloss`, `satin`, `matte`, `flat`, `semi`, `metallic`, `bright-metallic`, `chrome`, or write `R,G,B`. They are starting points; the sim is the judge.

- `--colour "#HEX=metallic"` gives that finish to everything in that colour. `--mask logos.png=gloss` does it for a shape. The last rule wins.
- With `--psd`, the template's own part finishes (carbon, vents) are kept, so always pass it.
- Metal darkens colour. If a colour looks dark in the sim, lighten it in the livery or lower red.
- Keep logos and sponsors `satin` or `gloss`, not metallic.
- Numbers placed by the sim take the finish of the area beneath them, so keep those areas non-metallic.
- Changed colours or moved a logo? Redo the spec map and the MIP too.
