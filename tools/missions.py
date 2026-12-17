"""Compile hand-authored mission plans to standard Ogmo levels. No game runtime dependencies."""
import argparse
from collections import deque
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "res" / "map"
PROJECT = json.loads((MAP / "ld45.ogmo").read_bytes())
DEFS = {e["name"]: e for e in PROJECT["entities"]}
TITLES = {
    8: ("The Prison Complex", 54, 42),
    9: ("The Industrial Foundry", 60, 46),
    10: ("The Military Headquarters", 64, 49),
    11: ("The Underground Laboratory", 66, 53),
    12: ("The Final Citadel", 78, 58),
}


def rect_cells(x1, y1, x2, y2):
    assert x1 <= x2 and y1 <= y2
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            yield x, y


def neighbors(x, y):
    return {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}


class Mission:
    def __init__(self, number):
        self.number = number
        self.title, self.w, self.h = TITLES[number]
        self.data = json.loads((MAP / "ending.json").read_bytes())
        self.data.update(width=self.w * 16, height=self.h * 16)
        self.layers = {layer["name"]: layer for layer in self.data["layers"]}
        for layer in self.layers.values():
            layer.update(gridCellsX=self.w, gridCellsY=self.h)
            if "data" in layer:
                tile = 135 if layer["name"] == "ground" else -1
                layer["data"] = [tile] * (self.w * self.h)
        self.grid = self.layers["collisions"]["grid"] = ["2"] * (self.w * self.h)
        self.entities = self.layers["entities"]["entities"] = []
        self.rooms = []
        self.props = {}
        self.open = set()
        self.routes = []
        self.hints = ()

    def room(self, name, kind, x1, y1, x2, y2):
        self.rooms.append((name, kind, x1, y1, x2, y2))
        self.rect(x1, y1, x2, y2)

    def rect(self, x1, y1, x2, y2):
        for x, y in rect_cells(x1, y1, x2, y2):
            assert 0 < x < self.w - 1 and 0 < y < self.h - 1, (x, y)
            self.open.add((x, y))
            self.grid[y * self.w + x] = "0"

    def path(self, *points, width=2):
        for (a, b), (x, y) in zip(points, points[1:]):
            assert a == x or b == y, (a, b, x, y)
            self.rect(min(a, x), min(b, y), max(a, x) + width - 1, max(b, y) + width - 1)

    def wall(self, x1, y1, x2, y2, cid=2):
        for x, y in rect_cells(x1, y1, x2, y2):
            assert 0 <= x < self.w and 0 <= y < self.h
            self.open.discard((x, y))
            self.grid[y * self.w + x] = str(cid)

    def prop(self, x, y, kind):
        self.props[x, y] = kind
        self.wall(x, y, x, y, 5)

    def furnish(self, kind, *points):
        for x, y in points:
            self.prop(x, y, kind)

    def entity(self, name, x, y, **values):
        spec = DEFS[name]
        e = dict(name=name, id=len(self.entities), _eid=spec["exportID"],
                 x=x * 16, y=y * 16, originX=spec["origin"]["x"], originY=spec["origin"]["y"])
        if values:
            e["values"] = values
        self.entities.append(e)

    def hero(self, x, y):
        self.entity("hero", x, y)

    def exit(self, x, y):
        self.entity("exit", x, y)

    def sign(self, x, y, text):
        self.entity("text", x, y, str=text, color="#ffda80ff", bg="")

    def door(self, x, y, color="gold"):
        self.entity("door", x, y, color=color)

    def item(self, x, y, kind):
        self.entity("item", x, y, type=kind)

    def guard(self, x, y, direction="left", static=False, loot=""):
        self.entity("guard", x, y, patrol=direction, static=str(static).lower(), loot=loot)

    def turret(self, x, y):
        self.entity("turret", x, y, loot="")

    def spike(self, x, y, fragile=False):
        self.entity("spikesFragile" if fragile else "spikes", x, y)

    def reachable(self, start, blocked):
        seen = {start}
        todo = deque([start])
        while todo:
            p = todo.popleft()
            for q in (neighbors(*p) & self.open) - blocked - seen:
                seen.add(q)
                todo.append(q)
        return seen

    def validate(self):
        occupied, doors, keys = {}, {}, {}
        for e in self.entities:
            p = e["x"] // 16, e["y"] // 16
            name = e["name"]
            if name == "text":
                continue
            assert p in self.open and p not in occupied, (self.number, p, name, occupied.get(p))
            occupied[p] = name
            if name == "door":
                doors[p] = e["values"]["color"]
                x, y = p
                assert neighbors(x, y) & self.open in (
                    {(x-1, y), (x+1, y)}, {(x, y-1), (x, y+1)}), ("gate", p)
            if name == "item" and e["values"]["type"].endswith("Key"):
                keys[e["values"]["type"]] = p
        start, = [p for p, name in occupied.items() if name == "hero"]
        end, = [p for p, name in occupied.items() if name == "exit"]
        assert not self.open.intersection(self.props)
        assert self.open == {(i % self.w, i // self.w) for i, c in enumerate(self.grid) if int(c) == 0}
        first = self.reachable(start, set(doors))
        second = self.reachable(start, {p for p, color in doors.items() if color == "gold"})
        full = self.reachable(start, set())
        assert keys["SilverKey"] in first, "Silver key unreachable"
        if self.number == 11:
            gold_only = self.reachable(start, {p for p, color in doors.items() if color == "silver"})
            assert keys["GoldKey"] in first and end not in gold_only, "Check independent wings"
        else:
            assert keys["GoldKey"] in second - first, "Check silver locks"
        assert end in full - second, "Check gold locks"
        assert full == self.open, ("disconnected", len(self.open-full), sorted(self.open-full)[:10])
        assert len(self.routes) == 2
        for route in self.routes:
            assert tuple(route[-1]) == end
            for pt in route:
                assert tuple(pt) in full, ("waypoint", pt)
        print(self.number, self.title, "reachable before / silver / gold:", len(first), len(second), len(full))

    def write(self):
        intro, silver, gold = self.hints
        self.data["values"] = dict(nextLevel="ending" if self.number == 12 else f"level{self.number+1}",
                                   mission=self.title, briefing=intro, silverHint=silver, goldHint=gold)
        if self.number == 11:
            self.data["values"]["bothHint"] = "Enter the core from N or S"
        self.validate()
        (MAP / f"level{self.number}.json").write_text(json.dumps(self.data, indent=2) + "\n",
                                                       encoding="utf-8", newline="\n")


def generate(numbers, layout_only=False):
    if not layout_only:
        from mission_art import decorate
    plans = {}
    for number in numbers:
        if number in (10, 12):
            import strongholds
            plan = strongholds.headquarters if number == 10 else strongholds.citadel
        else:
            import facilities
            plan = getattr(facilities, {8: "prison", 9: "foundry", 11: "laboratory"}[number])
        m = Mission(number)
        plan(m)
        if not layout_only:
            decorate(m)
        m.write()
        plans[str(number)] = m
    (ROOT / "bin").mkdir(exist_ok=True)
    for filename, field in [("routes", "routes"), ("areas", "rooms")]:
        path = ROOT / "bin" / (filename + ".json")
        result = json.loads(path.read_bytes()) if path.exists() and len(plans) < 5 else {}
        result.update({n: getattr(m, field) for n, m in plans.items()})
        path.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("levels", type=int, nargs="*", default=list(TITLES))
    parser.add_argument("--layout-only", action="store_true", help="Skip decoration for route testing")
    args = parser.parse_args()
    generate(args.levels, args.layout_only)

