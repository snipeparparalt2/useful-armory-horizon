#!/usr/bin/env python3
"""Batch C, souls: the phantom blade, the shadow crown and the reaper's armour, with their art,
and the charged-attack line on the greatswords and halberds.

    python3 tools/gen_batchc_souls.py            # tools/gen_phase1.py calls it
    python3 tools/gen_batchc_souls.py --preview DIR   # the art only, 8x, to look at

Writes only its own files (item and equipment data, models, textures) and merges its names into
the language file and its items into the creative tab. The items are loot (the citadel and the
reaper drop them), so there are no recipes. What they do needs Armory Lib, declared by
armory_lib() below, which tools/gen_armory_lib.py calls at its Batch C souls anchor.

Art: 16x16 icons and the worn layers (128x64, as the mod's other armour) drawn here, our own
pixels: a hooded dark-violet reaper style with faint soul-cyan accents. The worn layers have an
`_e` twin holding only the glowing pixels (eyes, stitches), which Horizon draws full bright.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_new_art as N  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NS = "useful_armory"
ASSETS = ROOT / "content/assets" / NS
DATA = ROOT / "content/data" / NS
ITEMS = DATA / "horizon/item"

# ------------------------------------------------------------------ palettes (dark to light)
CLOTH = N.ramp('0a0510', '150a22', '221135', '321a4e', '45266a', '5e3a8c')
SOUL = N.R['soul']
BONE = N.R['bone']
WRAP = N.ramp('100c14', '1e1726', '2e2438', '42354e', '584868', '726086')
GHOST = N.ramp('1e1838', '3c3470', '6c68b0', '9cb0e0', 'cce4f4', 'f2fcff')
CROWN = N.ramp('15121e', '2a2438', '40385a', '5a4f7c', '7a6ca0', 'a496c8')


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", newline="\n")


# ------------------------------------------------------------------ icons
# A mask is drawn as shapes: '#' cloth (shaded here, lit from the top left), 'o' the dark of an
# opening, 'k' a crease, 'b' bone, 's' a soul glint, 'z' a faint soul stitch, 'n' wraps or sash,
# 'w' a lighter wrap band, 'd' a dark sole.
def shade_mask(mask, seed):
    rnd = random.Random(seed)
    h, w = len(mask), len(mask[0])
    assert all(len(r) == w for r in mask), [len(r) for r in mask]
    out = [['.'] * w for _ in range(h)]
    for y, row in enumerate(mask):
        cols = [x for x, ch in enumerate(row) if ch in '#n']
        lo, hi = (min(cols), max(cols)) if cols else (0, 1)
        for x, ch in enumerate(row):
            t = (x - lo) / max(1, hi - lo)                 # 0 at the lit left edge, 1 at the right
            if ch == '#':
                v = 4.3 - 2.4 * t - 0.6 * y / h + rnd.uniform(-0.25, 0.25)
                if y == 0 or mask[y - 1][x] not in '#nwb':
                    v += 0.7                                # the top of a fold catches the light
                out[y][x] = '012345'[max(1, min(5, round(v)))]
            elif ch == 'o':
                out[y][x] = '0'
            elif ch == 'k':
                out[y][x] = '1'
            elif ch == 'b':
                out[y][x] = 'E' if t < 0.5 else 'C'
            elif ch == 's':
                out[y][x] = 'e'
            elif ch == 'z':
                out[y][x] = 'c'
            elif ch == 'd':
                out[y][x] = 'q'
            elif ch == 'n':
                out[y][x] = 'pqrstu'[max(1, min(4, round(3.6 - 2.0 * t)))]
            elif ch == 'w':
                out[y][x] = 'u' if t < 0.5 else 't'
    return [''.join(r) for r in out]


HOOD = [
    "................",
    ".......##.......",
    "......####......",
    ".....######.....",
    "....########....",
    "....##oooo##....",
    "...##oooooo##...",
    "...##oooooo##...",
    "...##osoosk##...",
    "...##oooooo##...",
    "..###oooooo###..",
    "..####oooo####..",
    ".#####kbbk#####.",
    ".##############.",
    "..############..",
    "................",
]

ROBE = [
    "................",
    "................",
    "...####..####...",
    "..#####oo#####..",
    ".######oo######.",
    ".######bb######.",
    ".###k##oo##k###.",
    ".###k#z##z#k###.",
    ".###k######k###.",
    ".###k######k###.",
    ".##.k#z##z#k.##.",
    ".##.k######k.##.",
    ".#.#.######.#.#.",
    "....########....",
    "....#.#..#.#....",
    "................",
]

LEGGINGS = [
    "................",
    "................",
    "...##########...",
    "...nnnnbbnnnn...",
    "...##########...",
    "...##########...",
    "...#####k####...",
    "...####kk####...",
    "...#####..####..",
    "..######..#####.",
    "..#####...#####.",
    "..#z###...###z#.",
    "..#####...#####.",
    "..#.#.#...#.#.#.",
    "................",
    "................",
]

BOOTS = [
    "................",
    "................",
    "................",
    "..#.#....#.#....",
    "..####...####...",
    "..nnnn...nnnn...",
    "..wnnw...wnnw...",
    "..nwwn...nwwn...",
    "..wnnw...wnnw...",
    "..nwwn...nwwn...",
    "..wnnzn..wnnzn..",
    "..nnnnnb.nnnnnb.",
    "..nnnnbb.nnnnbb.",
    "..dddddd.dddddd.",
    "................",
    "................",
]


def icon(mask, seed):
    return N.paint(shade_mask(mask, seed), [CLOTH, BONE, SOUL, WRAP])


def phantom_blade():
    """A ghostly blade on the diagonal, a soul-cyan core down its middle, a dark guard and
    wrapped grip, a soul gem for a pommel."""
    c = N.canvas()
    for y in range(1, 10):                                 # the blade: x + y == 15 is its core
        x = 15 - y
        if y > 1:
            c[y][x - 1] = '5' if y < 4 else '4'           # the lit edge
        c[y][x] = 'd' if y % 3 else 'e'                    # the soul core, flickering
        if y > 2:
            c[y][x + 1] = '3' if y < 6 else '2'           # the shaded edge
    c[1][14] = '5'
    for d in range(-2, 3):                                 # the guard, across the blade
        c[10 + d][5 + d] = 'E' if d < 0 else ('D' if d == 0 else 'C')
    c[8][3], c[12][7] = 'F', 'B'
    for i, (x, y) in enumerate(((4, 11), (3, 12), (2, 13))):
        c[y][x] = 'r' if i % 2 else 't'                    # the wrapped grip
    c[14][1] = 'f'                                         # the pommel's soul gem
    c[13][1], c[14][2] = 'c', 'c'
    return N.paint(N.rows_of(c), [GHOST, CROWN, SOUL, WRAP])


CROWN_ART = [
    "................",
    "................",
    "................",
    ".......FE.......",
    ".......ED.......",
    "...F...ED...F...",
    "...E..EEDC..D...",
    "...ED.EDDC.DC...",
    "..EEDDEDDCDDCB..",
    "..FEEEEdeDDDCB..",
    "..EDcDDcdDCcCB..",
    "..EDDDDDDCCCCB..",
    "..FEEEEEDDDDCB..",
    "...CCCCCBBBBB...",
    "................",
    "................",
]


def shadow_crown():
    return N.paint(CROWN_ART, [CLOTH, CROWN, SOUL])


# ------------------------------------------------------------------ worn layers (128 x 64)
# The armour model's faces as vanilla's 64 x 32 layout has them, (u, v, width, height), doubled.
def box(u, v, w, h, d):
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
            "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h),
            "back": (u + 2 * d + w, v + d, w, h)}


HEAD, BODY, ARM, LEG = box(0, 0, 8, 8, 8), box(16, 16, 8, 12, 4), box(40, 16, 4, 12, 4), box(0, 16, 4, 12, 4)


class Worn:
    def __init__(self, seed):
        self.img = Image.new('RGBA', (128, 64), (0, 0, 0, 0))
        self.e = Image.new('RGBA', (128, 64), (0, 0, 0, 0))
        self.rnd = random.Random(seed)

    def put(self, x, y, colour, glow=False):
        self.img.putpixel((x, y), colour)
        if glow:
            self.e.putpixel((x, y), colour)

    def clear(self, x, y):
        self.img.putpixel((x, y), (0, 0, 0, 0))

    def face(self, rect, pal, folds=0.9, rows=None, light=0.0):
        """Fills a face (std coordinates) with shaded cloth at 2x: soft vertical folds, the top
        lighter, the bottom darker. `rows` limits it to those of its 2x rows."""
        u, v, w, h = (n * 2 for n in rect)
        r0, r1 = rows or (0, h)
        phase = self.rnd.uniform(0, 6)
        for j in range(r0, r1):
            for i in range(w):
                fold = math.sin(i * folds + phase) * 0.6
                s = 3.0 + fold + light - 1.0 * (j - r0) / max(1, r1 - r0) + self.rnd.uniform(-0.3, 0.3)
                if j == r0:
                    s += 0.8
                self.put(u + i, v + j, pal[max(1, min(5, round(s)))])
        return u, v, w, h

    def fray(self, rect, row):
        """Tatters a hem: every other pixel of a 2x row cleared, a few more above."""
        u, v, w, _ = (n * 2 for n in rect)
        for i in range(w):
            if i % 2 or self.rnd.random() < 0.25:
                self.clear(u + i, v + row)

    def thread(self, rect, row, every=3, colour=None):
        """A faint soul-cyan stitch along a 2x row: glows."""
        u, v, w, _ = (n * 2 for n in rect)
        for i in range(1, w - 1, every):
            self.put(u + i, v + row, colour or SOUL[2], glow=True)


def worn_layers():
    """Layer 1 (`humanoid`): hood, robe and sleeves, boots. Layer 2 (`humanoid_leggings`): the
    sash and the robe's skirt over the legs."""
    a = Worn(7)
    # ---- the hood
    for name in ("top", "right", "left", "back"):
        a.face(HEAD[name], CLOTH, light=0.3 if name == "top" else 0.0)
    u, v, w, h = (n * 2 for n in HEAD["top"])
    for j in range(h):                                     # the ridge down the hood's crown
        a.put(u + 7, v + j, CLOTH[4])
        a.put(u + 8, v + j, CLOTH[2])
    u, v, w, h = (n * 2 for n in HEAD["back"])
    for j in range(h):                                     # its back seam
        a.put(u + 7, v + j, CLOTH[1])
        a.put(u + 8, v + j, CLOTH[2])
    for side in ("right", "left"):                         # the rim where the hood meets the face
        u, v, w, h = (n * 2 for n in HEAD[side])
        edge = w - 1 if side == "right" else 0
        for j in range(h):
            a.put(u + edge, v + j, CLOTH[4])
    u, v, w, h = a.face(HEAD["front"], CLOTH, light=0.4)
    for j in range(h):
        for i in range(w):
            rim = j < 4 or i < 2 or i > 13 or (j > 12 and (i < 4 or i > 11))
            if not rim:
                a.put(u + i, v + j, CLOTH[0] if j > 6 else CLOTH[1])   # the dark inside the hood
    for i in range(2, 14):
        a.put(u + i, v + 3, CLOTH[5] if 4 < i < 11 else CLOTH[4])     # the lit brim
        a.put(u + i, v + 4, CLOTH[1])                                # and its shadow
    for x0 in (4, 10):                                     # two faint soul eyes
        for dx in (0, 1):
            a.put(u + x0 + dx, v + 8, SOUL[3], glow=True)
            a.put(u + x0 + dx, v + 9, SOUL[2], glow=True)
    # ---- the robe and its sleeves
    for name in ("top", "right", "left", "back"):
        a.face(BODY[name], CLOTH)
    u, v, w, h = a.face(BODY["front"], CLOTH)
    for j in range(10):                                    # the neck's V
        half = max(0, 3 - j // 3)
        for i in range(8 - half - 1, 8 + half + 1):
            a.put(u + i, v + j, CLOTH[0])
    for i, j in ((6, 9), (7, 9), (8, 9), (9, 9), (7, 10), (8, 10), (6, 10), (9, 10)):
        a.put(u + i, v + j, BONE[4] if (i + j) % 2 else BONE[3])     # a bone clasp
    for i, j in ((7, 11), (8, 11)):
        a.put(u + i, v + j, BONE[2])
    for j in range(12, h - 2, 2):                          # soul stitches down the front
        a.put(u + 4, v + j, SOUL[2], glow=True)
        a.put(u + 11, v + j, SOUL[2], glow=True)
    u, v, w, h = (n * 2 for n in BODY["back"])
    for j in range(8):                                     # the hood's drape over the back
        for i in range(4 + j // 2, 12 - j // 2):
            a.put(u + i, v + j, CLOTH[4] if j < 2 else CLOTH[3])
    for name in ("top", "right", "front", "left", "back", "bottom"):
        a.face(ARM[name], CLOTH, folds=1.3)
    for name in ("right", "front", "left", "back"):
        u, v, w, h = (n * 2 for n in ARM[name])
        for j in range(h - 4, h):                          # a darker, wider cuff
            for i in range(w):
                a.put(u + i, v + j, CLOTH[1] if j > h - 3 else CLOTH[2])
        a.thread(ARM[name], h - 5, every=3)
        a.fray(ARM[name], h - 1)
    # ---- the boots: wrapped shadow cloth, bone toe caps
    for name in ("right", "front", "left", "back"):
        u, v, w, h = (n * 2 for n in LEG[name])
        for j in range(12, h):
            for i in range(w):
                band = (i + j) % 6 < 2                     # the wraps wind round the leg
                s = 2 + band + (1 if j == 12 else 0) - (1 if j > h - 3 else 0)
                a.put(u + i, v + j, WRAP[max(1, min(5, s))])
        a.fray(LEG[name], 12)
        a.thread(LEG[name], 16, every=4)
    u, v, w, h = (n * 2 for n in LEG["front"])
    for i in range(1, 7):
        a.put(u + i, v + h - 3, BONE[4] if i < 4 else BONE[3])
        a.put(u + i, v + h - 2, BONE[3] if i < 4 else BONE[2])
    a.face(LEG["bottom"], WRAP, folds=0.0, light=-1.0)

    b = Worn(11)
    # ---- the sash and the skirt
    for name in ("right", "front", "left", "back"):
        u, v, w, h = (n * 2 for n in BODY[name])
        a_rows = (14, h)
        b.face(BODY[name], CLOTH, rows=a_rows)
        for j in (14, 15, 16, 17):
            for i in range(w):
                b.put(u + i, v + j, WRAP[4 if j == 14 else (3 if j < 17 else 1)])
    u, v, w, h = (n * 2 for n in BODY["front"])
    for i, j in ((6, 14), (7, 14), (8, 14), (9, 14), (6, 17), (7, 17), (8, 17), (9, 17),
                 (6, 15), (9, 15), (6, 16), (9, 16)):
        b.put(u + i, v + j, BONE[4] if j < 16 else BONE[3])        # the buckle
    b.put(u + 7, v + 15, SOUL[3], glow=True)
    b.put(u + 8, v + 16, SOUL[2], glow=True)
    for name in ("right", "front", "left", "back"):
        u, v, w, h = b.face(LEG[name], CLOTH, folds=1.1)
        b.thread(LEG[name], h - 4, every=3)
        b.fray(LEG[name], h - 1)
        b.fray(LEG[name], h - 2)
    b.face(LEG["top"], CLOTH)
    return a, b


# ------------------------------------------------------------------ the items
# id: (name, lore, rarity, kind); kinds: sword, trinket, or an armour slot
PIECES = {
    "reaper_hood": ("Reaper's hood", "head", 3, 363, "helmet"),
    "reaper_robe": ("Reaper's robe", "chest", 8, 528, "chestplate"),
    "reaper_leggings": ("Reaper's leggings", "legs", 6, 495, "leggings"),
    "reaper_boots": ("Reaper's boots", "feet", 3, 429, "boots"),
}
SET_LINE = "Full set: 2 souls a kill, and wither can't harm you"
BLADE_LINE = "Each hit spends a soul from your pool for 4 more damage"
CROWN_LINES = ["Your soul pool holds 150, and you see in the dark",
               "Wear it in a trinket slot (G)"]
SLAM_LINE = "Hold use 1 s, let go: slam all around (5 souls)"
THRUST_LINE = "Hold use 1 s, let go: thrust 6 blocks (5 souls)"
OWN_LINES = {SLAM_LINE, THRUST_LINE}


def greatswords():
    return sorted(p.stem for p in ITEMS.glob("*greatsword.json"))


def halberds():
    # `shadowotehrweapon` is the shadow halberd (its legacy name), as gen_phase2.py has it.
    return sorted([p.stem for p in ITEMS.glob("*halbert.json")] + ["quartzhalber", "shadowotehrweapon"])


def model(iid, parent="minecraft:item/generated"):
    write_json(ASSETS / "models/item" / f"{iid}.json",
               {"parent": parent, "textures": {"layer0": f"{NS}:item/{iid}"}})
    write_json(ASSETS / "items" / f"{iid}.json",
               {"model": {"type": "minecraft:model", "model": f"{NS}:item/{iid}"}})


def components(iid, lore):
    return {"minecraft:item_model": f"{NS}:{iid}",
            "minecraft:item_name": {"translate": f"item.{NS}.{iid}"},
            "!minecraft:cooking_fuel": {}, "!minecraft:repairable": {},
            "minecraft:lore": [{"text": line} for line in lore]}


def items():
    names = {}
    model("phantom_blade", "minecraft:item/handheld")
    blade = components("phantom_blade", [BLADE_LINE])
    blade.update({"minecraft:max_damage": 2031, "minecraft:enchantable": {"value": 10},
                  "minecraft:attribute_modifiers": [
                      {"type": "minecraft:attack_damage", "amount": 8, "id": "minecraft:base_attack_damage",
                       "operation": "add_value", "slot": "mainhand"},
                      {"type": "minecraft:attack_speed", "amount": -2.4, "id": "minecraft:base_attack_speed",
                       "operation": "add_value", "slot": "mainhand"}]})
    write_json(ITEMS / "phantom_blade.json",
               {"template": "minecraft:iron_sword", "components": blade, "rarity": "epic"})
    names[f"item.{NS}.phantom_blade"] = "Phantom blade"

    model("shadow_crown")
    write_json(ITEMS / "shadow_crown.json", {"template": "minecraft:iron_ingot",
                                             "components": components("shadow_crown", CROWN_LINES),
                                             "max_stack_size": 1, "rarity": "epic"})
    names[f"item.{NS}.shadow_crown"] = "Shadow crown"

    for iid, (name, slot, armour, durability, template) in PIECES.items():
        model(iid)
        made = components(iid, [SET_LINE])
        made.update({
            "minecraft:max_damage": durability, "minecraft:enchantable": {"value": 10},
            "minecraft:attribute_modifiers": [
                {"type": f"minecraft:{kind}", "amount": amount, "id": f"minecraft:armor.{template}",
                 "operation": "add_value", "slot": slot}
                for kind, amount in (("armor", armour), ("armor_toughness", 2))],
            "minecraft:equippable": {"slot": slot, "equip_sound": "minecraft:item.armor.equip_leather",
                                     "asset_id": f"{NS}:reaper"}})
        write_json(ITEMS / f"{iid}.json",
                   {"template": f"minecraft:iron_{template}", "components": made, "rarity": "rare"})
        names[f"item.{NS}.{iid}"] = name
    write_json(ASSETS / "equipment/reaper.json",
               {"layers": {"humanoid": [{"texture": f"{NS}:reaper"}],
                           "humanoid_leggings": [{"texture": f"{NS}:reaper"}]}})
    return names


def charge_lines():
    """The charged attack's line on each greatsword and halberd, replaced (not added again) on
    each run; the other lore stays."""
    for line, ids in ((SLAM_LINE, greatswords()), (THRUST_LINE, halberds())):
        for iid in ids:
            path = ITEMS / f"{iid}.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            comps = data.setdefault("components", {})
            lore = [x for x in comps.get("minecraft:lore", [])
                    if not (isinstance(x, dict) and x.get("text") in OWN_LINES)]
            # First, so gen_phase2.py's line (it appends its own) stays after it on every run.
            comps["minecraft:lore"] = [{"text": line}] + lore
            write_json(path, data)


def art():
    """{relative texture path: image}"""
    worn1, worn2 = worn_layers()
    return {
        "item/reaper_hood.png": icon(HOOD, 1),
        "item/reaper_robe.png": icon(ROBE, 2),
        "item/reaper_leggings.png": icon(LEGGINGS, 3),
        "item/reaper_boots.png": icon(BOOTS, 4),
        "item/phantom_blade.png": phantom_blade(),
        "item/shadow_crown.png": shadow_crown(),
        "entity/equipment/humanoid/reaper.png": worn1.img,
        "entity/equipment/humanoid/reaper_e.png": worn1.e,
        "entity/equipment/humanoid_leggings/reaper.png": worn2.img,
        "entity/equipment/humanoid_leggings/reaper_e.png": worn2.e,
    }


def main():
    for rel, img in art().items():
        p = ASSETS / "textures" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        img.save(p)
    names = items()
    charge_lines()
    lang = ASSETS / "lang/en_us.json"
    value = json.loads(lang.read_text())
    value.update(names)
    write_json(lang, value)
    tab = DATA / "horizon/creative_tab/armory.json"
    value = json.loads(tab.read_text())
    value["items"] += [f"{NS}:{i}" for i in ["phantom_blade", "shadow_crown", *PIECES]
                       if f"{NS}:{i}" not in value["items"]]
    write_json(tab, value)
    print(f"souls: {len(names)} items, charged attack lines on {len(greatswords())} greatswords "
          f"and {len(halberds())} halberds")


# ------------------------------------------------------------------ Armory Lib's sections
CROWN_ID, BLADE_ID = f"{NS}:shadow_crown", f"{NS}:phantom_blade"
WRAITH = "soul_wraith"


def armory_lib(trinkets, rules):
    """The sections tools/gen_armory_lib.py adds at its souls anchor: the crown added to
    `trinkets` (its list, passed in), the pool, the charged attacks and the soul weapon. A soul
    wraith's mob rule (the creatures agent's type) gets `steal_souls` in `rules` (its list)."""
    for rule in rules:
        if rule["kind"] == f"{NS}:{WRAITH}":
            rule.setdefault("steal_souls", 5)
    if (DATA / "horizon/entity_type" / f"{WRAITH}.json").is_file() and \
            not any(r["kind"] == f"{NS}:{WRAITH}" for r in rules):
        rules.append({"kind": f"{NS}:{WRAITH}", "steal_souls": 5})
    full = lambda names: [f"{NS}:{n}" for n in names]  # noqa: E731
    charged = {"multiplier": 2, "souls": 5, "cooldown_seconds": 5, "charge_seconds": 1,
               "setting": "weapon_effects"}
    return {
        "trinkets": trinkets + [{"items": [CROWN_ID], "setting": "trinkets"}],
        "soul_pool": {
            "max": 100, "per_kill": 1,
            "trinkets": [{"items": [CROWN_ID], "max": 150, "effects": ["minecraft:night_vision"],
                          "setting": "trinkets"}],
            "sets": [{"pieces": full(PIECES), "per_kill": 2, "immune": ["minecraft:wither"],
                      "setting": "set_bonuses"}],
        },
        "charged_attacks": [
            {"items": full(greatswords()), "attack": "slam", "radius": 3, **charged},
            {"items": full(halberds()), "attack": "thrust", "length": 6, **charged},
        ],
        "soul_weapons": [{"items": [BLADE_ID], "souls": 1, "bonus_damage": 4,
                          "setting": "weapon_effects"}],
    }


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--preview":
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for rel, img in art().items():
            big = img.resize((img.width * 8, img.height * 8), Image.NEAREST)
            sheet = Image.new('RGBA', big.size, (60, 60, 70, 255))
            sheet.alpha_composite(big)
            sheet.save(out / rel.replace('/', '__'))
    else:
        main()
