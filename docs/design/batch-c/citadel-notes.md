# Batch C, agent D: the shadow citadel, the sealed door and the map scrap

Built overnight 2026-11-13/14 on branch `batchc-citadel` in both repositories. The contract is
`docs/design/batch-c.md`; this file says what was built, where it differs and why, and what
only a play-test can confirm.

![Two simulated layouts at the walking level](citadel-layouts.png)

## The citadel, room by room

`tools/structures/shadow_citadel.py`, 17 pieces, surface-anchored like the crypt (land biomes,
spacing 64 / separation 24 chunks, so about one per 1,000 x 1,000 blocks), jigsaw depth 7, reach
128. A citadel is 31 to 121 pieces (mean 79) and up to 244 x 120 x 244 blocks.

1. **The tower** (start piece, surface). A ruined 17 x 17 tower of shadow bricks: cracked and
   mossy low down, two glowing bands of rune bricks (seen at night from far off), merlons where
   it still stands ~26 high, the north-east corner fallen with its rubble and a broken rune pillar
   lying east of it, stepped buttresses, arrow slits with bars, an arched south door, vines. It
   stands in a blighted clearing of coarse dirt, soul soil and gravel with bone piles, dead bushes
   and a broken gateway on the path. Inside: the stair mouth railed off, the light well railed in
   the middle of the floor with three soul cages hanging down it on chains from a beam, a broken
   altar with a wither skull and candles, and a ladder to what is left of the first floor, where a
   chest waits.
2. **The spiral stair.** 56 steps down in two square turns round the light well: a three-wide
   tunnel winding through solid masonry, a stepped ceiling, a soul cage over each landing, soul
   torches and rune bricks on the outer wall, barred windows into the well (you see the hanging
   cages and the depth), a cache on the half-way landing. At the bottom the well's floor of bones
   and skulls is seen through bars.
3. **The entrance hall.** 21 x 21 and 10 high, vaulted on four glowing rune pillars with soul
   cages, a star of rune bricks round a dais with the **waystone** in the middle (standing soul
   cages at its corners), two knight statues by the way north, stone benches, purple and black
   hangings, chests in two corners (`shadow_citadel_entrance`). No spawner: it is where the
   waystone brings you back. Doors: north (the Reaper's way), west (the library), east (a wing).
4. **The lore library** (always one, on the hall's west door). Shelves floor to ceiling on two
   floors, a balcony round three walls up a stone stair, four lecterns, reading desks with
   candles, a rune column with a ring of soul cages, purple runners, four chests of torn pages
   (`shadow_citadel_library`, two up, two down), a soul wraith spawner. Three more doors to wings.
5. **The Hall of Vigil** (gallery). A 29-long nave on two rows of rune pillars, soul cages
   between them, a black and purple runner, knight statues and hangings in the aisles, two shadow
   knight spawners, a chest in an alcove; four side doors to wings.
6. **The bridge over the abyss.** A cavern 47 wide and 46 deep with a lava lake ~15 across at the
   bottom, basalt columns standing in it, dripstone from the roof, glow lichen. 31 blocks above
   the lava: the south landing (a brick-lined tunnel between rune pillars), a narrow broken
   bridge (one span down to a single block, gaps to step over) to a round platform on a great
   pillar (rune circle, an obelisk with a soul cage, soul fire bowls, a wraith spawner), north
   over a short bridge to a landing on its own pier (a second wraith spawner), then east over a
   long bridge broken in three places to the far landing. A side bridge west breaks off two
   blocks short of a ledge with a chest, a soul cage and a statue (a jump for the bold); a spur
   north ends in mid-air. Soul cages hang on long chains from the roof over the way.
7. **The jailer's hall.** A vaulted aisle between two blocks of four barred cells (iron doors,
   one standing open; shackles on the back walls, bone piles, skulls, cobwebs, a cache in one
   cell, `shadow_citadel_cells`). In the middle of the aisle the **jailer's seal**, in the floor in
   a ring of rune and chiseled bricks, with shackles hanging on chains at the ring's corners. The
   jailer's desk, key hooks and a lectern by the far door, soul fire at the near end, a wraith
   spawner.
8. **The sealed gate.** A tall antechamber: in the north wall a gate of **25 sealed door blocks**
   (5 x 5; the middle one carries the glowing seal and keyhole) in a frame of reinforced
   deepslate under a carved crest of rune bricks, two great knight statues with long blades,
   soul braziers, rune pillars in the corners, a shadow knight spawner.
9. **The Reaper's throne** (boss). An octagonal hall 29 across under a stepped dome with a rune
   oculus: eight rune pillars round an arena of rings (rune, blackstone, crying obsidian) with
   the **reaper's seal** in the floor at its heart, soul fire bowls outside the pillars, soul cages
   from the dome, the throne on a dais against the north wall under a great scythe of bone set in
   the wall. Behind the throne a passage leads to:
10. **The reliquary** (treasure). The Reaper's hoard: the treasure chest
    (`shadow_citadel_treasure`) on an altar between rune pillars with a shadow block and one
    ultimate block, two lesser chests, heaps of gold, raw gold and shadow blocks, the bones of
    those who came before, a coffered ceiling of glowing runes.
11. **The wings** (random). Corridors (pointed vaults, rune ribs, soul cage alcoves), domed
    junctions (corner, T, crossing; bone shrines), **rune halls** (knight and wraith spawners, a
    shrine with a chest), **cell blocks** (wraith spawner), **barracks** (stone bunks, racks,
    statues, a knight spawner) and a **chapel** (pews before a soul-fire altar under a rune
    window). Open ends are bricked up.

**Exactly one boss, treasure and jailer room.** The Reaper's way is a chain of links, each with
its own connector name and a pool holding only the next piece, at selection and placement
priority 10: Horizon expands the whole chain before any other piece, and the only pieces placed
earlier (the hall's and the gallery's direct children) can't reach it. None of those pieces is
in any other pool. `python3 tools/dev/sim_citadel.py --layouts 2000` replays Horizon's jigsaw
rules (`jigsaw.rs`: shuffles, priorities, guaranteed/limited counts, rotations, can_attach,
free space, reach, the queue): **2000 layouts, 0 with problems**, each with exactly one gallery,
bridge, jailer's hall, gate, throne, reliquary and library and no overlapping boxes. It uses
Python's random in place of Java's, so the layouts are not the game's own. (The crypt's
simulation was never committed; this script could check the crypt too with small changes.)

## Also built

- **Forgotten armory:** the warden's forge, south-east of the hall (the piece is now 48 x 35 x 41):
  a master forge with a lava hearth behind bars and blast furnaces, anvils and quench troughs,
  four pillars, the **forge warden's seal** in the floor in a ring of iron and colosifite, the
  forge master's unfinished golem on a dais with the room's chest behind it. The way in is from
  the east end of the hall's south aisle, round the fallen vault's rubble.
- **Pigman outpost:** a gilded altar between the soul braziers before the hall door: a gold
  block on polished blackstone, stepped on all four sides.
- **Blocks:** shadow bricks (cracked, chiseled with the citadel's sigil, mossy), shadow brick
  stairs, slab and wall (vanilla's stair, slab and wall templates, so they place, join and drop as
  those do; in `minecraft:stairs`, `slabs`, `walls`), shadow rune bricks and rune pillar (an
  emissive element, light 7), soul cage (light 12, stands or hangs like a lantern), bone pile (1
  to 4 heaps, built up with more piles like sea pickles, drops bones), shackles (wall, floor or
  ceiling), sealed door (unbreakable, light 3, a `part` state for the seal block). Recipes: 8
  stone bricks round a shadow shard make 8 shadow bricks; smelting cracks them; the usual shapes
  and stonecutter recipes; glowstone dust makes rune bricks; iron bars and a soul lantern a soul
  cage; four bones a bone pile; nuggets and a chain shackles.
- **Items:** the citadel key; six torn pages telling the story (the Door, the Toll, the Jailer,
  the Abyss, the Reaper, the Hoard) in their tooltips. The faded map scrap's tooltip now says it
  points to the nearest citadel.
- **Loot:** `chests/shadow_citadel_entrance`, `_library` (pages, 10% upgrade tome), `_cells`,
  `_halls`, `_treasure` (reaper hood, robe, leggings and boots 25% each, shadow crown 20%, phantom
  blade 30%, upgrade tome 30%, relics, ultimate nuggets, a full soul jar now and then).
- **Armory Lib:** `sealed_doors` (a citadel key in hand opens every door block joined to the one
  clicked, up to 64, used up but in creative, with the vault's shutter sound, a respawn anchor
  going dark and soul flames; anything else: "Sealed. The citadel's jailer keeps the key") and
  `structure_finders` (the faded map scrap: "The citadel lies about 1,200 blocks north-east" from
  Horizon's own `/locate` search in the level the player is in, 32 placement cells, i.e. about
  32,000 blocks; else "The markings lead nowhere you can reach"; kept; 3 s cooldown).

## Closer versions, and why

- **Other agents' blocks and creatures.** In this tree `jailer_seal`, `reaper_seal`,
  `forge_warden_seal`, `shadow_knight` and `soul_wraith` don't exist yet, so the structure
  modules place stand-ins and say so on the console: the seals' own spent form (chiseled polished
  blackstone) and the vault guardian / shade in the spawners. The real ids go in by themselves
  when the files exist: **rerun `tools/gen_phase1.py --schema ...` after merging.** Seals sit in
  the floor with open air above (at least four blocks), as agent C asked.
- **Other agents' loot items** (upgrade tome, phantom blade, shadow crown, reaper armour) are left
  out of the citadel tables until their item files exist, and the generator names them; the same
  rerun puts them in.
- **`gen_phase1.py` outside the anchor:** its place check only knew `CHESTS` tables and `MOBS`
  creatures, and runs before any anchor, so the citadel could never pass it. Two small changes in
  `check_places`: a place may list its own tables (`"loot_tables"`), and a spawner creature
  counts once its entity file exists. Nothing else outside the anchor.
- **`structkit.py`:** our stairs, slabs and walls have states, and the validator refused any
  state on a mod block. It now checks them against the template's states (plus declared ones).
  `soul_cage`, `bone_pile` and `shackles` count as not solid for fence and wall joins. `render_nbt.py`
  got colours for the new blocks.
- **Bone pile** copies the sea pickle (cutout, needs a floor, grows by using more piles on it):
  no vanilla template is a low decorative heap that isn't replaceable. Under water it would count
  as waterlogged, harmlessly. **Shackles** copy the small amethyst bud (faces any way, nothing to
  click); they have no collision. **Soul cage** copies the soul lantern.
- **The sealed door** can't be broken, but the walls round the gate can: its frame is reinforced
  deepslate (very slow to mine), the rest is shadow brick. A determined player can dig round it.
- **The map scrap's search** runs in the click, on the server thread, as `/locate` does. Horizon
  builds the starts it passes (each citadel is ~80 pieces) only where the biome allows one
  (`may_start`); a long first search may be felt. Hence the cooldown.
- **No traps**, as asked. The abyss's broken bridges and lava are the danger; every gap on the
  main way can be stepped or jumped across without sprinting, and the jump to the west ledge (two
  blocks) is optional.

## Only a play-test can confirm

- Mod stairs/slabs/walls from vanilla templates place, join and render (multipart wall
  blockstate) as vanilla's do; structure palettes with our blocks' states resolve.
- The emissive runes glow on placed rune bricks, pillars, soul cages and the sealed door.
- The bridge cavern's lava stays put (sources in a closed bowl) and the start height puts the
  tower floor on the ground; the 56-step stair, the light well and its hanging cages.
- The sealed gate opens for the key (both hands), stays for anything else, and the key is used.
- The map scrap finds citadels in the Overworld, says "nowhere" in the Nether, and how long the
  first search takes.
- Seal positions suit agent C's spawning (boss on top of the seal block).

## Horizon facts found (fdc87ae)

- A Lithostitched `guaranteed` element is also capped at its count (`Limit::allows` checks
  `count < max` for both kinds), so `guaranteed` 1 means at most one too.
- Children are expanded by the placement priority of the **parent's** connector, highest first,
  first in first out (`Placer::next`); a piece's own connectors are tried in selection-priority
  order and each places its child at once. That is what makes a fixed chain possible.
- `max_distance_from_center` as one number sets both horizontal and vertical reach; horizontal
  may be 1..128 and `size` 0..20, or the structure is left out (`jigsaw_reach_in_range`).
- A block's `hardness: -1` is unbreakable (`horizon-mods` content check).
- The structure locator is the level in place's (`game.end.locator()`, swapped with the level),
  and `VanillaTerrain::locate(names, from, radius)` is what `/locate structure` calls.
- Python's `-I` flag hides the user site, where Pillow is installed on this PC: run the
  generators and `preview_place.py` without it.

## For the lead at merge time

1. Merge both branches; conflicts are expected only at the shared anchors (`gen_phase1.py
   main()`, `gen_armory_lib.py build()`, `hooks.rs load()`, `horizon-mixin.toml`, `Cargo.toml`),
   the lang file, the creative tab and the block tags (all additions).
2. Rerun `python3 tools/gen_phase1.py --schema <block_schema.json>`: the seals and the citadel
   creatures replace the stand-ins and the foreign loot joins the tables; it must print no
   "stands in" or "left out" lines. Then gen_phase2, gen_phase4, gen_armory_lib, package.
3. If agent C's mobs are added through `MOBS`, the entity-file allowance in `check_places` is
   simply unused; if through C's own generator, it is what lets the citadel's spawners pass.
