#!/usr/bin/env python3
"""Batch C, the shadow citadel's content: its blocks, items, art, names, recipes and loot.

    python3 -I tools/gen_batchc_citadel.py      (gen_phase1.py runs it at its citadel anchor)

Writes only the citadel's own files (docs/design/batch-c.md, agent D) and merges its names,
tags and creative-tab entries into the shared files without rewriting what is there:

  blocks   shadow_bricks, cracked_, chiseled_, mossy_shadow_bricks, shadow_brick_stairs, _slab,
           _wall (vanilla stair, slab and wall templates, so they place and join as those do),
           shadow_rune_bricks and shadow_rune_pillar (glowing runes: an emissive model element),
           soul_cage (glowing, stands or hangs like a lantern), bone_pile (1 to 4 heaps, built up
           like sea pickles), shackles (on a wall, floor or ceiling), sealed_door (unbreakable;
           Armory Lib opens a whole gate of them for a citadel key)
  items    citadel_key, torn_page_1 to torn_page_6 (the citadel's story in their tooltips)
  loot     chests/shadow_citadel_entrance, _library, _cells, _halls, _treasure
  lore     a "right-click" line on the faded map scrap, which now points to the nearest citadel

Art is drawn here (Pillow), from the palettes of tools/gen_textures.py. Items other agents add
tonight (upgrade_tome, phantom_blade, shadow_crown, the reaper armour) are put in the loot only
once their item files exist; until then they are left out and named on the console, so running
gen_phase1.py again after merging puts them in.
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_textures as B  # noqa: E402
from gen_new_art import R, paint  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NS = "useful_armory"
CONTENT = ROOT / "content"
DATA = CONTENT / "data" / NS
ASSETS = CONTENT / "assets" / NS
TEX = ASSETS / "textures"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", newline="\n")


def edit_json(path, change):
    value = json.loads(path.read_text())
    change(value)
    write_json(path, value)


def save_png(rel, img):
    path = TEX / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


# ------------------------------------------------------------------ palettes
def ramp(*hexes):
    return [B.hx(h) for h in hexes]


BRICK = ramp('0d0c16', '1b1a2a', '262538', '323149', '41405c', '58567a')   # mortar .. highlight
MOSS = ramp('16261a', '213a22', '2f5129', '416a33', '5a8540', '7aa458')
RUNE = ramp('3a1f78', '5a32b0', '8a5af0', 'b48cff', 'dcc8ff', 'f6eeff')      # violet glow
IRON = ramp('101116', '22242b', '363943', '50545f', '727783', '9ca2ad')
SOUL = R['soul']
BONE = R['bone']
PARCH = ramp('4a3a22', '7a6440', 'a89068', 'cbb68c', 'e2d2aa', 'f2e8cc')
INK = ramp('1a1410', '2e241a', '4a3a2a')


def grid_img(g, pal):
    img = Image.new('RGBA', (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = pal[g[y][x]]
    return img


def bricks(seed):
    """Tone grid (0 mortar .. 5 highlight) of shadow bricks: four courses of 4, bricks 8 long,
    every other course offset by 4; each brick bevelled (lit top-left, dark bottom-right)."""
    rnd = random.Random(f"citadel/{seed}")
    g = [[3] * 16 for _ in range(16)]
    for y in range(16):
        course, row = divmod(y, 4)
        off = 0 if course % 2 == 0 else 4
        for x in range(16):
            bx = (x + off) % 8
            if row == 3 or bx == 7:
                g[y][x] = 0
            elif row == 0 or bx == 0:
                g[y][x] = 4
            elif row == 2 or bx == 6:
                g[y][x] = 2
            else:
                g[y][x] = rnd.choice((3, 3, 3, 2, 4))
    for _ in range(6):                                   # a few pale flecks of shadow ore
        x, y = rnd.randrange(16), rnd.randrange(16)
        if g[y][x] == 3:
            g[y][x] = 5
    return g


def cracked(g, seed):
    rnd = random.Random(f"citadel/crack/{seed}")
    g = [r[:] for r in g]
    for _ in range(3):
        x, y = rnd.randrange(2, 14), rnd.randrange(16)
        for _ in range(rnd.randint(4, 8)):
            if 0 <= x < 16 and 0 <= y < 16:
                g[y][x] = 0 if rnd.random() < 0.7 else 1
                if x + 1 < 16 and g[y][x + 1] > 1:
                    g[y][x + 1] = 2
            x += rnd.choice((-1, 0, 1))
            y += 1
    for _ in range(4):                                    # chipped corners
        x, y = rnd.randrange(16), rnd.randrange(16)
        g[y][x] = 1
    return g


def shadow_bricks():
    return grid_img(bricks("bricks"), BRICK)


def cracked_shadow_bricks():
    return grid_img(cracked(bricks("bricks"), "a"), BRICK)


def mossy_shadow_bricks():
    g = bricks("mossy")
    img = grid_img(g, BRICK)
    px = img.load()
    rnd = random.Random("citadel/moss")
    # moss creeps up from the bottom and along the mortar
    for y in range(16):
        for x in range(16):
            reach = 0.03 + 0.45 * (y / 15) ** 3
            if g[y][x] == 0:
                reach += 0.25
            if rnd.random() < reach:
                tone = 2 + (1 if g[y][x] >= 3 else 0) + (1 if rnd.random() < 0.3 else 0)
                px[x, y] = MOSS[min(5, tone)]
    for x in range(16):                                  # a few tufts on the top course
        if rnd.random() < 0.2:
            px[x, 0] = MOSS[3]
    return img


def chiseled_shadow_bricks():
    """A framed panel with the citadel's sigil: a crescent blade over a closed eye."""
    g = [[3] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                g[y][x] = 0
            elif x in (1, 14) or y in (1, 14):
                g[y][x] = 4 if (x == 1 or y == 1) else 1
            elif x in (2, 13) or y in (2, 13):
                g[y][x] = 2
    sigil = [
        "....####....",
        "..##....##..",
        ".#........#.",
        "#..........#",
        "#...####...#",
        "...#....#...",
        "..#.####.#..",
        "...#....#...",
        "....####....",
        "............",
        "...#.##.#...",
        "....#..#....",
    ]
    for dy, row in enumerate(sigil):
        for dx, ch in enumerate(row):
            if ch == '#':
                x, y = 2 + dx, 2 + dy
                g[y][x] = 1
                if y + 1 < 14 and g[y + 1][x] == 3:
                    g[y + 1][x] = 4                     # lit lower lip of the carving
    return grid_img(g, BRICK)


RUNES = [                       # five 3 x 3 glyphs carved into the bricks
    ["#.#", ".#.", "#.#"], ["##.", "#..", "###"], [".#.", "###", ".#."],
    ["#..", "##.", "#.#"], ["###", "..#", ".##"],
]


def rune_bricks():
    g = bricks("runes")
    base = grid_img(g, BRICK)
    glow = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    bp, gp = base.load(), glow.load()
    spots = ((2, 1, 0), (10, 1, 1), (6, 5, 2), (2, 9, 3), (11, 9, 4), (7, 13, 0))
    for x0, y0, k in spots:
        for dy, row in enumerate(RUNES[k]):
            for dx, ch in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if ch == '#' and x < 16 and y < 16:
                    bp[x, y] = RUNE[1]
                    gp[x, y] = RUNE[4] if (dx + dy) % 2 else RUNE[3]
    return base, glow


def rune_pillar():
    """Side: a fluted column with a rune strip down the middle; end: rings round a lit core."""
    side = Image.new('RGBA', (16, 16))
    glow_side = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    sp, gs = side.load(), glow_side.load()
    rnd = random.Random("citadel/pillar")
    for y in range(16):
        for x in range(16):
            if x in (0, 15):
                t = 0
            elif x in (1, 14):
                t = 4 if x == 1 else 1
            elif x in (3, 12):
                t = 1                                    # flutes
            elif x in (4, 13):
                t = 4
            elif 6 <= x <= 9:
                t = 2
            else:
                t = rnd.choice((3, 3, 2))
            if y in (0, 15):
                t = 5 if y == 0 else 0
            sp[x, y] = BRICK[t]
    strip = ["#..#", ".##.", "#..#", "....", ".##.", "#..#", ".##.", "....",
             "##..", ".##.", "..##", "....", ".#..", "###.", ".#..", "...."]
    for y, row in enumerate(strip[1:15], start=1):
        for i, ch in enumerate(row):
            if ch == '#':
                sp[6 + i, y] = RUNE[1]
                gs[6 + i, y] = RUNE[4] if y % 2 else RUNE[3]
    end = Image.new('RGBA', (16, 16))
    glow_end = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    ep, ge = end.load(), glow_end.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            t = 0 if (x in (0, 15) or y in (0, 15)) else (2 if 5.2 <= d <= 6.2 else 3)
            if d <= 2.2:
                t = 1
            ep[x, y] = BRICK[t]
            if d <= 1.6:
                ep[x, y] = RUNE[2]
                ge[x, y] = RUNE[5] if d < 0.8 else RUNE[4]
            elif 5.2 <= d <= 6.2 and (int(math.degrees(math.atan2(y - 7.5, x - 7.5)) + 360) // 45) % 2:
                ge[x, y] = RUNE[3]
    return side, glow_side, end, glow_end


def iron_plate(seed):
    rnd = random.Random(f"citadel/iron/{seed}")
    img = Image.new('RGBA', (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = IRON[rnd.choice((2, 2, 3, 3, 4))]
    return img


def soul_wisp():
    img = Image.new('RGBA', (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, (y - 8.5) * 0.8)
            px[x, y] = SOUL[5 if d < 2.5 else 4 if d < 4.5 else 3 if d < 6.5 else 2]
    return img


def bone_tex():
    """Bone texture for the heap's sticks: pale shaft, knobbly darker ends at each edge."""
    img = Image.new('RGBA', (16, 16))
    px = img.load()
    rnd = random.Random("citadel/bone")
    for y in range(16):
        for x in range(16):
            t = rnd.choice((3, 4, 4, 4, 5))
            if x in (0, 15) or y in (0, 15):
                t = 2
            px[x, y] = BONE[t]
    return img


def skull_tex():
    """A bone skull's faces: eye sockets and teeth on the front half, cracks elsewhere."""
    img = bone_tex()
    px = img.load()
    for x, y in ((4, 6), (5, 6), (4, 7), (5, 7), (10, 6), (11, 6), (10, 7), (11, 7)):
        px[x, y] = BONE[0]
    for x, y in ((7, 9), (8, 9), (8, 10)):
        px[x, y] = BONE[1]
    for x in range(4, 12, 2):
        px[x, 12] = BONE[1]
    return img


def door_panel(seal):
    """The sealed door: a black iron leaf on shadow bricks, bands and rivets, a violet seal line
    (and on the `seal` block a ring with a keyhole) that glows."""
    img = Image.new('RGBA', (16, 16))
    glow = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px, gp = img.load(), glow.load()
    rnd = random.Random(f"citadel/door/{seal}")
    for y in range(16):
        for x in range(16):
            t = rnd.choice((1, 2, 2, 2, 3))
            if x in (0, 15) or y in (0, 15):
                t = 0
            elif y in (3, 12):
                t = 4                                     # iron bands
            elif y in (4, 13):
                t = 1
            px[x, y] = IRON[t]
    for x in (2, 13):
        for y in (3, 12):
            px[x, y] = IRON[5]                            # rivets
    if seal:
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                if 4.4 <= d <= 5.6:
                    px[x, y] = IRON[0]
                    gp[x, y] = RUNE[3] if (x + y) % 3 else RUNE[4]
        for x, y in ((7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8), (7, 9), (8, 9)):
            px[x, y] = IRON[0]                            # keyhole
            if y == 6:
                gp[x, y] = RUNE[5]
    else:
        for y in range(5, 12):                            # a vertical seal line
            px[7, y], px[8, y] = IRON[0], IRON[1]
            gp[7, y] = RUNE[4] if y % 2 else RUNE[3]
    return img, glow


# ------------------------------------------------------------------ item sprites
KEY = [
    "................",
    "................",
    "..00000.........",
    ".0244420........",
    "024aaa420.......",
    "04abbba40.......",
    "04abfba40.......",
    "04abbba40.......",
    "024aaa420.......",
    ".02444205555555.",
    "..0000003444434.",
    "..........4..4..",
    "..........3..3..",
    "..........2..2..",
    "................",
    "................",
]


def citadel_key():
    return paint(KEY, [IRON, RUNE, RUNE, IRON], outline=True)


PAGE_GLYPHS = {   # one small ink drawing per page, 6 x 5, drawn over the writing
    1: [".####.", "#....#", "#.##.#", "#.##.#", "######"],          # a door
    2: ["#.##.#", "######", "#.##.#", "#.##.#", "######"],          # a cage
    3: [".##...", "#..###", ".##.##", "......", "......"],          # a key
    4: ["#....#", ".#..#.", "..##..", ".#..#.", "#....#"],          # broken bridge
    5: ["#####.", "....##", "....#.", "...#..", "..#..."],          # a scythe
    6: ["#.##.#", "######", "#....#", "#....#", "######"],          # a throne
}


def torn_page(n):
    rnd = random.Random(f"citadel/page/{n}")
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = img.load()
    x0, x1, y0, y1 = 2, 13, 1, 14
    for y in range(y0, y1 + 1):
        # ragged torn edges: each row's ends wander a little, one corner is torn away
        left = x0 + rnd.choice((0, 0, 0, 1))
        right = x1 - rnd.choice((0, 0, 1, 1, 2))
        if n % 2 and y > y1 - 4:
            right -= (y - (y1 - 4))
        if not n % 2 and y < y0 + 3:
            left += (y0 + 3 - y)
        for x in range(left, right + 1):
            edge = x in (left, right) or y in (y0, y1)
            px[x, y] = PARCH[2 if edge else rnd.choice((3, 4, 4, 4, 5))]
    for y in range(y0 + 2, y1 - 1, 2):                    # lines of faded writing
        for x in range(x0 + 2, x1 - 1):
            if px[x, y][3] and rnd.random() < 0.62:
                px[x, y] = INK[2] if rnd.random() < 0.6 else PARCH[1]
    gx, gy = (5, 5) if n != 3 else (5, 6)
    for dy, row in enumerate(PAGE_GLYPHS[n]):
        for dx, ch in enumerate(row):
            if ch == '#' and px[gx + dx, gy + dy][3]:
                px[gx + dx, gy + dy] = INK[0]
    for _ in range(3):                                    # stains
        x, y = rnd.randrange(x0 + 1, x1), rnd.randrange(y0 + 1, y1)
        if px[x, y][3]:
            px[x, y] = PARCH[1]
    # outline round the paper
    out = img.copy()
    op = out.load()
    for y in range(16):
        for x in range(16):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < 16 and 0 <= y + dy < 16 and px[x + dx, y + dy][3]:
                    op[x, y] = PARCH[0]
                    break
    return out


# ------------------------------------------------------------------ models
def faces(tex, cull=True, skip=()):
    return {s: {"texture": tex, **({"cullface": s} if cull else {})}
            for s in ("down", "up", "north", "south", "east", "west") if s not in skip}


def el(frm, to, tex, glow=False, cull=False, rot=None, skip=()):
    e = {"from": frm, "to": to, "faces": faces(tex, cull, skip)}
    if glow:
        e.update({"shade": False, "light_emission": 15})
    if rot:
        e["rotation"] = rot
    return e


def glow_cube(base_textures, glow_textures, sides):
    """A full cube from `base_textures` (face -> texture key) and, slightly larger, an emissive
    copy carrying the glow textures on the faces in `sides`."""
    o = 0.005
    return [
        {"from": [0, 0, 0], "to": [16, 16, 16],
         "faces": {s: {"texture": base_textures[s], "cullface": s} for s in base_textures}},
        {"from": [-o] * 3, "to": [16 + o] * 3, "shade": False, "light_emission": 15,
         "faces": {s: {"texture": glow_textures[s], "cullface": s} for s in sides}},
    ]


def stairs_variants(model):
    """Vanilla's stair blockstate (stone_brick_stairs.json's rotations), for our models."""
    y_of = {"east": 0, "south": 90, "west": 180, "north": 270}
    out = {}
    for facing, y in y_of.items():
        for half in ("bottom", "top"):
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                m = model + ("" if shape == "straight" else "_inner" if shape.startswith("inner") else "_outer")
                yy = y
                if half == "bottom" and shape.endswith("left"):
                    yy = (y + 270) % 360
                if half == "top" and shape.endswith("right"):
                    yy = (y + 90) % 360
                v = {"model": m}
                if half == "top":
                    v["x"] = 180
                if yy:
                    v["y"] = yy
                if "x" in v or "y" in v:
                    v["uvlock"] = True
                out[f"facing={facing},half={half},shape={shape}"] = v
    return out


def wall_multipart(post, side, tall):
    parts = [{"when": {"up": "true"}, "apply": {"model": post}}]
    for kind, model in (("low", side), ("tall", tall)):
        for d, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            apply = {"model": model, "uvlock": True}
            if y:
                apply["y"] = y
            parts.append({"when": {d: kind}, "apply": apply})
    return parts


def cage_elements(hanging):
    dy = 1 if hanging else 0
    t = "#iron"
    els = [el([3, dy, 3], [13, dy + 1, 13], t), el([3, dy + 12, 3], [13, dy + 13, 13], t),
           el([4, dy + 13, 4], [12, dy + 14, 12], t)]
    for x, z in ((3, 3), (12, 3), (3, 12), (12, 12)):                    # corner posts
        els.append(el([x, dy + 1, z], [x + 1, dy + 12, z + 1], t))
    for x0, z0, x1, z1 in ((7, 3, 9, 3.5), (7, 12.5, 9, 13), (3, 7, 3.5, 9), (12.5, 7, 13, 9)):
        els.append(el([x0, dy + 1, z0], [x1, dy + 12, z1], t))           # middle bars
    els.append(el([3, dy + 6, 3], [13, dy + 7, 3.5], t))                 # a band round the middle
    els.append(el([3, dy + 6, 12.5], [13, dy + 7, 13], t))
    els.append(el([3, dy + 6, 3.5], [3.5, dy + 7, 12.5], t))
    els.append(el([12.5, dy + 6, 3.5], [13, dy + 7, 12.5], t))
    els.append(el([6, dy + 3, 6], [10, dy + 9, 10], "#wisp", glow=True))  # the caged soul
    els.append(el([7, dy + 9, 7], [9, dy + 10.5, 9], "#wisp", glow=True))
    if hanging:
        els.append(el([7.5, 15, 7.5], [8.5, 16, 8.5], t))                # the hook to the ceiling
    else:
        els.append(el([7, 13, 7], [9, 15, 9], t))                        # a carrying ring
    return els


def bone_pile_elements(n):
    """1 to 4 heaps: crossed bones lying at angles, a skull on the bigger piles."""
    rnd = random.Random(f"citadel/bones/{n}")
    els, count = [], (3, 6, 9, 12)[n - 1]
    for i in range(count):
        layer = i // 4
        length = rnd.choice((6, 7, 8, 9))
        x = rnd.uniform(2, 14 - length)
        z = rnd.uniform(2, 13)
        y = layer * 1.5
        e = el([x, y, z], [x + length, y + 1.5, z + 1.5], "#bone")
        e["rotation"] = {"angle": rnd.choice((-45, -22.5, 0, 22.5, 45)), "axis": "y",
                         "origin": [x + length / 2, y, z + 0.75]}
        els.append(e)
    if n >= 2:
        sx, sz = (9, 4) if n % 2 else (4, 9)
        top = (count // 4) * 1.5
        els.append(el([sx, top, sz], [sx + 4, top + 4, sz + 4], "#skull"))
        els.append(el([sx + 0.5, top, sz + 3.5], [sx + 3.5, top + 1.5, sz + 5], "#skull"))  # jaw
    if n == 4:
        els.append(el([2, 0, 2], [6, 4, 6], "#skull",
                      rot={"angle": 22.5, "axis": "y", "origin": [4, 0, 4]}))
    return els


def shackles_elements(where):
    """`wall`: a ring plate on the wall (the north side of the cell) with chains and two open
    cuffs hanging from it; `floor`: chains and cuffs lying round a floor ring; `ceiling`:
    hanging from the ceiling."""
    t = "#iron"
    if where == "wall":
        els = [el([5, 9, 0], [11, 14, 1], t), el([7, 10, 1], [9, 12, 2.5], t)]
        for i, (x, y) in enumerate(((6.5, 8.5), (5.5, 7), (4.5, 5.5), (9, 8.5), (10, 7), (11, 5.5))):
            els.append(el([x, y, 1.5], [x + 1, y + 1.5, 2.5], t))
        els += [el([3, 3, 1.5], [7, 5, 4.5], t), el([9, 3, 1.5], [13, 5, 4.5], t)]
        return els
    if where == "floor":
        els = [el([6, 0, 6], [10, 1, 10], t), el([7, 1, 7], [9, 2, 9], t)]
        for x, z in ((4, 8), (2.5, 9.5), (10, 8), (11.5, 6.5), (13, 5)):
            els.append(el([x, 0, z], [x + 1.5, 0.75, z + 1], t))
        els += [el([1, 0, 10], [4, 1.5, 13], t), el([12, 0, 2], [15, 1.5, 5], t)]
        return els
    els = [el([5, 15, 5], [11, 16, 11], t)]
    for y in range(13, 5, -2):
        els.append(el([5.5, y, 7.5], [6.5, y + 1.5, 8.5], t))
        els.append(el([9.5, y - 1, 7.5], [10.5, y + 0.5, 8.5], t))
    els += [el([4, 3, 6.5], [8, 5, 9.5], t), el([8, 2, 6.5], [12, 4, 9.5], t)]
    return els


# ------------------------------------------------------------------ blocks
# id: (name, template, properties, extra block-file keys, tab)
BRICK_PROPS = {"hardness": 3.5, "explosion_resistance": 6.0, "sounds": "minecraft:deepslate_bricks"}
BLOCKS = {
    "shadow_bricks": ("Shadow bricks", "minecraft:deepslate_bricks", BRICK_PROPS),
    "cracked_shadow_bricks": ("Cracked shadow bricks", "minecraft:cracked_deepslate_bricks", BRICK_PROPS),
    "chiseled_shadow_bricks": ("Chiseled shadow bricks", "minecraft:chiseled_deepslate", BRICK_PROPS),
    "mossy_shadow_bricks": ("Mossy shadow bricks", "minecraft:mossy_stone_bricks",
                            {**BRICK_PROPS, "sounds": "minecraft:deepslate_bricks"}),
    "shadow_brick_stairs": ("Shadow brick stairs", "minecraft:deepslate_brick_stairs", BRICK_PROPS),
    "shadow_brick_slab": ("Shadow brick slab", "minecraft:deepslate_brick_slab", BRICK_PROPS),
    "shadow_brick_wall": ("Shadow brick wall", "minecraft:deepslate_brick_wall", BRICK_PROPS),
    "shadow_rune_bricks": ("Shadow rune bricks", "minecraft:deepslate_bricks", {**BRICK_PROPS, "light": 7}),
    "shadow_rune_pillar": ("Shadow rune pillar", "minecraft:quartz_pillar", {**BRICK_PROPS, "light": 7}),
    "soul_cage": ("Soul cage", "minecraft:soul_lantern",
                  {"hardness": 3.5, "light": 12, "sounds": "minecraft:lantern"}),
    "bone_pile": ("Bone pile", "minecraft:sea_pickle",
                  {"hardness": 0.5, "light": 0, "sounds": "minecraft:bone_block"}),
    "shackles": ("Shackles", "minecraft:small_amethyst_bud",
                 {"hardness": 1.5, "light": 0, "sounds": "minecraft:iron_chain"}),
    "sealed_door": ("Sealed door", "minecraft:reinforced_deepslate",
                    {"hardness": -1.0, "explosion_resistance": 3600000.0, "light": 3,
                     "sounds": "minecraft:iron_block"}),
}
SHAPES = {
    "soul_cage": {"property": "hanging", "values": {
        "false": [[0.1875, 0, 0.1875, 0.8125, 0.9375, 0.8125]],
        "true": [[0.1875, 0.0625, 0.1875, 0.8125, 1, 0.8125]]}},
    "bone_pile": {"property": "pickles", "values": {
        "1": [[0.125, 0, 0.125, 0.875, 0.1875, 0.875]], "2": [[0.0625, 0, 0.0625, 0.9375, 0.3125, 0.9375]],
        "3": [[0.0625, 0, 0.0625, 0.9375, 0.375, 0.9375]], "4": [[0, 0, 0, 1, 0.4375, 1]]}},
    "shackles": {"property": "facing", "values": {
        "south": [[0.1875, 0.125, 0, 0.8125, 0.875, 0.3125]], "north": [[0.1875, 0.125, 0.6875, 0.8125, 0.875, 1]],
        "east": [[0, 0.125, 0.1875, 0.3125, 0.875, 0.8125]], "west": [[0.6875, 0.125, 0.1875, 1, 0.875, 0.8125]],
        "up": [[0, 0, 0, 1, 0.125, 1]], "down": [[0.25, 0.125, 0.25, 0.75, 1, 0.75]]}},
}
LORE = {
    "sealed_door": ["Sealed by the citadel's wardens. A citadel key opens the whole gate"],
    "soul_cage": ["A soul that never crossed over, kept for its light"],
}
# items: id -> (name, lore lines, rarity, stack)
PAGES = {
    1: ("The Door", ["We raised the citadel below the roots", "of the world, so the dead would have a",
                     "door. Each soul that passed paid the", "Keeper a toll."]),
    2: ("The Toll", ["The Keeper grew fond of the toll. Souls", "that should have gone on were kept in",
                     "cages, to light his halls."]),
    3: ("The Jailer", ["The jailer holds the only key. It sleeps", "in its chains among the cells and wakes",
                       "at the sound of a living heart."]),
    4: ("The Abyss", ["We broke the bridges over the abyss so", "nothing below could cross. The fire ate",
                      "the stones. It is still hungry."]),
    5: ("The Reaper", ["The Keeper is no man now. He took a", "scythe from the forge masters and named",
                       "himself the Reaper of the Vigil."]),
    6: ("The Hoard", ["Behind his throne lies all he took. Who", "carries it out becomes the next Keeper,",
                      "or the next soul in a cage."]),
}
NUMERAL = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI"}
ITEMS = {"citadel_key": ("Citadel key", [("The shadow citadel's jailer kept it.", "gray"),
                                         ("It opens the sealed gate.", "gray")], "rare", 1)}
for _n, (_title, _lines) in PAGES.items():
    ITEMS[f"torn_page_{_n}"] = (f"Torn page {NUMERAL[_n]}: {_title}",
                                [(line, "gray") for line in _lines] + [(f"Page {_n} of 6", "dark_gray")],
                                "uncommon", 16)


def block_files():
    names = {}
    for bid, (name, template, props) in BLOCKS.items():
        decl = {"template": template, "properties": props, "item": True,
                "components": {"minecraft:item_model": f"{NS}:{bid}",
                               "minecraft:item_name": {"translate": f"block.{NS}.{bid}"},
                               "minecraft:max_stack_size": 64,
                               "minecraft:rarity": "rare" if bid == "sealed_door" else "common"}}
        if bid in LORE:
            decl["components"]["minecraft:lore"] = [{"text": t, "color": "gray"} for t in LORE[bid]]
        if bid in SHAPES:
            decl["shapes"] = SHAPES[bid]
        if bid == "shackles":
            decl["collision_shapes"] = {"default": []}
        if bid == "sealed_door":
            decl["state_properties"] = {"part": {"type": "enum", "values": ["panel", "seal"]}}
            decl["default_state"] = {"part": "panel"}
        write_json(DATA / "horizon/block" / f"{bid}.json", decl)
        names[f"block.{NS}.{bid}"] = name
    return names


def m(path):
    return f"{NS}:block/{path}"


def models_and_states():
    bm = ASSETS / "models/block"
    bs = ASSETS / "blockstates"
    im = ASSETS / "models/item"
    cube = lambda tex: {"parent": "minecraft:block/cube_all", "textures": {"all": m(tex)}}  # noqa: E731
    for bid in ("shadow_bricks", "cracked_shadow_bricks", "chiseled_shadow_bricks", "mossy_shadow_bricks"):
        write_json(bm / f"{bid}.json", cube(bid))
        write_json(bs / f"{bid}.json", {"variants": {"": {"model": m(bid)}}})
    tex3 = {"bottom": m("shadow_bricks"), "top": m("shadow_bricks"), "side": m("shadow_bricks")}
    for suffix, parent in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
        write_json(bm / f"shadow_brick_stairs{suffix}.json", {"parent": f"minecraft:block/{parent}", "textures": tex3})
    write_json(bs / "shadow_brick_stairs.json", {"variants": stairs_variants(m("shadow_brick_stairs"))})
    write_json(bm / "shadow_brick_slab.json", {"parent": "minecraft:block/slab", "textures": tex3})
    write_json(bm / "shadow_brick_slab_top.json", {"parent": "minecraft:block/slab_top", "textures": tex3})
    write_json(bs / "shadow_brick_slab.json", {"variants": {
        "type=bottom": {"model": m("shadow_brick_slab")}, "type=top": {"model": m("shadow_brick_slab_top")},
        "type=double": {"model": m("shadow_bricks")}}})
    wall = {"wall": m("shadow_bricks")}
    for suffix, parent in (("_post", "template_wall_post"), ("_side", "template_wall_side"),
                           ("_side_tall", "template_wall_side_tall"), ("_inventory", "wall_inventory")):
        write_json(bm / f"shadow_brick_wall{suffix}.json", {"parent": f"minecraft:block/{parent}", "textures": wall})
    write_json(bs / "shadow_brick_wall.json", {"multipart": wall_multipart(
        m("shadow_brick_wall_post"), m("shadow_brick_wall_side"), m("shadow_brick_wall_side_tall"))})
    # glowing rune bricks and pillar
    all6 = ("down", "up", "north", "south", "east", "west")
    write_json(bm / "shadow_rune_bricks.json", {
        "parent": "minecraft:block/block",
        "textures": {"base": m("shadow_rune_bricks"), "glow": m("shadow_rune_bricks_glow"),
                     "particle": m("shadow_rune_bricks")},
        "elements": glow_cube({s: "#base" for s in all6}, {s: "#glow" for s in all6}, all6)})
    write_json(bs / "shadow_rune_bricks.json", {"variants": {"": {"model": m("shadow_rune_bricks")}}})
    ends = {"down": "#end", "up": "#end", "north": "#side", "south": "#side", "east": "#side", "west": "#side"}
    glows = {"down": "#glow_end", "up": "#glow_end", "north": "#glow_side", "south": "#glow_side",
             "east": "#glow_side", "west": "#glow_side"}
    write_json(bm / "shadow_rune_pillar.json", {
        "parent": "minecraft:block/block",
        "textures": {"side": m("shadow_rune_pillar_side"), "end": m("shadow_rune_pillar_top"),
                     "glow_side": m("shadow_rune_pillar_side_glow"), "glow_end": m("shadow_rune_pillar_top_glow"),
                     "particle": m("shadow_rune_pillar_side")},
        "elements": glow_cube(ends, glows, all6)})
    write_json(bs / "shadow_rune_pillar.json", {"variants": {
        "axis=y": {"model": m("shadow_rune_pillar")},
        "axis=z": {"model": m("shadow_rune_pillar"), "x": 90},
        "axis=x": {"model": m("shadow_rune_pillar"), "x": 90, "y": 90}}})
    # soul cage
    cage_tex = {"iron": m("soul_cage_iron"), "wisp": m("soul_cage_wisp"), "particle": m("soul_cage_iron")}
    for name, hanging in (("soul_cage", False), ("soul_cage_hanging", True)):
        write_json(bm / f"{name}.json", {"parent": "minecraft:block/block", "textures": cage_tex,
                                         "elements": cage_elements(hanging)})
    write_json(bs / "soul_cage.json", {"variants": {
        "hanging=false": {"model": m("soul_cage")}, "hanging=true": {"model": m("soul_cage_hanging")}}})
    # bone pile: each size turned four ways at random
    bone_tex_ = {"bone": m("bone_pile_bone"), "skull": m("bone_pile_skull"), "particle": m("bone_pile_bone")}
    variants = {}
    for n in range(1, 5):
        write_json(bm / f"bone_pile_{n}.json", {"parent": "minecraft:block/block", "textures": bone_tex_,
                                                "elements": bone_pile_elements(n)})
        variants[f"pickles={n}"] = [{"model": m(f"bone_pile_{n}"), **({"y": y} if y else {})}
                                    for y in (0, 90, 180, 270)]
    write_json(bs / "bone_pile.json", {"variants": variants})
    # shackles
    iron = {"iron": m("shackles_iron"), "particle": m("shackles_iron")}
    for where in ("wall", "floor", "ceiling"):
        write_json(bm / f"shackles_{where}.json", {"parent": "minecraft:block/block", "textures": iron,
                                                   "elements": shackles_elements(where)})
    write_json(bs / "shackles.json", {"variants": {
        "facing=south": {"model": m("shackles_wall")}, "facing=west": {"model": m("shackles_wall"), "y": 90},
        "facing=north": {"model": m("shackles_wall"), "y": 180}, "facing=east": {"model": m("shackles_wall"), "y": 270},
        "facing=up": {"model": m("shackles_floor")}, "facing=down": {"model": m("shackles_ceiling")}}})
    # sealed door
    for part in ("panel", "seal"):
        write_json(bm / f"sealed_door_{part}.json", {
            "parent": "minecraft:block/block",
            "textures": {"base": m(f"sealed_door_{part}"), "glow": m(f"sealed_door_{part}_glow"),
                         "edge": m("shadow_bricks"), "particle": m("sealed_door_panel")},
            "elements": glow_cube({"down": "#edge", "up": "#edge", "north": "#base", "south": "#base",
                                   "east": "#base", "west": "#base"},
                                  {s: "#glow" for s in ("north", "south", "east", "west")},
                                  ("north", "south", "east", "west"))})
    write_json(bs / "sealed_door.json", {"variants": {
        "part=panel": {"model": m("sealed_door_panel")}, "part=seal": {"model": m("sealed_door_seal")}}})
    # item models
    item_parent = {bid: bid for bid in BLOCKS}
    item_parent.update({"shadow_brick_wall": "shadow_brick_wall_inventory", "bone_pile": "bone_pile_3",
                        "shackles": "shackles_wall", "sealed_door": "sealed_door_seal"})
    for bid, model in item_parent.items():
        write_json(im / f"{bid}.json", {"parent": m(model)})
        write_json(ASSETS / "items" / f"{bid}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{bid}"}})


def art():
    save_png("block/shadow_bricks.png", shadow_bricks())
    save_png("block/cracked_shadow_bricks.png", cracked_shadow_bricks())
    save_png("block/mossy_shadow_bricks.png", mossy_shadow_bricks())
    save_png("block/chiseled_shadow_bricks.png", chiseled_shadow_bricks())
    base, glow = rune_bricks()
    save_png("block/shadow_rune_bricks.png", base)
    save_png("block/shadow_rune_bricks_glow.png", glow)
    side, gside, end, gend = rune_pillar()
    save_png("block/shadow_rune_pillar_side.png", side)
    save_png("block/shadow_rune_pillar_side_glow.png", gside)
    save_png("block/shadow_rune_pillar_top.png", end)
    save_png("block/shadow_rune_pillar_top_glow.png", gend)
    save_png("block/soul_cage_iron.png", iron_plate("cage"))
    save_png("block/soul_cage_wisp.png", soul_wisp())
    save_png("block/bone_pile_bone.png", bone_tex())
    save_png("block/bone_pile_skull.png", skull_tex())
    save_png("block/shackles_iron.png", iron_plate("shackles"))
    for part, seal in (("panel", False), ("seal", True)):
        img, glow = door_panel(seal)
        save_png(f"block/sealed_door_{part}.png", img)
        save_png(f"block/sealed_door_{part}_glow.png", glow)
    save_png("item/citadel_key.png", citadel_key())
    for n in PAGES:
        save_png(f"item/torn_page_{n}.png", torn_page(n))


def item_files():
    names = {}
    for iid, (name, lore, rarity, stack) in ITEMS.items():
        write_json(ASSETS / "models/item" / f"{iid}.json",
                   {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{iid}"}})
        write_json(ASSETS / "items" / f"{iid}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{iid}"}})
        write_json(DATA / "horizon/item" / f"{iid}.json", {
            "template": "minecraft:iron_ingot",
            "components": {"minecraft:item_model": f"{NS}:{iid}",
                           "minecraft:item_name": {"translate": f"item.{NS}.{iid}"},
                           "!minecraft:cooking_fuel": {}, "!minecraft:repairable": {},
                           "minecraft:lore": [{"text": t, "color": c, "italic": c != "dark_gray"} for t, c in lore]},
            "max_stack_size": stack, "rarity": rarity})
        names[f"item.{NS}.{iid}"] = name
    return names


# ------------------------------------------------------------------ recipes and block loot
I = f"{NS}:"


def recipes():
    rec = DATA / "recipe"
    shaped = {
        "shadow_bricks": (["BBB", "BSB", "BBB"], {"B": "minecraft:stone_bricks", "S": I + "shadow_shard"}, 8),
        "shadow_brick_stairs": (["B  ", "BB ", "BBB"], {"B": I + "shadow_bricks"}, 4),
        "shadow_brick_slab": (["BBB"], {"B": I + "shadow_bricks"}, 6),
        "shadow_brick_wall": (["BBB", "BBB"], {"B": I + "shadow_bricks"}, 6),
        "chiseled_shadow_bricks": (["S", "S"], {"S": I + "shadow_brick_slab"}, 1),
        "shadow_rune_bricks": ([" B ", "BGB", " B "], {"B": I + "shadow_bricks", "G": "minecraft:glowstone_dust"}, 4),
        "shadow_rune_pillar": (["R", "R"], {"R": I + "shadow_rune_bricks"}, 2),
        "soul_cage": (["NBN", "BLB", "NBN"], {"N": "minecraft:iron_nugget", "B": "minecraft:iron_bars",
                                            "L": "minecraft:soul_lantern"}, 1),
        "bone_pile": (["BB", "BB"], {"B": "minecraft:bone"}, 1),
        "shackles": (["NCN", "N N"], {"N": "minecraft:iron_nugget", "C": "minecraft:iron_chain"}, 1),
    }
    for rid, (pattern, key, count) in shaped.items():
        write_json(rec / f"{rid}.json", {"group": NS, "type": "minecraft:crafting_shaped", "pattern": pattern,
                                         "key": key, "result": {"id": I + rid, "count": count}})
    write_json(rec / "mossy_shadow_bricks.json", {
        "group": NS, "type": "minecraft:crafting_shapeless",
        "ingredients": [I + "shadow_bricks", "minecraft:vine"], "result": {"id": I + "mossy_shadow_bricks", "count": 1}})
    write_json(rec / "mossy_shadow_bricks_from_moss.json", {
        "group": NS, "type": "minecraft:crafting_shapeless",
        "ingredients": [I + "shadow_bricks", "minecraft:moss_block"], "result": {"id": I + "mossy_shadow_bricks", "count": 1}})
    write_json(rec / "cracked_shadow_bricks_smelting.json", {
        "type": "minecraft:smelting", "ingredient": I + "shadow_bricks",
        "result": {"id": I + "cracked_shadow_bricks"}, "experience": 0.1, "cookingtime": 200})
    for rid, count in (("shadow_brick_stairs", 1), ("shadow_brick_slab", 2), ("shadow_brick_wall", 1),
                       ("chiseled_shadow_bricks", 1)):
        write_json(rec / f"{rid}_stonecutting.json", {
            "type": "minecraft:stonecutting", "ingredient": I + "shadow_bricks",
            "result": {"id": I + rid, "count": count}})


def block_loot():
    lt = DATA / "loot_table/blocks"
    one = lambda bid, extra=None: {"rolls": 1, "entries": [{"type": "minecraft:item", "name": I + bid, **(extra or {})}],  # noqa: E731
                                   "conditions": [{"condition": "minecraft:survives_explosion"}]}
    for bid in BLOCKS:
        if bid == "sealed_door":
            continue
        if bid == "shadow_brick_slab":
            pools = [one(bid, {"functions": [{"function": "minecraft:set_count", "count": 2, "conditions": [
                {"condition": "minecraft:block_state_property", "block": I + bid, "properties": {"type": "double"}}]}]})]
        elif bid == "bone_pile":
            # a heap gives back the piles it was built from, and a few loose bones
            pools = [one(bid, {"functions": [{"function": "minecraft:set_count", "count": n, "conditions": [
                {"condition": "minecraft:block_state_property", "block": I + bid, "properties": {"pickles": str(n)}}]}
                for n in (2, 3, 4)]}),
                {"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:bone", "functions": [
                    {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0, "max": 2}}]}]}]
        else:
            pools = [one(bid)]
        write_json(lt / f"{bid}.json", {"type": "minecraft:block", "pools": pools})


# ------------------------------------------------------------------ chest loot
def entry(name, weight, lo=1, hi=1, worn=False):
    e = {"type": "minecraft:item", "name": name if ":" in name else I + name, "weight": weight}
    fns = []
    if hi > 1:
        fns.append({"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}})
    if worn:
        fns.append({"function": "minecraft:set_damage", "damage": {"type": "minecraft:uniform", "min": 0.3, "max": 0.8}})
    if fns:
        e["functions"] = fns
    return e


def rolls(lo, hi, entries, nothing=0):
    entries = list(entries)
    if nothing:
        entries.append({"type": "minecraft:empty", "weight": nothing})
    return {"rolls": lo if lo == hi else {"type": "minecraft:uniform", "min": lo, "max": hi}, "entries": entries}


def chance(name, p):
    """A pool that gives `name` with probability p (batch-c.md's percentages)."""
    return {"rolls": 1, "entries": [entry(name, 1)], "conditions": [{"condition": "minecraft:random_chance", "chance": p}]}


# Items other agents add tonight: used only once their files exist (see the module doc).
FOREIGN = {"upgrade_tome", "phantom_blade", "shadow_crown", "reaper_hood", "reaper_robe",
           "reaper_leggings", "reaper_boots"}
PAGE_ENTRIES = [entry(f"torn_page_{n}", 1) for n in PAGES]
CHESTS = {
    "shadow_citadel_entrance": [
        rolls(3, 5, [entry("minecraft:bread", 6, 1, 3), entry("minecraft:torch", 6, 2, 8), entry("minecraft:arrow", 5, 4, 12),
                     entry("minecraft:iron_ingot", 4, 1, 3), entry("minecraft:coal", 5, 2, 5),
                     entry("minecraft:cooked_beef", 3, 1, 3), entry("shadow_shard", 4, 1, 2)]),
        rolls(1, 1, [entry("soul_jar", 2), entry("minecraft:soul_lantern", 3, 1, 2), entry("shadowingot", 2),
                     entry("minecraft:golden_apple", 1)], nothing=4),
    ],
    "shadow_citadel_library": [
        rolls(2, 4, [entry("minecraft:paper", 6, 2, 6), entry("minecraft:book", 5, 1, 3), entry("minecraft:ink_sac", 4, 1, 3),
                     entry("minecraft:feather", 4, 1, 3), entry("minecraft:candle", 4, 1, 3),
                     entry("minecraft:lapis_lazuli", 4, 2, 6), entry("minecraft:experience_bottle", 3, 1, 3)]),
        rolls(1, 2, PAGE_ENTRIES),                        # the citadel's story, a page or two a chest
        rolls(1, 1, [entry("cracked_soul_gem", 2), entry("shadow_shard", 4, 1, 2), entry("tarnished_ring", 2)], nothing=6),
        chance("upgrade_tome", 0.10),
    ],
    "shadow_citadel_cells": [
        rolls(3, 5, [entry("minecraft:bone", 8, 1, 4), entry("minecraft:rotten_flesh", 6, 1, 3),
                     entry("minecraft:string", 4, 1, 3), entry("minecraft:iron_nugget", 5, 2, 6),
                     entry("minecraft:emerald", 2, 1, 2), entry("minecraft:gold_nugget", 3, 2, 6)]),
        rolls(1, 1, [entry("tarnished_ring", 3), entry("shadow_shard", 4, 1, 2), entry("ancient_hilt", 1),
                     entry("shadowdagger", 1, worn=True)], nothing=6),
    ],
    "shadow_citadel_halls": [
        rolls(3, 5, [entry("minecraft:iron_ingot", 5, 1, 4), entry("minecraft:gold_ingot", 4, 1, 3),
                     entry("minecraft:arrow", 5, 4, 12), entry("shadowingot", 4, 1, 2), entry("obsidainingot", 3, 1, 2),
                     entry("shadow_shard", 5, 1, 3), entry("minecraft:diamond", 1)]),
        rolls(1, 2, [entry("shadowsword", 2, worn=True), entry("shadowhelmet", 2, worn=True),
                     entry("shadowboots", 2, worn=True), entry("shadowgreatsword", 1, worn=True),
                     entry("shadowlegs", 1, worn=True), entry("cracked_soul_gem", 2),
                     entry("swordpart3", 1)], nothing=5),
    ],
    "shadow_citadel_treasure": [
        rolls(4, 6, [entry("minecraft:diamond", 4, 1, 3), entry("minecraft:gold_ingot", 6, 3, 8),
                     entry("minecraft:emerald", 5, 2, 6), entry("shadowingot", 6, 2, 4), entry("obsidainingot", 4, 2, 4),
                     entry("ultimatenugget", 3, 1, 3), entry("shadow_shard", 5, 2, 4),
                     entry("minecraft:netherite_scrap", 1), entry("minecraft:enchanted_golden_apple", 1)]),
        rolls(1, 2, [entry("cracked_soul_gem", 4), entry("ancient_hilt", 2), entry("forge_hammer_head", 2),
                     entry("tarnished_ring", 2), entry("swordpart1", 2), entry("swordpart2", 2),
                     entry("swordpart3", 2), entry("ultimateingot", 1), entry("soul_jar_full", 2)]),
        chance("reaper_hood", 0.25), chance("reaper_robe", 0.25), chance("reaper_leggings", 0.25),
        chance("reaper_boots", 0.25), chance("shadow_crown", 0.20), chance("phantom_blade", 0.30),
        chance("upgrade_tome", 0.30),
    ],
}


def chest_loot(known):
    """Writes the five tables. An item of ours that doesn't exist: a foreign one (see FOREIGN)
    is left out and reported; anything else is a mistake and stops the run."""
    left_out, missing = set(), set()
    for name, pools in CHESTS.items():
        kept = []
        for p in pools:
            entries = []
            for e in p["entries"]:
                item = e.get("name", "")
                if e["type"] == "minecraft:item" and item.startswith(I) and item[len(I):] not in known:
                    (left_out if item[len(I):] in FOREIGN else missing).add(item[len(I):])
                    continue
                entries.append(e)
            if any(e["type"] == "minecraft:item" for e in entries):
                kept.append({**p, "entries": entries})
        write_json(DATA / "loot_table/chests" / f"{name}.json", {"type": "minecraft:chest", "pools": kept})
    assert not missing, f"citadel loot names items the mod does not have: {sorted(missing)}"
    return sorted(left_out)


LOOT_TABLES = tuple(CHESTS)          # chests/<these>, used by tools/structures/shadow_citadel.py


# ------------------------------------------------------------------ shared files
SCRAP_LINE = "Right-click: it points to the nearest shadow citadel"


def shared_files(names):
    blocks = [I + b for b in BLOCKS]
    add = lambda vals: (lambda tag: tag.__setitem__("values", tag["values"] + [v for v in vals if v not in tag["values"]])) # noqa: E731
    tags = CONTENT / "data/minecraft/tags/block"
    edit_json(tags / "mineable/pickaxe.json", add(blocks))
    edit_json(DATA / "tags/block/all_blocks.json", add(blocks))
    for tag, bid in (("stairs", "shadow_brick_stairs"), ("slabs", "shadow_brick_slab"), ("walls", "shadow_brick_wall")):
        path = tags / f"{tag}.json"
        if not path.exists():
            write_json(path, {"values": []})
        edit_json(path, add([I + bid]))
    item_tags = CONTENT / "data/minecraft/tags/item"
    for tag, bid in (("stairs", "shadow_brick_stairs"), ("slabs", "shadow_brick_slab"), ("walls", "shadow_brick_wall")):
        path = item_tags / f"{tag}.json"
        if not path.exists():
            write_json(path, {"values": []})
        edit_json(path, add([I + bid]))
    edit_json(ASSETS / "lang/en_us.json", lambda lang: lang.update(names))
    tab = blocks + [I + i for i in ITEMS]
    edit_json(DATA / "horizon/creative_tab/armory.json",
              lambda t: t.__setitem__("items", t["items"] + [i for i in tab if i not in t["items"]]))

    def scrap(item):
        lore = item["components"].setdefault("minecraft:lore", [])
        if not any(isinstance(x, dict) and x.get("text") == SCRAP_LINE for x in lore):
            lore.append({"text": SCRAP_LINE, "color": "gray"})
    edit_json(DATA / "horizon/item/faded_map_scrap.json", scrap)


def main():
    names = block_files()
    names.update(item_files())
    models_and_states()
    art()
    recipes()
    block_loot()
    known = {p.stem for p in (DATA / "horizon/item").glob("*.json")} | {p.stem for p in (DATA / "horizon/block").glob("*.json")}
    left_out = chest_loot(known)
    shared_files(names)
    print(f"citadel: {len(BLOCKS)} blocks, {len(ITEMS)} items, {len(CHESTS)} chest tables")
    if left_out:
        print(f"citadel: NOTE left out of the loot until they exist (rerun after merging): {', '.join(left_out)}")


if __name__ == "__main__":
    main()
