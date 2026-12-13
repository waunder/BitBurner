# BN9 study measurement, 2026-12-13: does the player studying beat gang-first?

Ken's question (2026-12-13): with BN9's script hack exp at x0.05, is hacking climbing faster with (a) the player
studying, (b) studying plus hashes on "Improve Studying", or (c) the current gang-first plan (player on Homicide)?

## Setup

- Start: `saves/study-bn9-20261213.json.gz`, read-only DevTools export of the live save at 00:13 (BN9 run 1, cycle 2,
  7 installed, hacking 77, exp 11.1k, karma -23.8k, $82m, hacking and hacking_exp mults 1.5615, 5 Hacknet servers at
  ~1.44 hashes/s, capacity 320, 8 sleeves on Homicide).
- `rehearse.py <c|a|b> 45`: three copies at once, each on its own ports (web 9101-9103, DevTools 9641-9643, Remote API
  12941-12946), with a cloned tree, headless Chrome and every other host name unresolvable. The live game (9222, 12525-12527)
  was not touched except for the read-only export. The full bn9 profile ran in each copy (startup.js).
  - c: profile as live (karmaFirst, Homicide).
  - a: player_activity_config `override: "algorithms"`, ZB Institute of Technology (Volhaven).
  - b: as a, plus `hacknet_config.json` `{studyHashes: true, studyMaxLevel: 20}` (branch `bn9-study-hashes`: the
    manager keeps the next level's hashes unsold, buys the level, and buys cache when the next level exceeds capacity).
- A probe wrote exp, karma, money, hashes and study level every ~60 s (`series-<mode>.jsonl`). `model.py` takes rates
  over 00:23-01:08 (0.73h, after a 5-minute settle).

## Measured (observed in the copies, 0.73h each)

| | hack exp/h | karma/h | hacking 00:23 -> 01:08 | cash/h | hash sales in the run |
|---|---|---|---|---|---|
| c gang-first (Homicide) | 8.7k | -8,537 | 79 -> 89 | +$1,020m | $1,173m |
| a ZB Algorithms | 104k (x12) | -5,469 (64%) | 91 -> 130 | +$987m | as c |
| b ZB + study hashes | 255k (x29) | -5,641 (66%) | 95 -> 150 | -$37m | $36m |

- (a) per unit of hacking_exp mult: 66.6k exp/h (unfocused class; game base 4/s x ZB 4). Class fee $5.8m/h.
- (b) reached study level 12 (x3.4) in 50 min: 12 levels (3,900 hashes, about $975m of sales) plus 6 cache upgrades
  (capacity 320 -> 768). Hash sales stopped almost entirely, so hacknet buying fell ($234m vs $682m in c).
- Sleeves (8 on Homicide) give about 5.5k karma/h; the player's Homicide adds about 3k/h.
- hacknet_manager.js with the study code ran in copy b with no error; its total RAM was not read (the final `mem`
  call ran after the copy tree was removed).

## Modelled (computed by model.py)

- Gang (karma -54k), from the same point (-30.7k at 01:08): c 2.7h, a 4.3h, b 4.1h. Studying now delays the gang by
  about 1.5h (rates held flat; both rise as sleeves level up).
- This cycle's level if the plan holds 8h: c 128, a 187, b 209. All of it is lost at the next install (the advisor's next
  augmentation was 8.3h off at 23:11). In BN9, hacking money is about 1/1000, so a higher level now earns nothing.
- World Daemon (hacking 6000 at BN9 level x0.5): hacking mult M (= hacking_exp mult assumed) needed in a 24h final
  cycle: faction hacking work M39.0, Rothman Algorithms M34.5, ZB M32.6, ZB + 10 study levels M29.9, ZB + 20 levels
  M28.8. Today M is 1.56. Below about M25, hacking 6000 takes thousands of hours from any source.
  So the World Daemon is decided by multipliers (augmentations, NeuroFlux), whose money and reputation in BN9 come mostly from the gang
  (crime x0.5, hacking money ~1/1000; BN3, softcap 0.9, ran on its gang; BN10 run 3's gang made $5-10b/h and
  0.5-1.3m rep/h a few cycles in, against BN9's hash sales of about $1.4b/h).
- Daedalus hacking 2500: M15.5 (Rothman) vs M12.8 (ZB + 20 levels) in 24h.

## Decision

Neither study plan shortens the time to the World Daemon. Each pushes the gang back about 1.5h, and their exp is gone
at the next install. (b) also gives up about $1.1b of hash sales per 50 min. The run's time to the World Daemon is far
longer than 10h (M must go from 1.56 to about 30), so a 15% gain is not on offer from studying now. Result: nothing changed live.

Study does pay at the end: in the final hacking-gate cycle, ZB plus 20 study levels needs about 17% less multiplier
than Rothman (about 18 NeuroFlux levels' worth) and about 6x the exp per hour of Rothman. The code is on branch `bn9-study-hashes`
(default off, unit tested, staged bn9 775 of 775); turn it on with `university` ZB/Volhaven once the gang exists and
the hacking gates (2500, 6000) are the open gate.
