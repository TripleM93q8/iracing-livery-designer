# iRacing Livery Designer: a skill for Claude

**English** · [العربية](README.ar.md)

Describe the livery you want, send your car's template, approve a preview, and get files ready to upload to [Trading Paints](https://www.tradingpaints.com). It works for any car that has an iRacing template, and it talks to you in **English or Arabic**, whichever you write in.

![Example livery previewed on the car, front and rear](docs/preview.jpg)

*Example design made with the skill's tools, previewed on the car.*

## What you get

| File | What it is for |
|---|---|
| `1_livery_….tga` | Your livery, 24-bit, uploaded straight to Trading Paints |
| `2_for_iracing/car_spec_….tga` | The spec map (metallic, gloss, matte). iRacing turns it into the MIP the site needs |
| `steps.txt` | Upload steps in your language, with your own file names |
| `…_template.psd` | A layered PSD for later edits |

## How it works

1. **Car:** you name the exact model and year.
2. **Idea:** mood, colours, team name, logos, sponsors, and pictures of any livery you like, from several angles if possible.
3. **Template:** you send the car's PSD. It is free from [Trading Paints](https://www.tradingpaints.com/cartemplates) or iRacing's Paint page.
4. **Preview:** you get an image with colour options and suggestions, and ask for changes until you approve it.
5. **Files:** made only after you approve, then checked for size, format, damage and unpainted panels.
6. **Upload:** guided steps for the livery and the spec map.

![Left: every panel numbered from the template. Right: the finished livery file](docs/template.jpg)

*Left: the skill numbers every panel in your template. Right: the livery file built on it.*

## Install

**Claude app or claude.ai:** download [`iracing-livery-designer.skill`](iracing-livery-designer.skill), then upload it in Settings, in the Skills section. If the file isn't accepted, rename it to end in `.zip`. Code execution needs to be turned on.

**Claude Code:** copy the `iracing-livery-designer` folder into your skills folder and install the Python packages (Python 3.10 or newer).

Windows (PowerShell), from the downloaded repository:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item iracing-livery-designer "$env:USERPROFILE\.claude\skills\" -Recurse -Force
python -m pip install -r iracing-livery-designer\scripts\requirements.txt
```

macOS or Linux:

```bash
mkdir -p ~/.claude/skills
cp -r iracing-livery-designer ~/.claude/skills/
python3 -m pip install -r iracing-livery-designer/scripts/requirements.txt
```

Then start a new chat.

## Use it

Just ask, or type `/iracing-livery-designer` in Claude Code:

> I want a livery for my Acura NSX GT3 in iRacing. Navy and white with an orange accent, team name "Your Team".

Have these ready:

- the template PSD for your car
- your team logo and sponsor logos (transparent PNG or SVG)
- if another livery inspires you: pictures of it from several angles, if you can (front and rear three-quarter, side, top). One picture works, but more angles mean less guessing and a closer result
- for the preview: iRacing open on the same Windows computer, or a screenshot of the car in plain white from its Paint page

## Tested with

| Template | Reading and numbering panels | Livery, PSD and spec map |
|---|---|---|
| Mercedes-AMG GT3 2020 | Yes | Yes |
| Lamborghini Huracán GT3 EVO | Yes | Yes |
| McLaren 720S GT3 EVO | Yes | Yes |
| Acura NSX GT3 EVO 22 | Yes | Yes |

Other cars should work, because the tools read the layers in the template you send. If one doesn't, open an issue with the car's name and the message you got.

## Good to know

- **Spec map:** Trading Paints only takes a `.mip`, and only iRacing makes one. That step happens on your computer, and `steps.txt` explains it.
- **Preview:** with Claude Code on Windows and iRacing installed, the skill can photograph your car by itself, with your permission. It turns the car in the Paint page, takes the pictures in about a minute and a half, and restores your paint files. The preview then closely matches the sim (checked in the sim on the Mercedes and the McLaren). Elsewhere it uses one screenshot from you, and positions are approximate.
- **Always check the livery in iRacing before you upload it.**
- **Logos:** iRacing requires written permission for third-party logos and trademarks, and bans tobacco, alcohol, drugs and political content.
- **Painted numbers** need Trading Paints Pro.
- iRacing templates are not included here. Download them from the official pages.

## What's inside

```
iracing-livery-designer/     the skill
  SKILL.md                   workflow and language rules
  references/                design, previews, files, uploading
  scripts/                   template reader, exporter, spec map, previews, upload packer
iracing-livery-designer.skill   the same skill, packaged for upload
```

This is an unofficial project, not affiliated with iRacing, Trading Paints, Anthropic or any car maker. Names and trademarks belong to their owners.
