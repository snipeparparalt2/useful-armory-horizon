# Batch C (0.1.7): souls, upgrades, bosses, the shadow citadel

Planned with the owner on 2026-11-13 and built overnight by four agents. This file is the
contract they share: the owner's answers, the defaults the lead chose where he didn't decide, the
ids every agent may rely on, and who owns which files. Change a decision only with the owner.

## The owner's answers (2026-11-13, do not reopen)

**Soul forge** (the block `useful_armory:soul_forge` exists)
- Right-click opens a server menu (like backpacks and waystones), so it works in single player.
- One upgrade costs **one full soul jar + one relic + experience levels: 5 for the item's 1st
  upgrade, 10 for the 2nd, 15 for the 3rd**. Up to three different upgrades per item.
- **One relic each:** ancient hilt = sharpened, forge master's hammer head = reinforced, shadow
  shard = swift, tarnished ring = warded, cracked soul gem = soulbound, a glowstone block
  (`minecraft:glowstone`) = radiant. The faded map scrap stays the citadel's clue.
- **By kind, any item (vanilla or ours):** weapons take sharpened and swift; tools take swift;
  armour takes warded; everything takes reinforced, soulbound and radiant.
- **Modest numbers:** sharpened +2 attack damage; reinforced halves wear; swift +10% attack speed
  (weapons) or mining speed (tools); warded 8% less damage taken per upgraded piece worn (32% for
  four); soulbound kept on death; radiant gives light 12 while held or worn.
- The **upgrade tome** (citadel loot) pays for one upgrade instead of the jar and the levels; the
  relic is still needed.

**Souls and charged attacks**
- Every player has a **soul pool of up to 100** (150 with the shadow crown in a trinket slot).
- **Each melee kill adds 1 soul to the pool and 1 to a soul jar** in the hotbar or off hand, as
  jars fill now (the reaper set doubles both).
- Shown as **action bar text** "Souls 45/100" while holding a greatsword, halberd or the phantom
  blade, and when a charge starts.
- **Slam and thrust:** hold right-click 1 s and release. Greatsword: slam hitting every mob within
  3 blocks for 2x the sword's damage, with knockback. Halberd: thrust hitting every mob in a
  6-block line for 2x. Each costs 5 souls; 5 s cooldown.

**Bosses** (boss bar, phases, music; medium health; drawn bigger, hitboxes stay the template's)
- **Forge warden:** 200 health, drawn 1.5x, in the forgotten armory.
- **Pigman king:** 250 health, drawn 1.5x. Each pigman outpost gets a **gilded altar** (a gold
  block on polished blackstone); right-click it with a **souled nether star** and the king rises.
  (The same arrangement built anywhere works too; the owner accepted that.)
- **Reaper:** 300 health, drawn 1.8x, at the bottom of the shadow citadel.
- **Drops: own weapon + parts.** Warden: forge master's hammer head, one sword part (handle,
  middle or blade), 3-6 ultimate nuggets. Pigman king: pigman sword, 2-4 enchanted magma, a souled
  nether star. Reaper: reaper scythe, cracked soul gem, an ultimate ingot. Each also drops a full
  soul jar and lots of experience.
- **Music: vanilla tracks** (the game's own sound events, e.g. the dragon fight for the reaper,
  Nether music for the pigman king). Nothing is copied: the mod only names sound events.

**Shadow citadel** (one large, rare jigsaw dungeon deep underground, exactly one boss room and one
treasure room)
- **Found by:** a ruined tower on the surface over a long stair down (like the crypt's
  mausoleum), and right-clicking a **faded map scrap** says the direction and distance to the
  nearest citadel.
- **New blocks:** a shadow brick set (bricks, cracked, chiseled, mossy, stairs, slab, wall;
  craftable); glowing rune bricks and a rune pillar (emissive); decor: soul cage (glowing), bone
  pile, shackles; a **sealed door** in front of the boss room that opens only with a **citadel
  key**.
- **New creatures:** shadow knight (armoured hall guard), soul wraith (fast, drawn floating, each
  hit steals 5 souls from the pool), citadel jailer (80-health mini-boss with its own boss bar,
  guards the key room, drops the citadel key).
- **Rooms:** a lore library (lecterns, chests of torn lore pages whose tooltips tell the
  citadel's and the reaper's story), a bridge over the abyss (a huge cavern with narrow broken
  bridges over a drop with lava at the bottom), a waystone in the entrance hall. **No traps.**
- **Unique loot:** the reaper's armour set (4 pieces, citadel only; set bonus 2 souls per kill and
  wither immunity), the shadow crown trinket (night vision; pool holds 150), the phantom blade
  (each hit spends 1 soul for +4 damage), the upgrade tome.

**How it is built overnight** (owner's answers)
- Four Opus agents in parallel (no Fable), the lead merges, checks, packages and tags.
- When every check passes, the lead **pushes `main` and pre-release tags** in both repos
  (`v0.1.7-pre.N`, `v0.1.0-pre.N`) and **installs the builds** into the game folder (old ones
  to `horizon-mods/_old_builds`). Full releases still wait for his play-test and signing.
- If Horizon at `fdc87ae` can't do part of a feature: **build the closest version that works and
  note it** for the owner.

## Defaults the lead chose (the owner may change them in the morning)

- **Forge menu:** one chest row. Slot 0 the item, 1 the relic, 2 the full soul jar or upgrade
  tome, 4 the result preview (the item as it would be, with its new tooltip); the rest are locked
  panes. Clicking the preview pays and applies. The jar comes back empty (a `soul_jar`). A refusal
  (wrong kind, already has it, three already, too few levels) is said on the action bar.
  Closing the menu gives back everything in it.
- Upgrades live in the item's custom data (`armory_lib:upgrades`, a list of names) and show as
  tooltip lines ("Sharpened", "Soulbound", ...) in light purple. Soulbound items stay soulbound.
- Axes are weapons and tools: sharpened, swift (attack speed) and the common three. Tridents and
  maces count as weapons. Bows, crossbows and shields take only the common three.
- **Soul pool:** kept through death; stored per world like the trinkets
  (`<world>/armory_lib/souls/<uuid>` or one file, the agent's choice). Not enough souls: "Not
  enough souls (5 needed)" on the action bar. Charged attacks never hit the player, other players,
  the player's own companions or villagers.
- **Bosses:**
  - Forge warden: armour 10, attack 12, knockback resistance 1. Phase 1 heavy hits with
    knockback; phase 2 (50% health) its hits set you alight 5 s, +20% speed, calls 2 tower
    sentries once. Red bar. 50 experience.
  - Pigman king: attack 10, fire immune. Phase 1 hits slow you 2 s; phase 2 (50%) calls 3 lost
    pigmen once, +25% speed. Yellow bar. 50 experience.
  - Reaper: attack 14. Phase 1 hits wither you 3 s; phase 2 (66%) calls 3 shades; phase 3 (33%)
    +30% speed. Purple bar. 100 experience. Also drops one reaper armour piece and, 25% of the
    time, the phantom blade.
  - Citadel jailer: 80 health, attack 8, drawn 1.2x, white bar; drops the citadel key always and
    the upgrade tome 25% of the time.
  - Shadow knight: 40 health, armour 8, attack 7, speed 0.2, knockback resistance 0.5, drawn
    1.1x; drops shadow shards, iron nuggets, rarely a shadow ingot.
  - Soul wraith: 20 health, speed 0.35, attack 4, steals 5 souls a hit; 2% cracked soul gem.
- **How bosses appear:** an unbreakable **seal block** sits where the boss stands
  (`forge_warden_seal` in the forgotten armory's new boss room, `reaper_seal` in the citadel's
  boss room, `jailer_seal` in the key room). When a player comes within 10 blocks, Armory Lib
  spawns the boss there and turns the seal into a plain block (chiseled polished blackstone), so
  each boss rises once per place. Declared in `armory_lib.json` (`boss_triggers`). The pigman
  king comes from the altar instead.
- **Reaper's armour:** about diamond strength (3/8/6/3 armour, toughness 2, diamond durability),
  worn textures drawn by script. Sources: one piece from each reaper kill; the citadel treasure
  chest 25% a piece.
- **Shadow crown:** citadel treasure 20%. **Phantom blade:** sword, 8 attack, speed -2.4; citadel
  treasure 30%, reaper 25%. **Upgrade tome:** jailer 25%, citadel library chests 10%, treasure 30%.
- **Map scrap:** right-click says e.g. "The citadel lies about 1,200 blocks north-east"; the scrap
  is kept. If none is within the search range, "The markings lead nowhere you can reach".
- Six torn lore pages, found in the library's chests; their text is written by the citadel agent.

## Ids every agent may rely on

All in the `useful_armory` namespace unless written otherwise.

| Owner | Ids |
|---|---|
| A, forge | item `upgrade_tome` |
| B, souls | items `phantom_blade`, `shadow_crown`, `reaper_hood`, `reaper_robe`, `reaper_leggings`, `reaper_boots` |
| C, creatures | entities `forge_warden`, `pigman_king`, `reaper`, `citadel_jailer`, `shadow_knight`, `soul_wraith`; blocks `forge_warden_seal`, `reaper_seal`, `jailer_seal`; loot tables `entities/<each>` |
| D, citadel | structure `shadow_citadel`; blocks `shadow_bricks`, `cracked_shadow_bricks`, `chiseled_shadow_bricks`, `mossy_shadow_bricks`, `shadow_brick_stairs`, `shadow_brick_slab`, `shadow_brick_wall`, `shadow_rune_bricks`, `shadow_rune_pillar`, `soul_cage`, `bone_pile`, `shackles`, `sealed_door`; items `citadel_key`, `torn_page_1` to `torn_page_6`; loot tables `chests/shadow_citadel_*` |

Existing ids used: relics `ancient_hilt`, `forge_hammer_head`, `shadow_shard`, `tarnished_ring`,
`cracked_soul_gem`, `faded_map_scrap`; `soul_jar`, `soul_jar_full`, `soul_forge`, `waystone`,
`soulednetherstar`, `pigmansword`, `reaperscyth`, `emagma`, `swordpart1-3`, `ultimatenugget`,
`ultimateingot`; mobs `tower_sentry`, `lost_pigman`, `shade`; greatswords `*greatsword`,
halberds `*halbert` and `quartzhalber`.

`armory_lib.json` sections (new): `soul_forge` (A), `soul_pool`, `charged_attacks`,
`soul_weapons` and a `steal_souls` field on mob rules (B), `bosses` and `boss_triggers` (C),
`sealed_doors` and `structure_finders` (D). Each agent writes its own section reader, and the
file check (`checks_a_mods_file`) must accept the whole file.

## Who does what

| Agent | Library (`armory_lib`) | Useful Armory |
|---|---|---|
| **A, forge** | forge menu; the six upgrades (damage via the weapon hit hooks, wear via `native_item_damaged`, modifiers, death keep, light, tooltips via `native_tooltip`); the tome | `upgrade_tome` item and art; the `soul_forge` section; forge tooltip |
| **B, souls** | soul pool and its store; action bar; charged slam and thrust (`native_use_item`, `native_on_use_tick`, `native_release_using`); phantom blade; shadow crown's bonus; reaper set bonus; `steal_souls` | phantom blade, shadow crown, reaper armour (items, art, worn textures, recipes none); their sections |
| **C, creatures** | boss bars (`native_boss_bar`), phases (`native_register_goals`), music (`native_music`/`native_music_layers`), seal triggers, the altar summon | the six entity types, looks and textures, loot tables, seal blocks (data, art) |
| **D, citadel** | sealed door opened by the key; map scrap direction | the citadel (`tools/structures/shadow_citadel.py`, jigsaw like the crypt, simulated), surface ruin, the forgotten armory's boss room with the warden seal, the outpost's altar, all D blocks and items with art, lore pages, citadel loot tables |

**Shared files:** edit only at your own `---- Batch C: <yours> ----` anchor in the library's
`hooks.rs` `load()`, `horizon-mixin.toml` and `Cargo.toml`, and in Useful Armory's
`gen_armory_lib.py` `build()` and `gen_phase1.py` `main()`. New code goes in new files (one
feature module, a pure `*_logic.rs` that is also a `[[test]]`, one tiny helper per injection).
Don't edit another feature's files. `store.rs` and the lang file may conflict; the lead resolves
them. Put new generation in your own `tools/gen_batchc_<agent>.py` (writing only your files and
merging names into the lang file, never overwriting it) and call it at your anchor in
`gen_phase1.py`, before loot validation needs your items if your loot uses them.

## Checking (on the owner's PC, set up 2026-11-13)

The PC has no Rust of its own; the scripts use the launcher's toolchain (Rust 1.99.1,
windows-gnu with MinGW) and its horizon-mixins `e8cd0aa`, with Batch C's own Cargo home and
target in `work/useful-armory-port/.batchc/`:

```sh
.batchc/check-lib.sh <library tree>/mixins   # apply to Horizon fdc87ae and cargo check, one at a time
.batchc/test-lib.sh <library tree>           # the library's unit tests
ARMORY_LIB_FILE=<ua tree>/content/data/useful_armory/armory_lib.json .batchc/test-lib.sh <library tree> checks_a_mods_file
.batchc/tools/bin/cargo-horizon-mod.exe horizon-mod check <file>   # Horizon's packager check (.hmod or .hnmod)
```
`.batchc/other-mods/` holds the owner's other native mods unpacked, for checking the library
applied together with them.

`check-lib.sh` fails on a compile error or on any warning Horizon alone doesn't have (Horizon has
12 of its own on Windows, so plain `-D warnings` can't be used here). Useful Armory: run the
generators (`python3 tools/...`, Pillow is installed) with
`--schema ../useful-armory-port/.claude-scratch/block_schema.json` for structures, then
`tools/package.py`. Generators now write LF on Windows; PNG and NBT bytes differ from a Linux
build but their contents match, which is what the release workflow compares.
