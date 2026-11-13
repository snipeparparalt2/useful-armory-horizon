#!/usr/bin/env python3
"""Batch C, the soul forge: the upgrade tome (citadel loot that pays for one soul forge upgrade in
place of the full soul jar and the levels).

    python3 tools/gen_batchc_forge.py

Writes the tome's item definition, model and item JSON, its animated texture (a dark leather book
whose soul rune pulses faintly, drawn here pixel by pixel) and merges its name into the lang file
and its id into the creative tab. gen_phase1.py runs it at its soul forge anchor; it only writes
its own files and keys, so it can run any number of times. What the forge does is Armory Lib's,
declared in armory_lib.json (tools/gen_armory_lib.py, `soul_forge`).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_new_art as A  # noqa: E402
import gen_textures as B  # noqa: E402
from gen_phase1 import ASSETS, DATA, NS, edit_json  # noqa: E402
from gen_phase4 import item  # noqa: E402

TOME = "upgrade_tome"
LORE = ["Pays for one soul forge upgrade in place of the soul jar and the levels",
        "The relic is still needed"]
FRAMES = 8

LEATHER = A.ramp('140a1e', '24123a', '3a1e58', '522c76', '6c4096', '9068b8')

# The book, 3/4 from the front: S spine, C cover, P page edges, M metal corner caps, R the rune.
SHAPE = [
    '................',
    '................',
    '...SCCCCCCCCM...',
    '...SCCCCCCCCCM..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCP..',
    '...SCCCCCCCCCM..',
    '...SCCCCCCCCMP..',
    '....PPPPPPPPPP..',
    '................',
]
# The rune on the cover: a soul flame, 5 x 7, its core '5' the brightest.
RUNE = [
    '  3  ',
    '  4  ',
    ' 343 ',
    ' 454 ',
    '34543',
    '45554',
    ' 343 ',
]
RUNE_AT = (6, 4)


def frame(t):
    """One frame of the tome; t from 0 to 1 is the rune's pulse."""
    c = A.canvas()
    for y, row in enumerate(SHAPE):
        for x, ch in enumerate(row):
            if ch == 'S':
                c[y][x] = 'B' if y % 3 else 'A'             # spine, with its bands
            elif ch == 'C':
                # light from the top left, a crease beside the spine
                shade = 3 + (x + y < 11) - (x + y > 20) - (x == 4)
                c[y][x] = 'ABCDEF'[max(1, min(5, shade))]
            elif ch == 'P':
                c[y][x] = 'e' if (x + y) % 2 else 'd'      # page edges
            elif ch == 'M':
                c[y][x] = 's'
    rune = []
    for dy, row in enumerate(RUNE):
        for dx, ch in enumerate(row):
            if ch != ' ':
                x, y = RUNE_AT[0] + dx, RUNE_AT[1] + dy
                c[y][x] = ch
                rune.append((x, y))
    img = A.paint(A.rows_of(c), [A.R['soul'], LEATHER, A.R['bone'], A.R['silver']])
    px = img.load()
    # The faint glow: the cover around the rune takes a little of its light, more at the pulse.
    pulse = 0.5 - 0.5 * math.cos(t * 2 * math.pi)
    glow = A.R['soul'][3]
    for y in range(16):
        for x in range(16):
            if (x, y) in rune or SHAPE[y][x] != 'C':
                continue
            d = min(max(abs(x - rx), abs(y - ry)) for rx, ry in rune)
            if d <= 2:
                px[x, y] = B.mix(px[x, y], glow, (0.30 if d == 1 else 0.14) * (0.6 + 0.4 * pulse))
    for x, y in rune:
        if px[x, y][:3] != A.R['soul'][5][:3]:
            px[x, y] = B.mix(px[x, y], A.R['soul'][5], 0.35 * pulse)
    return img


def main():
    names = item(TOME, "Upgrade tome", LORE, "rare", 16)
    tex = ASSETS / "textures/item" / f"{TOME}.png"
    tex.parent.mkdir(parents=True, exist_ok=True)
    B.strip([frame(f / FRAMES) for f in range(FRAMES)]).save(tex)
    tex.with_name(tex.name + ".mcmeta").write_text(
        '{\n  "animation": { "frametime": 4 }\n}\n', newline="\n")
    edit_json(ASSETS / "lang/en_us.json", lambda lang: lang.update(names))
    tab = f"{NS}:{TOME}"
    edit_json(DATA / "horizon/creative_tab/armory.json",
              lambda t: t["items"].append(tab) if tab not in t["items"] else None)
    print(f"{TOME}: item, model, {FRAMES}-frame texture, name")


if __name__ == "__main__":
    main()
