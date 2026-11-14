#!/usr/bin/env python3
"""Lays out shadow citadels the way Horizon fdc87ae does and checks every layout.

    python3 tools/dev/sim_citadel.py [--layouts 1000] [--plans OUT.png]

A replay of JigsawPlacement as crates/horizon-world/src/worldgen/structure/jigsaw.rs has it
(`place_start`, `lay_out_children`, `Placer::children`, `Candidates::new/next`): the start's
rotation and element; each piece's connectors shuffled, then sorted by selection priority; per
connector its pool's Lithostitched `guaranteed` entries first, then the weight-expanded entries
shuffled, then the fallback's (only the fallback at the deepest level); `limited`/`guaranteed`
counts per start; the four rotations shuffled per candidate; `can_attach` (fronts opposite, the
child's name the parent's target); the child's box inside the reach box and clear of every
placed box; the queue by placement priority, first in first out. Python's random stands in for
Java's, so the layouts are not the game's own, but every rule that decides what can go where is.

Each layout must have exactly one of each piece of the Reaper's way (gallery, bridge, jailer,
gate, throne, reliquary) and the library, no two boxes overlapping, and everything in reach.
--plans draws the walking level of a few layouts (block colours from tools/dev/render_nbt.py).
"""
import argparse
import random
import sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from structkit import NS, block_name  # noqa: E402
from structures import shadow_citadel as C  # noqa: E402
from gen_phase1 import place_pools  # noqa: E402

DIRS = ("north", "east", "south", "west")
STEP = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0),
        "up": (0, 1, 0), "down": (0, -1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
CHAIN = ("gallery", "bridge", "jailer", "gate", "throne", "reliquary", "library")


def rot_pos(p, r):
    """StructureTemplate.transform with pivot 0: NONE, CLOCKWISE_90, CLOCKWISE_180, COUNTERCLOCKWISE_90."""
    x, y, z = p
    return [(x, y, z), (-z, y, x), (-x, y, -z), (z, y, -x)][r]


def rot_dir(d, r):
    return DIRS[(DIRS.index(d) + r) % 4] if d in DIRS else d


class Template:
    def __init__(self, name, piece):
        self.name, self.size = name, piece.size
        self.jigsaws = []
        for pos, orientation, nbt in piece.jigsaws():
            self.jigsaws.append(dict(pos=pos, front=orientation.split("_")[0], name=nbt.get("name"),
                                     target=nbt.get("target"), pool=nbt.get("pool"),
                                     sel=nbt.get("selection_priority", 0), place=nbt.get("placement_priority", 0)))

    def box(self, position, r):
        w, h, d = self.size
        a, b = rot_pos((0, 0, 0), r), rot_pos((w - 1, h - 1, d - 1), r)
        lo = [min(a[i], b[i]) + position[i] for i in range(3)]
        hi = [max(a[i], b[i]) + position[i] for i in range(3)]
        return lo, hi

    def world_jigsaws(self, position, r):
        return [dict(j, pos=tuple(rot_pos(j["pos"], r)[i] + position[i] for i in range(3)),
                     local=rot_pos(j["pos"], r), front=rot_dir(j["front"], r)) for j in self.jigsaws]


def intersects(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


def inside(box, container):
    return all(container[0][i] <= box[0][i] and box[1][i] <= container[1][i] for i in range(3))


class Pool:
    def __init__(self, fallback, elements):
        self.fallback = fallback
        self.raw = []                                    # (piece or None, weight, limit)
        for e in elements:
            spec = {"piece": e[0], "weight": e[1]} if isinstance(e, (tuple, list)) else dict(e)
            limit = None
            if "guaranteed" in spec:
                limit = dict(key=f"g:{spec['piece']}", max=spec["guaranteed"], min_depth=spec.get("min_depth", 0), guaranteed=True)
            elif "limit" in spec:
                limit = dict(key=f"l:{spec['piece']}", max=spec["limit"], min_depth=spec.get("min_depth", 0), guaranteed=False)
            self.raw.append((None if spec.get("empty") else spec["piece"], spec.get("weight", 1), limit))
        self.templates = [i for i, (_, w, _) in enumerate(self.raw) for _ in range(w)]
        self.guaranteed = [i for i, (_, _, lim) in enumerate(self.raw) if lim and lim["guaranteed"]]


def load():
    place = C.PLACE
    templates = {name: Template(name, build()) for name, build in place["pieces"].items()}
    pools = {"minecraft:empty": Pool("minecraft:empty", [])}
    for path, (fallback, elements) in place_pools(place).items():
        pools[f"{NS}:{path}"] = Pool(fallback, elements)
    return place, templates, pools


def lay_out(place, templates, pools, rng):
    max_depth, reach = place["size"], place["max_distance"]
    start_pool = pools[f"{NS}:{C.P}/start"]
    r0 = rng.randrange(4)
    start = templates[start_pool.raw[rng.choice(start_pool.templates)][0]]
    box0 = start.box((0, 0, 0), r0)
    cx, cz = (box0[0][0] + box0[1][0]) // 2, (box0[0][2] + box0[1][2]) // 2
    cy = box0[0][1] + 1
    container = ([cx - reach, cy - reach, cz - reach], [cx + reach, cy + reach, cz + reach])
    pieces = [dict(t=start, pos=(0, 0, 0), r=r0, box=box0, depth=0)]
    removed = [box0]
    queue, counts = {}, Counter()

    def children(idx, depth):
        src = pieces[idx]
        js = src["t"].world_jigsaws(src["pos"], src["r"])
        rng.shuffle(js)
        js.sort(key=lambda j: -j["sel"])
        for j in js:
            pool = pools.get(j["pool"])
            if pool is None or (not pool.templates and j["pool"] != "minecraft:empty"):
                continue
            fallback = pools.get(pool.fallback)
            if fallback is None:
                continue
            listed = []
            for p in ([pool, fallback] if depth != max_depth else [fallback]):
                listed += [(p, e) for e in p.guaranteed]
                order = list(p.templates)
                rng.shuffle(order)
                listed += [(p, e) for e in order if e not in p.guaranteed]
            sx, sy, sz = STEP[j["front"]]
            target_pos = (j["pos"][0] + sx, j["pos"][1] + sy, j["pos"][2] + sz)
            done = False
            for p, e in listed:
                piece_name, _, limit = p.raw[e]
                if limit and (depth < limit["min_depth"] or counts[limit["key"]] >= limit["max"]):
                    continue
                if piece_name is None:
                    break
                t = templates[piece_name]
                rotations = [0, 1, 2, 3]
                rng.shuffle(rotations)
                for r in rotations:
                    tjs = t.world_jigsaws((0, 0, 0), r)
                    rng.shuffle(tjs)
                    tjs.sort(key=lambda q: -q["sel"])
                    for tj in tjs:
                        if tj["front"] != OPP[j["front"]] or tj["name"] != j["target"]:
                            continue
                        position = tuple(target_pos[i] - tj["local"][i] for i in range(3))
                        box = t.box(position, r)
                        if not inside(box, container) or any(intersects(box, b) for b in removed):
                            continue
                        removed.append(box)
                        pieces.append(dict(t=t, pos=position, r=r, box=box, depth=depth + 1))
                        if limit:
                            counts[limit["key"]] += 1
                        if depth < max_depth:
                            queue.setdefault(j["place"], deque()).append((len(pieces) - 1, depth + 1))
                        done = True
                        break
                    if done:
                        break
                if done:
                    break

    children(0, 0)
    while queue:
        prio = max(queue)
        idx, depth = queue[prio].popleft()
        if not queue[prio]:
            del queue[prio]
        children(idx, depth)
    return pieces, container


def check(pieces, container):
    names = Counter(p["t"].name.split("/", 1)[1] for p in pieces)
    problems = [f"{n} x{names[n]}" for n in CHAIN if names[n] != 1]
    boxes = [p["box"] for p in pieces]
    for i in range(len(boxes)):
        if not inside(boxes[i], container):
            problems.append(f"{pieces[i]['t'].name} out of reach")
        for k in range(i):
            if intersects(boxes[i], boxes[k]):
                problems.append(f"{pieces[i]['t'].name} overlaps {pieces[k]['t'].name}")
    return names, problems


def plan(pieces, scale=3, level=1):
    """The walking level (y = level, the hall's floor is y 0) of one layout, top down."""
    from PIL import Image, ImageDraw
    import render_nbt
    lo = [min(p["box"][0][i] for p in pieces) for i in range(3)]
    hi = [max(p["box"][1][i] for p in pieces) for i in range(3)]
    w, d = hi[0] - lo[0] + 1, hi[2] - lo[2] + 1
    img = Image.new("RGB", (w * scale, d * scale), (250, 250, 248))
    px = img.load()
    built = {}
    for p in pieces:
        name = p["t"].name
        key = (name, p["r"])
        if key not in built:
            built[key] = C.PLACE["pieces"][name]().rotated(p["r"])
            built[key].finalize()
        piece = built[key]
        ox, oy, oz = p["box"][0]
        ly = level - oy
        for (x, y, z), (b, _) in piece.cells.items():
            if y != ly:
                continue
            c = (226, 226, 222) if block_name(b) in ("minecraft:air", "minecraft:cave_air") else render_nbt.colour(b)
            c = c[:3] if c else (226, 226, 222)
            X, Z = (ox + x - lo[0]) * scale, (oz + z - lo[2]) * scale
            for i in range(scale):
                for k in range(scale):
                    px[X + i, Z + k] = c
    draw = ImageDraw.Draw(img)
    for p in pieces:
        n = p["t"].name.split("/", 1)[1]
        if n in CHAIN + ("start",):
            x0, z0 = (p["box"][0][0] - lo[0]) * scale, (p["box"][0][2] - lo[2]) * scale
            draw.text((x0 + 4, z0 + 4), n, fill=(200, 30, 30))
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--layouts", type=int, default=1000)
    ap.add_argument("--plans")
    args = ap.parse_args()
    place, templates, pools = load()
    totals, sizes, bad = Counter(), [], 0
    extents = []
    for seed in range(args.layouts):
        pieces, container = lay_out(place, templates, pools, random.Random(seed))
        names, problems = check(pieces, container)
        totals.update({n: 1 for n in names})
        sizes.append(len(pieces))
        lo = [min(p["box"][0][i] for p in pieces) for i in range(3)]
        hi = [max(p["box"][1][i] for p in pieces) for i in range(3)]
        extents.append(tuple(hi[i] - lo[i] + 1 for i in range(3)))
        if problems:
            bad += 1
            print(f"layout {seed}: {', '.join(problems)}")
    n = args.layouts
    print(f"{n} layouts, {bad} with problems")
    print(f"pieces per citadel: {min(sizes)} to {max(sizes)}, mean {sum(sizes) / n:.1f}")
    print(f"extent (x, y, z) up to {tuple(max(e[i] for e in extents) for i in range(3))}")
    print("citadels with at least one: " + ", ".join(f"{k} {v}" for k, v in sorted(totals.items())))
    if args.plans:
        from PIL import Image
        imgs = [plan(lay_out(place, templates, pools, random.Random(s))[0]) for s in (1, 2)]
        out = Image.new("RGB", (sum(i.width for i in imgs) + 20, max(i.height for i in imgs)), (255, 255, 255))
        x = 0
        for im in imgs:
            out.paste(im, (x, 0))
            x += im.width + 20
        out.save(args.plans)
        print(f"wrote {args.plans}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
