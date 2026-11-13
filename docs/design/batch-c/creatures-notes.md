# Batch C: creatures and bosses (agent C)

Built overnight 2026-11-13 on branch `batchc-creatures` in both repos. Nothing here has been seen in
a running game: everything type-checks against Horizon `fdc87ae` and the pure logic has unit tests.

## What was built

**Useful Armory** (`tools/gen_phase1.py` MOBS, `tools/gen_armory_lib.py` looks/rules/bosses,
`tools/gen_batchc_creatures.py` art and seals):

| Creature | Health | Armour | Attack | Speed | Other | Drawn |
|---|---|---|---|---|---|---|
| Forge warden | 200 | 10 | 12 | 0.25 | knockback resistance 1, attack knockback 1.5 (heavy hits) | 1.5x, arms swing |
| Pigman king | 250 | 8 | 10 | 0.25 | knockback resistance 0.8, fire-proof | 1.5x, arms swing |
| Reaper | 300 | 8 | 14 | 0.26 | knockback resistance 1 | 1.8x, arms reaching |
| Citadel jailer | 80 | 6 | 8 | 0.24 | knockback resistance 0.6 | 1.2x, arms swing |
| Shadow knight | 40 | 8 | 7 | 0.2 | knockback resistance 0.5 | 1.1x, arms swing |
| Soul wraith | 20 | 0 | 4 | 0.35 | `steal_souls: 5` on its mob rule (agent B reads it) | 1x, 0.35 blocks off the ground, bobbing |

- All six are zombie copies with no natural spawns; their mob rules switch off daylight burning
  and drowned conversion. Bosses follow players from 40 blocks (the jailer 32).
- Loot, exactly as batch-c.md: warden (forge master's hammer head, one of the three sword parts,
  3-6 ultimate nuggets, full soul jar); pigman king (pigman sword, 2-4 enchanted magma, souled nether
  star, full soul jar); reaper (reaper scythe, cracked soul gem, ultimate ingot, full soul jar, one
  of the four reaper armour pieces, phantom blade 25%); jailer (citadel key, upgrade tome 25%);
  knight (0-2 shadow shards, 1-3 iron nuggets, shadow ingot 5%); wraith (cracked soul gem 2%).
- Textures (our own pixels, gen_new_art.py's painter, 64x64 humanoid layout, both limb areas,
  `_e` glow layers): warden in soot-black plate with a glowing visor slit and a forge burning in its
  chest; pigman king with a gold crown (head overlay, ruby glints), gold breastplate and red cape;
  reaper as a hooded skull in a tattered robe with purple soul light; jailer in a leather hood and
  jerkin with crossed chains and a key ring, pale glowing eyes; shadow knight in dark plate with a
  purple visor and chest sigil and a violet cape; soul wraith pale, a cyan soul in its chest, its
  shroud and legs fading out pixel by pixel.
- Seal blocks `forge_warden_seal` (orange runes, hammer and anvil), `reaper_seal` (purple, scythe),
  `jailer_seal` (white, key): bedrock template (unbreakable, blast-proof), light 6, polished
  blackstone sounds, a glowing rune layer as an emissive model element. In the creative tab for
  testing; no loot table.

**Armory Lib** (`bosses.rs`, `bosses_logic.rs` as the `bosses` test, six one-line helpers):

- `bosses` section: boss bar (colour from the file: warden red, king yellow, reaper purple, jailer
  white) to each player within 48 blocks, updated each tick, taken away when the boss dies or the
  player leaves its reach or level. Phases by health, kept as an entity tag
  (`armory_lib.boss_phase.<n>`, saved with the mob) so each phase's summons come once even across
  a reload: warden at 50% calls 2 tower sentries, +20% speed, its blows set you alight 5 s; king at
  50% calls 3 lost pigmen, +25% speed; reaper at 66% calls 3 shades, at 33% +30% speed. Speed is a
  permanent attribute modifier (`armory_lib:boss_phase_<n>`). Summons appear on a 2-block ring (or
  on the boss where the ring is blocked) and take the boss's target. A ravager's roar marks a new
  phase.
- Blows: king's slowness II 2 s and reaper's wither 3 s in every phase, warden's fire from phase 2.
- Experience: 50 / 50 / 100 (jailer 20, my default), the zombie template's own 5 included; the rest
  is dropped as orbs with the loot.
- Bosses never despawn, are never babies, never "leader" zombies (which get up to 4x health) and
  never call zombie reinforcements (on Hard a zombie copy calls copies of itself: a second forge
  warden).
- Music: while a boss with music is alive within 48 blocks, the client plays its vanilla track,
  cutting off what played: warden `minecraft:music.overworld.deep_dark`, king
  `minecraft:music.nether.crimson_forest`, reaper `minecraft:music.dragon` (all three checked in
  26.3's `sounds.json` in the PC's Horizon cache). The jailer has none (none was asked for).
- `boss_triggers`: once a second for each player (staggered by entity id), the blocks within 10
  blocks (a sphere) are checked for seals; a seal raises its boss on top, with the warden's emerge
  sound and smoke, and becomes chiseled polished blackstone. On peaceful, or in an unloaded chunk,
  the game refuses the spawn and the seal stays for later.
- The altar: a right click with a souled nether star on a gold block standing on polished
  blackstone raises the pigman king on top and uses the star up (anywhere, as the owner accepted).
- `hover` on a `mob_looks` entry lifts a creature's drawing (the soul wraith, 0.35 blocks, bobbing).
- File format: the comment above `parse` in `bosses_logic.rs`; `checks_a_mods_file` checks it.

## Closer versions, and why

- **Phases are not goals.** batch-c.md suggested `native_register_goals`; a phase calls helpers,
  which needs the game (`native_spawn_mob`), and a goal sees only its mob. So phases run in each
  nearby player's tick, and the zombie's own attack goals stay. `native_register_goals` isn't used.
- **Blows are heard in `native_living_damage_post`**, not `native_living_incoming_damage_v3`: v3 and
  `native_living_death` run only while `mod_api::mods()` is non-empty (a trait mod installed), and
  Armory Lib is a plain mixin bundle. damage_post has no such gate, gets the same damage source as
  v1 for a player victim (`hurt_source()` in `health.rs`), and fires only when the blow took health
  (a shield's block doesn't count). The king's and reaper's every-phase effects are in the bosses
  section, not on their mob rules, for the same reason. The warden's fire uses the existing
  `bridge::queue_ignite`, set alight by `gear.rs` the player's next tick.
- **Experience comes from `native_loot_drops`**, which fires for every mob death that drops loot,
  where `native_living_death` doesn't fire (above). With `doMobLoot` off there are no extra orbs.
- **No held items.** A mob a mod draws loses its held items at this commit, and posing an item in
  a hand can't be checked without the game, so the reaper's scythe is painted slung across its back
  and the jailer's keys hang from his belt.
- **Hitboxes stay the zombie's** (0.6 x 1.95): the reaper is drawn 3.5 blocks tall over it.
- **The wraith floats in the drawing only** (Armory Lib lifts it 0.35 blocks); it walks on the
  ground as a zombie does. Its legs also fade out in its texture.

## Only a play-test can confirm

- The seal scan finds seals (block state compared with the seal's default state) and the boss rises
  standing on it; the seal turns into chiseled polished blackstone.
- Boss bars show, follow the health and go away (single player and a LAN guest).
- The music switches to the boss's track and back to the biome's after the fight (the track plays
  to its end: vanilla's music manager doesn't cut a song for a quieter situation).
- Blow effects: that a player's entity id in `native_living_damage_post` is the one
  `native_acting_player().entity_id` gives, for the host and for LAN guests.
- The extra orbs drop at the boss's feet; phases' summons appear and attack.
- The wraith's lift: `priority = 1` on its injection puts it before the look's (checked in the
  staged source), so the translate reaches the look's drawing.
- The crown and hoods: the head overlay is drawn with cutout, so their gaps are see-through.
- Attack knockback 1.5 on the warden: Horizon's mob melee push from `attack_knockback`.

## New Horizon facts (fdc87ae)

- `native_living_incoming_damage_v3`, `native_living_death`, `native_living_knockback` and others
  are called only while `mod_api::mods()` is non-empty, which a plain mixin build never is
  (creatures.rs `mob_death_canceled`, native_hooks.rs around 9640). Ungated alternatives:
  `native_living_incoming_damage` (v1), `native_living_damage_pre/post` (through `health.rs`'s
  `DAMAGE_PRE/POST`), `native_loot_drops`, `native_player_tick`, `native_music`, `native_mob_submit`.
- An injection may carry `priority`: higher runs first at the same place, also within one bundle
  (checked by applying the bundle and reading the staged `native_mob_submit`).
- The zombie template's attributes include `attack_knockback`, `follow_range` and `scale` (scale
  does nothing for mobs); `fire_immune` is the template's and can't be set from data.
- Zombie copies on Hard call reinforcements of their own type, can be babies (5%) and "leaders"
  (extra health, `minecraft:leader_zombie_bonus`), as vanilla zombies. The library undoes this for
  bosses only; vault guardians, tower sentries and the other zombie copies keep it.
- Music events of 26.3 include `music.dragon`, `music.nether.{nether_wastes, crimson_forest,
  soul_sand_valley, warped_forest, basalt_deltas}` and `music.overworld.deep_dark`. A boss bar's
  `music` flag only plays the dragon music in the End (`Situation::music`).
- `native_server_players()` is empty "in a world nobody else can join", so per-player server work
  belongs in `native_player_tick` (the acting player), which works in single player too.

## For the lead at merge time

- Drop `BATCH_C_ELSEWHERE` in `tools/gen_phase1.py` once A's `upgrade_tome`, B's `phantom_blade`
  and reaper armour and D's `citadel_key` are merged, so the loot check covers them again (until
  then it prints a note naming the missing ones).
- `steal_souls: 5` is on the soul wraith's mob rule; B's reader must accept it there.
- D's seals: the boss rises on top of the seal block, so put the seal in the floor with two blocks
  of air above (three for the reaper's drawing to clear a ceiling, though its hitbox needs two).
- The altar needs a souled nether star (`soulednetherstar`); the king drops one, so a king can be
  raised again.
- Not done: Armory Lib's README doesn't describe `bosses`, `boss_triggers` or `hover` yet (the
  format is above `parse` in `bosses_logic.rs`); fold it in with the other agents' sections.
