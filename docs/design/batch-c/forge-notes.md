# Batch C, agent A: the soul forge and its upgrades

Built 2026-11-13 overnight on branch `batchc-forge` in both repos. Type-checked against Horizon
`fdc87ae` and unit-tested; **not played**. Everything below follows `docs/design/batch-c.md`;
where Horizon couldn't do the exact thing, the closer version is marked **Closer version**.

## What was built

**Armory Lib** (`mixins/armory_lib/`):
- `forge_logic.rs` (module `armory_lib_forge_logic`, `[[test]] name = "forge"`): the `soul_forge`
  section reader, the forge's rule (`plan`), the upgrade list, the wear and ward sums, and its
  `checks_a_mods_file`.
- `forge.rs` (module `armory_lib_forge`): the menu, the six upgrades, the forge files.
- One helper per injection: `forge_right_click`, `forge_server_tick`, `forge_menu_clicked`,
  `forge_menu_closed`, `forge_input_closed`, `forge_world_saved`, `forge_player_tick`,
  `forge_incoming_damage`, `forge_weapon_hit`, `forge_item_damaged`, `forge_loot_drops`,
  `forge_visuals`, `forge_tooltip`. All HEAD injections on the game's own `native_*` functions;
  several share a target with Batch A/B injections (new injections, nothing of theirs changed).
- `hooks.rs` `load()`: one line at the forge anchor (`armory_lib_forge::read`).

**Useful Armory**:
- `tools/gen_batchc_forge.py`: the `upgrade_tome` item (definition, model, item JSON, name,
  lore, creative tab) and its 8-frame animated texture (a violet leather book with page edges,
  silver corner caps and a soul-flame rune whose faint cyan glow pulses), drawn pixel by pixel
  with `gen_new_art.py`'s painter. Called at the forge anchor in `gen_phase1.py` `main()`.
- `tools/gen_armory_lib.py`: the `soul_forge` section at the forge anchor.
- The soul forge block's lore ("Right-click: add an upgrade to an item with a relic, / a full
  soul jar and 5, 10 or 15 levels (up to three)").

## How it works

- **Menu.** Right-click a `soul_forge` (sneaking with something in hand is left alone, so blocks
  can be placed against it). At the next `native_server_tick` a one-row server menu opens with
  input slots 0..3 (`native_open_menu_with_input`): 0 item, 1 relic, 2 full soul jar or upgrade
  tome; slot 3 and 5..8 are blank grey panes; slot 4 is the preview. Each server tick the
  preview follows the slots (recomputed only when the slots, the levels or creative change):
  the item as it would come out (its tooltip shows the new upgrade line) with "Click to forge"
  and what it uses, or a purple pane naming what is missing (grey) or wrong (red).
- **Forging.** A click (plain or shift) on slot 4 runs the rule (`forge_logic::plan`): one item,
  a known relic, not already that upgrade, fewer than `levels.len()` (3) upgrades, the right
  kind, a full jar (exactly one) or a tome, levels 5/10/15 unless a tome (none in creative).
  Refusals go on the action bar. On success the levels are taken first (if that fails nothing
  changes), then the three slots are replaced in one step: the item gains the upgrade, one relic
  goes, the jar becomes one `soul_jar` (or one tome goes). Smithing table sound, "Sharpened
  forged" in light purple on the action bar.
- **Closing** gives everything back (Horizon's own `clearContainer`: inventory, the rest
  dropped; dropped at the player when they left). The library only forgets the menu.
- **Never lose or duplicate.** At each `native_world_saved`, `<world>/armory_lib/forge/<uuid hex>.dat`
  gets what that player's open forge holds (plus anything still owed, below); a file with nothing
  to hold is deleted at that save. The world, the players and these files are thus always from
  the same save. When a world opens with such files (a crash while a forge was open), their items
  are owed to the player and given back at their next tick (`native_give_stack`; what doesn't fit
  waits for room); the file goes at the next save.
- **Upgrades** are `armory_lib:upgrades` in the item's custom data, a list of names; an item
  keeps them however it moves (soulbound items stay soulbound).
  - Sharpened: +2 to the player's weapon hit on a mob (`native_living_incoming_damage_v2`) and
    to a player's melee blow on another player (`native_living_incoming_damage_v3`, from the
    attacker's main hand noted at their last tick).
  - Swift: transient modifiers on the player while the item is in the main hand:
    `minecraft:attack_speed` +10% (`add_multiplied_total`) for a weapon,
    `minecraft:block_break_speed` +10% (`add_multiplied_base`) for a tool; an axe gets both.
    Re-given each tick it applies (a respawn's new body has none), taken off once it doesn't.
  - Reinforced: `native_item_damaged` keeps half of each wear (the whole half, and the odd point
    by a coin flip, so on average exactly half).
  - Warded: `native_living_incoming_damage_v3`, the victim player's damage times
    `1 - 0.08 x warded pieces worn` (noted at their last tick), except the void and `/kill`.
  - Soulbound: `native_loot_drops` of a dying player (their state swapped in, their inventory
    already emptied): soulbound stacks go back into the dying player's own inventory instead of
    dropping, so they stay through the respawn as with `keep_inventory`, saved with the player
    by the game itself (no extra file, so nothing to get out of step).
  - Radiant: `native_visuals` adds a warm light (radius 12, intensity 12/15) at the player and at
    each creature or player within 24 blocks holding or wearing a radiant item, sharing the
    library's 8-light budget with the gear light (the nearest are kept).
  - Tooltips: `native_tooltip` adds each upgrade's name under the item's name in light purple
    (lang keys `armory_lib.upgrade.<name>`, English fallback).
- **Kinds** (`soul_forge.kinds`): lists of item ids or `#item tags`, read with Horizon's server
  tags (`native_server_item_in_tag`). Useful Armory's file: weapons `#minecraft:swords`, `#axes`,
  `#spears`, trident, mace and our swords, daggers, greatswords, halberds, specials, axes and the
  reaper scythe; tools `#axes`, `#pickaxes`, `#shovels`, `#hoes` and ours; armour the four
  `#minecraft:*_armor` tags and ours. Bows, crossbows, shields, elytra and everything else take
  only the common three. Our items are listed by id: their templates don't put them in vanilla's
  tags, and adding them to `minecraft:` tags would change their enchanting too.

## Closer versions and deviations (for the owner)

- **The forge menu closes nothing on success**; the result appears in slot 0 at once, as asked.
  Horizon's helper `native_set_menu_items` can't touch input slots, so the library writes the
  three slots in the hub's own record of the open menu (`Guest::native_menu`), a pinned-commit
  internal like the rest of the library. Only play can confirm the client redraws them at the
  next container sync (it should: the sync compares every slot).
- **Sharpened is added after the attack strength scaling** (a flat +2 on the hit), not as an
  attribute modifier, so the item's "Attack Damage" tooltip line doesn't change and a weak,
  uncharged swing still gets the full +2. An item modifier would have to copy the item's default
  modifiers, which Horizon doesn't hand to mods. Player-vs-player gets it from the attacker's
  main hand as last ticked.
- **Reinforced** finds the worn stack by item id (the hook names only the item): the main hand,
  then the armour, then the off hand. Holding a plain and a reinforced copy of the same item in
  both hands may halve the wrong one's wear.
- **Soulbound items come back in the inventory, not their old slot**: the drop list has no
  slots, so armour must be put on again after a respawn. It works where a player's death runs as
  a guest of the server (single player's integrated server, LAN, dedicated); Horizon's
  `native_item_damaged` and death paths for "the host of a LAN world" are not covered.
- **Radiant** light is Horizon's visual coloured light (as the gear light): it lights what the
  player sees, not the block light level spawning reads.
- **Warded** applies to players only (mobs wearing warded armour get nothing).
- The soul forge's lore is in `tools/gen_phase4.py`'s `BLOCK_LORE` (a two-line addition next to
  the waystone's), outside the anchors: that script writes the block's definition whole on every
  run, so lore added anywhere else would be lost.
- `soul_forge` names `"setting": "soul_forge"`, a key with no switch on the page, which reads as
  on. To give it a switch, the lead can add `{"key": "soul_forge", "label": "Soul forge"}` to the
  page's switches in `gen_armory_lib.py` (outside my anchor, so I left it).
- Item stacks of more than one are refused ("Upgrade one item at a time"), and so is a stack of
  full jars (a jar must come back empty in its slot).

## What only a play-test can confirm

- The menu opens a tick after the click, the preview follows the slots, and the forged item
  shows in slot 0 at once; shift-click and number keys fill the slots.
- Levels are taken (5, 10, 15), none with the tome or in creative; the jar comes back empty.
- Closing (Escape, death, leaving, walking away with another menu) returns everything.
- After killing the game with a forge open and items in it, the next load gives them back once
  (the autosave or pause save must have run while they were in it).
- Swift: the attack cooldown bar fills faster and blocks break faster on both sides (the client
  must receive the attribute change, as the trinkets' modifiers do).
- Reinforced items lose durability about half as fast; warded armour reduces damage; soulbound
  items are in the inventory after a respawn; radiant light around self and others; the light
  purple tooltip lines; the tome's animation and the forge's lore.

## Horizon facts found (fdc87ae)

- `native_set_menu_items` keeps a menu's input slots as the player left them; a mod changes them
  only through the hub's `Guest::native_menu` (pub) from a hook where the hub is in `game.lan`
  (`native_menu_clicked`, `native_server_tick`); the tick's container sync sends the change.
- `native_menu_clicked` is heard for clicks on a menu-with-input's non-input slots only; clicks on
  input slots move items by vanilla's rules and are not heard.
- `native_item_damaged` names only the item id, after Unbreaking, for guests (not "the host of a
  LAN world"), the player's state swapped in.
- `native_loot_drops` also hears a dying player's drops (`entity` `minecraft:player`, `player`
  their UUID, inside `as_guest`, inventory already emptied by `death_drops`); a guest's respawn
  keeps the record's inventory, so stacks put back there survive the death.
- `native_living_incoming_damage_v2` fires for a player's weapon hits on mobs only; v3 for every
  hit, with `victim_uuid` for player victims and `attacker_uuid` for player attackers.
- Bundle injections share one budget of 8 coloured lights per frame (`budget_visuals` takes the
  first 8 the injections left in the list).
- `native_world_saved` fires after every `save_game_with`: autosave, `/save-all`, pausing single
  player, and the integrated server's final save, which comes after the players left.
- `native_server_item_in_tag(stack, tag)` works from any server hook once the world's tags load.

## For the lead at merge

- Shared-file edits are at the forge anchors only, except the `BLOCK_LORE` lines in
  `tools/gen_phase4.py` (see above).
- After merging, run the Useful Armory generators in the usual order; `gen_phase1.py` runs
  `gen_batchc_forge.py` itself, before the citadel's loot (which names `upgrade_tome`).
- README text for Armory Lib (not edited there, to keep the merge clean), for the "What it does"
  table and the file format:

  | Soul forge | Its blocks, the jar and tome that pay, level costs, what counts as weapons, tools and armour, six upgrades with their relics | A right click opens a forge menu: item, relic, full jar or tome; a click on the preview adds the upgrade. Sharpened (+damage), reinforced (less wear), swift (faster attacks or mining), warded (less damage per piece), soulbound (kept through death), radiant (light while held or worn) |

  ```json
  "soul_forge": {
    "blocks": ["mymod:soul_forge"], "setting": "forge",
    "full_jar": "mymod:soul_jar_full", "empty_jar": "mymod:soul_jar", "tome": "mymod:tome",
    "levels": [5, 10, 15],
    "kinds": {"weapons": ["#minecraft:swords", "mymod:dagger"], "tools": ["#minecraft:pickaxes"],
              "armour": ["#minecraft:head_armor"]},
    "upgrades": [
      {"name": "sharpened", "relic": "mymod:hilt", "kinds": ["weapons"], "amount": 2.0},
      {"name": "radiant", "relic": "minecraft:glowstone", "kinds": ["all"], "amount": 12}
    ]
  }
  ```
  `levels`: one cost per upgrade an item may have (1 to 6 entries). `kinds`: item ids or
  `#tags`; every item is also `all`. `name`: `sharpened`, `reinforced`, `swift`, `warded`,
  `soulbound`, `radiant`; `amount`: damage added (2), share of wear kept (0.5), speed added
  (0.1), damage taken off per piece (0.08, up to 0.25), light level (12, 1 to 15); `kinds`
  defaults to the owner's rule. Upgrades are `armory_lib:upgrades` (a list of names) in the
  item's custom data; open forges are kept in `<world>/armory_lib/forge/` across saves.
