"""Generate a standalone, spoiler-marked guide from the map renders and browser captures."""
import base64
from html import escape
from pathlib import Path
import re
import struct


ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "review"
STORIES = {
    8: ("Prison", "Break out of the south cells and reach the river sluice.",
        "Slip into the laundry drain behind the damaged bunk or leave through the cell block. "
        "The watch house and impound both lead to the warden. The sick bay opens a return route."),
    9: ("Foundry", "Cross the production floor and escape by freight lift.",
        "The stamping mill gives you an early view of the boiler gallery. Going through the "
        "warehouse instead puts you on the rail line. Look for a stash off the maintenance passage."),
    10: ("Headquarters", "Get into Signals, reach Command and leave by the motor gate.",
         "A dead drop hides behind the barracks. Take the archive stacks for a shorter, guarded "
         "approach, or trade distance for supplies along the inspection court and field hospital."),
    11: ("Laboratory", "Open the double seal on Experiment Zero.",
         "The west specimen vault and east isolation ward can be visited in either order. "
         "Both airlocks work. The damaged annex leads back to the lower entrance. "
         "Save the pharmacy for a difficult return trip."),
    12: ("Citadel", "Take the crown vault key and cross the twin towers.",
         "Approach the vault from the inner court or follow the aqueduct under the freight yard. "
         "The tower wings offer more cover than the central bridge. Look for aid at the foot of the bridge."),
}


def figure(path, label):
    raw = (REVIEW / (path + ".png")).read_bytes()
    width, height = struct.unpack(">II", raw[16:24])
    pixels = base64.b64encode(raw).decode()
    return (f'<figure><button class="photo" aria-label="Enlarge {label}">'
            f'<img alt="{label}" width="{width}" height="{height}" loading="lazy" '
            f'src="data:image/png;base64,{pixels}"></button>'
            f'<figcaption>{label}</figcaption></figure>')


def mission(number, rows):
    short, objective, tip = STORIES[number]
    key = str(number)
    title, grid, floor, areas, loops, choices, foes, items, doors, detail, tiles, estimate = rows[key]
    previous = rows["Old " + key]
    return f"""
    <section id="level{number}">
      <div class="row"><span class="tag">Mission {number:02} &nbsp; / &nbsp; {grid.replace('x',' × ')} tiles</span>
        <a class="play" href="https://nativenewengland.github.io/sabatogue/#level{number}">Play {short} &nbsp; ▶</a></div>
      <h2>{title.split(' ', 1)[1]}</h2>
      <p class="objective">{objective}</p>
      <p class="numbers">{areas} areas · {foes} enemies · {items} items · {doors} locks · {estimate.replace('-', '–')} estimated</p>
      <div class="pair">
        <div>{figure('before'+key,'Previous map · '+previous[1]+' tiles')}
             <p>{previous[2].split()[0]} → {floor.split()[0]} walkable tiles<br>
                {previous[3]} → {areas} areas<br>{previous[10]} → {tiles} tile designs</p>
             <p>{tip}</p></div>
        {figure('level'+key,'New floor plan · '+short)}
      </div>
      <details><summary>Roof plan and in-game screenshots</summary>
        <div class="gallery">
        {figure('roofs'+key,short+' · roof plan')}
        {figure('screenshots/before'+key,short+' · previous build')}
        {figure('screenshots/level'+key+'-start',short+' · starting point')}
        {figure('screenshots/level'+key,short+' · in play')}
        </div>
      </details>
    </section>"""


def main():
    metrics = (REVIEW / "metrics.md").read_text(encoding="utf-8")
    rows = {}
    for row in metrics.splitlines():
        cols = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cols) == 12 and re.fullmatch(r"\d+[x×]\d+", cols[1]):
            name = cols[0].split()[0] if cols[0][0].isdigit() else cols[0]
            rows[name] = cols
    links = "".join(f'<a href="#level{n}">{n:02} {STORIES[n][0]}</a>' for n in STORIES)
    missions = "".join(mission(n, rows) for n in STORIES)
    originals = "".join(figure(f"level{n}", f"Campaign map {n}") for n in range(8))
    comparison = []
    for k in [*(f"level{n}" for n in range(8)), *map(str, STORIES)]:
        cells = [escape(c) for c in rows[k]]
        if k.isdigit():
            cells[0] = k + " " + STORIES[int(k)][0]
        else:
            cells[0] = "Map " + k[5:]
        comparison.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
    page = Path(__file__).with_name("field_guide.html").read_text(encoding="utf-8")
    for key, content in (("NAV", links), ("TABLE", "".join(comparison)), ("ORIGINALS", originals),
                         ("MISSIONS", missions)):
        page = page.replace(f"<!--{key}-->", content)
    output = ROOT / "bin/missions.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(page, encoding="utf-8")
    print(f"{output.name} contains {page.count('<figure>')} previews, {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
