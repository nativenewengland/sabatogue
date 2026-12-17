"""Art direction for the five missions. The generator uses only the stdlib.

Run this file directly (with Pillow) to rebuild the original pixel sprites
that occupy the previously unused rows 12–17 of the project's 32-column sheet.
Rows 0–11 and all existing tile indices are preserved.
"""
from pathlib import Path
from random import Random


# Floor family, wall material, fixtures on south-facing walls.
ROOMS = {
    "cell":     (102, 1, (70, 427, 70, 428)),
    "gate":     (102, 2, (230, 428, 431)),
    "yard":     (99,  2, (433, 70, 230)),
    "office":   (134, 1, (230, 70, 434)),
    "store":    (102, 4, (428, 433, 70)),
    "archive":  (102, 4, (70, 434, 230)),
    "barracks": (102, 2, (70, 434, 70, 428)),
    "tunnel":   (134, 1, (428, 433, 429)),
    "machine":  (102, 1, (428, 431, 430)),
    "medical":  (134, 1, (432, 70, 432)),
    "lab":      (134, 1, (431, 428, 431)),
}


def decorate(m):
    """Apply material and detail passes without changing any navigable cell."""
    rng = Random(45000 + m.number)
    w, h = m.w, m.h
    grid = m.layers["collisions"]["grid"]
    ground, main, glow, roofs = [m.layers[key]["data"] for key in ("ground", "main", "add", "roofs")]
    floor = m.open | set(m.props)
    foundry, underground, citadel = m.number == 9, m.number == 11, m.number == 12
    positions = {(e["x"]//16, e["y"]//16): e for e in m.entities}
    keep_clear = set(positions)
    for (x, y), e in positions.items():
        if e["name"] == "text":
            keep_clear.update((x+dx, y) for dx in range(-2, 3))
        if e["name"] == "turret":
            keep_clear.update((x+dx, y+dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    def cells(x1, y1, x2, y2):
        for y in range(max(0, y1), min(h, y2+1)):
            for x in range(max(0, x1), min(w, x2+1)):
                yield x, y

    def mark(x, y, tile):
        if (x, y) in m.open and (x, y) not in keep_clear and main[y*w+x] < 0:
            main[y*w+x] = tile

    def light(x, y, tile=15):
        # Original orange fixtures use 3x3 cells, blue/violet pools use 4x4.
        side = 3 if tile == 15 else 4
        for a, b in cells(x-1, y-1, x+side-2, y+side-2):
            i = b*w+a
            if glow[i] == -1:
                glow[i] = tile + (b-y+1)*32 + a-x+1

    area, wall = {}, {}
    for name, kind, x1, y1, x2, y2 in m.rooms:
        for p in cells(x1-1, y1-1, x2+1, y2+1):
            if p not in floor:
                wall[p] = ROOMS[kind][1]
            elif x1 <= p[0] <= x2 and y1 <= p[1] <= y2:
                area[p] = kind

    # Edge walls carry the mass of each building. Recessed service channels
    # break up deep negative space beyond them, not playable corridors.
    for x, y in cells(0, 0, w-1, h-1):
        p, i = (x, y), y*w+x
        kind = area.get(p)
        if p not in floor:
            if grid[i] != "2":
                continue  # An explicitly chosen wall material in the plan.
            if p in wall:
                grid[i] = str(wall[p])
            elif any(q in floor for q in cells(x-1, y-1, x+1, y+1)):
                grid[i] = "1" if underground or foundry else "2"
            else:
                grid[i] = "3"
                if 1 < x < w-2 and 1 < y < h-2:
                    variant = ((x*19+y*7+x*y) % 13) % 3
                    main[i] = (449 if foundry else 450 if underground else 448) + 3*variant
            continue
        base = ROOMS[kind][0] if kind else (134 if m.number in (8, 10, 12) else 102)
        if kind == "yard":
            base = 131 if (x//4 + y//3) % 3 == 0 else 99
            if underground:
                base = 134
        ground[i] = base + rng.randrange(3)
        if p in m.props:
            # Collision material 5 draws a rug edge in the original renderer.
            # A dark substrate instead keeps each prop's silhouette readable.
            grid[i] = "3"
            main[i] = {
                "bed": 391 if kind == "medical" else 390,
                "crate": 384 + (x+y)%2,
                "desk": 386 + int((x+y)%3 == 0 or kind == "lab"),
                "plant": 392 if kind == "yard" else 393,
                "machine": 388 if foundry and (x+y)%2 else 389,
                "tank": 397 if foundry and y%2 else 396,
                "rack": 394 if kind in ("office", "archive", "lab") else 395,
                "rubble": 398 if underground or y%2 else 399,
            }[m.props[p]]

    for name, kind, x1, y1, x2, y2 in m.rooms:
        cx, cy = (x1+x2)//2, (y1+y2)//2
        # Room-specific architecture goes on the lintel, leaving the floor
        # and side openings clear for the silhouettes of moving characters.
        for x in range(x1, x2+1):
            i = (y1-1)*w+x
            if (x, y1-1) in floor or (x, y1-1) in keep_clear or (x, y1) not in floor:
                continue
            dx = x-x1
            if kind == "machine" and dx%6 < 4:
                main[i] = 430 if dx%6 == 2 else 429
            elif dx%6 == 1 and kind not in ("yard", "tunnel"):
                light(x, y1-1)
            elif dx%3 == 0 or kind in ("cell", "medical") and dx%2 == 0:
                main[i] = ROOMS[kind][2][(dx//3)%len(ROOMS[kind][2])]
                if citadel and main[i] in (434, 230):
                    main[i] = 435
                if main[i] == 70 and (x, y1) not in keep_clear:
                    glow[i+w] = 72

        # Stretch the two original bordered carpets like nine-slice panels.
        if kind in ("office", "archive", "barracks"):
            width, height = min(7, x2-x1-1), min(5, y2-y1-1)
            if min(width, height) >= 2:
                left, top = cx-(width-1)//2, cy-(height-1)//2
                base = 224 if kind == "office" or citadel else 227
                for x, y in cells(left, top, left+width-1, top+height-1):
                    if (x, y) in m.open:
                        tx = 0 if x == left else 2 if x == left+width-1 else 1
                        ty = 0 if y == top else 2 if y == top+height-1 else 1
                        main[y*w+x] = base + tx + 32*ty

        if kind == "yard" and not underground:
            # Irregular tufts, with the largest clusters at exterior corners.
            for x, y in cells(x1, y1, x2, y2):
                edge = min(x-x1, x2-x) + min(y-y1, y2-y)
                if foundry:
                    if y == cy:
                        mark(x, y, 417)
                    elif edge < 4 and rng.random() < .4:
                        mark(x, y, 421)
                elif edge < 4 and rng.random() < .6:
                    mark(x, y, rng.choice((35, 36, 37, 67, 68, 69)))
                elif rng.random() < .23:
                    mark(x, y, rng.choice((162, 163, 164)))
        elif kind in ("machine", "gate"):
            for x, y in cells(x1, y1, x2, y2):
                if kind == "machine" and y in (y1+1, y2-1) and x1 < x < x2:
                    mark(x, y, 419)
                elif kind == "gate" and x in (cx-1, cx+1):
                    mark(x, y, 418 if foundry else 420)
                elif x == cx and y%3 == 0:
                    mark(x, y, 416)
        elif kind == "tunnel":
            for x, y in cells(x1, y1, x2, y2):
                if (y == cy or x == cx) and (x+y)%4 == 1:
                    mark(x, y, 426)
                elif rng.random() < .15:
                    mark(x, y, 421)
            light(cx, cy, 19)
        elif kind in ("lab", "medical"):
            light(cx, cy, 19)
            for x, y in cells(x1, y1, x2, y2):
                if x in (x1, x2) and y%3 == 1:
                    mark(x, y, 416)
        elif kind == "cell":
            for x in range(x1+1, x2+1, 4):
                mark(x, y2-1, 425)
                mark(x, y1+1, 422)

        # Only roof service spaces and annexes. Never cover a door or sign,
        # or put the hero, exit or an objective under a closed roof.
        if kind in ("store", "tunnel", "barracks", "archive"):
            if not any(p in positions and (
                positions[p]["name"] in ("hero", "exit", "door", "text", "turret")
                or positions[p].get("values", {}).get("type", "").endswith("Key"))
                for p in cells(x1, y1, x2, y2)):
                for x, y in cells(x1, y1, x2, y2):
                    if (x, y) in floor:
                        roofs[y*w+x] = 33
                if kind == "tunnel" or x2-x1 <= 3:
                    for x, y in cells(x1-1, y1-1, x2+1, y2+1):
                        if x < x1 or x > x2 or y < y1 or y > y2:
                            mark(x, y, 421)

    # Local traces make dropped papers, coolant leaks and damage tell a story.
    for (x, y), prop in sorted(m.props.items()):
        if prop in ("machine", "tank") and (x+y)%3 == 0:
            light(x, y, 23 if foundry else 19)
        if prop == "tank":
            mark(x, y+1, 424)
        elif prop == "desk" and x%2 == 0:
            mark(x, y+1, 423)
        elif prop == "rubble":
            mark(x, y-1, 421)
            mark(x+1, y, 421)
        elif prop == "crate" and x%3 == 0:
            mark(x, y+1, 422)
    for (x, y), e in positions.items():
        if e["name"] == "door":
            for a, b in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
                if (a,b) not in floor and (a,b) not in keep_clear:
                    main[b*w+a] = 230 if e["values"]["color"] == "gold" else 434
        if e["name"] == "exit":
            light(x, y, 19)

    # Landmarks occupy existing inaccessible platforms, so a change to
    # structural geometry can never put a large facade across a route.
    def facade(x, y, tile, width, height):
        footprint = list(cells(x, y, x+width-1, y+height-1))
        assert len(footprint) == width*height and floor.isdisjoint(footprint), (m.number, x, y)
        for a, b in footprint:
            main[b*w+a] = tile + (a-x) + 32*(b-y)

    if m.number == 8:
        facade(23, 16, 480, 3, 3)  # Guard post overlooking the exercise court.
        light(24, 16)
        for x in (8, 12, 16):
            main[35*w+x] = 70
            main[37*w+x] = 427
        # Cracked plaster and a loose chain point into the hidden drain.
        for y in range(22, 37):
            if (2, y) in m.open:
                roofs[y*w+2] = 33
        for x, y, tile in ((4, 37, 421), (3, 37, 425), (2, 37, 426), (3, 21, 421)):
            mark(x, y, tile)
        for x in (44, 45, 46):
            main[36*w+x] = 430 if x == 45 else 429
    elif foundry:
        for x, y in ((32, 6), (11, 20), (25, 35)):
            facade(x, y, 483, 3, 3)
            light(x+1, y+1, 23)
        for x, y in ((18, 19), (25, 16), (34, 16), (25, 26), (34, 26)):
            facade(x, y, 486, 2, 2)
        # Broken sleeper marks continue the rail spur into the freight lift.
        for y in range(5, 10):
            mark(6, y, 418)
        for x in range(47, 56):
            mark(x, 23, 417)
        for x in range(46, 49):
            main[27*w+x] = 430 if x == 47 else 429
    elif m.number == 10:
        facade(24, 28, 488, 3, 3)
        facade(41, 20, 491, 4, 3)
        facade(50, 11, 495, 4, 2)
        facade(10, 19, 499, 2, 3)
        for x in (16, 23, 25):
            if m.props.get((x, 7)) == "desk":
                main[7*w+x] = 387
        for x in (20, 22, 24):
            mark(x, 10, 423)
    elif underground:
        for x, y in ((17, 26), (53, 17), (26, 19), (37, 31)):
            facade(x, y, 505, 3, 3)
            light(x+1, y+1, 19)
        for x, y in ((47, 42), (52, 40), (43, 3), (26, 31), (38, 20)):
            facade(x, y, 486, 2, 2)
        for y in (23, 29):
            for x in range(31, 35):
                main[y*w+x] = 431 if x in (32, 33) else 429
        for x in (16, 21):
            for y in range(24, 33, 2):
                mark(x, y, rng.choice((35, 37, 67)))
    elif citadel:
        for x, y in ((36, 40), (37, 22)):
            facade(x, y, 491, 4, 3)
        for x, y in ((24, 4), (49, 4), (29, 7), (44, 7), (22, 9), (51, 9)):
            facade(x, y, 501, 4, 2)
        for x in (36, 40):
            main[5*w+x] = 435
            light(x, 5)
        for y in range(2, 12):
            for x in range(37, 40):
                if (x, y) in m.open:
                    row = 0 if y == 2 else 2 if y == 11 else 1
                    main[y*w+x] = 224 + x-37 + 32*row
        for x, y in ((31, 23), (45, 24), (22, 28), (12, 41), (61, 41)):
            facade(x, y, 499, 2, 3)
        for x in (37, 39):
            main[w+x] = 435


def build_sprites():
    import base64
    import json
    from PIL import Image, ImageDraw

    sheet_path = Path(__file__).resolve().parents[1] / "res/map/tilesets/tileset.png"
    sheet = Image.open(sheet_path).convert("RGBA")
    assert sheet.size == (512, 512)

    # The outlines, iron, brass, brick and leaf ramps match the old walls.
    ink, shade, steel, mid, light = "#0a0e13", "#18212e", "#283746", "#3e556b", "#6e857b"
    paper, ice, mint = "#d6c593", "#9cbab2", "#5df1c3"
    coal, oak, wood, brass = "#26151b", "#634122", "#977240", "#c59d5d"
    red, rust, fire, gold = "#741a20", "#aa4c36", "#ff642b", "#ffd95b"
    green, leaf, moss = "#13281d", "#27523c", "#56904b"

    def begin():
        nonlocal tile, draw
        tile = Image.new("RGBA", (16, 16))
        draw = ImageDraw.Draw(tile)

    def box(x, y, w, h, c):
        draw.rectangle((x, y, x+w-1, y+h-1), fill=c)

    def line(c, *path):
        draw.line(path, fill=c)

    def dot(x, y, c):
        draw.point((x, y), fill=c)

    def emit(i):
        sheet.paste(tile, (16*(i%32), 16*(i//32)))

    tile = draw = None
    for n in (0, 1):
        # Wooden shipping crate and banded provision case.
        begin()
        box(0, 1, 16, 15, ink)
        box(1, 2, 14, 12, oak)
        box(1, 2, 14, 8, wood)
        for y in (4, 7, 10, 13):
            box(1, y, 14, 1, oak if y < 9 else coal)
        box(1, 1, 14, 1, brass)
        if n:
            for x in (2, 11):
                box(x, 1, 3, 13, steel)
                box(x, 1, 1, 9, light)
                dot(x+1, 11, ice)
            box(6, 4, 4, 3, paper)
            box(6, 6, 3, 1, wood)
        else:
            for x in (1, 13):
                box(x, 2, 2, 11, wood)
                box(x, 2, 1, 8, brass)
            line(oak, 2, 9, 13, 1)
            line(brass, 2, 8, 12, 1)
            line(brass, 4, 9, 13, 2)
        emit(384+n)

        # A writing desk with paperwork or an amber glass radio terminal.
        begin()
        box(0, 2, 16, 11, ink)
        box(1, 12, 3, 3, coal)
        box(12, 12, 3, 3, coal)
        box(1, 3, 14, 8, oak)
        box(1, 3, 14, 6, wood)
        box(1, 9, 14, 1, brass)
        if n:
            box(2, 0, 11, 7, ink)
            box(3, 1, 9, 5, steel)
            box(4, 2, 7, 3, green)
            line(mint, 4, 3, 6, 3, 7, 2, 8, 4, 9, 3, 10, 3)
            box(4, 7, 7, 2, shade)
            box(5, 7, 4, 1, mid)
            dot(13, 7, gold)
        else:
            box(3, 4, 5, 5, oak)
            box(4, 3, 5, 5, paper)
            box(5, 4, 3, 1, wood)
            box(5, 6, 2, 1, rust)
            box(11, 4, 2, 3, coal)
            dot(11, 4, gold)
        emit(386+n)

        # Boiler firebox and geared dynamo. Units tile edge to edge.
        begin()
        box(0, 0, 16, 16, ink)
        box(1, 1, 14, 13, steel)
        box(1, 1, 14, 1, light)
        for x in (1, 13):
            box(x, 1, 2, 12, mid)
            dot(x, 2, ice)
            dot(x, 12, ink)
        box(3, 3, 10, 9, ink)
        if n:
            draw.ellipse((4, 3, 11, 10), fill=mid)
            for dx, dy in ((-2, 3), (-3, -2), (2, -3), (3, 2)):
                line(shade, 7, 7, 7+dx, 7+dy)
            box(7, 6, 2, 2, brass)
            box(5, 13, 3, 1, mint)
        else:
            for x, y in ((4, 6), (6, 4), (8, 5), (10, 6)):
                box(x, y, 1, 11-y, fire)
                box(x, 8, 1, 3, gold)
            box(4, 13, 8, 1, rust)
        emit(388+n)

        begin()
        # Barracks blankets or bleached infirmary sheets.
        box(0, 2, 16, 13, ink)
        box(1, 1, 14, 11, steel)
        for x in (0, 14):
            box(x, 1, 2, 12, mid)
            box(x, 1, 2, 1, light)
        box(2, 3, 12, 8, light)
        box(3, 4, 3, 5, paper)
        box(6, 3, 8, 9, light if n else "#334965")
        box(6, 3, 8, 7, ice if n else "#425f84")
        box(6, 3, 1, 8, paper if n else light)
        if n:
            box(10, 4, 1, 5, red)
            box(8, 6, 5, 1, red)
        else:
            box(12, 3, 1, 7, mid)
        emit(390+n)

        begin()
        if n:
            box(4, 7, 8, 8, coal)
            box(5, 9, 6, 5, rust)
            box(4, 9, 8, 2, wood)
        for cx, cy in ((4, 6), (7, 4), (11, 6), (6, 8), (10, 9 if n else 11)):
            draw.ellipse((cx-4, cy-4, cx+4, cy+4), fill=green)
            draw.ellipse((cx-3, cy-3, cx+2, cy+1), fill=leaf)
            line(moss, cx-2, cy-1, cx-1, cy-2, cx, cy-2)
        emit(392+n)

        begin()
        box(0, 0, 16, 16, ink)
        box(1, 1, 14, 13, steel if n else oak)
        box(1, 1, 14, 1, light if n else brass)
        if n:
            for x in (2, 9):
                box(x, 3, 5, 10, mid)
                for y in (4, 6):
                    box(x+1, y, 3, 1, shade)
                box(x, 9, 1, 2, paper)
        else:
            for y in (3, 9):
                box(2, y, 12, 4, coal)
                for j, color in enumerate((rust, paper, green, wood, mid, red)):
                    box(2+2*j, y+(j%2), 1, 4-j%2, color)
                box(1, y+4, 14, 1, wood)
        emit(394+n)

        # Containment vessels with round lids and glass sight gauges.
        begin()
        box(1, 3, 14, 11, ink)
        box(3, 1, 10, 15, ink)
        box(2, 4, 12, 9, steel)
        box(3, 6, 10, 7, red if n else leaf)
        box(4, 9, 8, 3, rust if n else "#278381")
        box(4, 6, 1, 5, gold if n else mint)
        dot(8, 10, fire if n else ice)
        draw.ellipse((2, 0, 13, 6), fill=mid, outline=ink)
        box(5, 1, 6, 1, light)
        box(6, 3, 4, 2, shade)
        box(5, 13, 6, 1, mid)
        emit(396+n)

        begin()
        for x, y, size in ((0, 6, 6), (6, 2, 8), (2, 9, 7), (9, 10, 6), (3, 4, 5)):
            box(x, y, size, 6, ink)
            box(x+1, y, size-1, 4, oak if n else steel)
            box(x+1, y, size-2, 2, rust if n else mid)
            dot(x+1, y, wood if n else light)
        emit(398+n)

    # Floor decals. Transparent gaps preserve each room's floor material.
    begin()
    box(1, 2, 14, 12, ink)
    for x in range(2, 15, 3):
        box(x, 3, 1, 10, steel)
    box(1, 2, 14, 1, mid)
    box(1, 8, 14, 1, shade)
    box(1, 14, 14, 1, steel)
    emit(416)
    for k in (0, 1):
        begin()
        for y in (3, 12):
            box(0, y-1, 16, 3, ink)
            box(0, y, 16, 1, mid)
            dot(8, y, light)
        if k:
            tile = tile.transpose(Image.Transpose.ROTATE_90)
        emit(417+k)
        begin()
        for x in range(-4, 17, 8):
            for n in range(4):
                line("#8b672e", x+n, 9, x+3+n, 6)
        if k:
            tile = tile.transpose(Image.Transpose.ROTATE_90)
        emit(419+k)

    begin()
    line(ink, 0, 13, 4, 10, 4, 8, 10, 6, 14, 1)
    line(ink, 7, 7, 5, 6, 5, 3)
    box(10, 9, 2, 2, steel)
    dot(12, 7, mid)
    dot(4, 11, mid)
    emit(421)
    begin()
    for x, y in ((2, 7), (5, 3), (10, 9)):
        for i in range(3):
            line("#62453b", x+i*2, y, x+i*2-1, y+3)
    emit(422)
    begin()
    for x, y in ((3, 6), (5, 3), (11, 8)):
        box(x, y, 4, 5, oak)
        box(x, y, 4, 4, "#867454")
        box(x+1, y+1, 2, 1, oak)
    emit(423)
    begin()
    for x, y, size in ((10, 6, 2), (6, 9, 4), (13, 12, 1), (2, 5, 1)):
        draw.ellipse((x-size, y-size+1, x+size, y+size), fill="#113a38")
        dot(x, y, "#24705d")
    emit(424)
    begin()
    for i in range(4):
        x, y = 3+i*3, 10-i*2
        draw.ellipse((x-2, y-1, x+2, y+2), outline=mid if i%2 else steel)
    emit(425)
    begin()
    draw.ellipse((2, 2, 13, 13), fill=ink, outline=steel)
    for x in (5, 7, 9, 11):
        box(x, 6, 1, 4, mid)
    emit(426)
    begin()
    for x in (4, 6, 8, 10):
        box(x, 5, 1, 6, "#ab9674")
    line(paper, 3, 10, 11, 5)
    emit(427)

    # Wall fixtures and window inserts.
    begin()
    box(1, 2, 14, 10, shade)
    box(1, 2, 14, 1, mid)
    for y in (4, 6, 8, 10):
        box(3, y, 10, 1, ink)
    emit(428)
    for n in (0, 1):
        begin()
        for y in (1, 8):
            for i, c in enumerate((ink, steel, light, mid, steel, shade, ink)):
                box(0, y+i, 16, 1, c)
            box(1, y, 2, 7, shade)
            box(1, y+1, 1, 5, mid)
        if n:
            draw.ellipse((3, 3, 12, 12), outline=ink, fill=red)
            draw.ellipse((5, 5, 10, 10), outline=rust, fill=shade)
            line(fire, 5, 5, 10, 10)
            line(rust, 10, 5, 5, 10)
        emit(429+n)
    begin()
    box(3, 1, 10, 10, ink)
    box(4, 2, 8, 7, steel)
    for x in (5, 7, 9):
        box(x, 3, 1, 3, mint if x == 5 else light)
    box(5, 7, 4, 1, red)
    dot(10, 7, fire)
    emit(431)
    begin()
    box(2, 0, 12, 12, shade)
    box(3, 1, 10, 10, ice)
    box(4, 5, 8, 2, red)
    box(7, 2, 2, 8, red)
    emit(432)
    begin()
    line(coal, 0, 4, 4, 6, 8, 4, 11, 7, 11, 9, 15, 10)
    line(oak, 3, 6, 5, 11, 3, 15)
    box(9, 8, 2, 2, oak)
    emit(433)
    for n in (0, 1):
        begin()
        box(3, 2, 10, 1, coal)
        box(4, 3, 8, 1, brass)
        for x in range(5, 11):
            box(x, 4, 1, 11-int(abs(7.5-x)), red if n else steel)
            dot(x, 14-int(abs(7.5-x)), brass)
        box(7, 5, 2, 5, brass if n else ice)
        box(6, 6, 4, 1, paper)
        emit(434+n)

    # Three families of recessed channels in the non-playable margins.
    for n, (base, dark, bright) in enumerate((
        ("#10212c", "#121a23", "#1b3943"),
        ("#33161c", "#21151c", "#69301e"),
        ("#10232a", "#0d181e", "#1a3d38"),
    )):
        for variant in range(3):
            begin()
            box(0, 0, 16, 16, base)
            for y, x, length in ((1, 11, 3), (3, 0, 4), (6, 9, 6), (11, 3, 5), (14, 12, 2)):
                if variant == 1 and y%2 or variant == 2 and not y%2:
                    continue
                x = (x+variant*5) % 15
                box(x, y, length, 1, dark)
                box(x+1, y+1, length-1, 1, bright)
            emit(448+n+variant*3)

    # Large features are authored as contiguous pixel surfaces. The map
    # stamps them back as 16 px cells with the same 32-column row stride.
    def panel(w, h, color=steel):
        nonlocal tile, draw
        tile = Image.new("RGBA", (w, h), ink)
        draw = ImageDraw.Draw(tile)
        box(1, 1, w-2, h-4, color)
        box(2, 1, w-4, 1, light)
        box(2, h-5, w-4, 2, shade)
        for x in (3, w-4):
            for y in (3, h-7):
                dot(x, y, ice)

    # Grilled watch post with searchlight windows.
    panel(48, 48)
    for x in (3, 39):
        box(x, 4, 6, 37, shade)
        box(x+1, 4, 2, 37, mid)
        for y in (5, 29, 36):
            box(x, y, 6, 2, light)
    box(10, 5, 28, 23, ink)
    box(12, 7, 24, 17, "#534239")
    for x in range(12, 36, 4):
        box(x, 8, 2, 14, brass)
        box(x, 9, 2, 8, gold)
        box(x+2, 6, 1, 20, shade)
    box(10, 15, 28, 2, shade)
    box(9, 26, 30, 2, light)
    for x in (11, 25):
        box(x, 31, 12, 10, shade)
        for y in (33, 36, 39):
            box(x+1, y, 10, 1, mid)
    emit(480)

    # Riveted ore press with furnace beneath.
    panel(48, 48)
    box(4, 5, 40, 33, ink)
    for x in (5, 38):
        box(x, 6, 5, 33, mid)
        box(x+1, 6, 2, 32, light)
        for y in (6, 13, 33):
            box(x-1, y, 7, 4, steel)
    box(15, 5, 18, 14, mid)
    box(17, 6, 4, 12, light)
    box(12, 16, 24, 6, wood)
    for x in range(13, 34, 5):
        for n in range(2):
            line(shade, x+n, 21, x+3+n, 16)
    box(12, 23, 24, 13, red)
    for x in range(13, 36):
        height = (x*13+x*x)%7 + 4
        box(x, 36-height, 1, height, fire)
        box(x, 35-height//2, 1, height//2+1, gold)
    for x in range(15, 36, 6):
        box(x, 26, 2, 11, ink)
    box(10, 38, 28, 1, rust)
    emit(483)

    panel(32, 32)
    draw.ellipse((4, 3, 27, 26), fill=ink, outline=light)
    for dx, dy in ((-10, 1), (-5, -8), (6, -8), (10, 1), (5, 9), (-5, 9)):
        draw.polygon(((16, 15), (16+dx, 15+dy), (16+dx-dy//3, 15+dy+dx//3)),
                     fill=mid, outline=steel)
    draw.ellipse((12, 11, 19, 18), fill=wood, outline=ink)
    box(15, 14, 2, 2, gold)
    emit(486)

    # Communications dish with hazard beacon.
    panel(48, 48)
    draw.ellipse((6, 18, 41, 41), fill=shade, outline=ink)
    box(14, 16, 20, 18, mid)
    for y in (21, 24, 27, 30):
        box(16, y, 16, 1, steel)
    draw.ellipse((4, 2, 42, 28), fill=mid, outline=ink)
    draw.ellipse((4, 2, 42, 24), fill=light, outline=ice)
    for x, y in ((6, 10), (18, 4), (38, 9), (35, 19), (22, 23), (10, 19)):
        line(mid, 23, 14, x, y)
    draw.ellipse((17, 8, 29, 19), fill=steel)
    line(ink, 23, 14, 29, 1)
    line(shade, 24, 14, 30, 1)
    box(28, 1, 4, 3, rust)
    box(29, 1, 2, 2, gold)
    emit(488)

    # Brass-trimmed standards and masonry piers.
    panel(64, 48, "#452128")
    for x in (4, 49):
        box(x, 5, 11, 35, rust)
        box(x, 5, 3, 35, wood)
        for y in (7, 33):
            box(x-2, y, 15, 4, oak)
            box(x-2, y, 15, 1, brass)
    box(14, 4, 36, 3, brass)
    for x in range(17, 47):
        length = 36-abs(x-32)//2
        box(x, 7, 1, length, red if x%7 else "#861f25")
        dot(x, 6+length, brass)
        dot(x, 5+length, wood)
    draw.polygon(((21, 15), (27, 19), (31, 12), (36, 19), (42, 15),
                  (39, 24), (24, 24)), fill=brass)
    box(24, 25, 16, 2, wood)
    box(26, 25, 11, 1, gold)
    box(30, 19, 3, 3, red)
    emit(491)

    # Large table map with a dotted route and brass pins.
    panel(64, 32, oak)
    box(5, 4, 54, 21, paper)
    for x in range(6, 59, 6):
        box(x, 4, 1, 21, "#bfab7a")
    for y in range(6, 25, 6):
        box(6, y, 53, 1, "#bfab7a")
    draw.polygon(((6, 13), (18, 6), (24, 10), (18, 16), (15, 24), (6, 24)), fill=light)
    draw.polygon(((39, 12), (51, 4), (57, 8), (57, 21), (43, 17)), fill=light)
    for x, y in ((15, 16), (22, 18), (26, 18), (30, 16), (35, 13), (40, 11), (46, 9)):
        box(x, y, 2, 2, red)
    for x, y in ((15, 16), (46, 9)):
        draw.ellipse((x-3, y-3, x+4, y+4), outline=red)
    emit(495)

    panel(32, 48, "#462429")
    for x in (4, 23):
        box(x, 4, 5, 36, rust)
        box(x, 4, 2, 36, wood)
    for y in (4, 33, 39):
        box(2, y, 28, 3, oak)
        box(2, y, 28, 1, brass)
    box(12, 11, 8, 16, ink)
    box(15, 12, 2, 12, fire)
    box(15, 13, 1, 8, gold)
    emit(499)

    panel(64, 32, "#462429")
    for x in range(2, 64, 12):
        box(x, 3, 8, 6, rust)
        box(x, 3, 8, 1, wood)
    box(1, 10, 62, 2, oak)
    for x in (5, 45):
        box(x, 13, 14, 13, ink)
        for n in range(3):
            box(x+2+n*4, 15, 2, 9, rust)
    box(22, 11, 20, 15, red)
    box(24, 11, 16, 2, brass)
    draw.polygon(((27, 16), (30, 19), (32, 15), (34, 19), (37, 16),
                  (36, 22), (28, 22)), fill=brass)
    emit(501)

    # A sealed specimen with three fluid lines.
    panel(48, 48)
    for x in (5, 37):
        box(x, 4, 6, 37, shade)
        box(x+1, 6, 3, 26, green)
        box(x+1, 16, 1, 14, mint)
        box(x+1, 35, 3, 2, gold)
    draw.ellipse((11, 29, 36, 42), fill=shade, outline=ink)
    box(12, 9, 24, 27, ink)
    box(13, 9, 22, 25, "#154749")
    box(16, 12, 15, 22, "#24705d")
    box(15, 14, 1, 17, mint)
    draw.ellipse((12, 3, 35, 13), fill=mid, outline=ink)
    box(17, 5, 13, 1, light)
    draw.ellipse((19, 15, 27, 23), fill=green, outline=mint)
    line(green, 24, 23, 26, 28, 22, 29, 21, 33)
    for x, y in ((27, 29), (21, 25), (30, 17), (28, 14), (31, 24), (19, 30)):
        dot(x, y, mint)
    emit(505)
    sheet.save(sheet_path, optimize=True)

    # Ogmo keeps a cached image in the project alongside its external PNG.
    # Update this field alone, preserving unrelated editor changes verbatim.
    project = sheet_path.parents[1] / "ld45.ogmo"
    raw = project.read_bytes()
    tilesets = json.loads(raw)["tilesets"]
    cache, = [t["image"] for t in tilesets if t["path"] == "tilesets/tileset.png"]
    current = b"data:image/png;base64," + base64.b64encode(sheet_path.read_bytes())
    if cache.encode() != current:
        assert cache and raw.count(cache.encode()) == 1
        project.write_bytes(raw.replace(cache.encode(), current))


if __name__ == "__main__":
    build_sprites()
