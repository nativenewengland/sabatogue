# Sabotage missions 8–12 · independent design review

Build `015222666e190913`. Scores are design judgments on a ten-point scale. An 8 indicates a strong, working design with a specific limitation. A 9 marks an unusually strong feature worth carrying into another mission. I reserved 10 for features supported by independent first-time player observations.

I compared the [campaign benchmarks](metrics.md), original maps, revised cutaways, roof views, browser captures and the QA team's input replay logs. I also checked the bundled JSON against the source maps. The replays use known routes. They demonstrate possible solutions and reveal pressure points, but cannot establish typical first-visit time or how easily a newcomer finds a secret.

## Route checks

I counted four-direction steps between tile centers, treating every spike and turret as blocked and opening matching doors only after reaching the key. All placed items remained reachable, and no legal incomplete key set gave access to an exit. The figures exclude exploration, combat and detours. Diagonals and pickup proximity can shorten an actual run.

| Map | Open cells | Guards set to patrol | Closest enemy at spawn, tiles | Shortest route through key centers, steps |
|---|---:|---:|---:|---:|
| 8 | 1,104 | 10 of 15 | 12.5 | 137 |
| 9 | 1,285 | 14 of 21 | 11.4 | 163 |
| 10 | 1,401 | 19 of 28 | 12.5 | 125 |
| 11 | 1,472 | 18 of 29 | 12.0 | 184 gold first, 204 silver first |
| 12 | 1,821 | 20 of 30 | 7.6 | 182 |

The [original fifth combat map](level4.png) and [following map](level5.png) use 706 and 887 open cells. Level 5 packs 42 enemies into that second footprint. The new maps have fewer enemies per tile and permit escape while enemies remain active. This makes route selection more valuable and lets a practiced player finish quickly. In particular, carrying a guard can protect the player through several rooms.

## 8 · [The Prison Complex](level8.png)

| Quality | /10 | Evidence |
|---|---:|---|
| Layout complexity | 8 | The cell block feeds the laundry and receiving. The exercise court connects the records wing with the impound lot, though both obvious early routes meet again near the visitor gallery. |
| Visual quality | 8 | Grilles, bunks and scratch marks stay distinct at gameplay scale. The [roof view](roofs8.png) hides much of the laundry until entry, making the visit sign useful. |
| Gameplay variety | 8 | The drain offers a quiet opening. Crossing the court introduces the first turret, while the narrow staff approach favors grabbing a guard. The court can be avoided. |
| Environmental storytelling | 9 | A chain trails across the first cell toward a grate beside broken masonry. That physical clue leads directly to the escape passage. Records and the warden's desks explain where access is controlled. |
| Exploration | 9 | Returning through the sick bay provides healing and a new silver shortcut. The concealed room off the quarters holds another heal and a grenade. |
| Difficulty balance | 8 | The empty-handed start has over twelve tiles of separation from the nearest foe. Both tested paths carried a guard from the gallery area to the exit without losing health, making this a gentle opener. |
| Replayability | 8 | Route A used the watch house bridge and north sluice gate. B returned through the sick bay and reached the west sluice gate. Both still require records first. |
| Consistency with the original | 9 | As in level 5, the silver and gold doors divide purple interiors and a grassy turret court. The cell layout gives that familiar material palette a new purpose. |

## 9 · [The Industrial Foundry](level9.png)

| Quality | /10 | Evidence |
|---|---:|---|
| Layout complexity | 9 | The outer production loop wraps around a four-door distributor. Collecting silver changes that island into a crossing between four previously separate approaches. |
| Visual quality | 9 | Orange furnace mouths, cool tank lights and hazard bands distinguish the mill from the darker flue. Fans mark the distributor corners without covering its gold key. |
| Gameplay variety | 9 | The mill offers narrow lanes beside spikes, while the warehouse uses staggered crate cover. Three turrets and eleven throwable barrels give the two routes different opportunities for timing and interaction. |
| Environmental storytelling | 8 | The cargo lanes run from the loading sign through stacked crates to the rail yard. The payroll desk anchors the office. The furnaces themselves are scenery. |
| Exploration | 8 | The west flue and overhead service passage each contain a heal. The lost-property alcove offers two rewards but sits close to the obvious warehouse path. |
| Difficulty balance | 8 | Both principal runs lost health. The southern run recovered near the shift office shortly after being hit. Seven heals leave room for mistakes. |
| Replayability | 9 | The mill route crossed the distributor west to north and used the east lift door. The warehouse route crossed south to west and used the south lift door. |
| Consistency with the original | 8 | Existing barrels, spike interactions, door colors and sentry behavior carry the industrial scene. The extra stripes and machinery make the floor busier than level 4. |

## 10 · [The Military Headquarters](level10.png)

| Quality | /10 | Evidence |
|---|---:|---|
| Layout complexity | 9 | Four silver crossings link a pair of offset courtyards. Three gold paths into the motor gate reward observing how the hospital, court and switchboard connect. |
| Visual quality | 9 | The large dish, court banner and command map give the three principal destinations different silhouettes. The tall bookcases in the browser capture match the blocked archive aisle. |
| Gameplay variety | 8 | The archive favors tight turns between patrols. The longer inspection route repeatedly costs the player a captured guard. Both routes use the same key sequence. |
| Environmental storytelling | 8 | Bunk rows lead toward the quartermaster, blue consoles mark the exchange and the map table puts command beyond the inspection court. The two key offices share a similar carpet treatment. |
| Exploration | 9 | A concealed dead drop near the barracks contains a gun and heal. The officer's reserve beyond command rewards a second detour, and the field hospital gives a recuperating player another way out. |
| Difficulty balance | 8 | The initial 7/10 reflected an uninterrupted run across the archive. Shelving and patrols forced the revised A run around the stacks at row 12. Time from silver door to gold rose from 4.9 to 8.0 seconds. Following that same path without grabbing failed three times near command, making the quickest solution depend on good timing or protection. |
| Replayability | 9 | The 129-step run used the barracks, archive and switchboard. The 203-step run traded distance for depot supplies, a court crossing and a hospital exit. |
| Consistency with the original | 9 | Movable guards, fragile spikes around cover and turret courts carry forward level 5's close encounters. Nineteen patrolling guards keep the open approaches active. |

## 11 · [The Underground Laboratory](level11.png)

| Quality | /10 | Evidence |
|---|---:|---|
| Layout complexity | 9 | Either outer wing can be visited first. The central chamber reverses the order of the locks at its north and south entrances. Both require both keys. |
| Visual quality | 9 | Large teal specimen tanks stand apart from the small jars and vents. The cold pools of light frame the central exit while keeping patrols visible. |
| Gameplay variety | 9 | The eastern treatment room demands timing, the western vault offers a choice of two paths around the vivarium, and the paired locks turn route planning into a puzzle. |
| Environmental storytelling | 9 | The BREACH sign, debris and spills in failed cultures contrast with intact tanks at the center. The isolation bunks and pharmacy place the human consequences nearby. |
| Exploration | 9 | Cold storage and the far eastern pharmacy reward leaving the loop. The abandoned annex becomes a return path once the eastern seal is recovered. |
| Difficulty balance | 8 | The east-first run died in treatment, restarted automatically and then succeeded. Health returned from two to three near isolation. The opening eastern route is harsher than the western one. |
| Replayability | 9 | Both acquisition orders worked in the browser. Silver first ended via the southern pair of doors, gold first via the northern pair. Changing order also changes which shortcut helps on the return. |
| Consistency with the original | 8 | The keys and grabbable guards behave as before. The unfamiliar two-lock requirement is readable from the colored thresholds, two inventory icons and updated objective. |

## 12 · [The Final Citadel](level12.png)

| Quality | /10 | Evidence |
|---|---:|---|
| Layout complexity | 9 | Six silver crossings open up the inner court, eastern buildings and buried approach. Three gold gates distribute arrivals along the last bridge. A raised central obstruction breaks the straight line to the exit. |
| Visual quality | 9 | Repeated crowns tie the exposed courts to the final rampart. The dark water and bright red masonry outline the separate wings, and the lit escape sign remains visible over the bridge. |
| Gameplay variety | 9 | A close barracks approach, a choice around the central dais and a final dash past twin turrets ask for different uses of cover. The central gate now requires a turn toward one tower. |
| Environmental storytelling | 8 | The crowns grow more prominent between the outer court, vault and final crossing. The narrow supply road explains how goods bypass the ceremonial entrance. The treasury and vault share similar props. |
| Exploration | 9 | Rubble in the western well conceals extra supplies, while the eastern aqueduct reaches the vault from behind. Returning to the southern wall after obtaining silver opens a substantial alternate crossing. |
| Difficulty balance | 8 | A direct approach across the inner court failed twice during development. Moving along the north edge allowed a successful crossing. Heals behind all three final gates soften the last encounter, but the center remains exposed. |
| Replayability | 9 | The west gallery route led to the eastern tower. Doubling back through the low southern passage led instead to the central bridge. These choices change both the traversal and the final encounter. |
| Consistency with the original | 9 | Level 5's grass court, stone flanks and familiar door colors return at a larger scale. The final escape uses the campaign exit and returns to the original ending. |
