#!/usr/bin/env python3
"""Writes content/data/useful_armory/armory_lib.json: what Useful Armory's items and creatures
do beyond data, for Armory Lib (https://github.com/snipeparparalt2/armory_lib) to carry out.

    python3 tools/gen_armory_lib.py

Useful Armory has no code of its own. With Armory Lib installed, this file gives the mod its
settings page, the glow of its glowing gear, its creatures' looks, rules, sounds and
companions, the gold chicken, the armour set bonuses, the tool abilities, the hoes' harvest
sweep and the weapon effects. Without the library the file is ignored and the items, ores,
creatures and places still work.
The format is in Armory Lib's README.
"""
import json
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_phase4 import TRINKETS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NS = "useful_armory"
ITEMS = sorted(p.stem for p in (ROOT / "content/data" / NS / "horizon/item").glob("*.json"))
MOBS = sorted(p.stem for p in (ROOT / "content/data" / NS / "horizon/entity_type").glob("*.json"))


def ids(*names):
    """Full ids of items that must exist."""
    missing = [n for n in names if n not in ITEMS]
    if missing:
        raise SystemExit(f"no such items: {missing}")
    return [f"{NS}:{n}" for n in names]


def blocks(*names):
    """Full ids of blocks that must exist."""
    have = {p.stem for p in (ROOT / "content/data" / NS / "horizon/block").glob("*.json")}
    missing = [n for n in names if n not in have]
    if missing:
        raise SystemExit(f"no such blocks: {missing}")
    return [f"{NS}:{n}" for n in names]


def trinket(iid, mods):
    """One trinkets entry: the off-hand modifiers of gen_phase4.py, or the lapis ring's bonus."""
    made = {"items": ids(iid)}
    if mods:
        made["modifiers"] = [{"attribute": m["type"], "amount": m["amount"],
                              "operation": m["operation"]} for m in mods]
    else:
        made["experience_bonus"] = 0.25  # the lapis armour set's bonus
    made["setting"] = "trinkets"
    return made


def ending(suffix):
    return ids(*[i for i in ITEMS if i.endswith(suffix)])


# Item -> glow colour. These are the sprites gen_textures.py marks as glowing (its GLOW table).
GLOW = [
    ("aquiteaxe", 0x8cffe2),
    ("aquitebody", 0x8cffe2),
    ("aquiteboots", 0x8cffe2),
    ("aquitedagger", 0x8cffe2),
    ("aquitegreatsword", 0x8cffe2),
    ("aquitehalbert", 0x8cffe2),
    ("aquitehelmet", 0x8cffe2),
    ("aquitehoe", 0x8cffe2),
    ("aquitelegs", 0x8cffe2),
    ("aquitepickaxe", 0x8cffe2),
    ("aquiteshovel", 0x8cffe2),
    ("aquitesword", 0x8cffe2),
    ("erottenflesh", 0xb4ff46),
    ("lavasword", 0xff8c1e),
    ("shadowaxe", 0x9e60ff),
    ("shadowbody", 0x9e60ff),
    ("shadowboots", 0x9e60ff),
    ("shadowdagger", 0x9e60ff),
    ("shadowgreatsword", 0x9e60ff),
    ("shadowhelmet", 0x9e60ff),
    ("shadowhoe", 0x9e60ff),
    ("shadowlegs", 0x9e60ff),
    ("shadowotehrweapon", 0x9e60ff),
    ("shadowpickaxe", 0x9e60ff),
    ("shadowshovel", 0x9e60ff),
    ("shadowsword", 0x9e60ff),
    ("souleater", 0xe8aaec),
    ("soulednetherstar", 0x96f0ff),
    ("thenetherlegacy", 0x50e6f0),
]

# Head, chest, legs, feet (the ids are the mod's legacy names), then what the whole set does.
SETS = [
    (["aquitehelmet", "aquitebody", "aquitelegs", "aquiteboots"],
     {"effects": ["minecraft:water_breathing", "minecraft:dolphins_grace"]}),
    (["colosifitearmorhelmet", "colosifitearmorbody", "colosifitearmorlegs", "colosifitearmorboots"],
     {"effects": ["minecraft:fire_resistance"]}),
    (["emeraldarmorhelmet", "emeraldarmorbody", "emeraldarmorlegs", "emeraldarmorboots"],
     {"effects": ["minecraft:luck"]}),
    (["lapisarmorhelmet", "lapisarmorbody", "lapisarmorlegs", "lapisarmorboots"],
     {"experience_bonus": 0.25}),
    (["obsidainarmorhelmet", "obsidainarmorbody", "obsidainarmorlegs", "obsidainarmorboots"],
     {"knockback_taken": 0.5, "explosion_taken": 0.5}),
    (["quartzamorhelmet", "quartzamorbody", "quartzamorlegs", "quartzamorboots"],
     {"effects": ["minecraft:speed"]}),
    (["redstonearmorhelmet", "redstonearmorbody", "redstonearmorlegs", "redstonearmorboots"],
     {"effects": ["minecraft:haste"]}),
    (["shadowhelmet", "shadowbody", "shadowlegs", "shadowboots"],
     {"effects": ["minecraft:night_vision"]}),
    (["ultimateahelmet", "ultimateabody", "ultimatealegs", "ultimateaboots"],
     {"no_fall_damage": True, "regen": {"every_ticks": 80, "health": 1.0}}),
]

# Creature -> rules beyond "stays what it is and doesn't burn in daylight" (zombie copies).
MOB_RULES = {
    "ember_brute": {"fire_proof": True, "ignite_seconds": 4},
    "lost_pigman": {"fire_proof": True},
    "tide_lurker": {"on_hit": [{"effect": "minecraft:slowness", "amplifier": 1, "ticks": 100}]},
    # Batch C. The bosses' hits are in BOSSES below (Armory Lib hears them without a trait mod).
    "pigman_king": {"fire_proof": True},
    # Each hit takes 5 souls from the player's pool (the soul pool's own field, read by its section).
    "soul_wraith": {"steal_souls": 5},
}

# Creatures drawn on another body than a zombie's, or at another size: the rig and its size.
# "hover" draws a creature that many blocks above the ground (Armory Lib's bosses section reads it).
LOOKS = {
    "shadow_hound": {"rig": "wolf", "scale": 1.5},
    "armory_golem": {"rig": "humanoid", "scale": 1.3},
    "forge_warden": {"rig": "humanoid", "scale": 1.5},
    "pigman_king": {"rig": "humanoid", "scale": 1.5},
    "reaper": {"scale": 1.8},
    "citadel_jailer": {"rig": "humanoid", "scale": 1.2},
    "shadow_knight": {"rig": "humanoid", "scale": 1.1},
    "soul_wraith": {"hover": 0.35},
}

# Bosses (Batch C): a boss bar of their colour while a player is within 48 blocks, the music of the
# fight (vanilla events), experience on top of the zombie template's 5, what its blows do to a player
# ("on_hit", "ignite_seconds") and phases. A phase begins when the boss's health first falls to "below"
# of its maximum: it calls "summon" once, moves "speed" faster (a share of its base speed), and its
# blows do what the phase adds as well.
BOSSES = {
    "forge_warden": {"color": "red", "experience": 50, "music": "minecraft:music.overworld.deep_dark",
                     "phases": [{"below": 0.5, "summon": {"kind": "tower_sentry", "count": 2},
                                 "speed": 0.2, "ignite_seconds": 5}]},
    "pigman_king": {"color": "yellow", "experience": 50, "music": "minecraft:music.nether.crimson_forest",
                    "on_hit": [{"effect": "minecraft:slowness", "amplifier": 1, "ticks": 40}],
                    "phases": [{"below": 0.5, "summon": {"kind": "lost_pigman", "count": 3}, "speed": 0.25}]},
    "reaper": {"color": "purple", "experience": 100, "music": "minecraft:music.dragon",
               "on_hit": [{"effect": "minecraft:wither", "amplifier": 0, "ticks": 60}],
               "phases": [{"below": 0.66, "summon": {"kind": "shade", "count": 3}},
                          {"below": 0.33, "speed": 0.3}]},
    "citadel_jailer": {"color": "white", "experience": 20},
    # ---- Wave 2: sea and fire (bosses) ----
    # ---- Wave 2: deep (bosses) ----
    # ---- Wave 2: land and Nether (bosses) ----
}
# Seal block -> the boss it holds. A player within 10 blocks raises it; the seal becomes plain stone.
SEALS = {"forge_warden_seal": "forge_warden", "reaper_seal": "reaper", "jailer_seal": "citadel_jailer"}


def bosses():
    lang = json.loads((ROOT / "content/assets" / NS / "lang/en_us.json").read_text())
    made = []
    for mob, spec in BOSSES.items():
        if mob not in MOBS:
            raise SystemExit(f"no such creature: {mob}")
        boss = {"kind": f"{NS}:{mob}", "name": lang[f"entity.{NS}.{mob}"], **json.loads(json.dumps(spec))}
        for phase in boss.get("phases", []):
            if "summon" in phase:
                if phase["summon"]["kind"] not in MOBS:
                    raise SystemExit(f"no such creature: {phase['summon']['kind']}")
                phase["summon"]["kind"] = f"{NS}:{phase['summon']['kind']}"
        made.append(boss)
    return made


def boss_triggers():
    seals = [{"boss": f"{NS}:{boss}", "block": blocks(seal)[0], "radius": 10,
              "becomes": "minecraft:chiseled_polished_blackstone"} for seal, boss in SEALS.items()]
    # The gilded altar: a gold block on polished blackstone, used with a souled nether star.
    altar = {"boss": f"{NS}:pigman_king", "block": "minecraft:gold_block",
             "on": "minecraft:polished_blackstone", "use_item": ids("soulednetherstar")[0]}
    return seals + [altar]

# Copies of the wandering trader that follow and fight for a player, with a tame wolf's goals.
COMPANIONS = {
    "shadow_hound": {"tame_with": ["bloddyrottenflesh"], "tame_chance": 0.33,
                     "heal_with": ["bloddyrottenflesh", "minecraft:rotten_flesh"], "heal": 6.0,
                     "attack_damage": 5.0},
    "armory_golem": {"summon_with": "golem_core", "heal_with": ["minecraft:iron_ingot"],
                     "heal": 15.0, "attack_damage": 10.0},
}

# Their voices: vanilla events (a content mod can't add minecraft: ones), pitched.
SOUNDS = {
    "shadow_hound": {"ambient": "entity.wolf.growl", "hurt": "entity.wolf.hurt",
                     "death": "entity.wolf.death", "pitch": 0.7},
    "armory_golem": {"ambient": "entity.iron_golem.repair", "hurt": "entity.iron_golem.hurt",
                     "death": "entity.iron_golem.death", "pitch": 0.8},
}

PIGLIN_FAMILY = ["minecraft:piglin", "minecraft:piglin_brute", "minecraft:hoglin",
                 "minecraft:zoglin", "minecraft:zombified_piglin"]


def build():
    manifest = tomllib.loads((ROOT / "content/horizon-mod.toml").read_text())
    by_colour = {}
    for item, rgb in GLOW:
        by_colour.setdefault(rgb, []).extend(ids(item))
    textures = ROOT / "content/assets" / NS / "textures/entity"
    looks, rules = [], []
    for mob in MOBS:
        if not (textures / mob / f"{mob}.png").is_file():
            raise SystemExit(f"no texture for {mob}")
        look = {"kind": f"{NS}:{mob}", "rig": "zombie", "texture": f"{NS}:entity/{mob}/{mob}",
                **LOOKS.get(mob, {})}
        if (textures / mob / f"{mob}_e.png").is_file():
            look["emissive"] = f"{NS}:entity/{mob}/{mob}_e"
        looks.append(look)
        template = json.loads((ROOT / "content/data" / NS / "horizon/entity_type" / f"{mob}.json")
                              .read_text())["template"]
        if template == "minecraft:zombie":
            # Copies of a zombie: daylight must not light them, nor water turn them into drowned.
            rules.append({"kind": f"{NS}:{mob}", "no_conversion": True, "no_sunburn": True,
                          **MOB_RULES.get(mob, {})})
    companions = []
    for mob, c in sorted(COMPANIONS.items()):
        if mob not in MOBS:
            raise SystemExit(f"no such creature: {mob}")
        made = {"kind": f"{NS}:{mob}", "setting": "companions", **c}
        for key in ("tame_with", "heal_with"):
            if key in made:
                made[key] = [i if ":" in i else ids(i)[0] for i in made[key]]
        if "summon_with" in made:
            made["summon_with"] = ids(made["summon_with"])[0]
        companions.append(made)
    hoes = [h for h in ending("hoe")]
    return {
        "schema": 1,
        "page": {
            "title": f"{manifest['name']} {manifest['version']}",
            "description": "Glowing gear lights up the world; full armour sets give bonuses; "
                           "sneak to vein mine, dig 3 x 3 or fell trees; hoes harvest an area; "
                           "weapons have effects; shadow hounds and armory golems fight for you; "
                           "gold chickens lay nuggets; trinkets in their own slots (G), backpacks, "
                           "waystones, the recall charm and the soul jar. "
                           "Each part can be switched off here.",
            "switches": [
                {"key": "glow", "label": "Glow"},
                {"key": "set_bonuses", "label": "Set bonuses"},
                {"key": "vein_mining", "label": "Vein mining"},
                {"key": "wide_dig", "label": "Wide dig"},
                {"key": "tree_felling", "label": "Tree felling"},
                {"key": "harvest_sweep", "label": "Harvest sweep"},
                {"key": "weapon_effects", "label": "Weapon effects"},
                {"key": "companions", "label": "Companions"},
                {"key": "gold_chickens", "label": "Gold chickens"},
                {"key": "backpacks", "label": "Backpacks"},
                {"key": "soul_jar", "label": "Soul jar"},
                {"key": "waystones", "label": "Waystones"},
                {"key": "trinkets", "label": "Trinkets"},
                {"key": "soul_forge", "label": "Soul forge"},
            ],
        },
        "gear_lights": [{"items": items, "color": f"#{rgb:06x}", "setting": "glow"}
                        for rgb, items in sorted(by_colour.items())],
        "mob_looks": looks,
        "mob_rules": rules,
        "mob_sounds": [{"kind": f"{NS}:{mob}", **s} for mob, s in sorted(SOUNDS.items())],
        "companions": companions,
        # One chicken in 40 is gold, picked from its UUID; it lays a nugget about every 5 minutes.
        "mob_variants": [
            {"kind": "minecraft:chicken", "name": "gold_chicken", "one_in": 40,
             "setting": "gold_chickens",
             "drops": {"item": "minecraft:gold_nugget", "every_ticks": 6000},
             "look": {"rig": "chicken", "texture": f"{NS}:entity/chicken/gold_chicken"}},
        ],
        "armor_sets": [{"pieces": ids(*pieces), "setting": "set_bonuses", **bonus}
                       for pieces, bonus in SETS],
        "tools": [
            {"items": ids("colosifitepickaxe", "emeraldpickaxe", "shadowpickaxe"),
             "ability": "vein_mine", "setting": "vein_mining"},
            {"items": ids("obsidianpickaxe", "obsidianshovel"),
             "ability": "wide_dig", "setting": "wide_dig"},
            {"items": ids("aquiteaxe", "emeraldaxe", "shadowaxe"),
             "ability": "fell_tree", "setting": "tree_felling"},
        ],
        # The mod's ores, which no ore tag lists.
        "ores": [f"{NS}:{b}" for b in ("aquiteore", "colosifiteore", "shadowore",
                                       "deepslate_aquite_ore", "deepslate_colosifite_ore",
                                       "deepslate_shadow_ore")],
        "harvest": [
            {"items": hoes, "radius": 1, "setting": "harvest_sweep"},
            {"items": ids("reaperscyth"), "radius": 2, "setting": "harvest_sweep"},
        ],
        "weapons": [
            {"items": ending("dagger"), "setting": "weapon_effects", "backstab": 2.0},
            {"items": ending("greatsword"), "setting": "weapon_effects",
             "splash": {"radius": 1.5, "share": 0.5}},
            {"items": ids("lavasword"), "setting": "weapon_effects", "fire_ticks": 80},
            {"items": ids("souleater"), "setting": "weapon_effects", "heal_on_kill": 2.0},
            {"items": ids("pigmansword"), "setting": "weapon_effects",
             "bonus_against": {"kinds": PIGLIN_FAMILY, "multiplier": 1.5}},
            {"items": ids("thenetherlegacy"), "setting": "weapon_effects",
             "bonus_in": {"dimension": "minecraft:the_nether", "multiplier": 1.5}},
            {"items": ids("reaperscyth"), "setting": "weapon_effects", "heads": True},
        ],
        "backpacks": [
            {"items": ids("backpack_small"), "rows": 1, "setting": "backpacks"},
            {"items": ids("backpack_medium"), "rows": 2, "setting": "backpacks"},
            {"items": ids("backpack_large"), "rows": 3, "setting": "backpacks"},
        ],
        "soul_jars": [{"item": ids("soul_jar")[0], "full": ids("soul_jar_full")[0],
                       "capacity": 50, "setting": "soul_jar"}],
        "waystones": [{"blocks": blocks("waystone"), "cooldown_seconds": 60, "cost_levels": 0,
                       "setting": "waystones"}],
        "recall": [{"items": ids("recall_charm"), "cost_levels": 1, "cooldown_seconds": 120,
                    "setting": "waystones"}],
        "trinket_slots": {"slots": 3, "key": "key.keyboard.g", "setting": "trinkets"},
        "trinkets": [trinket(iid, spec[3]) for iid, spec in TRINKETS.items()],
        # ---- Batch C: soul forge and upgrades ----
        # The soul forge: the item, a relic and a full soul jar (it comes back empty) or the
        # upgrade tome, and 5, 10, 15 levels (none with the tome) add one of six upgrades. What
        # counts as a weapon, a tool or armour: vanilla's item tags, and ours by name.
        "soul_forge": {
            "blocks": blocks("soul_forge"), "setting": "soul_forge",
            "full_jar": ids("soul_jar_full")[0], "empty_jar": ids("soul_jar")[0],
            "tome": ids("upgrade_tome")[0], "levels": [5, 10, 15],
            "kinds": {
                "weapons": ["#minecraft:swords", "#minecraft:axes", "#minecraft:spears",
                            "minecraft:trident", "minecraft:mace"]
                + ending("sword") + ending("dagger") + ending("halbert")
                + ids("quartzhalber", "shadowotehrweapon", "souleater", "thenetherlegacy",
                      "reaperscyth")
                + [f"{NS}:{i}" for i in ITEMS if i.endswith("axe") and "pic" not in i],
                "tools": ["#minecraft:axes", "#minecraft:pickaxes", "#minecraft:shovels",
                          "#minecraft:hoes"]
                + [f"{NS}:{i}" for i in ITEMS
                   if i.endswith(("axe", "shovel", "hoe")) or i == "reaperscyth"],
                "armour": ["#minecraft:head_armor", "#minecraft:chest_armor",
                           "#minecraft:leg_armor", "#minecraft:foot_armor"]
                + ending("helmet") + ending("body") + ending("legs") + ending("boots"),
            },
            "upgrades": [
                {"name": "sharpened", "relic": ids("ancient_hilt")[0], "kinds": ["weapons"],
                 "amount": 2.0},
                {"name": "reinforced", "relic": ids("forge_hammer_head")[0], "kinds": ["all"],
                 "amount": 0.5},
                {"name": "swift", "relic": ids("shadow_shard")[0], "kinds": ["weapons", "tools"],
                 "amount": 0.1},
                {"name": "warded", "relic": ids("tarnished_ring")[0], "kinds": ["armour"],
                 "amount": 0.08},
                {"name": "soulbound", "relic": ids("cracked_soul_gem")[0], "kinds": ["all"]},
                {"name": "radiant", "relic": "minecraft:glowstone", "kinds": ["all"],
                 "amount": 12},
            ],
        },
        # ---- Batch C: soul pool and charged attacks ----
        # The shadow crown joins `trinkets` (this replaces that list with it added); the soul
        # pool, charged attacks, the phantom blade; `steal_souls` on the soul wraith's rule.
        **__import__("gen_batchc_souls").armory_lib(
            [trinket(iid, spec[3]) for iid, spec in TRINKETS.items()], rules),
        # ---- Batch C: creatures and bosses ----
        "bosses": bosses(),
        "boss_triggers": boss_triggers(),
        # ---- Batch C: citadel, door and map scrap ----
        # A citadel key opens a whole gate of sealed door blocks; the faded map scrap says the way
        # to the nearest shadow citadel (Armory Lib's citadel.rs).
        "sealed_doors": [{"blocks": blocks("sealed_door"), "key": ids("citadel_key")[0], "max_blocks": 64,
                          "sound": "minecraft:block.vault.open_shutter",
                          "locked": "Sealed. The citadel's jailer keeps the key"}],
        "structure_finders": [{"items": ids("faded_map_scrap"), "structure": f"{NS}:shadow_citadel",
                               "name": "The citadel", "radius": 32, "cooldown_seconds": 3,
                               "not_found": "The markings lead nowhere you can reach"}],
        # ---- Wave 2: spawn rules and fixes ----
        # ---- Wave 2: sea and fire ----
        # ---- Wave 2: deep ----
        # ---- Wave 2: land and Nether ----
    }


if __name__ == "__main__":
    out = ROOT / "content/data" / NS / "armory_lib.json"
    made = build()
    roster = out.with_name("creature_roster.json")
    if roster.exists():
        for section, entries in json.loads(roster.read_text()).items():
            if section == "weapons":
                items = {item for entry in entries for item in entry["items"]}
                made[section] = [entry for entry in made.get(section, []) if not items.intersection(entry.get("items", []))] + entries
            else:
                kinds = {entry["kind"] for entry in entries}
                made[section] = [entry for entry in made.get(section, []) if entry.get("kind") not in kinds] + entries
    out.write_text(json.dumps(made, indent=2) + "\n", newline="\n")
    print(out.relative_to(ROOT))
