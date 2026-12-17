# About

_You are Colonel Jean-François Hubert from the French army. As the most badass colonel ever, you take on your missions naked, without any weapon._
_Improvise, adapt, overcome._

_Sabotage_ is my **Ludum Dare 45** entry. It was created in about 72h using Haxe language. The theme was _“Start with nothing”_.

You can play/download it here: https://deepnight.net/games/sabotage/

## Browser build

Run these commands from the project root with Python 3.10 or later.

```sh
python tools/build_browser.py
python tools/build_browser.py --check
```

The first command embeds the campaign maps, Ogmo project and both tilesets in the tracked Heaps runtime. It updates the script version in `redist/js/index.html`. The second checks the embedded resources, campaign links and version without writing files.

For Haxe source changes, use `python tools/build_browser.py --compile` to run `haxe js.hxml` before packing. The historical toolchain needs compatible versions of `castle`, `heaps`, `deepnightLibs` and `heapsOgmo`. This project does not pin those versions. The default packer reuses the shipped JavaScript, so its checks cover assets and links only.

Open `redist/js/index.html` and press Space at the title screen. Append `#level8`, `#level9`, `#level10`, `#level11` or `#level12` to the URL before starting to play an individual mission. Press R to restart it. Deploy `index.html` and `client.js` from that directory together at the root of `game-pages`.

## Missions 8–12

[Start in the prison](https://nativenewengland.github.io/sabatogue/#level8) or [open the mission atlas](https://nativenewengland.github.io/sabatogue/missions.html). The atlas contains spoilers. Arrows or WASD move the player. Space grabs and uses objects. Backspace drops them. Both keys are permanent for the current mission. In the laboratory, either wing can be visited first.

The Ogmo files in `res/map` are playable as saved. To regenerate the five missions from the design sources, run the following commands in order. The generator **overwrites the five JSON files**, so preserve direct Ogmo edits in the plans first. Layouts and QA waypoints live in `tools/facilities.py` and `tools/strongholds.py`. The shared writer checks gate orientation, unique starting and ending positions, key dependencies and walkable connections.

```sh
python tools/missions.py
python tools/build_browser.py
python tools/build_browser.py --check
python tools/qa/replay.py --restart --capture
python tools/qa/replay.py --campaign --size 640,500
```

The asset build reuses the committed Heaps runtime. For this release, the Haxe changes were also applied directly to that runtime because the historical Haxe compiler and libraries were unavailable. See [replay instructions](tools/qa/README.md) for browser selection, timing and test instrumentation.

## Art and review

The expanded sheet keeps the original tile IDs. If editing the generated artwork, use Python with Pillow and run `python tools/mission_art.py` before building. It redraws the new sprites and synchronizes the Ogmo image cache. The saved sheet is sufficient for a regular build.

After generating the maps, the following commands recreate the comparisons. Pillow is used for the previews. The metrics and previews read the earlier maps from Git history, including `770c630`. The atlas uses the selected playtest captures in `review/screenshots`. When updating those, choose the relevant frames from `bin` after running the replay suite.

```sh
python tools/level_metrics.py
python tools/preview_maps.py
python tools/preview_maps.py --roofs 8 9 10 11 12
python tools/field_guide.py
```

Publish `bin/missions.html` next to the launcher as a standalone guide. The game does not download the guide during play.

[Metrics](review/metrics.md) · [Design review](review/quality.md) · [Playtest results](review/playtests.md) · [Campaign connections](review/transitions.md)
