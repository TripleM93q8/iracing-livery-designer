# Previewing on the same car

The preview is only for approval; the file is the real work. Pick the quickest method that is enough:

| | Method | When |
|---|---|---|
| A | Photograph the car automatically (`capture_car.py auto`, then `uv_preview.py`) | **First choice** when iRacing is on this Windows computer. Matches the sim, and later changes need no new pictures |
| B | Composite on one screenshot (`photo_preview.py`) | No access to the client's iRacing. Positions are approximate |
| C | Flat template with panels named | The client can't send a screenshot |

AI-generated images are not suitable for approval: they alter logos and the car's shape, and Trading Paints bans them in the Showroom.

## A. Photographing the car

The car wears 8 coded paints from one fixed angle, which reveals where each pixel of the picture sits on the template. The result is one `.npz` file per angle that works for any design on that car. If this car was captured before, reuse its `.npz` files and go to "Showing the design".

### Capturing a new car (Windows)

The sim reloads the paint as soon as the file changes, so the tool can do everything: it keeps the driver's files safe, measures one full turn of the car, turns and zooms it to each angle, swaps the eight paints, takes the pictures and puts the files back. Two angles take about a minute and a half.

1. Tell the client what will happen and get a yes: the mouse moves by itself for about two minutes, and their paint files are swapped and restored.
2. They must be out of any session, with Trading Paints closed from the icon next to the clock. The tool refuses to start otherwise.
3. In iRacing: open **Paint**, choose the car, and check **Show Custom Paint** is on. The car opens seen from behind; leave it like that. iRacing stays in front with nothing covering it. If you can control the screen and the client agreed, do this step for them.
4. Run it. `CAR` is the car's folder in `Documents\iRacing\paint`. List the folders and pick the match; if there are several generations, confirm with the client. `ID` is their Customer ID, the number in their file names there.

```
python scripts/capture_car.py auto --folder CAR --id ID --session work/cap
```

5. Look at one shot of each view in `work/cap/shots`: right car, right angle, nothing cut off.
6. Leave Paint with **Close**, without saving.

The default views are `front34` (front right) and `rear34` (rear left). Others: `front34_left`, `rear34_right`, `left`, `right`, `front`, `rear`, or any `name=degrees`.

If something goes wrong:
- "not seen from straight behind": the car was already turned. Choose another car and then this one again, so the view starts fresh.
- "stopped: the mouse was moved": the files are already back. Run it again with a new `--session`.
- "could not measure a full turn": use `run` instead of `auto`. The client sets each angle and presses **F8**.
- Interrupted by a crash or a closed window: run `capture_car.py finish --session work/cap`, which restores their files from the saved copies.

Then turn the pictures of each view into a map, and keep the maps for the next design on this car:

```
python scripts/uv_preview.py solve --shots work/cap/shots/front34 --out car_packs/CAR/front34.npz
```

- "background differs": the camera or light changed. Redo the angle.
- "under 70% read": the shot is small or blurry. Over 90% is normal.
- After the first capture of a new car, compare one preview with a real shot of the same livery (`paint` then `shot`) before relying on it. If iRacing updates the car's model or template, capture it again.

### Learn the panels first

Show the panel map on the car from each angle. You see where each number lands, and the arrow shows which way is "up" for that panel in the template:

```
python scripts/uv_preview.py render --map car_packs/CAR/front34.npz --art work/template/parts_test.png --out work/parts_front34.png
```

Note down the panel number, its name (right door, bonnet...) and its direction.

### Showing the design

```
python scripts/uv_preview.py render --map car_packs/CAR/front34.npz --art work/art.png --out work/preview_v1_front34.png
```

- Positions and colours match the sim, but not the finish: the preview is matte, so tell the client that metal will shine more in the sim.
- **Real finish:** shoot white and black from the same angle with the actual spec map, and pass them with `--white` and `--black`.
- The number shown is the one on the car when it was captured. The sim puts each driver's own.

## B. Composite on a screenshot

Ask for a screenshot of the car in **plain** white or light grey (iRacing's Paint page, a pattern without stripes). If it wears an old livery, its logos show through the design.

1. Open the screenshot, `guide.png` and `parts_test.png`, and mark matching points for each panel: door corners, wheel arch edge, tip of the headlight. 4 points for a flat panel, 8 or more for a curved one.
2. Write them in `panels.json` (format at the top of the script). Points go in the same order in `photo` and `art`.
3. Put everything that isn't paint in `holes`: tyres, windows, lights, number plate.
4. Run it with `--debug` first to see the points, then without.

```
python scripts/photo_preview.py --photo car.png --art work/art.png --panels panels.json --out work/preview_v1.png
```

Cover every painted panel visible in the screenshot, or half the car stays white. Tell the client that positions are approximate and exact in the final file.

## Before sending any preview
Zoom in and check: text is right and not mirrored, no colour on tyres or glass, stripes join across panels, and it is the car they asked for.

## Boards
`scripts/sheet.py` lays out numbered colour options, or the final board with all angles. Write its titles and labels in the client's language; Arabic is joined and ordered correctly.
