# Custom creature expansion — development

Six reviewed designs now have content registrations, loot, recipes, atlas textures, emissive masks and interpolated geometry. They require the matching development Armory Lib from this work; the previous library does not understand custom geometry.

| Creature | Habitat configuration | Drops | Crafting output |
|---|---|---|---|
| Aquite Reefclaw | Beaches and stony shores | Tidal pincer | Reefsplitter |
| Cinderback | Badlands and Nether wastes | Furnace heart | Cindermaul |
| Veilray | Dark forest | Veil membrane | Veilblade |
| Prismwing | Flower forest | Prismatic wing shard | Prism Bow |
| Ruincoil | Dripstone caves | Runed vertebra | Coil Spear |
| Hollowhart | Forest and old-growth birch forest | Heartwood core, antler fragments | Briar Staff |

The library supplies grounded hunting, neutral retaliation for Hollowhart, and collision-aware flying movement for Veilray and Prismwing. Custom hitboxes are installed with the goal sets. Cinderback is fire immune. Ruincoil's melee hit slows briefly. Cindermaul uses the existing fire and splash effects; Veilblade uses the existing backstab effect.

This is an initial implementation, not the final combat design. Prismwing currently attacks in melee rather than firing a shard volley. The proposed spear lunges, bow rainbow shot, Briar Staff roots and Hollowhart root/charge sequence are not implemented. The bow uses normal bow mechanics. Spawn balance, multiplayer synchronization, save/reload behavior, and visual fidelity need in-game validation before release.

## Rebuild the new content

Run `node tools/gen_creature_roster.cjs`, then `node tools/check_creature_roster.cjs`. Both use Node's standard library only. The generator owns only the new creatures and their items, plus their entries in shared registration files. Existing equipment textures are not regenerated.

`tools/mob_models.cjs` is the editable geometry source, migrated from the reviewed preview. Each model exports 48 keyframes at 12 fps, interpolated by the renderer. The final frames blend into the first pose to close the loop. A texture atlas supplies pixel shading; a matching transparent emissive atlas draws only the glowing areas. Prismwing's atlas coordinates change with animation to cycle its colors.

`data/useful_armory/creature_roster.json` preserves the custom looks, rules and weapon effects when the older Armory Lib config generator runs.

For manual tests, summon with `/summon useful_armory:<creature_id>`; IDs are `aquite_reefclaw`, `cinderback`, `veilray`, `prismwing`, `ruincoil` and `hollowhart`. Use a disposable world while this expansion is under development.
