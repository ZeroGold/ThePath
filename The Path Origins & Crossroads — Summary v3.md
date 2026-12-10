# The Path: Origins & Crossroads — Summary v3

Dec 7, 2026 · @Jeremiah

## Overview

The Path becomes two games built on one Godot codebase. **The Path: Origins** is a small, cheap game that remakes the 2017 demo. **The Path: Crossroads** is the premium game with all the new mechanics. Its main menu shows "Crossroads" with a small "The Path:" above it.

The agent court's verdict after 12 rounds is to go ahead, with conditions. Origins builds the audience and tests the core loop. Crossroads is built only if Origins clears a greenlight bar.

The pitch: "In The Path, the boss waited. In Crossroads, it's coming for you."

**Combat and multiplayer are drafts.** Both still need to be fully designed in a later session.

Source: the 2017 demo at [ZeroGold/ThePath](https://github.com/ZeroGold/ThePath), about 960 lines of Python and tkinter. Earlier checkpoints: Summary v1 and v2.

## The Path: Origins

Origins keeps the 2017 rules: the boss waits at the end of the path, you only move forward, and losing a fight sends you back to the start. It adds only cheap depth.

| Move | Encounter chance | Extra |
| --- | --- | --- |
| Walk | 25% | 50% chance of a wandering salesman (the shop) |
| Jog | 50% | — |
| Run | 100% | — |

**Kept from 2017:**

- You start with Fireball.
- The shop sells weapons, including the silver sword.
- Fights pay gold and XP.
- Every boss can be beaten without its weakness. Landing the weakness shows special text such as "The werewolf was set ablaze!!!!"

**Added:**

- Three space types you can see on the path: elite, rest and boss clue.
- The boss slowly gets stronger each turn, shown in a visible way such as a moon phase.
- Each boss gets one in-battle twist.
- A bestiary, region checkpoints, and a daily seed with a leaderboard.

**Never in Origins:** a boss that moves. Origins ends with a teaser where the boss starts walking, linking to Crossroads.

**Release:** free or $2–5 on itch.io, the web, mobile and Steam. Build time is capped at 3–4 months.

## The Path: Crossroads

In Crossroads, you and the boss share each 12-space path. You can move forward or back 1, 2 or 3 spaces, and you choose where the fight happens. The journey runs forest, village, mountain, lava, castle.

**Core mechanics:**

- **Walking boss:** the boss's next move is shown in advance, and a fight happens only if you land on its space.
- **Moving backward:** backward moves raise the chance of an encounter and pay less. An enrage clock makes the boss faster the longer you stay in a region, which stops endless stalling.
- **Slip past:** you take a free hit, grab the lair item from space 12, then either flee forward or turn and fight.
- **Pursuer:** a boss you fled follows you into the next region and comes at you from behind. You can shake it off at rest spaces, and killing it earns a bonus.
- **Each region's items counter the next boss.** Every boss also has two counters that don't need DLC.
- **Losing restarts the current region**, and a Pursuer comes back with you. An optional Ironman mode restarts the whole run instead.

**Bosses (first draft):**

| Region | Boss | On the path | In battle | Hunted mode |
| --- | --- | --- | --- | --- |
| Forest | Spider Queen | Lays webs that cost you a move | Webs root you; fire burns them | A new web every turn |
| Village | Werewolf | +1 move during the full moon (every 3rd turn) | Transforms at half HP; weak to fire and silver | Full moon every 2nd turn |
| Mountain | The Huntsman | The one timed boss; sets snares on spaces you've visited | Marks you so attacks crit; dodging clears the mark | His timer applies to every boss |
| Lava | Magma Golem | Spaces it crosses turn to lava | Its armor heats up; frost cracks it | The lava spreads |
| Castle | Lich | Raises monsters as it walks; teleports past you once | Revives at its phylactery unless you have a holy item | Raises an earlier boss as a Pursuer |

**Timer and Hunted mode:**

- Normal difficulty has no timer. Only the Huntsman is timed, and only when he is within about 3 spaces.
- If you run out of time, the boss takes a free step.
- Relaxed difficulty and an accessibility setting turn the timer off.
- Beating the Huntsman unlocks **Hunted**, an opt-in mode with its own daily seed and leaderboard. Its changes are mostly tuning, not new systems.

**Classic mode:** the 2017 rules played inside Crossroads. The boss doesn't move, you only move forward, the odds are 25/50/100, and the salesman appears only when you Walk. It keeps the new art and regions, has its own leaderboard, and is free for anyone who owns Origins.

**Release:** premium, $10–15.

## Combat (draft)

> **Note:** Combat still needs to be fully designed. Everything below is a starting point from Round 12, not a final design.

Both games share one combat engine in a portrait layout built for mobile.

- **Layout:** the enemy, its HP and an icon showing its next attack sit at the top. The hero's HP and MP sit at the bottom.
- **Actions:** Attack, Spell, Item and Guard. Each button shows its hit chance, and you're guaranteed a hit after two misses.
- **Weapons and spells:** your weapon sets your element (silver, iron or frost). Spells cost MP, and Fireball is the first.
- **Weakness hits:** these deal double damage, flash "WEAK!", shake the screen and show the special text. Each weakness found is recorded in the bestiary.
- **Bosses:** each boss changes its fighting rule at 50% HP. Boss fights never resolve automatically.
- **Regular monsters:** fights last 1–3 turns and can be fast-forwarded. Monster types you've already beaten can be resolved automatically.
- **Origins:** shows no icon for the enemy's next attack, and you can't flee from a boss.
- **Crossroads:** shows next-attack icons. The space you fight on matters (web, lava, snare). Fleeing is the slip past. Hunted mode adds a timer to combat turns.

## Multiplayer (draft)

> **Note:** Multiplayer still needs to be fully designed. It is planned for later and will be added to both games after launch.

Both games launch with daily seeds and leaderboards. The court advised against putting "Multiplayer coming soon" on the menu, because unkept promises like that hurt reviews, as they did for No Man's Sky.

**Build now:** a deterministic game core, so the same seed and the same moves always produce the same game. Every action is a command, and a run is stored as a seed plus its list of commands. This takes about 2–3 weeks and makes replays, ghosts and verified leaderboards possible, along with adding multiplayer later.

**Planned order:**

1. **Async, both games:** ghost races on the same seed, challenges from friends, and weekly tournaments. About 3–4 weeks.
2. **"Be the Boss" (Crossroads):** player 2 controls the boss in local hot-seat play, and Steam Remote Play Together makes it playable online for free.
3. **Online versus and 2-player co-op (Crossroads):** in co-op, one hero baits the boss while the other grabs the lair item. Players commit moves secretly and reveal them together, hosted through Steam lobbies. About 2–3 months.
4. **Ranked with Elo:** only if there are enough players. About 4–6 months, plus $50–300 a month in hosting.

Origins stays async-only.

## Business model

The plan is a premium game with a free funnel, and no free-to-play economy. A solo developer can't support ads, in-app purchases, privacy compliance and live operations, and that model pushes toward pay-to-win.

| Product | Price | Contents |
| --- | --- | --- |
| The Path: Origins | Free or $2–5 | The 2017 game, remade |
| The Path: Crossroads | $10–15 | 5 regions, the Huntsman, Classic mode |
| Crossroads free update (\~2 months after launch) | Free | Classes, Hunted mode, 1 region |
| Region expansions (first: the Dragon path) | $5–8 | 3 regions and bosses, with their themed weapons and Hunted variants |
| Supporter pack | Optional | Cosmetics only |

**Rules:**

- Never sell power, lives, gold or the answer to a boss's weakness.
- Weapons are never sold separately.
- Ranked, daily and Ironman modes use the base loadout.
- Ads are opt-in only and never pay out gold.

The model to follow is Vampire Survivors.

## Roadmap and open questions

Both games together take about 14–17 months for one developer, so leave extra buffer. Rebuild in Godot 4 using the 2017 code as the spec. Keep all content in data files, and run both games from one project with two config presets.

1. **Months 0–4, Origins:** a paper test of the core loop, then the rebuild, then release.
2. **Months 4–6:** gather data, start the Discord community, and open the Crossroads Steam page.
3. **Months 6–17, Crossroads:** a paper test comparing the walking boss, the shared path and a hybrid of the two. Then a Godot prototype with toggles, a vertical slice, a Next Fest demo, and launch.
4. **After launch:** the free update, region DLC, then multiplayer in tiers.

**Greenlight bars:**

- **To build Crossroads:** about 5,000 Origins players or about 1,000 sign-ups, a median playtime of 30 minutes or more, and 2,000 or more Crossroads wishlists.
- **After Next Fest:** about 7,000 Crossroads wishlists and a median demo playtime of 30 minutes or more. If it misses, cut scope or stop.

**Open questions:**

- [ ] Design combat fully: numbers, enemy roster, items, classes.
- [ ] Design multiplayer fully: which modes, and in what order.
- [ ] In Crossroads, should "the boss gets stronger" stay a stat increase, or merge into the enrage clock as speed?
- [ ] Ship all Hunted variants in the free update, or 3 at launch?
- [ ] Which boss mechanic wins the paper test, and what breaks a tie?
- [ ] Story and NPCs, such as entering villages and talking to people. Parked for now.

**Shelved ideas:**

- **Door to Tomorrow:** the title of the 2017 rewrite. Kept for a future title, mode or DLC.
- **Origins 2:** if players prefer the classic loop.
- **Village → volcano → dragon:** the first DLC path.
