# The Path preview: to-do notes

## Enemies

- Every enemy now has sprites. Slime: slithers in, slither + acid spit to attack, split → merging → healed when it regenerates, splits when hit.
- **Every enemy has a special trick** (first pass, numbers are guesses):
  - **Hero Sword (secret):** 20% of attacks strike twice ("The Hero Sword blazes with light… it strikes again!"). The shop never mentions it. Tune with `double_strike` / `double`.
  - **Thief:** 30% of turns it grabs for your purse instead of attacking. It steals 10–25g, but you slap its hand away 1 time in 4. Beat it to get the gold back; flee or lose and it's gone.
    It then has a 40% chance to run off with the gold, ending the fight (THIEF_ESCAPE).
  - **Slime:** oozes back together for +6 HP each turn. Fire stops it reforming that turn.
  - **Wild Dog:** 25% of the time it bites twice in one turn.
  - **Goblin:** 30% of the time it lights a bomb and throws it next for +7 damage.
  - **Iron Hound (elite beast):** armor plating cuts weapon damage by 6 (Fireball goes through). Every 3rd turn its furnace core glows as a warning, and next turn it lunges for +12 damage.
  - **Werewolf (boss):** at half HP it transforms into a frenzy and slashes harder.
- The Iron Hound is also rarer (about 1 in 12 fights), tougher (110 HP, 16 ATK), pays more (60g, 20 XP) and can't be fled from.

## Sound

- Howls ship as WAVs in `assets/sounds` (no extra installs needed; re-make them with `python howl_synth.py`, which needs numpy): the power-up howl (Werewolf fight starts, Full Moon), the transform howl (Werewolf at half HP) and the short howl (Wild Dog, Iron Hound).

- Music (phone version only): five looping themes synthesized in the page (title, path, battle, Werewolf, shop), no audio files. Tunes and instruments live in `SCORE` in `web/index.html`.

## Phone version (web/index.html)

- **Guard** (battle command): halves the damage of the monster's next hit. Only in the phone version so far.
- The phone version has the title screen (the knight walks onto the forest path, then Play), full-screen encounters, shop, boss intro and battle effects; the desktop game (`path_preview.py`) has none of these yet.
