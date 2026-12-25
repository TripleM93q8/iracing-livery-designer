# Drawing on the template

## Method
- Draw at the template's size (usually 2048×2048), ideally at double size and then scale down, for smooth edges.
- Build the artwork with code that reads its colours from one place (Python/OpenCV or SVG). Requests like "same design in another colour" or "remove the sponsors" then become a one-line change.
- Keep elements separate: base, shapes, stripes, ornament, team logo, sponsors.
- Save `art.png` at the template's size.

## Laying out panels
- Panels may be rotated or flipped in the template. Rely on the numbered panel map (`parts_test.png`) shown on the car itself, not on guesses from the template's shapes.
- **Filling a whole panel:** each pixel value in `parts.png` is its panel number, so fill by number instead of rectangles that spill onto neighbours. Extend the edge a few pixels without entering another panel.
- **Both sides:** mirror shapes and stripes, but never text or logos, or they read backwards.
- **Stripes that cross panels** (bonnet to bumper, bumper to wing) are where most mistakes show. Run the colour at least 8 pixels past the panel's edge and check the join up close in the preview.
- Leave no small part unpainted: mirrors, wing ends, splitter, boot lid, pit board.

## Legibility
- A logo has to read from far away. Shrink the preview to 400 pixels wide: if it can't be read, enlarge it or add contrast.
- Dark on dark disappears. When the base colour changes, recheck every text and ornament on it. On a gradient, switch the ornament's colour at the crossover, letter by letter, to one clean colour.
- Leave clear space around a logo. Ornament goes around it, not under it.
- Put nothing important in the number areas (red in `guide.png`), because iRacing draws over them. iRacing may place its own sponsors in the green areas.
- Lights, glass and wheels usually can't be painted from the livery file. Don't promise them.

## Colours
Main 60%, secondary 30%, accent 10%. Starting points to adapt to the client's idea:

| Mood | Main | Secondary | Accent |
|---|---|---|---|
| Luxury / فخم | Silver `#BCBFC4` | Black `#141518` | Gold `#C9A063` |
| Aggressive / هجومي | Black `#141518` | Red `#D61622` | White `#F0F0EE` |
| Classic / كلاسيكي | White `#F2F0EA` | Navy `#14284B` | Red `#C8202B` |
| Desert / صحراوي | Sand `#D8C3A0` | Dark brown `#3A2A20` | Copper `#B8683A` |
| Neon / نيون | Dark grey `#23262B` | Turquoise `#19B5B0` | Orange `#FF7A1A` |

Keep one option close to the request and make one bolder. If the team has fixed colours, start from them.

## Text on the car
- Copy the text exactly as the client sent it, and check it letter by letter in the preview.
- Before applying a new phrase, send numbered font samples with the team logo on the car's colours and let the client choose.
- **Arabic:** use a real Arabic font and an engine that joins letters (browser/SVG, or Pillow with raqm). AI image generators break Arabic letters and logos. Changa, Cairo and Tajawal read well small; Aref Ruqaa suits large ornament.
- **Latin:** heavy, wide or condensed bold faces survive speed and distance. Avoid thin strokes and tight spacing.

## Sponsors
- Main: front wings, bonnet, rear wing. Secondary: lower doors, rear bumper. Flags and small logos: one row under the window.
- Match sizes by visual area, not width.
- Use the logo's official dark-background version if there is one, and don't recolour a logo without asking.
- Give logos a non-metallic finish, because metal darkens their colours.
- Make a version without sponsors if the design may be shared publicly.
