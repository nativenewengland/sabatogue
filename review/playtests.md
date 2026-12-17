# Sabotage browser playtests

**All five missions cleared on two routes and a third run through every door.** A separate uninterrupted run from level 6 through the ending confirmed all seven transitions. The suite used the local browser bundle `015222666e190913` in Microsoft Edge 159.0.4402.55.

## Results

Each route entry gives the planned distance in tiles and the observed time in seconds. Timing starts when the mission loads and includes a 2.1-second pause at spawn. It excludes earlier attempts and the check after exiting. The driver knows the map and reacts every 40 ms. First-visit estimates in [the benchmark](metrics.md) still need human timing data.

| Mission | Route A | Route B | All doors | Gates opened | Next scene |
|---|---:|---:|---:|---:|---|
| 8 · The Prison Complex | 151 / 36.5 s | 197 / 45.4 s | 219 / 51.3 s | 6 of 6 | Foundry |
| 9 · The Industrial Foundry | 185 / 43.5 s | 195 / 46.0 s | 209 / 49.3 s | 6 of 6 | Headquarters |
| 10 · Military Headquarters | 129 / 29.7 s | 203 / 46.2 s | 335 / 75.7 s | 7 of 7 | Laboratory |
| 11 · The Underground Laboratory | 242 / 62.7 s | 250 / 60.1 s | 292 / 69.7 s | 7 of 7 | Citadel |
| 12 · The Final Citadel | 210 / 50.9 s | 246 / 56.4 s | 418 / 96.8 s | 9 of 9 | Original ending |

### What changed between routes

| Mission | Route A | Route B |
|---|---|---|
| Prison | Crossed the north records gate and approached the docks from the north. | Crossed the lower silver gate and approached the docks from the west. |
| Foundry | Entered the distributor from the west and reached the freight lift from the east. | Entered from the south and went through the lift's south gate. |
| Headquarters | Followed the archive aisle, turned around the shelving and used the eastern motor gate approach. | Crossed the middle checkpoint and took the southern gate approach. |
| Laboratory | Collected silver first, then gold, and unlocked the south entrance to the core. | Collected gold first and followed the alternate HUD hint to silver. Opened the north entrance. |
| Citadel | Crossed the upper silver gate and took the eastern tower. | Used the lower silver gate, dodged north of the central sentry and crossed the staggered bridge. |

### Checks and corrections

- All 15 successful runs collected both keys and displayed the matching objective changes. Each of the five separate door runs opened every gate, including optional shortcuts. The hero stayed within the sampled camera bounds, and no mobile patrol remained on its starting tile for the entire run.
- Every route A run pressed R after collecting the first key. Respawn position, health, held item, both keys, enemy and spike counts, door positions and state, and placed item positions and types matched the original snapshot. Laboratory B also recovered from a death and finished on its next attempt.
- A knockback in the laboratory displaced the automated player two tiles from its route. The driver steered back into the corridor on retest and completed the seven-door run. In the Citadel, a direct crossing in front of the central sentry led to repeated deaths. A two-tile sidestep north gave enough room to get through.
- The continuous run covered 928 planned tiles with zero deaths. It followed the in-game exits from 6 through 7, then all five missions and the ending. After each exit, the observer checked the expected scene and the new hero for another 1.6 seconds to catch a double advance. The temporary test page permits starting at 6. The published shortcuts remain limited to 8–12.

### Difficulty check

At a 16 ms frame interval on a smaller window, route A with Space available finished in 38.2, 46.2, 31.8, 64.5 and 52.9 seconds, respectively. Citadel A needed the same north sidestep in the opposite direction at this frame rate. The straight crossing had failed three times.

An extra test used only movement after the title screen. The prison was clearable without taking damage. In the foundry, the player lost two health points and recovered at a pickup. Three deaths ended the headquarters run, and three ended the laboratory run. In the Citadel, two deaths used most of the time budget and the third attempt was incomplete. These results describe the scripted paths. Other tactics remain possible.

## In-game comparisons

Each image is a direct canvas capture. The first column of images shows the earlier versions of levels 8–12. The last column links to complete maps.

| Mission | Earlier spawn | New spawn | During play | Maps |
|---|---|---|---|---|
| Prison | [Earlier](screenshots/before8.png) | [Cells](screenshots/level8-start.png) | [Warden's approach](screenshots/level8.png) | [Before](before8.png) · [After](level8.png) |
| Foundry | [Earlier](screenshots/before9.png) | [Loading](screenshots/level9-start.png) | [Furnace](screenshots/level9.png) | [Before](before9.png) · [After](level9.png) |
| Headquarters | [Earlier](screenshots/before10.png) | [Signals approach](screenshots/level10-start.png) | [Command room](screenshots/level10.png) | [Before](before10.png) · [After](level10.png) |
| Laboratory | [Earlier](screenshots/before11.png) | [Seal junction](screenshots/level11-start.png) | [Core](screenshots/level11.png) | [Before](before11.png) · [After](level11.png) |
| Citadel | [Earlier](screenshots/before12.png) | [Perimeter](screenshots/level12-start.png) | [Final escape](screenshots/level12.png) | [Before](before12.png) · [After](level12.png) |

## Reproduction and limits

From the project root, with the generated routes and current browser build present, run the following commands.

```powershell
python tools/build_browser.py --check
python tools/qa/replay.py --restart --capture
python tools/qa/replay.py --bridge
python tools/qa/replay.py --campaign --size 640,500
```

The [replay guide](../tools/qa/README.md) explains how to regenerate the routes, rerun individual missions and inspect the logs. The primary runs used 1006 × 753 canvas pixels with a virtual 30 ms frame interval. The temporary observer reads state and dispatches normal browser inputs. All movement, collisions, combat, key collection, opening and scene changes use the shipped game code.

These checks sample specific routes, timings and viewport sizes. They cannot cover every sequence of enemy pushes, thrown objects or detours. The mission generator independently checks walkable connectivity and required key order. The original combat stages before 6 were outside this continuous browser run.
