![Three themes: a night train, ornament balloons, paper lanterns](media/banner.png)

# New Year themes for Claude Code

[По-русски](README.ru.md)

Three living New Year backgrounds for the Claude desktop app. Mountains, trees and trains are all drawn with text characters. The picture shows what Claude is doing, and the sign counts the days to New Year by itself.

| | Claude is idle | Claude is working | Claude is waiting for you |
| --- | --- | --- | --- |
| **Night train** | quiet snow, empty bridge | a train crosses the bridge | fireworks |
| **Balloon day** | balloons hang in the air | balloons fly | confetti |
| **Pink lanterns** | a few lanterns | new lanterns rise from the lake | every lantern is lit |

## Install

**Claude desktop app:** in a Code chat click **+** next to the message box → **Plugins** → **Add marketplace**, enter `fluxo159/new-year-themes`, then **Add plugin**.

**Terminal:**

```bash
claude plugin install new-year-themes --marketplace fluxo159/new-year-themes
```

**Inside Claude Code in a terminal:**

```
/plugin install new-year-themes --marketplace fluxo159/new-year-themes
```

The backgrounds are drawn in the desktop app (Code tab). A terminal window can't show them.

## Use

- `/new-year` opens a card with pictures to pick from
- `/new-year night`, `/new-year day`, `/new-year pink` pick a theme right away
- `/new-year off` turns it off
- `/new-year ru`, `/new-year en` change the language

Your choice is remembered for every chat. After five quiet minutes the picture stands still to save power, and moves again when Claude starts working.

## Look

The clips are sped up two times.

**Night train**

![Night train](media/night.gif)

**Balloon day**

![Balloon day](media/day.gif)

**Pink lanterns**

![Pink lanterns](media/pink.gif)

Full-size pictures of every state are in [media/en](media/en).

## Add your own theme

Each theme is a folder in [mod/hooks/themes](mod/hooks/themes): colors and words in `index.ts`, the picture in `scene.ts`. The pictures are built by Python scripts in [tools](tools):

```bash
python3 tools/build.py
```

Tests:

```bash
claude plugin test mod
```

## Privacy and license

The mod sends nothing anywhere. It stores two things on your computer: the chosen theme and the language.

[MIT](LICENSE), except `mod/hooks/make-colors.js` and `make-colors.d.ts`, the color helper that Claude Code gives to mod authors. This is a fan project, not made or endorsed by Anthropic.
