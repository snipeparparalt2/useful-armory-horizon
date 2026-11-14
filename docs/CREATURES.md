# Custom creature preview

This development build targets Horizon `fdc87ae`. Use the matching Armory Lib creature build; older libraries cannot render these custom models. This is a test build, not a published release.

## Included

| Creature | Drop | Craftable equipment |
|---|---|---|
| Aquite Reefclaw | Tidal Pincer | Reefsplitter |
| Cinderback | Furnace Heart | Cindermaul |
| Veilray | Veil Membrane | Veilblade |
| Prismwing | Prismatic Wing Shard | Prism Bow |
| Ruincoil | Runed Vertebra | Coil Spear |
| Hollowhart | Heartwood Core, Antler Fragment | Briar Staff |

Each creature has an original cuboid model, 48 animation frames, a texture atlas and an emissive mask. Prismwing cycles its luminous colours. Veilray and Prismwing use flying movement; Hollowhart retaliates when hurt. Hollowhart now uses a persistent monster template instead of the wandering-trader template that disappeared during earlier testing.

The 13 new item sprites are original 32×32 pixel art with stronger colour and continuous dark outlines. Hypixel+ was used as a visual reference, not copied into the mod. Existing item art is preserved.

Spawn entries cover beaches for Reefclaw, badlands and Nether wastes for Cinderback, dark forests for Veilray, flower forests for Prismwing, dripstone caves for Ruincoil, and forests/old-growth birch forests for Hollowhart. These currently inherit monster spawning restrictions; natural spawn frequency needs play testing.

## Install and test

1. Back up your worlds and test in a spare world.
2. Replace the old Useful Armory file in `horizon-mods` with `useful_armory-0.1.7-creatures.1.hmod`. Keep only one version installed.
3. Replace the old Armory Lib file in `horizon-native-mods` with `armory_lib-0.1.0-creatures.1.hnmod` and rebuild Horizon's native build.
4. Use that native build. No extra glow library or texture pack is needed.

Do not put the `.hmod` in `horizon-native-mods`: it intentionally has no `horizon-native.json`. The `.hnmod` contains that native manifest at its root.

Suggested checks: summon each creature, inspect day/night appearance and animation, fight it, collect drops, craft its weapon, then save and reopen the world. Check Hollowhart remains present and only retaliates. Check flying creatures against walls and ceilings. Natural spawning and multiplayer still need testing.

## Validation and remaining work

The current plain-mixin integration passes an offline Horizon client compile check. All 105 library logic tests passed. The content checker validates six model/atlas/emissive sets, registrations, spawn/loot references and six recipes. Earlier runtime testing used the previous library loading system; the current packages have not been opened in game.

Cindermaul has fire/splash rules, Veilblade has a backstab multiplier, and Ruincoil applies slowness. Planned ranged volleys, charged bow attacks, spear lunges and staff rooting are not implemented in this preview. Worn rainbow armour colour cycling is a separate future feature.
