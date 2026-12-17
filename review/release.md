# Sabotage missions 8–12

The [Pages deployment](https://github.com/nativenewengland/sabatogue/actions/runs/49182101531) for [game-pages commit b03bd9e](https://github.com/nativenewengland/sabatogue/commit/b03bd9e6fc9bc9aa33531a4eb4794d6fa125cd7f) published the root launcher, the Heaps bundle and a separate [mission atlas](https://nativenewengland.github.io/sabatogue/missions.html). The atlas contains spoilers. The local build ID is `015222666e190913`.

## Live smoke tests

All five public URLs loaded through the click prompt and Space at the title. The table records the objective shown at spawn. If changing only the fragment in an already running game, reload the page to start that mission.

| Link | First objective | Optional discovery |
|---|---|---|
| [Prison Complex](https://nativenewengland.github.io/sabatogue/#level8) | Silver key in northwest records | Drain beside the broken bunk and the contraband cache |
| [Industrial Foundry](https://nativenewengland.github.io/sabatogue/#level9) | Silver in the southwest shift office | Lost property and the overhead passage |
| [Military Headquarters](https://nativenewengland.github.io/sabatogue/#level10) | Silver key in northwest signals | Dead letter drop and officer's reserve |
| [Underground Laboratory](https://nativenewengland.github.io/sabatogue/#level11) | Recover both seals, west and east | Cold storage and the pharmacy |
| [Final Citadel](https://nativenewengland.github.io/sabatogue/#level12) | Silver key in the western treasury | Smugglers' well and the buried aqueduct |

The [full replays](playtests.md) ran locally in Microsoft Edge with automated inputs. They included both planned routes, an all-door run per mission and one continuous run from level 6 to the ending. Public checks covered startup, the correct map and objective, and the atlas zoom view. [Original campaign checks](transitions.md) used artificial enemy defeats to test automatic advancement on levels 0–5.

## Design constraints

- The game uses top-down movement on a 16-pixel grid. The hero's vertical sprite offset during an action does not provide platform traversal. Routes use the walkable collision grid.
- Keys and recovery items are picked up within one tile with line of sight. Grabbing a barrel requires half a tile, other carried items 0.7 tiles and eligible enemies two tiles. Taking a key leaves the player's hands free. Its color opens multiple doors until a level change or restart.
- Guard sight expands from five to nine tiles when alerted. The eight-tile turret encounters have corners or detours. Spikes interact with stunned or thrown enemies. The foundry's glowing floor markings and the lab's tanks are decoration and do not inflict contact damage.
- Each new map has one exit. Escape is the completion condition, so clearing all enemies is optional. Hidden caches and alternative routes provide equipment or recovery without adding quest flags. The laboratory permits either key order. The four other missions require silver before gold.
- The [benchmarks](metrics.md) count floor cells and geometric loops. The [independent review](quality.md) also checks routes with turrets and spikes excluded. The [browser tests](playtests.md) may take longer paths because the planner favors cover.

## Source checkout

The browser asset pack and syntax checks passed. A fresh Haxe compilation reported `Cannot compile js.hxml. The haxe executable is missing from PATH.` Runtime changes were applied to both the Haxe sources and the existing JavaScript. Rebuilding the assets from the saved maps reproduces the deployed ID. A clean compile with the historical libraries remains unverified.

Local files for levels 6 and 7 match the connected maps in `770c630` and contain no conflict markers. The workspace denied creation of `.git/index.lock`, so Git still shows those two paths as unmerged. From the repository root, `git add -- res/map/level6.json res/map/level7.json` marks those resolutions without committing. The deployment changed only the three public files on `game-pages`. The local source changes remain uncommitted.
