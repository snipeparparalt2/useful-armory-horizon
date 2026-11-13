# Batch C, agent B (souls): notes

Built overnight 2026-11-13 on branch `batchc-souls` in both repos. Everything here type-checks
against Horizon `fdc87ae` and has unit tests where it is logic; **none of it has run in a game.**

## What was built

**Armory Lib** (`souls.rs` as `game::armory_lib_souls`, `souls_logic.rs` as
`game::armory_lib_souls_logic` and the `souls` test; one helper per injection, `souls_*.rs`):

- **Soul pool.** Each player's souls, 0 to 100, kept per world in
  `<world>/armory_lib/souls/<uuid>.json` (`{"souls": 45}`), written whenever the count changes,
  outside the player file, so it stays through death. Each kill by the player's own blow
  (`native_mob_killed`) adds 1.
- **Action bar** "Souls 45/100" (aqua) about once a second while a greatsword, halberd or the
  phantom blade is in the main hand, and when a charge starts. Lang keys with English fallbacks:
  `armory_lib.souls.pool`, `armory_lib.souls.not_enough` ("Not enough souls (5 needed)"),
  `armory_lib.souls.cooldown` ("Ready again in 3 s").
- **Charged attacks.** Greatswords and halberds answer `native_use_duration` with 72000, so a
  right click is held like a bow; `native_use_animation` raises them (the trident's pose); at 1 s
  a crossbow "loaded" click plays; let go after 1 s (`native_release_using`):
  - greatsword **slam**: every creature whose middle is within 3 blocks of the player's middle
    takes 2 x the player's `attack_damage` (the held weapon's, with strength and the like) from the
    player, with its knockback plus a push away and up; explosion, soul-fire and soul particles,
    the mace's heavy ground smash sound;
  - halberd **thrust**: every creature whose middle is on a 6-block line from the eyes (1 block to
    each side) takes 2 x; soul-fire along the line, a sweep, the trident throw sound.
  - 5 souls (free in creative), then 5 s: the item greys out as an ender pearl does, and another
    charged weapon let go within the 5 s only says "Ready again in N s".
  - Never hit: players (they aren't in the mob list), villagers and wandering traders, and any
    mob owned by the player (the `armory_lib.owner.<uuid>` tag, or a vanilla pet's owner).
- **Phantom blade** (`soul_weapons`): each hit spends 1 soul for +4 damage, while the pool has it.
- **Shadow crown** (`soul_pool.trinkets`): in a trinket slot, night vision (given for 16 s every
  2 s, taken off with the crown) and a pool of 150. Listed in `trinkets` so the slots take it.
- **Reaper set** (`soul_pool.sets`): all four worn, 2 souls a kill and the soul jar fills twice;
  wither can't harm the wearer (the effect is taken off each tick and wither damage cancelled).
- **`steal_souls`** on a `mob_rules` entry: that creature's melee blow on a player takes that many
  souls, in the player's next tick; the pool line shows in red.
- Declared in `armory_lib.json` as `soul_pool`, `charged_attacks`, `soul_weapons` and
  `mob_rules[].steal_souls`; `souls_logic::read` reads them and its `checks_a_mods_file` accepts
  the whole file (so do the other five readers).

**Useful Armory** (`tools/gen_batchc_souls.py`, called at the souls anchor of `gen_phase1.py`
`main()`; `gen_armory_lib.py` calls its `armory_lib()` at its anchor):

- `phantom_blade`: iron-sword template, attack modifier 8, speed -2.4, 2031 durability (a
  netherite sword's), enchantability 10, epic.
- `shadow_crown`: a trinket item (stack 1, epic), no attributes of its own.
- `reaper_hood/robe/leggings/boots`: 3/8/6/3 armour, toughness 2 each, diamond durability
  (363/528/495/429), enchantability 10, rare, leather equip sound, equipment asset
  `useful_armory:reaper`. Like the mod's other armour, `!minecraft:repairable`.
- Lore: the blade, the crown, "Full set: 2 souls a kill, and wither can't harm you" on each reaper
  piece, and "Hold use 1 s, let go: slam all around (5 souls)" / "... thrust 6 blocks (5 souls)"
  first on each greatsword and halberd (gen_phase2.py's line stays after it; reruns are stable).
- Art, all drawn by the script (`--preview DIR` renders it 8x): six 16x16 icons, and the worn
  layers at 128x64 like the mod's other armour, `textures/entity/equipment/humanoid/reaper.png`
  (hood with a dark face and two faint soul eyes, robe with a bone clasp and soul stitches, frayed
  sleeves, wrapped boots with bone toe caps) and `humanoid_leggings/reaper.png` (sash with a bone
  buckle, tattered skirt), each with an `_e` twin holding only the soul-cyan pixels. Checked
  first that Horizon reads `assets/<ns>/equipment/<name>.json` layers `humanoid` and
  `humanoid_leggings` and draws `<ns>:entity/equipment/<kind>/<texture>` (`armor_stands.rs`), and
  an `_e` overlay full bright (OptiFine emissive, default suffix `_e`), as the mod's aquite and
  shadow armour already do.
- Names merged into `en_us.json`, the six items appended to the creative tab. No recipes.

## Closer versions and choices (the owner may change them)

1. **Damage goes through `native_living_incoming_damage` (v1), not v2/v3.** At `fdc87ae`,
   `native_living_incoming_damage_v2` (player weapon hits) and `_v3` (with UUIDs) are only called
   while `mod_api::mods()` is not empty, that is, while a **trait mod** is built in
   (`mace.rs` `hurt_by_player`, `native_hooks.rs` `hurt_server`). The launcher's plain build of a
   mixin bundle has none (`entry::main()` passes an empty list), so in the owner's build **v2 and
   v3 never fire**. v1 is called on every hit regardless (`health::HURT_SERVER` is always set). A
   player's own melee hit names no causing entity in v1 (`causing` is 0 for `Who::Player`), so
   the phantom blade finds its wielder with `horizon_client::health::knockback_attacker()`, the
   entity id the attack's knockback scope sets. See "For the lead" below: this affects code
   outside my feature too.
2. The phantom blade's soul is spent on the **first** player-attack hit of each tick, so a sweep
   doesn't spend more souls or add the bonus to every mob it sweeps. The soul is taken from the
   pool at the wielder's next tick (the hit has no game).
3. **Hold to charge works**, so no sneak fallback was needed: a mod's item with no `consumable`,
   `blocks_attacks` or kinetic weapon that gets a `native_use_duration` above 0 is used over time
   on a right click (`item_use.rs` `mod_use`), on the server and in the client's prediction, and is
   never eaten.
4. A charge from the **off hand** does nothing (the damage is the main hand's).
5. **Free in creative**, as the recall charm's levels are.
6. The **shadow halberd** (`shadowotehrweapon`, named "Shadow halbert") is a halberd too; the
   contract's `*halbert` pattern missed its legacy id. gen_phase2.py already treats it as one.
7. Souls past the pool's size (the crown taken off at 130) go with the next change, as health
   past a lower maximum does.
8. The crown's bonus reads the player's trinket file once a second (`trinkets.rs` keeps what the
   slots hold private); while the trinkets menu is open, that is what the slots held as it opened,
   as for the trinkets' own modifiers.
9. **Switches:** the page is outside my anchor, so no new switch. Charged attacks and the phantom
   blade follow "Weapon effects", the reaper set "Set bonuses", the crown "Trinkets"; the pool
   itself is on whenever Useful Armory is.
10. Kills by a slam or thrust give no souls (`native_mob_killed` hears only the player's own blow).
11. The soul wraith's `steal_souls: 5` is set by `armory_lib()` on the wraith's rule in
    `gen_armory_lib.py`'s `rules` list (a zombie copy gets one), or added as its own rule when the
    type exists without one. My branch has no wraith yet, so nothing is set there.
12. Wither: also the effect itself is taken off each tick, so the wither boss's and wither
    skeletons' effect doesn't linger.

## What only a play-test can confirm

- Holding right-click with a greatsword starts a use on the integrated server and the release
  reaches `native_release_using` there (the client predicts the same use).
- The raised pose looks right for a sword; the 1 s click; that attacking while charging is simply
  swallowed, as with a bow.
- Slam and thrust reach and damage feel right; knockback plus push isn't too much; the item
  greys out for 5 s.
- The action bar line doesn't fight other messages (it is sent once a second while a weapon that
  uses souls is held).
- The phantom blade's +4 lands (`knockback_attacker()` holds the player's entity id when the hit
  reaches v1) and one soul goes per swing.
- The crown's night vision and 150; the reaper set's 2 souls a kill and two jar souls; wither
  harmless.
- A soul wraith's blow takes 5 souls (needs agent C's creature).
- The worn layers and the glowing eyes and stitches on a player; the icons in the inventory.

## New Horizon facts (fdc87ae)

- `native_living_incoming_damage_v2`, `_v3`, `native_living_knockback` (`knockback()`),
  `native_damage::note_player` (v3's player UUIDs) and several other hooks are skipped while
  `mod_api::mods()` is empty, i.e. in any build with no trait mod (`grep mods().is_empty()` in
  `crates/horizon-client/src` lists them). `native_living_incoming_damage` (v1),
  `native_living_damage_pre/post`, `native_mob_killed`, `native_hurt_enemy`, `native_player_tick`
  and the item use hooks are not.
- In v1 a player's melee hit on a mob has `causing` 0; `health::knockback_attacker()` is the
  attacker's entity id during the attack.
- `native_use_duration` (no user, both sides) makes a mod item a hold-and-release item;
  `native_on_use_tick` gets the ticks left; `native_release_using` gets `time_left`, so the time
  held is `duration - time_left`. `native_use_animation` (client) picks the pose.
- `native_hurt_entity(dimension, id, amount, type, Some(player entity))` hurts a mob as the
  player, with the player's knockback; `native_push_mob` adds velocity.

## For the lead at merge time

- **v2/v3 are dead in the owner's build** (fact 1 above). Existing library code relies on them:
  `weapon_hit.rs` (backstab, bonus against, bonus in a dimension, splash notes), `incoming_damage.rs`
  (fire-proof creatures, mob hit effects and `ignite_seconds`, sets' fall and explosion cuts),
  `knockback.rs` (obsidian set). Agent A's sharpened and warded probably too. Moving them to v1
  (`native_living_incoming_damage(entity, kind, damage_type, causing, direct, amount, canceled)`)
  with entity ids makes them work without a trait mod; a player victim is `kind ==
  "minecraft:player"` with its entity id, a player attacker is `knockback_attacker()`.
- Check after merging C that `useful_armory:soul_wraith`'s mob rule in `armory_lib.json` has
  `"steal_souls": 5` (C may set it too; the same value either way).
- `gen_armory_lib.py`: my anchor re-sets `"trinkets"` (the same list plus the crown); if another
  agent's anchor also re-sets it, keep both additions.
- Consider a "Souls" switch on the page and a word about souls in its description (outside my
  anchor).
- README of the library, a row and fields to add:
  - Row: `| Soul pool | A pool size, souls a kill, trinkets and sets that change it; charged weapons; soul weapons; steal_souls on mob rules | Keeps each player's souls per world, shows them on the action bar, slams or thrusts when a charged weapon is let go, adds damage to soul weapons' hits, takes souls on a creature's blow |`
  - Format: `"soul_pool": {"max": 100, "per_kill": 1, "trinkets": [{"items": [...], "max": 150, "effects": [...]}], "sets": [{"pieces": [...], "per_kill": 2, "immune": ["minecraft:wither"]}]}`,
    `"charged_attacks": [{"items": [...], "attack": "slam" | "thrust", "radius" | "length": 3 | 6, "multiplier": 2, "souls": 5, "cooldown_seconds": 5, "charge_seconds": 1}]`,
    `"soul_weapons": [{"items": [...], "souls": 1, "bonus_damage": 4}]`, `mob_rules[].steal_souls`.
- Run `tools/item_list.py` for `docs/items.md`, and repackage (my commits leave `dist/` alone).
