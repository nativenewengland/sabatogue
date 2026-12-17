# Sabotage browser replays

Run from the repository root with Python 3.10+ and Microsoft Edge. For another Chromium browser, supply its executable path with `--browser`. No browser extension or WebDriver is needed.

The mission generator writes the five Ogmo files and `bin/routes.json`. Save any hand edits to the JSON before regenerating. Skip the first two commands if the maps, routes and browser build already agree.

```powershell
python tools/missions.py
python tools/build_browser.py
python tools/build_browser.py --check
python tools/qa/replay.py --restart --capture
python tools/qa/replay.py --bridge
python tools/qa/replay.py --campaign --size 640,500
```

The default suite starts each mission using its published fragment. It walks the two routes in `bin/routes.json`, then collects the keys and visits every gate in a third run. The planner finds walkable turns between checkpoints, accounts for locked doors and favors cover. Its map knowledge makes it much quicker than a first-time player. The `--restart` option presses R on route A after the first key and compares the reset with the initial state.

The bridge and campaign checks start in the first intermission. A temporary copy of the startup filter accepts `#level6` for these two checks only. The bridge check follows the exits from 6 to 7 to 8. The campaign check keeps playing to the ending. It follows A by default or B with `--route b`.

## How the run works

The runner compares each embedded level with the corresponding Ogmo file. It loads the actual compiled game into a temporary copy of its HTML page with an observer for positions, inventory, health, doors, guards, HUD text and transitions. The driver uses mouse and keyboard events on the canvas. It presses arrows for movement, taps Space near guards and allows ordinary pickups, damage, death and restarts. There is no teleportation, level skip, immunity or inventory editing.

Edge runs headlessly with a private temporary profile and a virtual clock. A timer schedules every animation frame at 30 ms because headless virtual time can skip animation callbacks. The game still draws every frame. The observer samples state every 40 ms. Reruns can vary with enemy behavior, timing and knockback. Try `--workers 1` if software WebGL renders too slowly.

## Focused checks

```powershell
python tools/qa/replay.py 11 --route b --capture
python tools/qa/replay.py 12 --route sweep
python tools/qa/replay.py --route a --period 16 --size 640,500
python tools/qa/replay.py --route a --period 16 --size 640,500 --no-grab
```

The last run deliberately ignores close encounters. Deaths and incomplete routes are useful difficulty signals in this test. Any unsuccessful run returns a nonzero exit code. Inspect `bin/level*-*.json` for observed time, actual visited tiles, input checkpoints, key and door events, health changes, resets and errors. With `--capture`, the matching PNGs are direct canvas captures. Reusing the same options overwrites the previous output. See [the browser playtest report](../../review/playtests.md) for the recorded results.

For the Citadel A retest at 16 ms, copy `bin/routes.json` to `bin/detour.json`. In the first route under `"12"`, insert `[38,17], [45,17], [45,19]` immediately after `[38,19]`. This takes the northern edge of the room to avoid the central patrol. Run the following command.

```powershell
python tools/qa/replay.py 12 --route a --routes bin/detour.json --period 16 --size 640,500
```
