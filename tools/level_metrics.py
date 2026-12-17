"""Recompute review/metrics.md from the original maps and the current campaign."""

from collections import Counter, deque
from pathlib import Path
import json
import math
import subprocess


ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "res" / "map"
BEFORE = "770c63038a8bbd2434e805bc192c33f0f58bfb05"
UPSTREAM = "4aa3fa166336bff6f05261441c4aeb4c225ce10f"


def historical_map(revision, name):
    raw = subprocess.check_output(
        ["git", "show", f"{revision}:res/map/{name}.json"], cwd=ROOT
    )
    return json.loads(raw)


def components(cells, offsets):
    remaining = cells.copy()
    while remaining:
        pending = [remaining.pop()]
        region = set(pending)
        while pending:
            x, y = pending.pop()
            for dx, dy in offsets:
                point = (x + dx, y + dy)
                if point in remaining:
                    remaining.remove(point)
                    pending.append(point)
                    region.add(point)
        yield region


def independent_loops(floor, width, height):
    # Diagonally touching walls leave no gap for four-direction floor movement.
    cardinal = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    around = cardinal + [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    main_floor = max(components(floor, cardinal), key=len)
    solid = {(x, y) for x in range(width) for y in range(height)} - main_floor
    count = 0
    for island in components(solid, around):
        if len(island) >= 4 and all(
            0 < x < width - 1 and 0 < y < height - 1 for x, y in island
        ):
            count += 1
    return count


def distribution(entities, width, height):
    counts = [0] * 4
    for entity in entities:
        east = entity["x"] // 16 >= width / 2
        south = entity["y"] // 16 >= height / 2
        counts[2 * south + east] += 1
    return " / ".join(map(str, counts))


def distance_map(floor, start):
    """Shortest cardinal distances from a cell to the rest of its component."""
    if start not in floor:
        raise ValueError(f"Blocked start at {start}")
    distances = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if neighbor in floor and neighbor not in distances:
                distances[neighbor] = distances[x, y] + 1
                queue.append(neighbor)
    return distances


def key_routes(floor, entities, routes):
    """Check the saved JSON independently of the editor's in-memory plan."""
    cells = {
        (e["x"] // 16, e["y"] // 16): e
        for e in entities if e["name"] != "text"
    }
    start, = [p for p, e in cells.items() if e["name"] == "hero"]
    end, = [p for p, e in cells.items() if e["name"] == "exit"]
    doors = {p: e["values"]["color"] for p, e in cells.items() if e["name"] == "door"}
    keys = {
        e["values"]["type"]: p for p, e in cells.items()
        if e["name"] == "item" and e["values"]["type"].endswith("Key")
    }
    silver, gold = keys["SilverKey"], keys["GoldKey"]
    silver_only = floor - {p for p, c in doors.items() if c == "gold"}
    gold_only = floor - {p for p, c in doors.items() if c == "silver"}
    first = distance_map(floor - doors.keys(), start)
    via_silver = distance_map(silver_only, silver)
    via_gold = distance_map(gold_only, gold) if gold in first else {}
    last = distance_map(floor, end)
    if end in via_silver or end in via_gold or set(last) != floor:
        raise ValueError("Key bypass or inaccessible floor")
    shortest = first[silver] + via_silver[gold] + last[gold]
    if via_gold:
        shortest = min(shortest, first[gold] + via_gold[silver] + last[silver])
    lengths = []
    for route in routes:
        pos, steps = start, 0
        locked = doors.copy()
        for waypoint in map(tuple, route):
            steps += distance_map(floor - locked.keys(), pos)[waypoint]
            if waypoint in (gold, silver):
                color = "gold" if waypoint == gold else "silver"
                locked = {p: c for p, c in locked.items() if c != color}
            pos = waypoint
        if locked or pos != end:
            raise ValueError("Route must include both keys and reach the exit")
        lengths.append(steps)
    return len(first), len(via_silver), len(via_gold) or "-", len(last), shortest, *lengths


def patrol_clearance(floor, entities):
    """Trace initial, straight patrol lanes with every door still closed."""
    def cell(e):
        return e["x"] // 16, e["y"] // 16

    start, = [cell(e) for e in entities if e["name"] == "hero"]
    lanes, guards, turrets = [], set(), set()
    open_cells = floor - {cell(e) for e in entities if e["name"] == "door"}
    for e in entities:
        if e["name"] == "turret":
            turrets.add(cell(e))
        if e["name"] != "guard":
            continue
        guards.add(cell(e))
        if str(e["values"].get("static")).lower() == "true":
            continue
        if e.get("nodes"):
            raise ValueError("Patrol clearance expects straight patrols without waypoints")
        dx, dy = (1, 0) if e["values"]["patrol"] in ("left", "right") else (0, 1)
        x, y = cell(e)
        while (x - dx, y - dy) in open_cells:
            x, y = x - dx, y - dy
        length = 0
        while (x, y) in open_cells:
            guards.add((x, y))
            x, y = x + dx, y + dy
            length += 1
        lanes.append(length)
    return (
        len(lanes), f"{min(lanes)}-{max(lanes)}",
        f"{min(math.dist(start, p) for p in guards):.1f}",
        f"{min(math.dist(start, p) for p in turrets):.1f}",
    )


def duration(seconds):
    rounded = 5 * round(seconds / 5)
    return f"{rounded // 60}:{rounded % 60:02d}"


def item_list(types):
    return ", ".join(
        f"{item} ×{n}" if n > 1 else item for item, n in sorted(Counter(types).items())
    ) or "—"


class Survey:
    def __init__(self, label, data, areas, decisions, routes=None):
        self.label = label
        self.areas = areas
        self.decisions = decisions
        layers = {layer["name"]: layer for layer in data["layers"]}
        width = math.ceil(data["width"] / 16)
        height = math.ceil(data["height"] / 16)
        self.dimensions = f"{width}×{height}"
        size = width * height
        grid = layers["collisions"]["grid"]
        if len(grid) != size:
            raise ValueError(f"{label} has {len(grid)} cells, expected {size}")
        floor = {(i % width, i // width) for i, value in enumerate(grid) if int(value) < 1}
        self.floor = len(floor)
        self.loops = independent_loops(floor, width, height)
        self.open_fraction = f"{len(floor) / size:.0%}"
        entities = layers["entities"]["entities"]
        self.routes = key_routes(floor, entities, routes) if routes else None
        self.patrols = patrol_clearance(floor, entities) if routes else None
        counts = Counter(e["name"] for e in entities)
        enemies = [e for e in entities if e["name"] in {"guard", "turret"}]
        items = [e for e in entities if e["name"] == "item"]
        self.guards = counts["guard"]
        self.posts = sum(
            e["name"] == "guard" and str(e.get("values", {}).get("static")).lower() == "true"
            for e in enemies
        )
        self.turrets = counts["turret"]
        self.enemies = len(enemies)
        self.items = len(items)
        self.spikes = counts["spikes"] + counts["spikesFragile"]
        self.doors = counts["door"]
        self.enemy_sectors = distribution(enemies, width, height)
        self.item_sectors = distribution(items, width, height)
        self.supplies = item_list(e["values"]["type"] for e in items)
        self.drops = item_list(
            e["values"]["loot"] for e in enemies if e.get("values", {}).get("loot")
        )
        if counts["exit"]:
            self.finish = f"{counts['exit']} exit" + ("s" if counts["exit"] > 1 else "")
        else:
            self.finish = "Clear" if enemies else "End"
        self.tiles = len({
            tile for layer in layers.values() for tile in layer.get("data", []) if tile >= 0
        })
        self.ground = len(set(layers["ground"]["data"]) - {-1})
        self.roof = sum(tile >= 0 for tile in layers["roofs"]["data"])
        overlays = zip(layers["main"]["data"], layers["add"]["data"])
        decorated = {
            (i % width, i // width) for i, (main, light) in enumerate(overlays)
            if main >= 0 or light >= 0
        }
        self.detail = f"{len(decorated) / size:.1%}"
        self.floor_detail = f"{len(floor & decorated) / self.floor:.1%}"
        estimate = (
            self.floor / 10 + self.guards * 3 + self.turrets * 5
            + self.doors * 3 + self.items
        )
        self.time = f"{duration(estimate * .75)}–{duration(estimate * 1.25)}"
        if self.finish == "End" or label in {"itch", "lab", "test"}:
            self.time = "—"

    def summary(self):
        return (
            f"| {self.label} | {self.dimensions} | {self.floor} ({self.open_fraction}) "
            f"| {len(self.areas)} | {self.loops} | {len(self.decisions)} | {self.enemies} "
            f"| {self.items} | {self.doors} | {self.detail} | {self.tiles} | {self.time} |"
        )

    def details(self):
        return (
            f"| {self.label} | {self.guards - self.posts} / {self.posts} / {self.turrets} | {self.enemy_sectors} "
            f"| {self.item_sectors} | {self.supplies} | {self.drops} | {self.spikes} "
            f"| {self.roof} | {self.ground} | {self.floor_detail} | {self.finish} |"
        )


# One entry per functional space and per distinct consequential choice. Names
# describe the layout for review and need not appear on screen.
ORIGINAL = {
    "intro": (
        "entry, movement lane, grip lane, staging bay, key gauntlet",
        "use the wall spikes or the open floor",
    ),
    "level0": (
        "silver post, spike lane, northern hall, gold post, eastern pit, link chamber, barrel store",
        "first spike angle, northern hall cover, heal timing, barrel use in the store",
    ),
    "level1": (
        "start booth, southern yard, double lock, turret hall, west arm, east arm, upper store, upper post",
        "south cover, resource before gate, flank around turret, north loop, return for healing",
    ),
    "level2": (
        "start room, southeast bay, southwest bay, north hall",
        "first barrel timing, north doorway choice, north wall or central item",
    ),
    "level3": (
        "arrival, north hall, west store, center, key alcove, east court, south gallery",
        "take key first or scout, first gold gate, stockpile use, south approach, eastern cache timing",
    ),
    "level4": (
        "entry, west hall, northwest block, north infirmary, northeast post, turret court, southwest store, south barracks, key room, east vault",
        "western fork, health detour, northeast route, turret approach, key approach, vault entrance, southern reserve",
    ),
    "level5": (
        "northwest gate, north passage, east yard, west office, inner hall, eastern store, southwest post, turret keep, west annex, south road, southern cache",
        "outer road direction, silver route, southern cache, first inner gate, west annex, health detour, central approach, gold shortcuts, last courtyard",
    ),
    "level6-copy0": ("credits room", ""),
}

EARLY = {
    "level8": ("entry office, key niche, exit hall", ""),
    "level9": ("guard lane, upper detour", "guard lane or northern bypass"),
    "level10": ("crossing, turret bay, supply niche", "optional recovery detour"),
    "level11": ("southern landing, middle walk, upper walk, exit shelf", "healing detour"),
    "level12": ("start, key office, guard lane, locked yard, turret bay, exit", "guard approach, healing detour"),
}

OTHER = {
    "lab": ("outer ring, west lab, entry, east lab, south bay, central yard, far yard", "outer route, lock order, recovery detour"),
    "itch": ("main room, detached island", "center item or side barrels"),
    "test": ("test floor, enclosed bay", "gate selection, supply selection"),
}

CHOICES = {
    "8": (
        "drain or cell block, laundry or court, visitor recovery detour, exercise court flank, "
        "watch house or impound approach, sick bay shortcut, contraband stash, sluice gate choice"
    ),
    "9": (
        "mill or warehouse, overhead service cut, lost property detour, rail or crane crossing, "
        "slag pit cover, west flue or boiler floor, distributor approach, central cache, lift entrance"
    ),
    "10": (
        "barracks or parade ground, depot supplies, hidden dead drop, radio service bypass, "
        "archive or court crossing, inspection court flank, officer's reserve detour, "
        "field hospital diversion, motor gate approach"
    ),
    "11": (
        "key order, failed cultures or vivarium, cold storage detour, archive bypass, "
        "relay or exterior passage, annex shortcut, pharmacy detour, return by observation or triage, "
        "north or south airlock, specimen cage recovery"
    ),
    "12": (
        "powder magazine or ash court, barracks approach, smugglers' well detour, gallery recovery, "
        "court or southern sally port, dais cache, watch or chancellery approach, aqueduct detour, "
        "pump station recovery, tower entrance, bridge cover"
    ),
}


def annotated(label, data, notes):
    areas, decisions = notes
    return Survey(label, data, areas.split(", "), decisions.split(", ") if decisions else [])


def load_groups():
    originals = []
    for name, notes in ORIGINAL.items():
        label = "Original 6" if name == "level6-copy0" else name
        originals.append(annotated(label, historical_map(BEFORE, name), notes))
    other = [annotated(name, historical_map(BEFORE, name), notes) for name, notes in OTHER.items()]
    bonus = annotated("Upstream 7", historical_map(UPSTREAM, "level7"), ("bonus room", ""))
    early = [
        annotated("Old " + name[5:], historical_map(BEFORE, name), notes)
        for name, notes in EARLY.items()
    ]
    connectors = [
        annotated(name, json.loads((MAPS / f"{name}.json").read_bytes()), (room, ""))
        for name, room in (("level6", "east passage"), ("level7", "bonus room"), ("ending", "credits room"))
    ]
    areas = json.loads((ROOT / "bin" / "areas.json").read_bytes())
    routes = json.loads((ROOT / "bin" / "routes.json").read_bytes())
    redesigned = []
    for number, choices in CHOICES.items():
        data = json.loads((MAPS / f"level{number}.json").read_bytes())
        label = number + " " + data["values"]["mission"]
        names = [room[0] for room in areas[number]]
        redesigned.append(Survey(label, data, names, choices.split(", "), routes[number]))
    return {
        "Original campaign": originals,
        "Other repository maps": [bonus] + other,
        "Campaign connections": connectors,
        "First expansion": early,
        "Redesigned missions": redesigned,
    }


def main():
    groups = load_groups()
    lines = [
        "# Sabotage mission benchmarks", "",
        "Map numbers follow the JSON filenames. The original combat maps display their number plus one "
        "and require defeating every enemy. The redesigned missions show titles and use exits, "
        "so players can choose which encounters to engage.", "",
        "Levels 4 and 5 set the late campaign benchmark. They contain 706 and 887 open cells, "
        "10 and 11 functional areas, four or five independent loops, 21 to 24 distinct tile IDs "
        "and overlays on 7.3% to 8.4% of cells. The previous five expansion maps had 93 to 178 open cells "
        "apiece, a single ground tile ID and no overlays.", "",
        "## Layout and pacing", "",
        "Times are planning estimates for a first visit in minutes and seconds. "
        "The counts of areas and choices are design judgments. The remaining measures come from Ogmo data.", "",
    ]
    for group, maps in groups.items():
        lines.extend([
            "### " + group, "",
            "| Map | Grid | Walkable | Areas | Loops | Choices | Foes | Items | Doors | Detail | Tile IDs | Est. time |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(m.summary() for m in maps), "",
        ])
    lines.extend([
        "## Key access and route lengths", "",
        "The first four numeric columns count cells reachable from spawn at each inventory state. "
        "A dash means the silver key must come first. The laboratory permits either key order. "
        "All five exits require both keys.", "",
        "| Mission | No keys | Silver only | Gold only | Both | Shortest | Route A | Route B |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for m in groups["Redesigned missions"]:
        lines.append(f"| {m.label} | " + " | ".join(map(str, m.routes)) + " |")
    lines.extend([
        "", "Distances count four-direction steps from spawn through both key cells to the exit. "
        "The shortest path uses the best available key order. The other two paths follow the "
        "authored test waypoints with the shortest walk between each pair. These checks use the saved "
        "collision and entity layers. They ignore enemy movement, diagonal travel and adjacent key pickup. "
        "They measure geometry independently of browser playtests.", "",
        "At 60 updates per second, full straight movement on clear ground approaches "
        "`0.014 / (1 - 0.82) * 60`, or 4.67 tiles per second. Carrying a barrel reduces that by 66%. "
        "The hero has no jump command. Keys and health pick up on sight within one tile. "
        "Manual grabs reach 0.5 tiles for barrels, 0.7 for other carryable items and two for grabbable foes. "
        "A key stays in inventory and opens matching doors from a neighboring cardinal cell. "
        "These rules come from `Hero.hx`, `Entity.hx`, `Item.hx`, `Door.hx` and `Const.hx`.", "",
        "## Spawn clearance", "",
        "With doors closed, the patrol check follows each mobile guard's row or column to both walls "
        "as in `Mob.hx`. Distances are in tiles from the hero's starting cell to the nearest guard "
        "position anywhere on a lane or post, and to the nearest turret. They ignore cover. "
        "Unalerted guards see up to five tiles and turrets up to eight. The model excludes pursuit "
        "and collisions between characters.", "",
        "| Mission | Patrols | Lane lengths | Nearest guard | Nearest turret |",
        "|---|---:|---:|---:|---:|",
    ])
    for m in groups["Redesigned missions"]:
        lines.append(f"| {m.label} | " + " | ".join(map(str, m.patrols)) + " |")
    lines.extend([
        "", "## Encounters and art", "",
        "Each distribution lists **northwest / northeast / southwest / southeast**, split at the middle "
        "of the full map. Enemy positions describe spawns before patrols move. Posted guards stay "
        "at their assigned cell until alerted and can pursue the hero. "
        "Gold and silver refer to permanent key pickups. Foes can carry additional loot.", "",
        "| Map | Patrol / post / turret | Foes by sector | Items by sector | Placed items | Drops | Spikes | Roof cells | Ground IDs | Open detail | Finish |",
        "|---|---:|---|---|---|---|---:|---:|---:|---:|---|",
    ])
    for maps in groups.values():
        lines.extend(m.details() for m in maps)
    lines.extend([
        "", "## Area and choice audit", "",
        "A room, yard or distinctive section with its own use counts as one area. "
        "A consequential route, resource or encounter decision counts once, even if it recurs. "
        "A forced trip for the only key adds no choice.", "",
        "| Map | Functional areas | Choices counted |", "|---|---|---|",
    ])
    for maps in groups.values():
        for m in maps:
            lines.append(f"| {m.label} | {', '.join(m.areas)} | {', '.join(m.decisions) or '—'} |")
    lines.extend([
        "", "## How to read the counts", "",
        "- **Walkable** counts open cells in the collision layer, including doorways after unlocking. "
        "It includes disconnected floor in test fixtures. Each cell measures 16 pixels per side.",
        "- **Loops** count independent paths around enclosed groups of at least four blocked cells "
        "in the largest connected floor region. Floor connects along edges. Walls also connect at corners. "
        "Smaller props are omitted to reduce noise. Some loops may lead to the same tactical outcome.",
        "- **Detail** counts the percentage of all map cells with a nonempty main or additive tile, counting overlaps once. "
        "**Open detail** applies the same rule only to walkable cells, excluding wall fixtures and background masonry. "
        "**Tile IDs** counts distinct authored IDs across ground, main, add and roof layers. "
        "Auto-rendered walls, shadows and sprites are separate.",
        "- **Estimated time** uses one second per ten open tiles, three per guard or door, five per turret and one per placed item. "
        "The range varies that figure by 25% either way, rounded to five seconds. "
        "This heuristic allows for exploration and encounters. It excludes retries. An exit rush can be much faster.",
        "- **Finish** records the map rule. Clear means all enemies must fall. End means a static room with no exit or auto-clear. "
        "Spikes affect stunned or thrown foes. They do not block walking.",
        "", "## Source notes", "",
        "The local snapshot `770c630` supplies the old missions and original maps. "
        "`level6-copy0.json` preserves the original credits room, also used as `ending.json`. "
        "The bonus room at `4aa3fa1` had a blocked spawn and no exit. "
        "The integrated versions of 6 and 7 are connecting rooms with east exits.", "",
        "The three noncampaign fixtures have no estimated campaign time. "
        "`lab.json` contains 945 collision entries, consistent with its 557×430 pixel bounds "
        "rounded up to 35×27 cells. Its saved 36×28 layer metadata disagrees with that array. "
        "`itch.json` contains a disconnected nine-cell island.", "",
        "From a checkout containing the two historical commits, run `python tools/missions.py` "
        "to generate the maps, room names and route waypoints, then `python tools/level_metrics.py` to refresh this report.",
    ])
    output = ROOT / "review" / "metrics.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
