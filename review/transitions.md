# Original campaign progression

**Pass.** Microsoft Edge 159.0.4402.55 loaded build `015222666e190913` from the title screen through The Prison Complex. Each of the nine transitions from the tutorial to level 8 fired once, in order. The browser reported no script errors.

## How this was tested

1. Verified the embedded resources and version with `python tools/build_browser.py --check`. Used a temporary copy of the local browser build in headless Edge with WebGL, a 25 ms frame timer and a virtual clock. Observers recorded calls to `startLevel`, `nextLevel` and `bigText` while forwarding their arguments unchanged.
2. Started with no URL fragment. Automated keyboard events pressed Space at the title screen, moved east, grabbed and threw the guard near the spikes, picked up the gold key and moved through the north exit. A first attempt throwing from row 16 missed the spikes. Moving to row 14 before throwing solved it.
3. **Artificial victory trigger on levels 0–5.** After each spawn the test called `mob.hit(null, 999)` on each active enemy. The game performed its own victory check, displayed “Mission complete” once, faded out and selected the next map. This verifies progression only. Combat on these six original maps was not played through manually.
4. Used Right Arrow to walk through the east exits on 6 and 7. The Prison Complex loaded at (6, 36) with 16 enemies and remained there for 2.83 seconds. No test code called a level change during this sequence.
5. For a separate credits check, the test explicitly loaded `ending` and observed it for 4.52 seconds. This direct load checks the credits display only. The level 12 playtest covers reaching the ending via gameplay.

## Recorded transitions

Map numbers use the Ogmo filenames. The original game displays “Level 1” for `level0.json` through “Level 8” for `level7.json`. The new missions display their names.

| From | To | Trigger | Time from artificial defeat to next spawn | Advances |
|---|---|---|---:|---:|
| intro | level0 | Keyboard, gold key and exit | — | 1 |
| level0 | level1 | 10 enemies defeated artificially | 2.525 s | 1 |
| level1 | level2 | 7 enemies defeated artificially | 2.550 s | 1 |
| level2 | level3 | 9 enemies defeated artificially | 2.575 s | 1 |
| level3 | level4 | 17 enemies defeated artificially | 2.575 s | 1 |
| level4 | level5 | 23 enemies defeated artificially | 2.575 s | 1 |
| level5 | level6 | 42 enemies defeated artificially | 2.550 s | 1 |
| level6 | level7 | Keyboard, east exit at (25, 12) | — | 1 |
| level7 | level8 | Keyboard, east exit at (25, 12) | — | 1 |

## Messages and credits

The test compared the text, RGB color and center position of each rendered Heaps text object against its Ogmo entity. All 12 matched. The screenshots show a visible exit in the two connecting rooms and no exit in the credits. The mission objective panel stayed hidden in all three rooms.

| In-game screenshot | Gold heading | Matched text objects |
|---|---|---:|
| [Level 6](transition-level6.png) | Continue through the east exit | 4/4 |
| [Level 7](transition-level7.png) | Continue through the east exit | 4/4 |
| [Ending](transition-ending.png) | Thanks for playing! | 4/4 |
