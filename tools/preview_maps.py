"""Draw static cutaways from Ogmo data, using the game's tiles and sprite atlas.

Run python tools/preview_maps.py with Pillow installed. The defaults compare
against the last local versions of the short missions, before the redesign.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image, ImageChops, ImageOps


ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "res"
BEFORE = "770c63038a8bbd2434e805bc192c33f0f58bfb05"


def sheet_tiles():
    sheet = Image.open(RES / "map/tilesets/tileset.png").convert("RGBA")
    return [sheet.crop((x, y, x+16, y+16))
            for y in range(0, sheet.height, 16) for x in range(0, sheet.width, 16)]


def atlas_sprites():
    """Unpack trimmed TexturePacker sprites, including their bottom offsets."""
    atlas = Image.open(RES / "atlas/tiles.png").convert("RGBA")
    metadata = (RES / "atlas/tiles.atlas").read_text()
    sprites = {}
    for name, raw in re.findall(r"^(\w+)\n((?:  .+\n?)+)", metadata, re.M):
        fields = dict(part.strip().split(": ") for part in raw.strip().splitlines())
        def pair(key):
            return map(int, fields[key].split(", "))
        x, y = pair("xy")
        w, h = pair("size")
        a, b = pair("orig")
        dx, dy = pair("offset")
        sprite = Image.new("RGBA", (a, b))
        sprite.paste(atlas.crop((x, y, x+w, y+h)), (dx, b-h-dy))
        sprites[name] = sprite
    return sprites


def draw_sign(canvas, entity, sprites):
    info = entity["values"]
    x, y = entity["x"]+8, entity["y"]+8
    if info.get("bg") in sprites:
        panel = sprites[info["bg"]]
        canvas.alpha_composite(panel, (x-panel.width//2, y-panel.height//2+2))
    font = Image.open(RES / "fonts/minecraftiaOutline.png").convert("RGBA")
    glyphs = {g.get("code"): g for g in ElementTree.parse(RES / "fonts/minecraftiaOutline.fnt").getroot()}
    for row, line in enumerate(info["str"].splitlines()):
        letters = [glyphs.get(c, glyphs[" "]) for c in line]
        left = x - sum(int(g.get("width")) for g in letters)//2
        for glyph in letters:
            sx, sy, w, h = map(int, glyph.get("rect").split())
            ox, oy = map(int, glyph.get("offset").split())
            letter = font.crop((sx, sy, sx+w, sy+h))
            tint = Image.new("RGBA", (w, h), info["color"][:7])
            canvas.alpha_composite(ImageChops.multiply(letter, tint), (left+ox, y-6+oy+row*12))
            left += int(glyph.get("width"))


def render(data, tiles, sprites, roofs=False):
    w, h = data["width"]//16, data["height"]//16
    layers = {layer["name"]:layer for layer in data["layers"]}
    entities = layers["entities"]["entities"]
    grid = list(map(int, layers["collisions"]["grid"]))
    roof = layers["roofs"]["data"]
    canvas = Image.new("RGBA", (16*w, 16*h), "#12111b")

    def solid(x, y):
        return 0 <= x < w and 0 <= y < h and grid[y*w+x] > 0

    def covered(x, y):
        return 0 <= x < w and 0 <= y < h and roof[y*w+x] >= 0

    for layer in ("ground", "collisions", "main", "add"):
        if layer == "collisions":
            for i, cid in enumerate(grid):
                if not cid:
                    continue
                x, y = i % w, i // w
                below = solid(x, y+1)
                canvas.alpha_composite(tiles[(cid+2)*32 + int(below)], (x*16, y*16))
                if cid != 5 and not below:
                    shadow = tiles[3+i%3].copy()
                    shadow.putalpha(shadow.getchannel("A").point(lambda p: int(p*.30)))
                    canvas.alpha_composite(shadow, (x*16, y*16+16))
            continue
        for i, tile in enumerate(layers[layer]["data"]):
            if tile < 0:
                continue
            x, y = i%w*16, i//w*16
            if layer == "add":
                bright = Image.new("RGB", (16, 16))
                bright.paste(tiles[tile], mask=tiles[tile])
                base = canvas.crop((x, y, x+16, y+16)).convert("RGB")
                canvas.paste(ImageChops.add(base, bright), (x, y))
            else:
                canvas.alpha_composite(tiles[tile], (x, y))

    spikes = {(e["x"]//16, e["y"]//16) for e in entities if e["name"].startswith("spikes")}
    for e in sorted(entities, key=lambda e: (e["name"] != "text", e["y"])):
        name, values = e["name"], e.get("values", {})
        x, y = e["x"]//16, e["y"]//16
        px, py = x*16+8, y*16+8
        if name == "text":
            draw_sign(canvas, e, sprites)
            continue
        if name == "door":
            vertical = solid(x, y+1)
            key = "door" if values["color"] == "gold" else "doorSilver"
            sprite = sprites[key+("V" if vertical else "H")]
            py += 8
            if vertical:
                px += 6 if covered(x-1, y) else -6
        elif name.startswith("spikes"):
            sprite = sprites["spike" if name == "spikes" else "spikeFragile"]
            if solid(x, y+1) and (x, y-1) not in spikes:
                py += 8
            elif solid(x, y-1) and (x, y+1) not in spikes:
                sprite = sprite.rotate(180)
                py += 6
            elif solid(x-1, y):
                sprite = sprite.rotate(-90)
                py += 8
            elif solid(x+1, y):
                sprite = sprite.rotate(90)
                py += 8
        else:
            key = {"hero": "heroIdle0", "guard": "guardIdle0", "turret": "turret0",
                   "item": values.get("type")}.get(name, name)
            sprite = sprites[key]
            if name == "guard" and values.get("patrol") == "left":
                sprite = ImageOps.mirror(sprite)
            if name in ("exit", "turret"):
                py += sprite.height//2
        canvas.alpha_composite(sprite, (px-sprite.width//2, py-sprite.height))

    if roofs:
        for i, tile in enumerate(roof):
            if tile < 0:
                continue
            x, y = i%w, i//w
            tx = 0 if not covered(x-1, y) else 2 if not covered(x+1, y) else 1
            ty = 0 if not covered(x, y-1) else 2 if not covered(x, y+1) else 1
            canvas.alpha_composite(tiles[ty*32+tx], (x*16, y*16-8))
    return canvas.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", default=BEFORE, help="Git revision with the previous levels")
    parser.add_argument("--out", type=Path, default=ROOT / "review")
    parser.add_argument("--roofs", action="store_true", help="Also render an overhead roof view")
    parser.add_argument("numbers", type=int, nargs="*", default=range(13))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tiles, sprites = sheet_tiles(), atlas_sprites()
    for i in args.numbers:
        path = f"res/map/level{i}.json"
        if i >= 8 and args.before:
            before = subprocess.check_output(["git", "show", f"{args.before}:{path}"], cwd=ROOT)
            render(json.loads(before), tiles, sprites).save(args.out / f"before{i}.png")
        level = json.loads((ROOT / path).read_text(encoding="utf-8-sig"))
        render(level, tiles, sprites).save(args.out / f"level{i}.png")
        if args.roofs:
            render(level, tiles, sprites, True).save(args.out / f"roofs{i}.png")


if __name__ == "__main__":
    main()
