"""Shadow citadel: a ruined shadow-brick tower on the surface over a spiral stair 56 blocks down,
and below it a great jigsaw dungeon, different every time. docs/design/batch-c.md (agent D);
the room-by-room tour is docs/design/batch-c/citadel-notes.md.

The dungeon has two halves:

* The Reaper's way, a fixed chain of linked pieces that every citadel has exactly once:
      start (entrance hall, waystone) -N-> gallery -N-> bridge over the abyss -E-> jailer's hall
      -> sealed gate -> the Reaper's throne (boss) -> reliquary (treasure)
  Each link has a connector name of its own (`shadow_citadel/link_<child>`) and a pool holding
  only that child, so a child can attach one way only and the chain's shape is fixed relative to
  the start. The chain's connectors have selection and placement priority 10: the start's chain
  door is tried before its other doors, and every chain piece is expanded before any other piece
  (Horizon's queue takes the highest placement priority first; jigsaw.rs `Placer::next`). So the
  only pieces placed before the chain is complete are the start's own children and the gallery's
  side children, and the chain is laid out so they can't reach it. The boss room, the treasure
  room and the jailer's hall are in no other pool, so there is never a second one.
  tools/dev/sim_citadel.py replays Horizon's jigsaw rules over many seeds to check it.
* The wings: random corridors, junctions and rooms (rune halls, cells, barracks, a chapel) that
  grow from the entrance hall's east door, the gallery's four side doors and the library's
  doors, the crypt's way (`shadow_citadel/door` connectors, pools that fall back to caps). The
  lore library hangs on the entrance hall's west door by its own link, so there is always one.

Pieces (outer size w x h x d; all but the start's surface part are closed shells that carve
their own air; doorways 3 x 3, or 5 x 5 on the Reaper's way, walls two thick):
  start       25 x 86 x 44  entrance hall (waystone) at the bottom, a square spiral stair round a
                            light well in a closed shaft, the ruined tower and its clearing on top
  gallery     17 x 13 x 33  the Hall of Vigil: rune pillars, soul cages, knight statues
  bridge      47 x 50 x 47  the abyss: a cavern with lava 31 blocks below broken bridges
  jailer      25 x 14 x 27  cells either side, the jailer's seal in the middle
  gate        21 x 16 x 15  the sealed gate (25 sealed door blocks) between two statues
  throne      33 x 22 x 33  the Reaper's octagonal hall: the reaper seal, the throne, a dome
  reliquary   19 x 11 x 19  the hoard: the treasure chest, two lesser chests
  library     25 x 14 x 23  the lore library: shelves on two floors, lecterns, four chests
  corridor, corner, t_junction, crossing, cells, rune_hall, barracks, chapel, cap

Connector conventions are the crypt's (tools/structures/crypt.py): a connector sits in the
middle of a doorway's bottom row on the outer face, front out, one above the walking floor.
"""
import math
import sys

from structkit import AIR, DATA, HORIZONTAL, NS, OPPOSITE, Piece, ccw, cw, state

from .crypt import _cobwebs, _lichen, _rect, _step, _vault

P = "shadow_citadel"
DOOR = f"{NS}:{P}/door"
OUT = f"{NS}:{P}/out"
CORRIDORS = f"{NS}:{P}/corridors"
BRANCHES = f"{NS}:{P}/branches"
EMPTY = "minecraft:empty"
CHAIN = 10                     # selection and placement priority of the Reaper's way


def link(child):
    """The connector name and pool of the link to `child`."""
    return f"{NS}:{P}/link_{child}"


SB = f"{NS}:shadow_bricks"
CRACKED = f"{NS}:cracked_shadow_bricks"
MOSSY = f"{NS}:mossy_shadow_bricks"
CHISELED = f"{NS}:chiseled_shadow_bricks"
RUNE = f"{NS}:shadow_rune_bricks"
PILLAR = f"{NS}:shadow_rune_pillar"
CAGE = f"{NS}:soul_cage"
BONES = f"{NS}:bone_pile"
SHACKLES = f"{NS}:shackles"
SEALED = f"{NS}:sealed_door"
WAYSTONE = f"{NS}:waystone"
SHADOW = f"{NS}:shadowblock"
SHADOW_ORE = f"{NS}:deepslate_shadow_ore"
PBB = "minecraft:polished_blackstone_bricks"
PB = "minecraft:polished_blackstone"
CPB = "minecraft:chiseled_polished_blackstone"
TABLES = ("shadow_citadel_entrance", "shadow_citadel_library", "shadow_citadel_cells",
          "shadow_citadel_halls", "shadow_citadel_treasure")
ROT = {"south": 0, "west": 4, "north": 8, "east": 12}
_told = set()


def _tell(text):
    if text not in _told:
        _told.add(text)
        print(f"shadow_citadel: {text}", file=sys.stderr)


def _ours(kind, name, fallback):
    """A block or creature another agent adds (batch-c.md): its id once its file exists in this
    tree, else `fallback`, said once on the console (rerun gen_phase1.py after merging)."""
    folder = "horizon/block" if kind == "block" else "horizon/entity_type"
    if (DATA / folder / f"{name}.json").is_file():
        return f"{NS}:{name}"
    _tell(f"{name} is not in this tree yet; {fallback} stands in for it")
    return fallback


def knight():
    return _ours("mob", "shadow_knight", f"{NS}:vault_guardian")


def wraith():
    return _ours("mob", "soul_wraith", f"{NS}:shade")


def seal(name):
    # The seal's own spent form (batch-c.md) stands in until the seal block exists.
    return _ours("block", name, CPB)


# ------------------------------------------------------------------ small parts
def _pal(p):
    m = p.mix
    return dict(
        wall=m((SB, 10), (CRACKED, 4), (MOSSY, 1)),
        floor=m((PBB, 5), ("minecraft:cracked_polished_blackstone_bricks", 2), ("minecraft:deepslate_tiles", 3)),
        trim=PB, accent=CHISELED, stair=SB, trim_stair="polished_blackstone", glow=RUNE)


def cage(p, x, y, z, hanging=False, chain=0):
    p.set(x, y, z, state(CAGE, hanging=hanging, waterlogged=False))
    for i in range(1, chain + 1):
        p.chain(x, y + i, z)


def bones(p, x, y, z, n=None):
    p.set(x, y, z, state(BONES, pickles=n or p.rnd.randint(1, 4), waterlogged=False))


def shackles(p, x, y, z, facing):
    """facing: away from what they hang on (south = on the wall north of the cell); up = on the
    floor, down = from the ceiling."""
    p.set(x, y, z, state(SHACKLES, facing=facing, waterlogged=False))


def rune_pillar(p, x, z, y0, y1, axis="y"):
    for y in range(y0, y1 + 1):
        p.set(x, y, z, state(PILLAR, axis=axis))


def statue(p, x, y, z, facing, sword=True):
    """A shadow knight's statue on a pedestal at (x, y, z), looking `facing`: legs of blackstone
    walls, a chiseled breastplate, a wither skull for a head, a blade (lightning rod) at its
    side."""
    p.set(x, y, z, CHISELED)
    p.wall(x, y + 1, z, "polished_blackstone")
    p.set(x, y + 2, z, CHISELED)
    p.set(x, y + 3, z, state("minecraft:wither_skeleton_skull", powered=False, rotation=ROT[facing]))
    if sword:
        sx, sz = _step(x, z, cw(facing))
        if p.in_bounds(sx, y + 1, sz) and p.get(sx, y + 1, sz) in (None, AIR):
            p.set(sx, y, sz, PB)
            p.set(sx, y + 1, sz, state("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))


def brazier(p, x, y, z):
    """A soul fire on soul soil in a ring of blackstone stairs' tops (a fire bowl)."""
    p.set(x, y, z, "minecraft:soul_soil")
    p.set(x, y + 1, z, "minecraft:soul_fire")


def hanging(p, x, y, z, colours):
    """A wool hanging down a wall from y: colours top to bottom."""
    for i, c in enumerate(colours):
        p.set(x, y - i, z, f"minecraft:{c}_wool")


def _door(p, x, z, facing, pal, pool, name=DOOR, target=DOOR, y=1, depth=2, w=3, h=3, prio=0,
          frame=True, arch=True):
    """A doorway w wide, h high, whose connector sits at (x, y, z) on the outer face, front
    `facing`; the opening runs `depth` cells inward, with a threshold, jambs and a lintel with
    a keystone. arch: corbels on the inner end's top corners."""
    lat, half = cw(facing), w // 2
    for k in range(depth):
        cx, cz = _step(x, z, facing, -k)
        for l in range(-half, half + 1):
            ax, az = _step(cx, cz, lat, l)
            for yy in range(y, y + h):
                p.set(ax, yy, az, AIR)
            p.set(ax, y - 1, az, pal["trim"])
            if p.in_bounds(ax, y + h, az):
                p.set(ax, y + h, az, pal["accent"] if l == 0 and k == 0 else pal["trim"])
        if frame:
            for l in (-half - 1, half + 1):
                ax, az = _step(cx, cz, lat, l)
                if p.in_bounds(ax, y, az):
                    for yy in range(y, y + h):
                        p.set(ax, yy, az, pal["trim"])
    if arch and depth > 1 and w >= 3:
        cx, cz = _step(x, z, facing, -(depth - 1))
        for l, d in ((-half, ccw(facing)), (half, cw(facing))):
            ax, az = _step(cx, cz, lat, l)
            p.stairs(ax, y + h - 1, az, pal["trim_stair"], d, half="top")
    p.jigsaw(x, y, z, facing, name, target, pool, selection_priority=prio, placement_priority=prio)


def chain_in(p, x, z, facing, pal, child, **kw):
    """The doorway a chain piece is attached by: named for its link, drawing nothing."""
    _door(p, x, z, facing, pal, EMPTY, name=link(child), target=EMPTY, **kw)


def chain_out(p, x, z, facing, pal, child, **kw):
    """The doorway the next chain piece attaches to."""
    _door(p, x, z, facing, pal, link(child), name=OUT, target=link(child), prio=CHAIN, **kw)


def _shell(p, pal, x0, z0, x1, z1, top, box=None, y0=0):
    """Solid box, interior x0..x1 / z0..z1 carved from y0 + 1 to top, a corbel course at top,
    the floor bordered, a plinth course on the wall faces."""
    w, h, d = p.size
    p.fill(*(box or (0, 0, 0, w - 1, h - 1, d - 1)), pal["wall"])
    p.clear((x0, y0 + 1, z0, x1, top, z1))
    _vault(p, _rect(x0, z0, x1, z1), top, pal["stair"])
    for x, z in _rect(x0, z0, x1, z1):
        p.set(x, y0, z, pal["trim"] if x in (x0, x1) or z in (z0, z1) else pal["floor"])
    for x, z in _rect(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
        if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
            p.set(x, y0 + 1, z, pal["trim"])


def _runes(p, box, chance):
    """Swap some wall bricks facing air in box for glowing rune bricks."""
    for x, y, z in Piece.box_cells(box):
        b = p.get(x, y, z)
        if b not in (SB, CRACKED, MOSSY):
            continue
        if any(p.get(x + dx, y, z + dz) == AIR for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))) \
                and p.rnd.random() < chance:
            p.set(x, y, z, RUNE)


def _scatter_bones(p, box, chance):
    for x, y, z in Piece.box_cells(box):
        if p.get(x, y, z) == AIR and p.get(x, y - 1, z) not in (None, AIR) \
                and "stairs" not in p.get(x, y - 1, z) and p.rnd.random() < chance:
            bones(p, x, y, z)


# ------------------------------------------------------------------ the start
# Entrance hall: box x 0..24, z 0..24, y 0..12 (interior x, z 2..22). The shaft: box x 4..20,
# z 23..39 (its north wall is the hall's south wall), interior x 6..18, z 25..37, written as
# (u, v) = (x - 6, z - 25). In it a stair three wide climbs round a core seven wide (u, v 3..9,
# walls one thick round a well u, v 4..8): corner landings 3 x 3, seven steps a side, 28 a
# turn, two turns from the bottom landing (the north lane, floor y 0) to the tower floor at
# GROUND. The tower stands on the shaft's walls; its floor is the ground layer.
GROUND = 56
START_W, START_H, START_D = 25, GROUND + 30, 44
UX, VZ = 6, 25
# side: (lane cell (u, v) of step i, lane j (0 against the outer wall), the way up)
LANES = {
    "E": (lambda i, j: (12 - j, 3 + i), "south"),
    "S": (lambda i, j: (9 - i, 12 - j), "west"),
    "W": (lambda i, j: (j, 9 - i), "north"),
    "N": (lambda i, j: (3 + i, j), "east"),
}
CORNER_AFTER = {"E": (10, 10), "S": (0, 10), "W": (0, 0), "N": (10, 0)}   # landing's (u0, v0)
OUTER = {"E": (1, 0), "S": (0, 1), "W": (-1, 0), "N": (0, -1)}            # toward the shaft wall


def _flights():
    """[(side, base)] of the eight flights, bottom first: steps at base + 1 .. base + 7, the
    landing after it at base + 7."""
    return [("ESWN"[k % 4], 7 * k) for k in range(8)]


def _xz(u, v):
    return UX + u, VZ + v


def start():
    p = Piece(f"{P}/start", START_W, START_H, START_D, f"{P}/start")
    pal = _pal(p)
    _hall(p, pal)
    _shaft(p, pal)
    _clearing(p)
    _tower(p, pal)
    return p


def _hall(p, pal):
    """The entrance hall: a 21 x 21 vaulted hall on four rune pillars, the waystone on a dais in
    the middle, statues by the way on, the shaft's passage in the south wall."""
    _shell(p, pal, 2, 2, 22, 22, 10, box=(0, 0, 0, 24, 12, 24))
    # floor: polished aisles from each door to the dais, a star of rune bricks round it
    for i in range(2, 23):
        for c in (11, 12, 13):
            p.set(c, 0, i, PB)
            p.set(i, 0, c, PB)
    for x, z in _rect(8, 8, 16, 16):
        r = max(abs(x - 12), abs(z - 12))
        if r == 4 or (r >= 3 and (x - 12 == 0 or z - 12 == 0 or abs(x - 12) == abs(z - 12))):
            p.set(x, 0, z, RUNE)
    # ribs across the vault and the crown
    for i in range(2, 23):
        p.set(12, 11, i, pal["trim"])
        p.set(i, 11, 12, pal["trim"])
    p.set(12, 11, 12, RUNE)
    # the four pillars, with capitals and bases
    for x, z in ((7, 7), (17, 7), (7, 17), (17, 17)):
        p.set(x, 1, z, CHISELED)
        rune_pillar(p, x, z, 2, 9)
        p.set(x, 10, z, CHISELED)
        for d in HORIZONTAL:
            ax, az = _step(x, z, d)
            p.stairs(ax, 1, az, "polished_blackstone", OPPOSITE[d])
            p.stairs(ax, 9, az, SB, OPPOSITE[d], half="top")
        cage(p, x, 8, z + (1 if z < 12 else -1), hanging=True)
        p.set(x, 9, z + (1 if z < 12 else -1), CHISELED)
    # the dais and the waystone
    for x, z in _rect(10, 10, 14, 14):
        edge = x in (10, 14) or z in (10, 14)
        if edge and not (x in (10, 14) and z in (10, 14)):
            d = "south" if z == 10 else "north" if z == 14 else "east" if x == 10 else "west"
            p.stairs(x, 1, z, SB, OPPOSITE[d])
        else:
            p.set(x, 1, z, CHISELED if edge else PBB)
    p.set(12, 1, 12, RUNE)
    p.set(12, 2, 12, WAYSTONE)
    for x, z in ((10, 10), (14, 10), (10, 14), (14, 14)):
        cage(p, x, 2, z)
    cage(p, 12, 9, 12, hanging=True, chain=1)
    # statues by the way on (north), benches along the side walls, hangings
    statue(p, 8, 1, 3, "south")
    statue(p, 16, 1, 3, "south")
    for x, face in ((2, "west"), (22, "east")):
        for z in (5, 6, 7, 17, 18, 19):
            p.stairs(x, 1, z, SB, face)
    for a, b in ((5, 1), (19, 1), (5, 23), (19, 23)):
        hanging(p, a, 8, b, ("black", "purple", "purple", "black"))        # north and south walls
        hanging(p, b, 8, a, ("black", "purple", "purple", "black"))        # west and east walls
    # chests and barrels in the corners
    p.chest(22, 1, 2, TABLES[0], "west")
    p.chest(2, 1, 22, TABLES[0], "east")
    p.barrel(22, 1, 3, "west")
    p.barrel(21, 1, 2, "up")
    p.barrel(2, 1, 21, "up")
    bones(p, 3, 1, 22, 2)
    p.candle(22, 2, 3, "purple", candles=3)
    # the way to the stair: through the south wall into the shaft's bottom landing
    for x in (11, 12, 13):
        p.set(x, 0, 23, PB)
        p.set(x, 0, 24, PB)
        for y in (1, 2, 3):
            p.set(x, y, 23, AIR)
            p.set(x, y, 24, AIR)
        p.set(x, 4, 22, PB)
    p.set(12, 4, 23, CHISELED)
    for x in (10, 14):
        for y in (1, 2, 3):
            p.set(x, y, 23, PB)
    _door(p, 12, 0, "north", pal, link("gallery"), name=OUT, target=link("gallery"), w=5, h=5, prio=CHAIN)
    _door(p, 0, 12, "west", pal, link("library"), name=OUT, target=link("library"), prio=CHAIN - 1)
    _door(p, 24, 12, "east", pal, CORRIDORS)
    _runes(p, (1, 2, 1, 23, 9, 23), 0.04)
    _cobwebs(p, (2, 8, 2, 22, 10, 22), 0.04)


def _shaft(p, pal):
    """The spiral stair down, as a winding tunnel in solid masonry round the light well."""
    masonry = p.mix((SB, 8), (CRACKED, 4), ("minecraft:deepslate_bricks", 2), ("minecraft:tuff", 1))
    core = p.mix((PBB, 5), ("minecraft:cracked_polished_blackstone_bricks", 2), (SB, 2))
    for x, y, z in Piece.box_cells((4, 0, 23, 20, GROUND - 1, 39)):
        if z >= 25 or y > 12:                           # the hall's south wall is the hall's
            u, v = x - UX, z - VZ
            ring = 3 <= u <= 9 and 3 <= v <= 9 and (u in (3, 9) or v in (3, 9))
            p.set(x, y, z, core() if ring else masonry())
    # the bottom landing: the north lane and both northern corners
    for u, v in _rect(0, 0, 12, 2):
        x, z = _xz(u, v)
        p.set(x, 0, z, PB if 5 <= u <= 7 else pal["floor"])
        for y in range(1, 5):
            p.set(x, y, z, AIR)
    for u, v in ((1, 1), (11, 1), (6, 1)):
        x, z = _xz(u, v)
        cage(p, x, 4, z, hanging=True)
    # flights and landings
    for k, (side, base) in enumerate(_flights()):
        cell, up = LANES[side]
        back = OPPOSITE[up]
        for i in range(7):
            s = base + 1 + i
            for j in range(3):
                u, v = cell(i, j)
                x, z = _xz(u, v)
                p.stairs(x, s, z, "polished_blackstone" if j == 1 else SB, up)
                for y in range(s + 1, min(s + 5, GROUND)):
                    p.set(x, y, z, AIR)
                if s + 5 < GROUND:
                    p.stairs(x, s + 5, z, SB, back, half="top")
            # the outer wall: a rune brick at eye height at steps 1 and 5, a soul torch at 3
            ou, ov = cell(i, 0)
            du, dv = OUTER[side]
            wx, wz = _xz(ou + du, ov + dv)
            if i in (1, 5) and s + 2 < GROUND:
                p.set(wx, s + 2, wz, RUNE)
            if i == 3 and s + 3 < GROUND:
                tx, tz = _xz(ou, ov)
                p.wall_torch(tx, s + 3, tz, OPPOSITE[_dir(du, dv)], soul=True)
            # windows into the well: bars in the core wall beside the inner lane
            if i in (1, 5):
                iu, iv = cell(i, 2)
                ru, rv = iu - du, iv - dv
                rx, rz = _xz(ru, rv)
                for y in (s + 1, s + 2):
                    if y < GROUND:
                        p.bars(rx, y, rz)
        u0, v0 = CORNER_AFTER[side]
        top = base + 7
        for u, v in _rect(u0, v0, u0 + 2, v0 + 2):
            x, z = _xz(u, v)
            p.set(x, top, z, pal["trim"] if (u, v) != (u0 + 1, v0 + 1) else RUNE)
            for y in range(top + 1, min(top + 5, GROUND + 1)):
                if top < GROUND:
                    p.set(x, y, z, AIR)
        if top < GROUND:
            cx, cz = _xz(u0 + 1, v0 + 1)
            cage(p, cx, top + 4, cz, hanging=True)
            if k == 3:                                    # half way: a small cache on a landing
                ex, ez = _xz(u0 + (2 if u0 else 0), v0 + (2 if v0 else 0))
                p.chest(ex, top + 1, ez, TABLES[0], "south")
    # the well: open from the bottom to the tower floor; bones and candles where it ends
    for u, v in _rect(4, 8, 8, 8) + _rect(4, 4, 8, 7):
        x, z = _xz(u, v)
        p.set(x, 0, z, "minecraft:soul_soil")
        for y in range(1, GROUND):
            p.set(x, y, z, AIR)
    for u, v in ((4, 4), (8, 4), (4, 8), (8, 8), (6, 6), (5, 7), (7, 5)):
        x, z = _xz(u, v)
        bones(p, x, 1, z, 4 if (u, v) == (6, 6) else None)
    x, z = _xz(6, 5)
    p.skull(x, 1, z, rotation=8)
    x, z = _xz(5, 5)
    p.candle(x, 1, z, "white", candles=3)
    for u in (5, 6, 7):                                   # the well seen from the bottom landing
        x, z = _xz(u, 3)
        for y in (1, 2, 3):
            p.bars(x, y, z)
    for y in range(4, GROUND, 9):                         # glow lichen high on the well's walls
        for u, v, side in ((4, 6, "west"), (8, 5, "east"), (6, 4, "north"), (5, 8, "south")):
            x, z = _xz(u, v)
            _lichen(p, x, y + (u % 3), z, side)
    _cobwebs(p, (6, 1, 25, 18, GROUND - 1, 37), 0.01)


def _dir(du, dv):
    return {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(du, dv)]


GRASSY = "minecraft:grass_block[snowy=false]"


def _clearing(p):
    """The ground layer round the tower: a blighted patch of coarse dirt, soul soil and gravel,
    cleared of anything growing, a path to the tower door, broken posts and bone piles."""
    g = GROUND
    ground = p.mix(("minecraft:coarse_dirt", 6), ("minecraft:soul_soil", 3), ("minecraft:gravel", 2),
                   ("minecraft:podzol[snowy=false]", 2), (GRASSY, 2), ("minecraft:mossy_cobblestone", 1))
    for x in range(START_W):
        for z in range(14, START_D):
            r = ((x - 12) / 13.0) ** 2 + ((z - 31) / 15.5) ** 2
            if r > 1.0 + p.rnd.uniform(-0.12, 0.05):
                continue
            if 4 <= x <= 20 and 23 <= z <= 39:
                continue
            p.set(x, g, z, ground())
            for y in range(g + 1, g + 14):
                p.set(x, y, z, AIR)
    path = p.mix(("minecraft:gravel", 4), (PB, 2), ("minecraft:cracked_polished_blackstone_bricks", 2),
                 ("minecraft:coarse_dirt", 2))
    for z in range(40, START_D):
        for x in (11, 12, 13):
            if p.is_set(x, g, z) and p.rnd.random() < 0.85:
                p.set(x, g, z, path())
    for x in (9, 15):                                     # a broken gateway
        for y in range(g + 1, g + 1 + (4 if x == 9 else 2)):
            p.set(x, y, 42, SB if y < g + 3 else CRACKED)
    p.slab(15, g + 3, 42, SB)
    p.set(16, g + 1, 41, CRACKED)
    for x, z in ((6, 41), (18, 42), (3, 30), (22, 36), (8, 20), (17, 19)):
        if p.get(x, g, z) not in (None, AIR) and p.get(x, g + 1, z) == AIR:
            bones(p, x, g + 1, z)
    for x, z in ((2, 34), (21, 24), (10, 41), (20, 40), (5, 22)):
        if p.get(x, g, z) == "minecraft:coarse_dirt":
            p.set(x, g + 1, z, "minecraft:dead_bush")


def _tower(p, pal):
    """The ruined tower on the shaft's walls: 17 x 17 with corner buttresses, a glowing rune band,
    arrow slits, an arched south door; the north-east corner has fallen and lies east of it.
    Inside: the stair mouth railed off, the well railed and hung with soul cages on chains from a
    beam, a ladder to what is left of the first floor, where a chest waits."""
    g = GROUND
    wall = p.mix((SB, 7), (CRACKED, 5), (MOSSY, 2))
    low = p.mix((MOSSY, 5), (CRACKED, 3), (SB, 2))

    def height(x, z):
        """The top course of the wall column at (x, z): ~26 up, lower toward the fallen corner."""
        fall = max(0.0, 14 - math.hypot(x - 20, z - 23)) * 1.7
        wobble = 2.5 * math.sin(x * 1.3 + z * 0.7) + 1.5 * math.sin(z * 2.1)
        return g + int(max(3, min(26, 25 + wobble - fall)))

    for x, z in _rect(4, 23, 20, 39):
        if not (x in (4, 5, 19, 20) or z in (23, 24, 38, 39)):
            continue
        top = height(x, z)
        for y in range(g, top + 1):
            b = low() if y <= g + 3 else wall()
            if y == g + 7 or (y == g + 18 and top > g + 18):
                b = RUNE if (x + z) % 2 else CHISELED                 # the glowing bands
            if y == g + 1:
                b = CHISELED if (x + z) % 3 == 0 else b
            p.set(x, y, z, b)
        if top >= g + 22 and (x in (4, 20) or z in (23, 39)) and (x + z) % 2 == 0:
            p.set(x, top + 1, z, wall())                              # merlons on the high parts
    # corner buttresses: an L of two piers and the corner between them, sloped caps
    for cx, cz, sx, sz in ((4, 23, -1, -1), (4, 39, -1, 1), (20, 39, 1, 1)):    # the NE one fell
        for bx, bz in ((cx + sx, cz), (cx, cz + sz), (cx + sx, cz + sz)):
            for y in range(g, g + 9):
                p.set(bx, y, bz, low() if y < g + 4 else wall())
            p.slab(bx, g + 9, bz, SB)
    # the tower floor over the shaft: everything but the stair mouth and the well
    floor = p.mix((PBB, 5), ("minecraft:cracked_polished_blackstone_bricks", 3), (SB, 2))
    for u, v in _rect(0, 0, 12, 12):
        x, z = _xz(u, v)
        mouth = 5 <= u <= 8 and v <= 2
        well = 4 <= u <= 8 and 4 <= v <= 8
        ring = 3 <= u <= 9 and 3 <= v <= 9 and not well
        if mouth or well:
            for y in range(g, g + 30):                                # open to the sky above
                p.set(x, y, z, AIR)
            continue
        if not p.get(x, g, z) or "stairs" not in p.get(x, g, z):
            p.set(x, g, z, CHISELED if ring else floor())
        for y in range(g + 1, g + 30):
            if p.in_bounds(x, y, z):
                p.set(x, y, z, AIR)
        if ring:
            p.wall(x, g + 1, z, SB)
    for v in range(3):                                                # rail on the mouth's west side
        x, z = _xz(4, v)
        p.wall(x, g + 1, z, SB)
    # the beam over the well and the soul cages hanging in it
    for u in range(0, 13):
        x, z = _xz(u, 6)
        p.set(x, g + 12, z, CHISELED if u in (0, 6, 12) else SB)
    for u, depth in ((5, 9), (6, 25), (7, 44)):
        x, z = _xz(u, 6)
        y = g - depth
        cage(p, x, y, z, hanging=True, chain=g + 11 - y)
    # the south door, slits, a ladder to the remains of the first floor
    for x in (11, 12, 13):
        p.set(x, g, 38, PB)
        p.set(x, g, 39, PB)
        for y in range(g + 1, g + 4):
            p.set(x, y, 38, AIR)
            p.set(x, y, 39, AIR)
    p.stairs(11, g + 4, 39, SB, "west", half="top")
    p.stairs(13, g + 4, 39, SB, "east", half="top")
    p.set(12, g + 4, 39, CHISELED)
    p.set(12, g + 5, 39, RUNE)
    for x, z, d in ((12, 23, "north"), (4, 31, "west"), (20, 31, "east"), (8, 39, "south"), (16, 39, "south")):
        for y in (g + 4, g + 5, g + 12, g + 13):
            ix, iz = _step(x, z, d, -1)
            if p.get(x, y, z) not in (None, AIR) and y <= height(x, z) - 1 and p.get(ix, y, iz) not in (None, AIR):
                p.set(x, y, z, AIR)
                p.bars(ix, y, iz)
    for y in range(g + 1, g + 10):
        p.ladder(UX, y, VZ + 8, "east")
    for u, v in _rect(0, 7, 3, 12) + _rect(0, 10, 12, 12):            # the first floor's remains
        x, z = _xz(u, v)
        if (u, v) == (0, 8):
            continue
        if p.rnd.random() < 0.85 or u <= 1:
            p.slab(x, g + 9, z, SB, type="top")
    p.set(UX, g + 9, VZ + 8, AIR)
    p.chest(UX, g + 10, VZ + 11, TABLES[0], "east")
    bones(p, UX + 1, g + 10, VZ + 11, 2)
    cage(p, UX + 2, g + 10, VZ + 12)
    # inside: a broken altar by the well, candles, cobwebs, a soul cage on the north wall
    x, z = _xz(10, 6)
    p.set(x, g + 1, z, CPB)
    p.skull(x, g + 2, z, rotation=4, kind="wither_skeleton")
    p.candle(x, g + 1, z - 1, "purple", candles=3)
    p.candle(x, g + 1, z + 1, "black", candles=2)
    for u, v in ((1, 5), (11, 11), (2, 11)):
        x, z = _xz(u, v)
        bones(p, x, g + 1, z)
    _cobwebs(p, (6, g + 5, 25, 18, g + 11, 37), 0.04)
    # the fallen corner's rubble east of the tower and inside it
    rubble = p.mix((CRACKED, 4), (SB, 2), ("minecraft:cobbled_deepslate", 3), ("minecraft:gravel", 1))
    for x, z in _rect(17, 21, 24, 30):
        if 6 <= x - UX <= 12 and 0 <= z - VZ <= 12:
            continue
        if x in range(4, 21) and z in range(23, 40):
            continue
        d = math.hypot(x - 21, z - 25)
        hgt = int(3.2 - d * 0.6 + p.rnd.uniform(-0.6, 0.6))
        for y in range(g + 1, g + 1 + max(0, hgt)):
            p.set(x, y, z, rubble())
        if hgt >= 0 and p.rnd.random() < 0.3:
            p.slab(x, g + 1 + max(0, hgt), z, SB)
    for x in range(21, 25):                                           # a fallen rune pillar
        p.set(x, g + 1, 33, state(PILLAR, axis="x"))
    for y in range(g + 1, g + 4):
        for x, z in ((17, 26), (18, 27)):
            p.set(x, y, z, rubble())
    # vines down the outer walls
    for x, z, side in ((3, 27, "east"), (3, 33, "east"), (21, 35, "west"), (8, 40, "north"), (15, 40, "north"),
                       (10, 22, "south"), (14, 22, "south")):
        top = height(x - (1 if side == "west" else -1 if side == "east" else 0),
                     z - (1 if side == "north" else -1 if side == "south" else 0))
        for y in range(top, max(g + 1, top - p.rnd.randint(4, 12)), -1):
            if p.in_bounds(x, y, z) and p.get(x, y, z) in (None, AIR):
                p.set(x, y, z, state("minecraft:vine", up=False, **{d: d == side for d in HORIZONTAL}))


# ------------------------------------------------------------------ the gallery
def gallery():
    """The Hall of Vigil, 17 x 13 x 33: a long nave on two rows of rune pillars, the chain's way
    north through it; soul cages hang between the pillars, statues keep watch in the aisles,
    two shadow knight spawners; side doors to the wings."""
    p = Piece(f"{P}/gallery", 17, 13, 33, f"{P}/gallery")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 14, 30, 9)
    # nave crown: a second corbel course and a slot to y 10 with rune bricks in it
    p.clear((5, 10, 2, 11, 10, 30))
    _vault(p, _rect(5, 2, 11, 30), 10, SB)
    for z in range(2, 31):
        p.set(8, 11, z, RUNE if z % 4 == 0 else SB)
    # pillars x 4 and 12, every 4 from z 5
    for z in range(5, 30, 4):
        for x in (4, 12):
            p.set(x, 1, z, CHISELED)
            rune_pillar(p, x, z, 2, 8)
            p.set(x, 9, z, CHISELED)
        for x in range(5, 12):                                       # a rib over each pair
            p.set(x, 10, z, PB if x != 8 else CHISELED)
        cage(p, 8, 9, z, hanging=True)
    # nave floor: a runner of black carpet between rune-brick borders, gaps worn through it
    for z in range(3, 30):
        p.set(5, 0, z, RUNE if z % 4 == 1 else PB)
        p.set(11, 0, z, RUNE if z % 4 == 1 else PB)
        for x in (7, 8, 9):
            if p.rnd.random() < 0.85:
                p.carpet(x, 1, z, "black" if x != 8 else "purple")
    # aisle statues and hangings between the pillars; a chest in an aisle alcove
    for z in (7, 15, 23):
        statue(p, 2, 1, z, "east")
        statue(p, 14, 1, z, "west")
    for z in (11, 19, 27):
        hanging(p, 1, 7, z, ("purple", "black", "black"))
        hanging(p, 15, 7, z, ("purple", "black", "black"))
    p.set(1, 1, 11, AIR)
    p.chest(1, 1, 11, TABLES[3], "east")
    p.set(1, 2, 11, AIR)
    cage(p, 1, 2, 11)
    p.spawner(8, 1, 11, knight())
    p.spawner(8, 1, 21, knight())
    _scatter_bones(p, (2, 1, 2, 14, 1, 30), 0.03)
    chain_in(p, 8, 32, "south", pal, "gallery", w=5, h=5)
    chain_out(p, 8, 0, "north", pal, "bridge", w=5, h=5)
    for z in (9, 25):                                                # side doors to the wings
        _door(p, 0, z, "west", pal, CORRIDORS)
        _door(p, 16, z, "east", pal, CORRIDORS)
    _cobwebs(p, (2, 7, 2, 14, 10, 30), 0.03)
    return p


# ------------------------------------------------------------------ the bridge over the abyss
BW, BH, BD = 47, 50, 47
DECK = 34                       # bridge deck blocks; standing and connectors at 35
LAVA_TOP = 3


def _in_cavern(x, y, z):
    if not (1 <= y <= 47):
        return False
    n = 0.09 * math.sin(x * 0.45 + z * 0.21) + 0.07 * math.sin(z * 0.37 - y * 0.29) + 0.05 * math.sin((x + y) * 0.52)
    # steep walls, a rounded roof and floor: a superellipse, so the lava lake below is wide
    dx, dy, dz = (x - 23) / 21.5, (y - 23) / 24.0, (z - 23) / 21.5
    return dx * dx + dz * dz + dy ** 4 < 1 + n


def bridge():
    """The abyss, 47 x 50 x 47: a cavern 46 deep with a lava lake at the bottom; the way crosses
    it on broken bridges 31 blocks above the lava: south landing -> a round platform on a great
    pillar -> north to a landing on its own pier -> east to the far landing. A side bridge west
    from the platform breaks off two blocks short of a ledge with a chest. Soul cages on long
    chains, basalt columns rising from the lava, dripstone, wraith spawners."""
    p = Piece(f"{P}/bridge", BW, BH, BD, f"{P}/bridge")
    pal = _pal(p)
    rock = p.mix(("minecraft:deepslate[axis=y]", 6), ("minecraft:tuff", 3), ("minecraft:cobbled_deepslate", 2),
                 ("minecraft:blackstone", 2), ("minecraft:smooth_basalt", 1))
    hot = p.mix(("minecraft:magma_block", 3), ("minecraft:blackstone", 3), ("minecraft:basalt[axis=y]", 2),
                ("minecraft:smooth_basalt", 1))
    for x, y, z in Piece.box_cells((0, 0, 0, BW - 1, BH - 1, BD - 1)):
        if _in_cavern(x, y, z):
            p.set(x, y, z, "minecraft:lava[level=0]" if y <= LAVA_TOP else AIR)
        else:
            p.set(x, y, z, hot() if y <= 8 else rock())
    # basalt columns standing in the lava, dripstone hanging from the roof, lichen on the walls
    for x, z, h in ((12, 18, 9), (31, 30, 13), (16, 31, 6), (30, 17, 16), (24, 35, 7), (35, 24, 5)):
        for y in range(1, 1 + h):
            if _in_cavern(x, y, z):
                p.set(x, y, z, "minecraft:basalt[axis=y]")
    for x, z in _rect(4, 4, 42, 42):
        roof = next((y for y in range(47, 20, -1) if _in_cavern(x, y, z) and not _in_cavern(x, y + 1, z)), None)
        if roof and p.rnd.random() < 0.06:
            n = p.rnd.choice((1, 2, 3))
            kinds = ["tip"] if n == 1 else ["frustum", "tip"] if n == 2 else ["base", "frustum", "tip"]
            for i, th in enumerate(kinds):
                p.set(x, roof - i, z, state("minecraft:pointed_dripstone", thickness=th,
                                            vertical_direction="down", waterlogged=False))
    for x, y, z in Piece.box_cells((1, 8, 1, 45, 46, 45)):
        if p.get(x, y, z) != AIR or p.rnd.random() > 0.035:
            continue
        for d, (dx, dz) in (("north", (0, -1)), ("south", (0, 1)), ("west", (-1, 0)), ("east", (1, 0))):
            nb = p.get(x + dx, y, z + dz)
            if nb not in (None, AIR) and "lava" not in nb:
                _lichen(p, x, y, z, d)
                break
    deck = p.mix((PBB, 4), (SB, 3), (CRACKED, 3), ("minecraft:cracked_polished_blackstone_bricks", 2))

    def pier(x, z, bottom=1):
        for y in range(DECK - 1, bottom - 1, -1):
            if p.get(x, y, z) not in (AIR, "minecraft:lava[level=0]") and y < DECK - 1:
                break
            p.set(x, y, z, p.rnd.choice((SB, SB, CRACKED, "minecraft:polished_basalt[axis=y]")))

    gone = set()

    def span(cells, broken=()):
        """Deck cells [(x, z)] but the `broken` ones, which fell into the lava."""
        gone.update(broken)
        for x, z in cells:
            if (x, z) not in broken:
                p.set(x, DECK, z, deck())

    # the central platform on its pillar
    for x, z in _rect(16, 16, 30, 30):
        d = math.hypot(x - 23, z - 23)
        if d <= 4.2:
            for y in range(0, DECK):
                if p.get(x, y, z) in (AIR, "minecraft:lava[level=0]") or y <= DECK - 1:
                    p.set(x, y, z, p.rnd.choice((SB, SB, CRACKED, MOSSY)) if y > 10 else
                          p.rnd.choice(("minecraft:basalt[axis=y]", SB, "minecraft:blackstone")))
        if d <= 6.5:
            p.set(x, DECK, z, RUNE if 2.5 <= d <= 3.2 else CHISELED if d < 1 else deck())
            for y in range(DECK + 1, DECK + 6):
                p.set(x, y, z, AIR)
        if 4.2 < d <= 5.6:
            p.set(x, DECK - 1, z, SB)                                   # the flare under the rim
        if 6.0 <= d <= 6.5 and p.rnd.random() < 0.6 and abs(x - 23) > 1 and abs(z - 23) > 1:
            p.wall(x, DECK + 1, z, SB)
    rune_pillar(p, 23, 23, DECK + 1, DECK + 4)
    p.set(23, DECK + 5, 23, CHISELED)
    cage(p, 23, DECK + 6, 23)
    for x, z in ((21, 21), (25, 25)):
        brazier(p, x, DECK, z)
    for x, z in ((25, 21), (21, 25)):
        bones(p, x, DECK + 1, z)
    p.spawner(23, DECK + 1, 26, wraith())

    # bridge A: south landing to the platform; B: platform to the north pier; C: east
    a = [(x, z) for x in (22, 23, 24) for z in range(29, 41)]
    span(a, broken={(23, 33), (24, 33), (23, 34), (24, 34), (22, 37), (24, 36)})
    b = [(x, z) for x in (22, 23, 24) for z in range(13, 17)]
    span(b, broken={(22, 15)})
    for x, z in _rect(20, 8, 26, 14):                                   # the north pier's landing
        p.set(x, DECK, z, deck())
        for y in range(DECK + 1, DECK + 6):
            p.set(x, y, z, AIR)
    for x, z in _rect(21, 9, 25, 13):
        pier(x, z)
    c = [(x, z) for x in range(27, 41) for z in (10, 11, 12)]
    span(c, broken={(32, 10), (32, 11), (32, 12), (35, 11), (35, 12), (36, 11), (36, 12), (29, 12)})
    d = [(x, z) for x in range(10, 17) for z in (22, 23, 24)]
    span(d, broken={(10, 22), (10, 24), (11, 22)})                     # the side bridge to the ledge
    e = [(23, z) for z in range(4, 8)]
    span(e, broken={(23, 4)})                                          # a spur broken off mid-air
    for x, z in a + b + c + d + e:
        if p.get(x, DECK, z) not in (None, AIR) and p.rnd.random() < 0.08 and (x, z) not in d:
            p.slab(x, DECK, z, SB)
    # parapets along the bridges, broken
    for x0, x1, z0, z1, (dx, dz) in ((21, 21, 29, 39, (1, 0)), (25, 25, 29, 39, (-1, 0)),
                                     (27, 40, 9, 9, (0, 1)), (27, 40, 13, 13, (0, -1)),
                                     (11, 16, 21, 21, (0, 1)), (11, 16, 25, 25, (0, -1))):
        for x, z in _rect(x0, z0, x1, z1):
            # a rail stands only beside deck that is still there, so it never bridges a gap
            if (x + dx, z + dz) not in gone and p.rnd.random() < 0.55:
                p.set(x, DECK, z, deck())
                p.wall(x, DECK + 1, z, SB)
    # piers and corbels under the bridges
    for x, z in ((22, 36), (24, 36), (22, 31), (24, 31), (29, 10), (29, 12), (34, 10), (34, 12),
                 (38, 10), (38, 12), (14, 22), (14, 24)):
        pier(x, z)
    for x, z in a + c + d:
        if p.get(x, DECK, z) not in (None, AIR) and p.get(x, DECK - 1, z) == AIR:
            if (x, z) in a:
                side = "west" if x == 22 else "east" if x == 24 else None
            elif (x, z) in c:
                side = "north" if z == 10 else "south" if z == 12 else None
            else:
                side = "north" if z == 22 else "south" if z == 24 else None
            if side:
                p.stairs(x, DECK - 1, z, SB, side, half="top")
    # the west ledge (reached by a two-block jump), carved into the wall
    for x, z in _rect(3, 20, 7, 26):
        p.set(x, DECK, z, deck())
        for y in range(DECK + 1, DECK + 6):
            p.set(x, y, z, AIR)
        pier(x, z, bottom=DECK - 4)
    p.chest(3, DECK + 1, 23, TABLES[3], "east")
    cage(p, 3, DECK + 1, 21)
    bones(p, 4, DECK + 1, 25, 3)
    p.skull(3, DECK + 1, 24, rotation=12)
    statue(p, 4, DECK + 1, 20, "east", sword=False)
    # landings at the doors: tunnels through the rock lined with bricks
    for x, z in _rect(19, 38, 27, 46):
        p.set(x, DECK, z, deck() if 20 <= x <= 26 else SB)
    for x, z in _rect(38, 8, 46, 16):
        p.set(x, DECK, z, deck() if 9 <= z <= 15 else SB)
    for (bx0, bz0, bx1, bz1) in ((20, 39, 26, 46), (39, 9, 46, 15)):
        for x, z in _rect(bx0, bz0, bx1, bz1):
            for y in range(DECK + 1, DECK + 7):
                edge = x in (bx0, bx1) if bx0 == 20 else z in (bz0, bz1)
                p.set(x, y, z, (RUNE if y == DECK + 3 and (x + z) % 4 == 0 else SB) if edge else AIR)
            p.set(x, DECK + 7, z, SB)
    rune_pillar(p, 20, 38, DECK + 1, DECK + 6)
    rune_pillar(p, 26, 38, DECK + 1, DECK + 6)
    rune_pillar(p, 38, 9, DECK + 1, DECK + 6)
    rune_pillar(p, 38, 15, DECK + 1, DECK + 6)
    p.spawner(23, DECK + 1, 11, wraith())
    # soul cages on long chains from the roof over the way
    for x, z in ((21, 34), (25, 30), (23, 15), (30, 9), (37, 13), (18, 23), (28, 23), (23, 18)):
        roof = next((y for y in range(47, DECK, -1) if p.get(x, y, z) == AIR and p.get(x, y + 1, z) not in (None, AIR)), None)
        if roof and roof > DECK + 6:
            low_ = DECK + p.rnd.randint(4, 8)
            for y in range(low_ + 1, roof + 1):
                p.chain(x, y, z)
            cage(p, x, low_, z, hanging=True)
    chain_in(p, 23, 46, "south", pal, "bridge", y=DECK + 1, w=5, h=5, depth=3, frame=False)
    chain_out(p, 46, 12, "east", pal, "jailer", y=DECK + 1, w=5, h=5, depth=3, frame=False)
    return p


# ------------------------------------------------------------------ the jailer's hall
def jailer():
    """The Jailer's Hall, 25 x 14 x 27: a vaulted aisle between two blocks of four barred cells
    (shackles, bones, an iron door each, a cache in one), the jailer's seal in a ring in the
    middle of the aisle with shackles hanging round it, his desk and key hooks by the far door."""
    p = Piece(f"{P}/jailer", 25, 14, 27, f"{P}/jailer")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 22, 24, 10)
    # the cell blocks: x 2..7 (west) and 17..22 (east), a ceiling over them at y 5
    for xs, front, face in (((2, 6), 7, "east"), ((18, 22), 17, "west")):
        for x in range(xs[0], xs[1] + 1):
            for z in range(2, 25):
                p.set(x, 5, z, SB)
                for y in range(6, 11):
                    p.set(x, y, z, pal["wall"]())
        for z in range(2, 25):
            p.set(front, 5, z, PB)
            for y in range(6, 11):
                p.set(front, y, z, pal["wall"]())
        for i, (z0, z1) in enumerate(((3, 6), (8, 11), (14, 17), (19, 22))):
            for z in (z0 - 1, z1 + 1):                                  # walls between the cells
                for x in range(xs[0], xs[1] + 1):
                    for y in range(1, 5):
                        p.set(x, y, z, SB)
                for y in range(1, 5):
                    p.set(front, y, z, PB)
            for z in range(z0, z1 + 1):
                for y in range(1, 5):
                    p.bars(front, y, z)
                for x in range(xs[0], xs[1] + 1):
                    p.set(x, 0, z, p.rnd.choice(("minecraft:cobbled_deepslate", "minecraft:soul_soil", "minecraft:gravel", PBB)))
            zm = (z0 + z1) // 2
            opened = i == 2
            for half, y in (("lower", 1), ("upper", 2)):
                p.set(front, y, zm, state("minecraft:iron_door", facing=face, half=half, hinge="left",
                                          open=opened, powered=False))
            back = xs[0] if face == "east" else xs[1]
            shackles(p, back, 2, z0 + 1, face)
            shackles(p, back, 2, z1 - 1, face)
            bones(p, back + (1 if face == "east" else -1), 1, z1)
            if i in (0, 3):
                p.skull(back, 1, zm, rotation=ROT[face] + 1)
            if i == 1 and face == "east":
                p.chest(back, 1, zm, TABLES[2], face)
            p.set(back, 3, zm, "minecraft:cobweb") if p.rnd.random() < 0.5 else None
    _vault(p, _rect(8, 2, 16, 24), 10, SB)
    # aisle floor and the seal ring
    for x, z in _rect(8, 2, 16, 24):
        p.set(x, 0, z, pal["floor"]() if abs(x - 12) > 1 else PB)
    for x, z in _rect(9, 10, 15, 16):
        r = max(abs(x - 12), abs(z - 13))
        if r == 3:
            p.set(x, 0, z, CHISELED)
        elif r == 2:
            p.set(x, 0, z, RUNE)
    p.set(12, 0, 13, seal("jailer_seal"))
    for x, z in ((9, 10), (15, 10), (9, 16), (15, 16)):                 # shackles hanging round it
        for y in range(6, 11):
            p.chain(x, y, z)
        shackles(p, x, 5, z, "down")
    # the jailer's desk and hooks by the north door, a lectern with his book
    for x in (15, 16):
        p.wall(x, 1, 4, "polished_blackstone")
        p.slab(x, 2, 4, "polished_blackstone", type="bottom")
        p.set(x, 3, 2, state("minecraft:tripwire_hook", attached=False, facing="south", powered=False))
    p.stairs(15, 1, 5, "polished_blackstone", "south")
    p.candle(16, 3, 4, "white", candles=2)
    p.set(9, 1, 3, state("minecraft:lectern", facing="south", has_book=False, powered=False))
    p.barrel(8, 1, 2, "up")
    p.barrel(8, 2, 2, "south")
    # light: soul cages hanging down the aisle, braziers at the far end
    for z in (5, 21):
        cage(p, 12, 9, z, hanging=True, chain=1)
    for x in (9, 15):
        p.set(x, 0, 23, "minecraft:soul_soil")
        p.set(x, 1, 23, "minecraft:soul_fire")
    p.spawner(12, 1, 20, wraith())
    _scatter_bones(p, (8, 1, 2, 16, 1, 24), 0.03)
    chain_in(p, 12, 26, "south", pal, "jailer", w=5, h=5)
    chain_out(p, 12, 0, "north", pal, "gate", w=5, h=5)
    _runes(p, (1, 6, 1, 23, 9, 25), 0.05)
    _cobwebs(p, (8, 7, 2, 16, 10, 24), 0.04)
    return p


# ------------------------------------------------------------------ the sealed gate
def gate():
    """The sealed gate, 21 x 16 x 15: a tall antechamber whose north wall holds a gate of 25
    sealed door blocks (the middle one carries the seal) in a frame of reinforced deepslate under
    a carved crest, between two great knight statues and soul braziers."""
    p = Piece(f"{P}/gate", 21, 16, 15, f"{P}/gate")
    pal = _pal(p)
    _shell(p, pal, 2, 4, 18, 12, 12)
    for x, z in _rect(3, 5, 17, 11):                                    # floor inlay to the gate
        if x in (9, 11):
            p.set(x, 0, z, RUNE)
        elif x == 10:
            p.set(x, 0, z, PB)
    # the frame, the gate passage and the gate
    for x in range(6, 15):
        for y in range(0, 8):
            for z in (1, 2, 3):
                p.set(x, y, z, "minecraft:reinforced_deepslate")
    for x in range(8, 13):
        for y in range(1, 6):
            for z in (0, 1, 3):
                p.set(x, y, z, AIR)
            p.set(x, y, 2, state(SEALED, part="seal" if (x, y) == (10, 3) else "panel"))
        p.set(x, 0, 3, PB)
    for x in range(7, 14):                                              # crest over the gate
        p.set(x, 8, 3, CHISELED)
    for x, y in ((9, 9), (10, 9), (11, 9), (10, 10)):
        p.set(x, y, 3, RUNE)
    p.set(10, 11, 3, CHISELED)
    # statues and braziers either side, rune pillars in the corners
    for x, f in ((4, "east"), (16, "west")):
        for y in (1, 2):
            p.set(x, y, 5, CHISELED if y == 1 else PB)
        p.wall(x, 3, 5, "polished_blackstone")
        p.wall(x, 4, 5, "polished_blackstone")
        p.set(x, 5, 5, CHISELED)
        p.set(x, 6, 5, CHISELED)
        p.set(x, 7, 5, state("minecraft:wither_skeleton_skull", powered=False, rotation=0))
        sx = x + (1 if x == 4 else -1)
        p.set(sx, 1, 5, PB)
        for y in range(2, 7):
            p.set(sx, y, 5, state("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for x in (6, 14):
        brazier(p, x, 0, 6)
        for d in HORIZONTAL:
            ax, az = _step(x, 6, d)
            if p.get(ax, 1, az) == AIR:
                p.slab(ax, 1, az, "polished_blackstone")
    for x, z in ((2, 4), (18, 4), (2, 12), (18, 12)):
        rune_pillar(p, x, z, 1, 11)
    for x in (5, 15):
        cage(p, x, 12, 9, hanging=True)
    hanging(p, 7, 11, 4, ("black", "purple", "purple", "black", "black"))
    hanging(p, 13, 11, 4, ("black", "purple", "purple", "black", "black"))
    p.spawner(10, 1, 9, knight())
    chain_in(p, 10, 14, "south", pal, "gate", w=5, h=5)
    p.jigsaw(10, 1, 0, "north", OUT, link("throne"), link("throne"),
             selection_priority=CHAIN, placement_priority=CHAIN)
    _cobwebs(p, (3, 9, 5, 17, 12, 11), 0.03)
    return p


# ------------------------------------------------------------------ the Reaper's throne
def _octagon(x, z, r):
    return abs(x - 16) <= r and abs(z - 16) <= r and abs(x - 16) + abs(z - 16) <= r + r // 2 + 1


def throne():
    """The Reaper's throne, 33 x 22 x 33: an octagonal hall under a stepped dome, eight rune
    pillars round an arena of rings with the reaper's seal at its heart, soul fire bowls, the
    throne on a dais against the north wall under a great bone scythe; behind the throne the way
    to the reliquary."""
    p = Piece(f"{P}/throne", 33, 22, 33, f"{P}/throne")
    pal = _pal(p)
    pal["wall"] = p.mix((SB, 8), (CRACKED, 3), ("minecraft:crying_obsidian", 0.3), ("minecraft:obsidian", 0.6))
    p.fill(0, 0, 0, 32, 21, 32, pal["wall"])
    hall = [(x, z) for x, z in _rect(2, 2, 30, 30) if _octagon(x, z, 14)]
    for x, z in hall:
        p.clear((x, 1, z, x, 14, z))
    _vault(p, hall, 14, SB)
    inner = [(x, z) for x, z in hall if _octagon(x, z, 10)]
    for x, z in inner:
        p.clear((x, 15, z, x, 17, z))
    _vault(p, inner, 17, SB)
    for x, z in inner:
        if abs(x - 16) <= 2 and abs(z - 16) <= 2:
            p.set(x, 18, z, RUNE)
            p.set(x, 17, z, AIR)
    # the arena floor: rings round the seal
    for x, z in hall:
        r = math.hypot(x - 16, z - 16)
        b = pal["floor"]()
        if r < 1:
            b = seal("reaper_seal")
        elif r < 2.5:
            b = RUNE
        elif r < 5.5:
            b = PB if int(r * 2) % 2 else PBB
        elif r < 6.5:
            b = "minecraft:crying_obsidian" if (x + z) % 3 == 0 else CHISELED
        elif r < 7.5:
            b = PB
        p.set(x, 0, z, b)
    # eight pillars on a circle
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        x, z = round(16 + 11 * math.cos(a)), round(16 + 11 * math.sin(a))
        p.set(x, 1, z, CHISELED)
        rune_pillar(p, x, z, 2, 12)
        p.set(x, 13, z, CHISELED)
        for d in HORIZONTAL:
            ax, az = _step(x, z, d)
            if p.get(ax, 13, az) == AIR:
                p.stairs(ax, 13, az, SB, OPPOSITE[d], half="top")
            if p.get(ax, 1, az) == AIR:
                p.stairs(ax, 1, az, "polished_blackstone", OPPOSITE[d])
    # soul fire bowls between the pillars, cages from the dome
    for x, z in ((6, 9), (26, 9), (6, 23), (26, 23)):
        p.set(x, 0, z, "minecraft:soul_soil")
        p.set(x, 1, z, "minecraft:soul_fire")
        for d in HORIZONTAL:
            ax, az = _step(x, z, d)
            if p.get(ax, 1, az) == AIR:
                p.slab(ax, 1, az, "polished_blackstone")
    for k in range(4):
        a = k * math.pi / 2
        x, z = round(16 + 6 * math.cos(a)), round(16 + 6 * math.sin(a))
        top = next(y for y in range(14, 22) if p.get(x, y, z) not in (None, AIR))
        cage(p, x, top - 3, z, hanging=True, chain=2)
    # the throne dais against the north wall
    for x, z in _rect(9, 3, 23, 9):
        if not _octagon(x, z, 14):
            continue
        y = 2 if z <= 7 else 1
        for yy in range(1, y + 1):
            p.set(x, yy, z, PBB)
        if z == 8:
            p.stairs(x, 1, z, "polished_blackstone", "north")
            p.set(x, 2, z, AIR)
        if z == 9:
            p.set(x, 1, z, AIR)
        if z == 7:
            p.stairs(x, 2, z, "polished_blackstone", "north")
    for x in range(10, 23):
        p.carpet(x, 3, 5, "black") if 12 <= x <= 20 and x not in (15, 16, 17) else None
    p.stairs(16, 3, 5, "polished_blackstone", "north")                  # the seat
    for x in (15, 17):
        p.set(x, 3, 5, CPB)
        p.set(x, 4, 5, state("minecraft:polished_blackstone_slab", type="bottom", waterlogged=False))
    for y in range(3, 9):
        p.set(16, y, 4, CHISELED if y < 8 else RUNE)
        for x in (15, 17):
            p.set(x, y, 4, SB if y < 7 else AIR)
    p.set(16, 9, 4, state("minecraft:wither_skeleton_skull", powered=False, rotation=0))
    for x in (12, 20):
        cage(p, x, 3, 4)
        p.candle(x, 3, 6, "purple", candles=4)
    # the bone scythe on the north wall over the throne: a shaft rising east, the blade curving west
    for i in range(8):
        p.set(19 + i // 2, 5 + i, 1, "minecraft:bone_block[axis=y]")
    for x in range(13, 23):
        p.set(x, 13 - (22 - x) // 4, 1, "minecraft:bone_block[axis=x]")
    p.set(12, 10, 1, "minecraft:bone_block[axis=y]")
    # hangings on the walls
    for x, z in ((2, 12), (2, 20), (30, 12), (30, 20)):
        hanging(p, x - (1 if x == 2 else -1), 11, z, ("purple", "black", "black", "black", "purple"))
    # the way behind the throne: a passage north to the reliquary
    for x in (15, 16, 17):
        for z in (2, 3):
            p.set(x, 2, z, PBB)
            for y in range(3, 6):
                p.set(x, y, z, AIR)
    _door(p, 16, 0, "north", pal, link("reliquary"), name=OUT, target=link("reliquary"), y=3, prio=CHAIN)
    chain_in(p, 16, 32, "south", pal, "throne", w=5, h=5, depth=3)
    _cobwebs(p, (3, 11, 3, 29, 17, 29), 0.02)
    return p


# ------------------------------------------------------------------ the reliquary
def reliquary():
    """The reliquary, 19 x 11 x 19, the Reaper's hoard behind his throne: the treasure chest on
    an altar between rune pillars, two lesser chests, heaps of gold, shadow and one ultimate
    block, the bones of those who came before, a coffered ceiling of glowing runes."""
    p = Piece(f"{P}/reliquary", 19, 11, 19, f"{P}/reliquary")
    pal = _pal(p)
    pal["wall"] = p.mix((SB, 6), (PBB, 3), (CRACKED, 2))
    _shell(p, pal, 2, 2, 16, 16, 8)
    for x, z in _rect(3, 3, 15, 15):                                    # coffered ceiling
        if x in (5, 9, 13) or z in (5, 9, 13):
            p.set(x, 8, z, PB)
        else:
            p.set(x, 9, z, RUNE)
            p.set(x, 8, z, AIR)
    # the altar
    for x, z in _rect(6, 2, 12, 4):
        p.set(x, 1, z, CHISELED if z == 2 else PBB)
    for x in range(6, 13):
        p.stairs(x, 1, 5, "polished_blackstone", "north")
    p.chest(9, 2, 3, TABLES[4], "south")
    p.set(9, 2, 2, SHADOW)
    p.set(9, 3, 2, f"{NS}:ultimateblock")
    for x in (7, 11):
        p.set(x, 2, 2, "minecraft:gold_block")
        p.candle(x, 3, 2, "purple", candles=3)
    for x in (5, 13):
        rune_pillar(p, x, 2, 1, 7)
    # the lesser chests and the heaps
    p.chest(3, 1, 9, TABLES[3], "east")
    p.chest(15, 1, 9, TABLES[3], "west")
    for cx, cz in ((3, 14), (15, 14), (3, 4), (15, 4)):
        for dx, dz, h in ((0, 0, 2), (1 if cx < 9 else -1, 0, 1), (0, -1 if cz > 9 else 1, 1)):
            for y in range(1, 1 + h):
                p.set(cx + dx, y, cz + dz, p.rnd.choice(("minecraft:gold_block", "minecraft:raw_gold_block", SHADOW)))
    for x, z in ((5, 13), (13, 13), (8, 15), (10, 7), (6, 9), (12, 10)):
        bones(p, x, 1, z)
    p.skull(8, 1, 12, rotation=3)
    p.skull(11, 1, 14, rotation=9, kind="wither_skeleton")
    for x, z in ((5, 9), (13, 9)):
        cage(p, x, 7, z, hanging=True, chain=0)
    chain_in(p, 9, 18, "south", pal, "reliquary", w=3, h=3)
    _cobwebs(p, (3, 6, 3, 15, 7, 15), 0.04)
    return p


# ------------------------------------------------------------------ the lore library
def library():
    """The lore library, 25 x 14 x 23, on the entrance hall's west door: shelves floor to ceiling
    on two floors, a balcony round three walls reached by a stair, reading desks with lecterns, a
    rune column with a soul cage chandelier, four chests of torn pages; a wraith spawner."""
    p = Piece(f"{P}/library", 25, 14, 23, f"{P}/library")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 22, 20, 11)
    shelf = lambda f: p.rnd.choice(("minecraft:bookshelf", "minecraft:bookshelf", state(  # noqa: E731
        "minecraft:chiseled_bookshelf", facing=f, **{f"slot_{i}_occupied": p.rnd.random() < 0.6 for i in range(6)})))
    # balcony at floor y 5 along the north, west and east walls, three deep, railed
    for x, z in _rect(2, 2, 22, 20):
        if z <= 4 or x <= 4 or x >= 20:
            p.set(x, 5, z, p.rnd.choice(("minecraft:dark_oak_planks", PBB)) if p.rnd.random() < 0.2 else PBB)
            edge = (z == 4 and 5 <= x <= 19) or (x in (4, 20) and 4 <= z <= 18)
            if edge:
                p.wall(x, 6, z, SB)
    for x, z in ((4, 4), (20, 4), (4, 20), (20, 20), (4, 12), (20, 12)):
        rune_pillar(p, x, z, 1, 4)
    # shelves: the walls under and over the balcony
    for x, z in _rect(2, 2, 22, 20):
        wall_side = "south" if z == 2 else "east" if x == 2 else "west" if x == 22 else None
        if wall_side is None:
            continue
        door = (x in (2, 22) and 10 <= z <= 12) or (z == 2 and 11 <= x <= 13)
        for y in list(range(1, 5)) + list(range(6, 11)):
            if p.get(x, y, z) == AIR and not (door and y < 4):
                p.set(x, y, z, shelf(wall_side))
    # the stair up along the south wall (west), rising west onto the balcony
    for i, x in enumerate(range(9, 4, -1)):
        for z in (19, 20):
            p.stairs(x, 1 + i, z, SB, "west")
            for y in range(1, 1 + i):
                p.set(x, y, z, SB)
            for y in range(2 + i, 5 + i):
                if p.get(x, y, z) not in (None,) and y <= 10:
                    p.set(x, y, z, AIR)
    # reading desks and lecterns, the rune column and its chandelier
    for z in (8, 15):
        for x in range(7, 11):
            p.wall(x, 1, z, "polished_blackstone")
            p.slab(x, 2, z, SB)
        p.stairs(8, 1, z + 1, SB, "north")
        p.stairs(10, 1, z - 1, SB, "south")
        p.candle(7, 3, z, "white", candles=2)
        for x in range(14, 18):
            p.wall(x, 1, z, "polished_blackstone")
            p.slab(x, 2, z, SB)
        p.candle(17, 3, z, "white", candles=3)
    for x, z, f in ((12, 6, "south"), (12, 17, "north"), (8, 12, "east"), (16, 12, "west")):
        p.set(x, 1, z, state("minecraft:lectern", facing=f, has_book=False, powered=False))
    rune_pillar(p, 12, 12, 1, 11)
    for x, z in ((11, 12), (13, 12), (12, 11), (12, 13)):
        cage(p, x, 8, z, hanging=True, chain=0)
        p.set(x, 9, z, CHISELED)
    for x in range(7, 18):
        for z in (11, 12, 13):
            if p.get(x, 0, z) not in (RUNE,):
                p.set(x, 0, z, "minecraft:dark_oak_planks" if (x + z) % 2 else PBB)
    for x in range(7, 18):
        p.carpet(x, 1, 11, "purple") if p.get(x, 1, 11) == AIR else None
        p.carpet(x, 1, 13, "purple") if p.get(x, 1, 13) == AIR else None
    # the chests: two below, two on the balcony
    for x, y, z, f in ((21, 1, 9, "west"), (3, 1, 14, "east"), (6, 6, 3, "south"), (21, 6, 16, "west")):
        p.set(x, y, z, AIR)
        p.chest(x, y, z, TABLES[1], f)
    # paper and candles about, a cage on each balcony corner
    for x, z in ((3, 3), (21, 3), (3, 19)):
        cage(p, x, 6, z)
    for x, y, z in ((3, 6, 12), (21, 6, 9), (20, 1, 18), (3, 6, 6)):
        if p.get(x, y, z) == AIR:
            p.candle(x, y, z, p.rnd.choice(("white", "purple")), candles=p.rnd.randint(1, 4))
    p.spawner(12, 1, 9, wraith())
    chain_in(p, 12, 22, "south", pal, "library")
    _door(p, 12, 0, "north", pal, CORRIDORS)
    _door(p, 0, 11, "west", pal, CORRIDORS)
    _door(p, 24, 11, "east", pal, CORRIDORS)
    _cobwebs(p, (5, 8, 5, 19, 11, 19), 0.03)
    return p


# ------------------------------------------------------------------ the wings: corridors
def corridor():
    """7 x 7 x 13, straight: 3 wide inside under a pointed vault, rune-brick ribs, a soul cage in
    an alcove each side, bones along the walls."""
    p = Piece(f"{P}/corridor", 7, 7, 13, f"{P}/corridor")
    pal = _pal(p)
    p.fill(0, 0, 0, 6, 6, 12, pal["wall"])
    p.clear((2, 1, 0, 4, 4, 12))
    _vault(p, _rect(2, 0, 4, 12), 4, SB, open_=[(x, z) for x in (2, 3, 4) for z in (-1, 13)])
    for z in range(13):
        p.set(3, 0, z, PB)
        p.set(2, 0, z, pal["floor"]())
        p.set(4, 0, z, pal["floor"]())
        p.set(3, 5, z, RUNE if z % 3 == 0 else SB)
        p.set(3, 4, z, AIR)
    for z in (3, 9):
        for x in (1, 5):
            p.set(x, 1, z, CHISELED)
            p.set(x, 2, z, PB)
            p.set(x, 3, z, RUNE)
    for x, into in ((1, "east"), (5, "west")):
        p.set(x, 1, 6, AIR)
        p.set(x, 2, 6, AIR)
        cage(p, x, 1, 6)
        p.set(x, 0, 6, CHISELED)
    _scatter_bones(p, (2, 1, 1, 4, 1, 11), 0.05)
    _door(p, 3, 0, "north", pal, BRANCHES, depth=1, arch=False)
    _door(p, 3, 12, "south", pal, BRANCHES, depth=1, arch=False)
    _cobwebs(p, (2, 3, 1, 4, 4, 11), 0.05)
    return p


def _junction(name, doors):
    """9 x 8 x 9: a 5 x 5 chamber under a dome with a soul cage hanging from a rune keystone;
    closed sides get a bone shrine with shackles."""
    p = Piece(f"{P}/{name}", 9, 8, 9, f"{P}/{name}")
    pal = _pal(p)
    p.fill(0, 0, 0, 8, 7, 8, pal["wall"])
    p.clear((2, 1, 2, 6, 4, 6))
    p.clear((3, 5, 3, 5, 5, 5))
    _vault(p, _rect(2, 2, 6, 6), 4, SB)
    _vault(p, _rect(3, 3, 5, 5), 5, "polished_blackstone")
    p.set(4, 6, 4, RUNE)
    cage(p, 4, 5, 4, hanging=True)
    for x, z in _rect(2, 2, 6, 6):
        r = max(abs(x - 4), abs(z - 4))
        p.set(x, 0, z, {0: CHISELED, 1: RUNE if (x + z) % 2 else PB, 2: pal["floor"]()}[r])
    centres = {"north": (4, 0), "south": (4, 8), "west": (0, 4), "east": (8, 4)}
    inner = {"north": (4, 1), "south": (4, 7), "west": (1, 4), "east": (7, 4)}
    for d in HORIZONTAL:
        if d in doors:
            continue
        x, z = inner[d]
        into = OPPOSITE[d]
        lat = cw(into)
        for l in (-1, 0, 1):
            ax, az = _step(x, z, lat, l)
            for y in (1, 2, 3):
                p.set(ax, y, az, AIR)
            bones(p, ax, 1, az, 3 if l == 0 else None)
        p.skull(x, 2, z, rotation=ROT[into])
    for d in doors:
        _door(p, *centres[d], d, pal, BRANCHES)
    _cobwebs(p, (2, 4, 2, 6, 5, 6), 0.08)
    return p


def corner():
    return _junction("corner", ("south", "east"))


def t_junction():
    return _junction("t_junction", ("west", "east", "south"))


def crossing():
    return _junction("crossing", ("north", "east", "south", "west"))


# ------------------------------------------------------------------ the wings: rooms
def cells():
    """15 x 8 x 15: a short cell block, two barred cells either side of an aisle (shackles,
    bones, a cache in one), a wraith spawner in the aisle."""
    p = Piece(f"{P}/cells", 15, 8, 15, f"{P}/cells")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 12, 12, 5)
    for xs, front, face in (((2, 4), 5, "east"), ((10, 12), 9, "west")):
        for z0, z1 in ((2, 6), (8, 12)):
            for z in range(z0, z1 + 1):
                for y in range(1, 5):
                    p.bars(front, y, z)
                for x in range(xs[0], xs[1] + 1):
                    p.set(x, 0, z, p.rnd.choice(("minecraft:soul_soil", "minecraft:cobbled_deepslate", "minecraft:gravel")))
            zm = (z0 + z1) // 2
            for half, y in (("lower", 1), ("upper", 2)):
                p.set(front, y, zm, state("minecraft:iron_door", facing=face, half=half, hinge="right",
                                          open=p.rnd.random() < 0.3, powered=False))
            back = xs[0] if face == "east" else xs[1]
            shackles(p, back, 2, z0 + 1, face)
            shackles(p, back, 2, z1 - 1, face)
            bones(p, back + (1 if face == "east" else -1), 1, z0 + 1)
            p.skull(back, 1, z1 - 1, rotation=ROT[face])
        for y in range(1, 5):
            for x in range(xs[0], xs[1] + 1):
                p.set(x, y, 7, SB)
            p.set(front, y, 7, PB)
    p.chest(12, 1, 10, TABLES[2], "west")
    for z in range(2, 13):
        p.set(7, 0, z, PB)
    cage(p, 7, 5, 4, hanging=True)
    cage(p, 7, 5, 10, hanging=True)
    shackles(p, 7, 5, 7, "down")
    p.spawner(7, 1, 7, wraith())
    _door(p, 7, 14, "south", pal, CORRIDORS)
    _door(p, 7, 0, "north", pal, CORRIDORS)
    _cobwebs(p, (2, 3, 2, 12, 5, 12), 0.06)
    return p


def rune_hall():
    """17 x 11 x 17, the Hall of Runes: a square hall on four rune pillars round a sunken rune
    circle, soul cages on chains, knight and wraith spawners, a chest by a shrine; four doors."""
    p = Piece(f"{P}/rune_hall", 17, 11, 17, f"{P}/rune_hall")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 14, 14, 8)
    for x, z in _rect(3, 3, 13, 13):
        r = math.hypot(x - 8, z - 8)
        if r < 4.6:
            p.set(x, 0, z, RUNE if 3.5 <= r < 4.6 else CHISELED if r < 1 else PB)
    for x, z in ((5, 5), (11, 5), (5, 11), (11, 11)):
        p.set(x, 1, z, CHISELED)
        rune_pillar(p, x, z, 2, 7)
        p.set(x, 8, z, CHISELED)
    for x, z in ((8, 4), (8, 12), (4, 8), (12, 8)):
        cage(p, x, 6, z, hanging=True, chain=2)
    for i in range(2, 15):
        p.set(8, 9, i, RUNE if i % 2 else SB)
        p.set(i, 9, 8, RUNE if i % 2 else SB)
    # a shrine in the north-east corner with the chest
    p.set(13, 1, 3, CPB)
    p.skull(13, 2, 3, rotation=6, kind="wither_skeleton")
    p.chest(12, 1, 2, TABLES[3], "south")
    p.candle(14, 1, 2, "purple", candles=4)
    bones(p, 14, 1, 3, 2)
    p.spawner(8, 1, 6, knight())
    p.spawner(8, 1, 10, wraith())
    for d, (x, z) in (("north", (8, 0)), ("south", (8, 16)), ("west", (0, 8)), ("east", (16, 8))):
        _door(p, x, z, d, pal, CORRIDORS)
    _runes(p, (1, 2, 1, 15, 7, 15), 0.06)
    _cobwebs(p, (2, 6, 2, 14, 8, 14), 0.03)
    return p


def barracks():
    """15 x 9 x 17: the knights' barracks: stone bunks with black blankets, weapon racks, armour
    on stands (statues), a table, a chest; a knight spawner."""
    p = Piece(f"{P}/barracks", 15, 9, 17, f"{P}/barracks")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 12, 14, 6)
    for z in (3, 6, 10, 13):
        for x, f in ((2, "east"), (12, "west")):
            p.set(x, 1, z, CHISELED)
            p.carpet(x, 2, z, "black")
            x2 = x + (1 if f == "east" else -1)
            p.set(x2, 1, z, SB)
            p.carpet(x2, 2, z, "black")
    for x in range(5, 10):                                              # racks on the north wall
        p.wall(x, 1, 2, "polished_blackstone")
        p.set(x, 2, 2, state("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False) if x % 2
              else state("minecraft:end_rod", facing="up"))
    statue(p, 5, 1, 8, "east", sword=False)
    statue(p, 9, 1, 8, "west", sword=False)
    for z in (7, 8, 9):                                                 # the table
        p.wall(7, 1, z, "polished_blackstone")
        p.slab(7, 2, z, SB)
    p.candle(7, 3, 8, "white", candles=3)
    p.chest(12, 1, 8, TABLES[3], "west")
    p.barrel(12, 1, 9, "up")
    cage(p, 7, 6, 5, hanging=True)
    cage(p, 7, 6, 11, hanging=True)
    p.spawner(7, 1, 12, knight())
    _door(p, 7, 16, "south", pal, CORRIDORS)
    _door(p, 7, 0, "north", pal, CORRIDORS)
    _cobwebs(p, (2, 5, 2, 12, 6, 14), 0.05)
    return p


def chapel():
    """15 x 12 x 17, the Shrine of the Vigil: rows of stone pews facing an altar of soul fire under
    a rune window, soul cages, candles, a chest behind the altar; one door."""
    p = Piece(f"{P}/chapel", 15, 12, 17, f"{P}/chapel")
    pal = _pal(p)
    _shell(p, pal, 2, 2, 12, 14, 9)
    for z in range(3, 15):
        p.set(7, 0, z, PB)
        p.carpet(7, 1, z, "purple") if z > 5 else None
    for z in (7, 9, 11, 13):
        for x in (3, 4, 5, 9, 10, 11):
            p.stairs(x, 1, z, SB, "south")
    for x in range(4, 11):                                              # the altar step
        p.set(x, 1, 3, PBB)
        p.set(x, 1, 4, PBB)
        p.stairs(x, 1, 5, "polished_blackstone", "north")
    p.set(7, 1, 3, "minecraft:soul_soil")
    p.set(7, 2, 3, "minecraft:soul_fire")
    for x in (6, 8):
        p.set(x, 2, 3, CPB)
        p.candle(x, 3, 3, "purple", candles=4)
    for y in range(3, 9):                                               # the rune window
        for x in (6, 7, 8):
            p.set(x, y, 1, RUNE if (x == 7 or y in (4, 7)) else SB)
    p.chest(3, 1, 3, TABLES[3], "south")
    for x, z in ((4, 9), (10, 9), (7, 6)):
        cage(p, x, 8, z, hanging=True, chain=1)
    for x, z in ((2, 14), (12, 14), (12, 3)):
        p.candle(x, 1, z, "white", candles=p.rnd.randint(2, 4))
    _door(p, 7, 16, "south", pal, CORRIDORS)
    _cobwebs(p, (2, 7, 2, 12, 9, 14), 0.04)
    return p


def cap():
    """Dead end: the doorway bricked up with cracked shadow bricks (the pools' fallback)."""
    p = Piece(f"{P}/cap", 3, 4, 1, f"{P}/cap")
    fill = p.mix((CRACKED, 4), (SB, 3), ("minecraft:cobbled_deepslate", 2))
    for x in range(3):
        p.set(x, 0, 0, PB)
        for y in (1, 2, 3):
            p.set(x, y, 0, fill)
    p.set(1, 2, 0, CHISELED)
    p.jigsaw(1, 1, 0, "north", DOOR, DOOR, EMPTY, final_state=CRACKED)
    return p


PIECES = {f"{P}/{name}": build for name, build in (
    ("start", start), ("gallery", gallery), ("bridge", bridge), ("jailer", jailer), ("gate", gate),
    ("throne", throne), ("reliquary", reliquary), ("library", library), ("corridor", corridor),
    ("corner", corner), ("t_junction", t_junction), ("crossing", crossing), ("cells", cells),
    ("rune_hall", rune_hall), ("barracks", barracks), ("chapel", chapel), ("cap", cap))}
LINKS = ("gallery", "bridge", "jailer", "gate", "throne", "reliquary", "library")

PLACE = {
    "name": P,
    "pieces": PIECES,
    # Surface-anchored like the crypt: the start's ground layer GROUND (56) replaces the top
    # block of terrain (start_height -GROUND; jigsaw.rs place_start), so the entrance hall is 56
    # under land and the abyss's lava 31 below that.
    "step": "surface_structures",
    "start_height": -GROUND,
    "surface": True,
    "terrain": "none",
    "biomes": ["#minecraft:is_forest", "#minecraft:is_taiga", "#minecraft:is_savanna", "#minecraft:is_badlands",
               "#minecraft:is_hill", "#minecraft:is_mountain", "#minecraft:is_jungle", "minecraft:plains",
               "minecraft:sunflower_plains", "minecraft:meadow", "minecraft:desert", "minecraft:snowy_plains",
               "minecraft:cherry_grove", "minecraft:dark_forest"],
    "spacing": 64,
    "separation": 24,
    "salt": 418200113,
    # The chain is the start plus six links; the wings get the same depth.
    "size": 7,
    "max_distance": 128,
    # The citadel's own chest tables, written by tools/gen_batchc_citadel.py.
    "loot_tables": TABLES,
    "pools": {
        f"{P}/start": [(f"{P}/start", 1)],
        **{f"{P}/link_{child}": [(f"{P}/{child}", 1)] for child in LINKS},
        f"{P}/corridors": {"fallback": f"{P}/caps", "elements": [
            (f"{P}/corridor", 4), (f"{P}/corner", 2), (f"{P}/t_junction", 1), (f"{P}/crossing", 1)]},
        f"{P}/branches": {"fallback": f"{P}/caps", "elements": [
            (f"{P}/corridor", 2), (f"{P}/corner", 1), (f"{P}/t_junction", 1),
            {"piece": f"{P}/rune_hall", "weight": 3, "limit": 4},
            {"piece": f"{P}/cells", "weight": 2, "limit": 3},
            {"piece": f"{P}/barracks", "weight": 2, "limit": 2},
            {"piece": f"{P}/chapel", "weight": 1, "limit": 1},
        ]},
        f"{P}/caps": [(f"{P}/cap", 1)],
    },
}
