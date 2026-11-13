# 0.1.7 wave 2: placement rules, seven new places, fixes

Planned with the owner on 2026-11-13, to run overnight **after Batch C (`batch-c.md`) is merged**,
because it touches the same structure files. Same rules, checks and overnight authority as Batch C
(push `main` and pre-release tags when every check passes, install the builds, closest version +
note where Horizon at `fdc87ae` can't do something).

## The owner's answers (do not reopen)

- **The problem he has seen:** places **float or are buried** (hang over drops, sink into hills,
  cut into terrain).
- **Spawn system: placement rules + an overnight world scan.** Every place gets biome, slope and
  water rules, its own spacing, and keep-away distances from villages and the other mod places.
  A script runs a headless Horizon server, generates test worlds and reports every place that
  floats, is buried, lands in water or clumps; the rules are retuned from what it finds. If the
  headless server can't be driven on this PC, fall back to rules only and note it.
- **Seven new places, each with its own loot table and one unique item found only there:**
  from the 0.2.0 roadmap (pulled into 0.1.7 by the owner): **aquite reef**, **colosifite
  fissure**, **shadow rift**; new: **lapis observatory**, **redstone foundry**, **emerald
  caravan**, **obsidian bastion** (Nether). Each with custom loot and mobs.
- **Mobs: the large places get a new guardian mob and a named mini-boss** (boss bar, reusing
  Batch C's boss code, a sure relic drop). Existing mobs fill in where they fit.
- **Fixes:** the lapis set's +25% experience only from kills and mining (today every orb); the
  shadow hound and armory golem really sit when told to; a docs refresh (README checklist,
  `docs/items.md`, `docs/MOD-PAGE.md`, `docs/VALIDATION.md`).
- **Built by:** one spawn agent and three place agents (Opus), then the spawn agent retunes every
  place, old and new; docs by a Sonnet agent at the end.

## Defaults the lead chose (the owner may change them)

**Which places are large** (guardian + mini-boss): the reef, the fissure, the rift, the foundry
and the bastion. The observatory and the caravan are small and use existing mobs (the caravan's
guards are tower sentries and vault guardians dressed as bandits through the existing looks, or
plain guardians; agent's choice).

| Place | Where | Guardian / mini-boss (working names) | Unique item (working idea) |
|---|---|---|---|
| Aquite reef | warm and lukewarm ocean floor, ruins half buried in sand with aquite crystal | reef warden / the tide matriarch; tide lurkers around | reef pearl: trinket, more air and faster swimming |
| Colosifite fissure | badlands: a crack with lava falls and colosifite seams | magma husk / the cinder tyrant; ember brutes around | ember heart: trinket, fire resistance |
| Shadow rift | deep dark, a ruin round a torn rift; shades come out at night | rift stalker / the hollow seer; shades around | rift eye: trinket, see in the dark while sneaking (closest: night vision while sneaking) |
| Lapis observatory | mountain peaks and windswept hills, a ruined stargazing tower | existing mobs | star chart: right-click points to the nearest mod place (Batch C's structure finder) |
| Redstone foundry | underground with a surface chimney entrance, working piston and redstone machines | foundry automaton / the foreman; vault guardians around | clockwork gauntlet: trinket, haste |
| Emerald caravan | plains and savanna, wrecked wagons and a trader's strongbox | existing mobs as bandits | merchant's ledger: trinket, +1 luck and better trades if Horizon allows, else luck only |
| Obsidian bastion | Nether (crimson and warped forests, soul sand valley), obsidian and crying obsidian keep | obsidian sentinel / the bastion lord; lost pigmen around | obsidian heart: trinket, +2 armour |

Unique items work through the existing trinket system (attribute modifiers and carried effects)
where possible, so they need no new code. Mini-bosses appear from seal blocks as in Batch C.
Their art is drawn by script; no placeholder art.

**Placement rules** (the spawn agent decides the exact form after reading Horizon's structure
code): per place a biome tag, `terrain_adaptation` (`beard_thin` / `beard_box` for surface
buildings, `bury` for ruins, none for deep rooms), a start height from the surface heightmap for
surface places, `exclusion_zone`s against villages and each other mod place, and spacing and
separation per place. The scan reports, per place: how many generated in N test worlds, and
how many floated (air under the footprint), were buried (solid above the entrance), sat in water
or clumped (two mod places within K chunks), with coordinates for `/tp`.

## Who does what

| Agent | Work |
|---|---|
| **S, spawn** | Placement rules for all places; the headless world-scan script and its report; then the lapis XP fix and the sitting pose while the place agents work; at the end, retune every place (old twelve, the citadel, the new seven) from a final scan. |
| **P1, sea and fire** | Aquite reef, colosifite fissure: structures, guardians, mini-bosses, loot, unique items, art. |
| **P2, deep** | Shadow rift, redstone foundry: same. |
| **P3, land and Nether** | Lapis observatory, emerald caravan, obsidian bastion: same. |
| **Docs (Sonnet)** | README checklist, items list, mod page, validation notes, at the very end. |

Each agent edits shared files only at its own wave 2 anchor (added by the lead on merged
`main`), writes its notes in `docs/design/wave-2/<agent>-notes.md`, and follows `batch-c.md`'s
rules and checks.

## Order

1. Batch C merged, checked, packaged, tagged, pushed, installed.
2. Lead adds wave 2 anchors, makes worktrees, starts S, P1, P2, P3.
3. P1-P3 done: lead merges them; S retunes every place from a final scan; lead merges S.
4. Docs agent; lead runs every check, packages, tags the next pre-releases, pushes, installs, and
   updates `HANDOFF.md`.
