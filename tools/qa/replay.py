"""Replay Ogmo waypoints in an instrumented copy of the browser build."""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from heapq import heappop, heappush
from html import unescape
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / "bin"
WEB = ROOT / "redist/js"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
NEIGHBORS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def location(entity):
    return entity["x"] // 16, entity["y"] // 16


class Floor:
    """Plan walkable lines between designer-specified checkpoints."""

    def __init__(self, level):
        width = level["width"] // 16
        layers = {layer["name"]: layer for layer in level["layers"]}
        grid = layers["collisions"]["grid"]
        self.floor = {(i % width, i // width) for i, value in enumerate(grid) if int(value) == 0}
        self.keys = {}
        self.doors = {}
        self.cost = {point: 1.0 for point in self.floor}
        for entity in layers["entities"]["entities"]:
            point = location(entity)
            kind = entity["name"]
            if kind == "hero":
                self.start = point
            elif kind == "exit":
                self.exit = point
            elif kind == "item" and entity["values"]["type"].endswith("Key"):
                self.keys[point] = entity["values"]["type"].removesuffix("Key").lower()
            elif kind == "door":
                self.doors[point] = entity["values"]["color"]
            elif kind in ("guard", "turret"):
                self.avoid(point, kind)

    def avoid(self, point, kind):
        """Favor cover where two otherwise equivalent walkable routes exist."""
        x, y = point
        radius = 8 if kind == "turret" else 4
        for a, b in self.floor:
            distance = (a - x)**2 + (b - y)**2
            if distance > radius**2:
                continue
            steps = max(abs(a - x), abs(b - y))
            ray = ((round(x + (a - x) * i / steps), round(y + (b - y) * i / steps))
                   for i in range(1, steps))
            if all(tile in self.floor for tile in ray):
                if kind == "turret":
                    self.cost[a, b] += 3 + max(0, 10 - distance) * 4
                else:
                    self.cost[a, b] += 0.32 + max(0, 5 - distance) * 0.24

    def walk(self, start, goal, inventory):
        # Dijkstra with a small turn penalty prevents aimless zigzags in open rooms.
        queue = [(0, start, (0, 0), [])]
        visited = set()
        while queue:
            cost, point, previous, path = heappop(queue)
            if point == goal:
                return path
            if (point, previous) in visited:
                continue
            visited.add((point, previous))
            for dx, dy in NEIGHBORS:
                tile = point[0] + dx, point[1] + dy
                if tile not in self.floor or (tile == self.exit and tile != goal):
                    continue
                if tile in self.doors and self.doors[tile] not in inventory:
                    continue
                direction = (dx, dy)
                if (tile, direction) in visited:
                    continue
                score = cost + self.cost[tile] + (0.35 if direction != previous else 0)
                heappush(queue, (score, tile, direction, path + [tile]))
        raise ValueError(f"No path from {start} to {goal} with {inventory}")

    def itinerary(self, points):
        """Only release a direction at a corner or at an explicit checkpoint."""
        start = self.start
        inventory = set()
        steps = []
        length = 0
        for landmark in points:
            if isinstance(landmark, str):
                steps.append(landmark)
                continue
            goal = tuple(landmark)
            segment = [start] + self.walk(start, goal, inventory)
            for previous, current, following in zip(segment, segment[1:], segment[2:]):
                if previous[0] != following[0] and previous[1] != following[1]:
                    steps.append(current)
            if start != goal:
                steps.append(goal)
            inventory.update(self.keys[tile] for tile in segment if tile in self.keys)
            start = goal
            length += len(segment) - 1
        if start != self.exit:
            raise ValueError(f"Route must finish at {self.exit}")
        return steps, length

    def sweep(self, order):
        """Visit every gate after earning its key, including optional shortcuts."""
        result = [tuple(p) for p in order if not isinstance(p, str) and tuple(p) in self.keys]
        gates = set(self.doors)
        while gates:
            nearest = min(gates, key=lambda gate: (math.dist(gate, result[-1]), gate))
            result.append(nearest)
            gates.remove(nearest)
        return result + [self.exit]


def read_level(bundle, number):
    raw = (ROOT / f"res/map/level{number}.json").read_bytes()
    name = f"R_map_level{number}_json".encode()
    embedded = re.search(rb'name : "' + name + rb'", data : "([^"]+)"', bundle)
    if not embedded or json.loads(base64.b64decode(embedded[1] + b"===")) != json.loads(raw):
        raise ValueError(f"Stale level {number} in browser bundle. Run tools/build_browser.py")
    return Floor(json.loads(raw))


def test_page(bundle, job):
    # Expose live values to an observer in this temporary page only.
    observer = """window.inspectGame = () => ({
        game: Game.ME, mobs: en_Mob.ALL, doors: en_Door.ALL, items: en_Item.ALL,
        spikes: en_Spike.ALL, kinds: ItemType, scale: Const.SCALE
    });"""
    runtime = bundle.decode("utf-8")
    if job["number"] == 6:
        # Only the temporary page accepts entry at the first intermission.
        # All later transitions, including the bridge through 7, use live exits.
        predicate = "/^level(8|9|10|11|12)$/"
        if runtime.count(predicate) != 1:
            raise ValueError("Expected the original level fragment allowlist")
        runtime = runtime.replace(predicate, "/^level(6|8|9|10|11|12)$/")
    if runtime.count("Boot.main();") != 1:
        raise ValueError("Unexpected Heaps entry point")
    runtime = runtime.replace("Boot.main();", observer + "\nBoot.main();")
    driver = (HERE / "driver.js").read_text(encoding="utf-8")
    contents = (
        '<pre id="report" hidden></pre><script>const job=' + json.dumps(job) + ";\n" +
        driver + "</script><script>" + runtime.replace("</script", r"<\/script") + "</script>"
    )
    template = (WEB / "index.html").read_text(encoding="utf-8")
    page, count = re.subn(r'<script[^>]*src="client\.js[^"]*"[^>]*></script>',
                          lambda match: contents, template)
    if count != 1:
        raise ValueError("Expected one client.js include")
    return page


def run_browser(args, page, budget, number):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        index = Path(tmp) / "index.html"
        index.write_text(page, encoding="utf-8")
        command = [
            str(args.browser), "--headless=new", f"--user-data-dir={Path(tmp) / 'profile'}",
            "--no-first-run", "--disable-extensions", "--disable-background-networking",
            "--disable-sync", "--no-default-browser-check", "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader", "--mute-audio", f"--window-size={args.size}",
            f"--virtual-time-budget={budget}", "--dump-dom", index.as_uri() + f"#level{number}",
        ]
        process = subprocess.run(command, capture_output=True, timeout=240)
    report = re.search(rb'<pre id="report"[^>]*>(.*?)</pre>', process.stdout, re.S)
    if not report or not report[1]:
        raise RuntimeError(f"No browser report. Edge returned {process.returncode}: {process.stderr[-800:]}")
    return json.loads(unescape(report[1].decode())), process.stdout


def replay(args, bundle, job_info):
    number, route, floor, points = job_info
    steps, length = floor.itinerary(points)
    slug = f"level{number}-{route}" + ("-no-grab" if args.no_grab else "")
    if args.period != 30:
        slug += f"-{args.period}ms"
    job = dict(number=number, path=steps, restart=args.restart and route == "a",
               capture=args.capture, period=args.period, grab=not args.no_grab)
    if route in ("bridge", "campaign"):
        job["follow"] = {}
        routes = json.loads(args.routes.read_bytes()) if route == "campaign" else {}
        for stage in range(7, 13 if routes else 8):
            current = read_level(bundle, stage)
            points = [current.exit] if stage == 7 else routes[str(stage)][args.route == "b"]
            path, extra = current.itinerary(points)
            job["follow"][f"level{stage}"] = path
            length += extra
    page = test_page(bundle, job)
    result, markup = run_browser(args, page, 18000 + length * 510, number)
    result.update(path=steps, bundle=sha256(bundle.replace(b"\r\n", b"\n")).hexdigest()[:16],
                  length=length, screenshots=[], period=args.period, grab=job["grab"])
    for name, body in re.findall(rb'<pre id="capture-(\w+)"[^>]*>data:image/png;base64,([^<]+)</pre>',
                                 markup):
        filename = f"{slug}-{name.decode()}.png"
        (OUTPUT / filename).write_bytes(base64.b64decode(body))
        result["screenshots"].append(filename)
    if route == "sweep" and result["status"].get("doors") != len(floor.doors):
        result["errors"].append("One or more doors did not open")
    if job["restart"] and not result.get("reset"):
        result["errors"].append("Restart did not restore the initial stage")
    if result.get("outOfFrame"):
        result["errors"].append("Player left the camera")
    if result.get("pass") and result.get("unmovedPatrols"):
        result["errors"].append(f"Unmoved patrols at {result['unmovedPatrols']}")
    if result.get("pass") and route != "bridge":
        events = result["events"]
        first = max(i for i, event in enumerate(events) if event[1] in ("start", "restart"))
        inventory = {event[2] for event in events[first:] if event[1] == "key"}
        if inventory != {"SilverKey", "GoldKey"}:
            result["errors"].append("Reached exit without both keys")
        if len({event[2] for event in events if event[1] == "objective"}) < 3:
            result["errors"].append("Objective did not advance through three stages")
    if not result.get("pass") and not result["errors"]:
        result["errors"].append("Ran out of browser time before a stable transition")
    result["pass"] = bool(result.get("pass") and not result["errors"])
    (OUTPUT / f"{slug}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    verdict = "PASS" if result["pass"] else "FAIL"
    print(slug, verdict, f"{length} tiles", result["status"], result["errors"], flush=True)
    return result["pass"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("levels", type=int, nargs="*", default=list(range(8, 13)))
    parser.add_argument("--route", choices=["a", "b", "sweep"], help="Only one route")
    parser.add_argument("--routes", type=Path, default=OUTPUT / "routes.json")
    parser.add_argument("--browser", type=Path, default=EDGE)
    parser.add_argument("--capture", action="store_true", help="Save in-game PNGs to bin/")
    parser.add_argument("--bridge", action="store_true", help="Test level 6 through level 8 only")
    parser.add_argument("--campaign", action="store_true", help="Play from 6 through the original ending")
    parser.add_argument("--restart", action="store_true", help="Test R on route A after collecting a key")
    parser.add_argument("--no-grab", action="store_true", help="Skip Space when guards approach")
    parser.add_argument("--size", default="1040,850", help="Browser width,height in pixels")
    parser.add_argument("--period", type=int, default=30, help="Virtual milliseconds per animation frame")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    if not args.bridge and not args.routes.exists():
        parser.error("Run python tools/missions.py first to generate bin/routes.json")
    bundle = (WEB / "client.js").read_bytes()
    if args.campaign and (args.route == "sweep" or args.bridge):
        parser.error("--campaign supports either route a or b, and includes the bridge")
    if args.bridge or args.campaign:
        floor = read_level(bundle, 6)
        route = "campaign" if args.campaign else "bridge"
        ok = replay(args, bundle, (6, route, floor, [floor.exit]))
        raise SystemExit(0 if ok else 1)
    routes = json.loads(args.routes.read_bytes())
    jobs = []
    for number in args.levels:
        floor = read_level(bundle, number)
        a, b = routes[str(number)]
        for route, points in [("a", a), ("b", b), ("sweep", floor.sweep(a))]:
            if not args.route or route == args.route:
                jobs.append((number, route, floor, points))
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda job: replay(args, bundle, job), jobs))
    raise SystemExit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
