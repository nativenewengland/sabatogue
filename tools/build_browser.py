"""Refresh the tracked Heaps browser runtime with the campaign's Ogmo resources."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile


ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "res/map"
CLIENT = ROOT / "redist/js/client.js"
INDEX = CLIENT.with_name("index.html")
CAMPAIGN = ["intro", *(f"level{i}" for i in range(13)), "ending"]
RESOURCE = re.compile(rb'(\{ name : "(R_map_\w+)", data : ")[^"]*("})')
SCRIPT = re.compile(rb'src="client\.js(?:\?v=[0-9a-f]+)?"')


def map_resources():
    files = ["ld45.ogmo", "tilesets/tileset.png", "tilesets/markers.png"]
    files.extend(f"{name}.json" for name in CAMPAIGN)
    entries = {}
    for name in files:
        data = (MAPS / name).read_bytes()
        if not name.endswith(".png"):
            # The embedded resources use Windows line endings even on Unix checkouts.
            data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            try:
                level = json.loads(data)
            except ValueError as error:
                raise SystemExit(f"Invalid map resource {name}: {error}") from error
            if name.endswith(".json"):
                verify_transition(name[:-5], level)
        resource = "R_map_" + name.replace("/", "_").replace(".", "_")
        entries[resource.encode()] = base64.b64encode(data).rstrip(b"=")
    return entries


def verify_transition(name, level):
    index = CAMPAIGN.index(name)
    target = level["values"].get("nextLevel", "")
    exits = [e for layer in level["layers"] for e in layer.get("entities", [])
             if e["name"] == "exit"]
    if name == "ending":
        if exits or target:
            raise SystemExit("The credits room must terminate the campaign.")
        return
    expected = CAMPAIGN[index + 1]
    if not target and name.startswith("level"):
        target = "level" + str(int(name[5:]) + 1)
    if target != expected:
        raise SystemExit(f"{name} leads to {target!r}, expected {expected!r}.")
    if name.startswith("level") and int(name[5:]) >= 6 and not exits:
        raise SystemExit(f"{name} needs an exit to advance.")


def pack(runtime):
    entries = map_resources()
    for name in CAMPAIGN:
        filename = name + ".json"
        if f"y{len(filename)}:{filename}t".encode() not in runtime:
            raise SystemExit(f"{filename} missing from Heaps file index. Recompile with --compile.")
    seen = set()

    def embed(match):
        key = match[2]
        if key not in entries:
            return match[0]
        if key in seen:
            raise SystemExit(f"Duplicate resource {key!r}.")
        seen.add(key)
        return match[1] + entries[key] + match[3]

    result = RESOURCE.sub(embed, runtime)
    missing = entries.keys() - seen
    if missing:
        raise SystemExit(f"Missing resources in runtime: {sorted(missing)}")
    return result


def write_atomic(path, content):
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(content)
    try:
        Path(temp.name).replace(path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compile", action="store_true", help="recompile Haxe code first")
    parser.add_argument("--check", action="store_true", help="check for stale resources without writing")
    args = parser.parse_args()
    runtime = CLIENT
    if args.compile:
        runtime = ROOT / "bin/client.js"
        runtime.parent.mkdir(exist_ok=True)
        try:
            subprocess.run(["haxe", "js.hxml"], cwd=ROOT, check=True)
        except FileNotFoundError as error:
            raise SystemExit("Cannot compile js.hxml. The haxe executable is missing from PATH.") from error
        except subprocess.CalledProcessError as error:
            raise SystemExit(error.returncode) from error
    client = pack(runtime.read_bytes())
    version = hashlib.sha256(client.replace(b"\r\n", b"\n")).hexdigest()[:16]
    html, count = SCRIPT.subn(f'src="client.js?v={version}"'.encode(), INDEX.read_bytes())
    if count != 1:
        raise SystemExit("Expected one client.js script in redist/js/index.html.")
    for path, content in [(CLIENT, client), (INDEX, html)]:
        if not path.exists() or path.read_bytes() != content:
            if args.check:
                raise SystemExit(f"Stale {path.name}. Run python tools/build_browser.py")
            write_atomic(path, content)
    print(f"Sabotage {version}: {len(CAMPAIGN)} campaign maps, Ogmo project and both tilesets.")


if __name__ == "__main__":
    main()
