#!/usr/bin/env python3
"""Batch C (0.1.7), creatures and bosses: the art of the six new creatures and the three seal blocks.

    python3 tools/gen_phase1.py ...    # calls main() at its "creatures and bosses" anchor

Writes only its own files and adds its names to the language file and the creative tab:

  * textures/entity/<mob>/<mob>.png and <mob>_e.png (glowing pixels only) for the forge warden,
    pigman king, reaper, citadel jailer, shadow knight and soul wraith, on the 64x64 humanoid
    (zombie) layout with both limb areas painted, drawn with gen_new_art.py's painter. Armory Lib
    draws them at their own sizes (armory_lib.json "mob_looks"); their hitboxes stay the zombie's.
  * the seal blocks forge_warden_seal, reaper_seal and jailer_seal: unbreakable rune plates (bedrock
    template) with a glowing rune layer. Armory Lib raises a seal's boss when a player comes near and
    turns the seal into chiseled polished blackstone (armory_lib.json "boss_triggers").

The creatures' data (entity types, loot, names) is gen_phase1.py's MOBS.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_new_art import P, humanoid  # noqa: E402
from gen_phase1 import ASSETS, DATA, NS, edit_json, write_json  # noqa: E402

# ------------------------------------------------------------------ the six creatures
# Faces are ascii art on gen_new_art's humanoid layout: head 8x8, body 8x12, arms and legs 4x12;
# '*' and '+' glow (they also go to the _e texture), '.' is see-through. `hat` is the head's
# overlay box (a crown, a hood), drawn a little larger than the head.

# Forge warden: a soot-black armoured smith, a forge burning in its chest, a glowing visor slit.
WARDEN_PAL = P(**{'1': '0e0c0d', '2': '1b1819', '3': '2a2526', '4': '3d3634'}, k='060505',
               i='55525a', I='8a8590', a='34200f', A='54351c', **{'*': 'ffd65a', '+': 'ff7a1a'})
WARDEN = dict(
    head_front=['43344334', '4i3333i4', '33333333', '2+*++*+2', '1k1kk1k1', '32k22k23', '332ii233', '23333332'],
    head_side=['43344333', '33333333', '33333333', '22222222', '3333k333', '33k33333', '333i3333', '22222222'],
    head_back=['43333334', '33333333', '3i3333i3', '22222222', '33333333', '33333333', '3i3333i3', '22222222'],
    head_top=['44444444', '43333334', '43iIIi34', '4iI44Ii4', '4iI44Ii4', '43iIIi34', '43333334', '44444444'],
    body_front=['4iI33Ii4', '34333343', '33+**+33', '3+*++*+3', '33+**+33', '34333343', '2k2222k2',
                'aAAAAAAa', 'aAaAAaAa', 'aAAAAAAa', 'aAA+AAAa', 'aaaaaaaa'],
    body_back=['43333334', '34333343', '33333333', '33i33i33', '33333333', '3k3333k3', '22222222',
               'aAAAAAAa', 'aAaAAaAa', 'aAAAAAAa', 'aAAAAAAa', 'aaaaaaaa'],
    arm=['4444', '3ii3', '3333', '2222', '3333', '3+33', '2222', 'iIIi', 'IiiI', 'kkkk', 'k+kk', 'kkkk'],
    leg=['aAAa', 'AaaA', '3333', '3333', '2222', '3343', '3333', '2222', 'iIIi', '3333', '2222', '1111'],
)

# Pigman king: a crowned, gold-armoured pigman with a red cape and a ruby that glows.
KING_PAL = P(**{'1': '4a2228', '2': 'b0606a', '3': 'dc8a8e', '4': 'f2b0b0'}, y='f0c840', k='160808',
             n='e89aa0', N='8a3a46', w='f4ecd8', g='6e4606', G='b8820e', h='e2b020', H='fff07a',
             r='7a1018', R='b0202e', **{'*': 'ff3a52', '+': 'ffb060'})
_CROWN = ['h.H..H.h', 'hHhHhHhH', 'G*GhhG*G', '........', '........', '........', '........', '........']
KING = dict(
    head_front=['33333333', '34333343', '3yk33ky3', '33333333', '3nnnnnn3', '3nNnnNn3', '3wnnnnw3', '23333332'],
    head_side=['2G333333', 'GG333333', '33333333', '33333333', '33333333', '3333n333', '33333333', '22222222'],
    head_back=['33333333', '33333333', '33433333', '33333333', '33333433', '33333333', '33333333', '22222222'],
    head_top='3',
    body_front=['GhhhhhhG', 'hGHhhHGh', 'hhG**Ghh', 'hhhGGhhh', 'GhhhhhhG', 'gGGGGGGg', 'NNNyyNNN',
                'gGhhhhGg', 'GhGhhGhG', 'hhhhhhhh', '3gGGGGg3', '33333333'],
    body_back=['GRRRRRRG', 'RRrRRrRR', 'RrRRRRrR', 'RRRRRRRR', 'RRrRRRRR', 'RRRRRrRR', 'NNNNNNNN',
               'RRRRRRRR', 'RrRRRRrR', 'RRRRRRRR', 'RRRrRRRR', 'rRrRrRrR'],
    arm=['hHHh', 'GhhG', 'gGGg', '3333', '3333', '3433', '3333', 'hGGh', 'GhhG', 'hHHh', '3333', '2222'],
    leg=['NNNN', 'gGGg', 'GhhG', 'hHhh', 'GhhG', 'gGGg', '3333', '3333', 'hGGh', 'GhhG', 'gGGg', '1111'],
    hat={'front': _CROWN, 'right': _CROWN, 'left': _CROWN, 'back': _CROWN, 'top': '.', 'bottom': '.'},
)

# Reaper: a hooded skeleton in a tattered robe, purple soul light in its eyes, chest and sash, its
# scythe slung across its back (a mob a mod draws has no held items at this Horizon commit).
REAPER_PAL = P(**{'1': '08050c', '2': '140c1c', '3': '20142c', '4': '311f45'}, k='040206',
               b='c2b9a0', B='e6dfca', d='857c66', w='3e2818', W='634428', s='80848e', S='c6cad2',
               **{'*': 'ecc8ff', '+': 'a24cff'})
_HOOD_SIDE = ['34433443', '33443344', '33344333', '23333332', '22333322', '22233222', '12222221', '11222211']
REAPER = dict(
    head_front=['22222222', '2kkkkkk2', 'kbBBBBbk', 'kB*kk*Bk', 'kbBkkBbk', 'kkbddbkk', 'kbdbdbdk', 'kkbbbbkk'],
    head_side=_HOOD_SIDE,
    head_back=['33333333', '34333343', '33433433', '33343333', '23333332', '22333322', '12233221', '11222211'],
    head_top='3',
    body_front=['34433443', '343kk343', '33kbBk33', '33BkkB33', '33kbBk33', '33k*+k33', '2+2+2+2+',
                '33333333', '34333343', '33343333', '23333332', '22322322'],
    body_back=['sSSS3333', '3sSSS333', '33sSW333', '333Ww333', '3333Ww33', '33333Ww3', '2+2+2+Ww',
               '3333333w', '33333333', '34333343', '23333332', '22322322'],
    arm=['4444', '3443', '3333', '3333', '2332', '3333', '3333', '2222', '1221', 'bBBb', 'dbbd', 'bddb'],
    leg=['3333', '3333', '3343', '3333', '2333', '3333', '3332', '2333', '3232', '2222', '2.2.', '.2..'],
    hat={'front': ['34444443', '3......3', '3......3', '3......3', '2......2', '2......2', '2......2', '1......1'],
         'right': _HOOD_SIDE, 'left': [r[::-1] for r in _HOOD_SIDE],
         'back': ['33333333', '34333343', '33433433', '33343333', '23333332', '22333322', '12233221', '11222211'],
         'top': '4', 'bottom': '.'},
)

# Citadel jailer: a pallid gaoler in a leather hood and jerkin, chains crossed over his chest, a ring
# of brass keys at his belt, pale eyes that glow in the dark of the cells.
JAILER_PAL = P(**{'1': '2c2f29', '2': '4c5244', '3': '6c735e', '4': '8a927a'}, k='0c0c0c',
               l='2e2012', L='4e3620', c='45474f', C='8a8e98', y='9a7414', Y='e0c050', **{'*': 'e6f4ff'})
JAILER = dict(
    head_front=['22222222', '23333332', '3k3333k3', '3*k33k*3', '33333333', '33k22k33', '3kkkkkk3', '23333332'],
    head_side=['22222222', '33333333', '33333333', '33333333', '33333333', '3333k333', '33333333', '22222222'],
    head_back=['22222222', '33333333', '33333333', '33333333', '33333333', '33333333', '33333333', '22222222'],
    head_top='2',
    body_front=['lLLLLLLl', 'CcLLLLcC', 'LCcLLcCL', 'LLCccCLL', 'LLcCCcLL', 'LcCLLCcL', 'cCyYYyCc',
                'lLyLLyLl', 'LLYyyYLL', 'lLLYLLLl', 'LlLLLLlL', 'llllllll'],
    body_back=['lLLLLLLl', 'LLLLLLLL', 'LCcLLcCL', 'LLCccCLL', 'LLLCCLLL', 'LLCccCLL', 'cCcCcCcC',
               'lLLLLLLl', 'LLLLLLLL', 'lLLLLLLl', 'LlLLLLlL', 'llllllll'],
    arm=['LLLL', '3333', '3433', '3333', '3333', '2332', 'cCCc', 'CccC', '3333', '3343', '3333', '2222'],
    leg=['llll', 'LLLL', 'LlLL', 'LLLL', 'LLlL', 'LLLL', 'LLLL', 'lLLl', 'cCCc', 'CccC', 'cccc', '1111'],
    hat={'front': ['lLLLLLLl', 'LlLLLLlL', 'L......L', 'l......l', '........', '........', '........', '........'],
         'right': ['lLLLLLLl', 'LLlLLlLL', 'LLLLLLLL', 'lLLLLLLl', 'LlLLLLlL', 'l......l', '........', '........'],
         'left': ['lLLLLLLl', 'LLlLLlLL', 'LLLLLLLL', 'lLLLLLLl', 'LlLLLLlL', 'l......l', '........', '........'],
         'back': ['lLLLLLLl', 'LLlLLlLL', 'LLLLLLLL', 'lLLLLLLl', 'LlLLLLlL', 'LLLLLLLL', 'lLLLLLLl', '........'],
         'top': 'L', 'bottom': '.'},
)

# Shadow knight: dark plate with a glowing purple visor and chest sigil, a ragged violet cape.
KNIGHT_PAL = P(**{'1': '07070d', '2': '11111c', '3': '1d1d2e', '4': '2f2f46'}, v='3a1878', V='6a30c0',
               p='190b29', Q='2a1444', **{'*': 'f2e4ff', '+': 'b070ff'})
KNIGHT = dict(
    head_front=['33444433', '34333343', '33333333', '3+*++*+3', '22222222', '3v2222v3', '33v22v33', '23333332'],
    head_side=['33444333', '34333333', '33333333', '22222222', '33333333', '3v333333', '33333333', '22222222'],
    head_back=['33444433', '33333333', '33333333', '22222222', '33333333', '33333333', '33v33v33', '22222222'],
    head_top=['33333333', '33344333', '3334V333', '333VV333', '333VV333', '3334V333', '33344333', '33333333'],
    body_front=['43333334', '34vVVv43', '33v++v33', '333vv333', '33333333', '34333343', '22222222',
                'vvvvvvvv', '3V3333V3', '33333333', '32333323', '22222222'],
    body_back=['4QQQQQQ4', 'QQpQQpQQ', 'QpQQQQpQ', 'QQQQQQQQ', 'QQQpQQQQ', 'QQQQQQQQ', 'QpQQQQpQ',
               'QQQQpQQQ', 'QQpQQQQQ', 'QQQQQQpQ', 'pQpQpQpQ', 'p.p.pp.p'],
    arm=['4444', '3V33', '3333', '2222', '3333', '3333', '2222', 'vVVv', '3333', '3443', '2222', '1111'],
    leg=['3333', '3343', '3333', '2222', '3333', '3v33', '3333', '2222', '3333', '3443', 'vvvv', '1111'],
)

# Soul wraith: a pale ghost, a cyan soul burning in its chest, its shroud and legs fading to nothing
# (Armory Lib also draws it a little above the ground, "hover" in armory_lib.json).
WRAITH_PAL = P(**{'1': '56697f', '2': '8499b0', '3': 'b4c6d4', '4': 'dce8f2'}, k='18202e',
               **{'*': 'd8fbff', '+': '72e6ff'})
WRAITH = dict(
    head_front=['33444433', '34444443', '3kk44kk3', '3k*44*k3', '34444443', '334kk433', '3344k433', '23333332'],
    head_side=['33444433', '34444443', '34444443', '34444443', '33444433', '33344333', '23333332', '22333322'],
    head_back=['33444433', '34434443', '34443443', '33444433', '33434333', '23343332', '2.3332.2', '.2.22.2.'],
    head_top='4',
    body_front=['33444433', '34444443', '3443+443', '344+*+43', '3443+443', '34444443', '33444433',
                '34343433', '23333332', '2323.323', '2.2.2..2', '.2...2..'],
    body_back=['33444433', '34444443', '34444443', '34444443', '33444433', '33444433', '33344333',
               '34333433', '23333332', '2323.323', '2..2.2.2', '..2...2.'],
    arm=['4444', '3443', '3333', '3433', '3333', '2332', '3333', '2323', '2222', '2.2.', '.2.2', '....'],
    leg=['3333', '2332', '2323', '2.2.', '.2.2', '2...', '..2.', '....', '....', '....', '....', '....'],
)

CREATURES = {
    'forge_warden': (WARDEN_PAL, WARDEN),
    'pigman_king': (KING_PAL, KING),
    'reaper': (REAPER_PAL, REAPER),
    'citadel_jailer': (JAILER_PAL, JAILER),
    'shadow_knight': (KNIGHT_PAL, KNIGHT),
    'soul_wraith': (WRAITH_PAL, WRAITH),
}


def creatures():
    for name, (pal, parts) in CREATURES.items():
        skin = humanoid(pal, **parts)
        folder = ASSETS / "textures/entity" / name
        folder.mkdir(parents=True, exist_ok=True)
        skin.img.save(folder / f"{name}.png")
        assert skin.e.getbbox(), f"{name} has no glowing pixels"
        skin.e.save(folder / f"{name}_e.png")


# ------------------------------------------------------------------ the seals
# A seal is a plate of dark polished stone cut with a ring of runes and its boss's sign in the middle.
# The cuts are drawn dim on the plate and bright on the glow layer, an emissive model element.
SIGNS = {
    # boss sign, 5 x 5 at (5, 5): a hammer over an anvil, a scythe, a key
    "forge_warden_seal": ("Forge warden's seal", (255, 130, 40), [
        "XXXX.", ".X...", ".X...", "XXXXX", ".X.X."]),
    "reaper_seal": ("Reaper's seal", (176, 96, 255), [
        "XXXX.", "....X", "..X..", ".X...", "X...."]),
    "jailer_seal": ("Jailer's seal", (224, 240, 255), [
        "XXX..", "X.X..", "XXX..", ".X...", ".XX.."]),
}
PLATE = [(22, 19, 25), (30, 26, 34), (38, 33, 43), (48, 42, 54), (62, 55, 70)]


def plate(seed):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            shade = 2 + (rnd.random() < 0.3) - (rnd.random() < 0.2)
            if edge == 0:
                shade = 0 if (x + y) % 5 else 1
            elif edge == 1:
                shade = 4 if x == 1 or y == 1 else 1      # bevel: lit from the top left
            px[x, y] = PLATE[max(0, min(4, shade))] + (255,)
    return img


def cut(img, glow, at, colour):
    """A rune cut at `at`: dim on the plate, bright on the glow layer."""
    dim = tuple(int(c * 0.35 + p * 0.65) for c, p in zip(colour, PLATE[0]))
    img.putpixel(at, dim + (255,))
    glow.putpixel(at, colour + (255,))


def seal(bid, colour, sign):
    top, top_glow = plate(bid + "-top"), Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):                                   # the ring of runes, broken into glyphs
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.5)
            angle = math.degrees(math.atan2(y - 7.5, x - 7.5)) % 360
            if 5.5 <= r <= 6.2 and int(angle // 20) % 3 != 2:
                cut(top, top_glow, (x, y), colour)
    for dy, row in enumerate(sign):
        for dx, ch in enumerate(row):
            if ch == "X":
                cut(top, top_glow, (5 + dx, 5 + dy), colour)
    for at in ((2, 2), (13, 2), (2, 13), (13, 13)):       # a stud in each corner
        cut(top, top_glow, at, colour)
    side, side_glow = plate(bid + "-side"), Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for x in range(3, 13):                                # a band of runes round the plate's edge
        if x % 3 != 2:
            cut(side, side_glow, (x, 7 if x % 2 else 8), colour)
    for name, img in ((bid + "_top", top), (bid + "_top_glow", top_glow),
                      (bid + "_side", side), (bid + "_side_glow", side_glow)):
        img.save(ASSETS / "textures/block" / f"{name}.png")


def face(tex, side):
    return {"uv": [0, 0, 16, 16], "texture": f"#{tex}", "cullface": side}


def seal_block(bid, name):
    sides = {"down": "side", "up": "top", "north": "side", "south": "side", "east": "side", "west": "side"}
    textures = {k: f"{NS}:block/{bid}_{k}" for k in ("top", "side", "top_glow", "side_glow")}
    textures["particle"] = textures["side"]
    write_json(ASSETS / "models/block" / f"{bid}.json", {
        "parent": "minecraft:block/block", "textures": textures, "elements": [
            {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {s: face(t, s) for s, t in sides.items()}},
            {"from": [-0.005] * 3, "to": [16.005] * 3, "shade": False, "light_emission": 15,
             "faces": {s: face(f"{t}_glow", s) for s, t in sides.items() if s != "down"}}]})
    write_json(ASSETS / "blockstates" / f"{bid}.json", {"variants": {"": {"model": f"{NS}:block/{bid}"}}})
    write_json(ASSETS / "models/item" / f"{bid}.json", {"parent": f"{NS}:block/{bid}"})
    write_json(ASSETS / "items" / f"{bid}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{bid}"}})
    # Bedrock's template: unbreakable and blast-proof; no loot table, as nothing can break it.
    write_json(DATA / "horizon/block" / f"{bid}.json", {
        "template": "minecraft:bedrock",
        "properties": {"hardness": -1.0, "explosion_resistance": 3600000.0, "light": 6,
                       "sounds": "minecraft:polished_blackstone"},
        "item": True,
        "components": {"minecraft:item_model": f"{NS}:{bid}",
                       "minecraft:item_name": {"translate": f"block.{NS}.{bid}"},
                       "minecraft:max_stack_size": 64, "minecraft:rarity": "epic",
                       "minecraft:lore": [{"text": "Something waits beneath it. Come near, if you dare"}]}})
    return {f"block.{NS}.{bid}": name}


def main():
    creatures()
    names, tab = {}, []
    for bid, (name, colour, sign) in SIGNS.items():
        seal(bid, colour, sign)
        names.update(seal_block(bid, name))
        tab.append(f"{NS}:{bid}")
    edit_json(ASSETS / "lang/en_us.json", lambda lang: lang.update(names))
    edit_json(DATA / "horizon/creative_tab/armory.json",
              lambda t: t.__setitem__("items", t["items"] + [i for i in tab if i not in t["items"]]))
    print(f"Batch C creatures: {len(CREATURES)} creature textures, {len(SIGNS)} seal blocks")


if __name__ == "__main__":
    main()
