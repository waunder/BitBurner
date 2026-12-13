# Build brief: Stanek's Gift for BitNode 13 (the node after BN9)

Written 2026-12-10 by the BN9 build session (request 2026-12-10-4-bitburner-bn9-build), as docs/bn9-hacknet-build-brief.md
was written for BN9. Facts below are read from the game's own bundle (Bitburner 3.0.2, `main.bundle.js`, unpacked
2026-12-08 to build/bn8-rehearsal/app); nothing here has been observed in a BN13 game.

## BN13's numbers (bundle, `case 13`)

Hacking level x0.25, other stats x0.7, hack exp x0.1, class/gym, company, crime and faction-work exp x0.5, faction rep
x0.6, script hack money x0.2, server max money x0.3375, Hacknet x0.4, crime and company money x0.4, contracts x0.4,
gang softcap 0.3 (gang unique augs x0.1), darknet money x0.1, 4S x10, corporation useless (valuation x0.001),
Bladeburner rank x0.45, **Stanek's Gift power x2**, extra size +1, cloud servers allowed (softcap 1.6),
**World Daemon x3: hacking 9000** at a level multiplier of 0.25. Start money is exactly the travel cost ($200k), and the
game greets you with "Trouble is brewing in Chongqing".

## Why it blocks

Nothing in this repository touches `ns.stanek` (searched core, profiles, tools, docs on 2026-12-10). Hacking 9000 at
x0.25 level and x0.1 exp is out of reach on hacking alone: BN9 (x0.5, x0.05, 6000) is the nearest comparison and its
pace should be measured first. The node's own engine is the Gift (power x2 here).

## The rule that shapes the start

From the bundle's Church text: "you will be turned away if you have purchased or installed any augmentations beside
NeuroFlux Governors. You are, however, permitted to install augmentations as normal once you have joined the church."
So the Gift must be accepted before the first augmentation is bought. Travel to Chongqing costs the whole starting
cash; anything that spends first (TOR, programs, home RAM) delays it until cash returns.

## Wanted

1. `stanek_manager.js` (profile bn13): travel to Chongqing and `ns.stanek.acceptGift()` first (2GB), then place a
   fragment layout (`placeFragment` 5GB, `activeFragments` 5GB) chosen for hacking skill and hacking exp first, then
   charge (`chargeFragment` 0.4GB; power grows with the charging script's threads, so it competes with MCP for home
   and cloud RAM: decide the split by measured gain per GB). RAM costs from the bundle: acceptGift 2, canPlace 0.5,
   charge 0.4, deleteAt 0.15, fragmentAt 2, place 5, placedFragments 5, width/height 0.4.
2. A guard so nothing buys an augmentation before the Gift is accepted (aug_install.js and the install advisor;
   auto install already holds in a run not listed in tools/install_approvals.json, and finish_node.py lists the new run
   at entry, so the guard must be in the advisor's verdict).
3. capital_bootstrap/early order on $200k: travel before any other spend.
4. profiles/bn13 (bitnodes empty until a fresh-BN13 copy rehearsal passes), run_target with the numbers above.
5. Rehearse as BN9 was: finish a doctored-ready BN9 copy into BN13 with the real finish_node.py, observe the Gift
   accepted with no manual step, fragments placed and charging, and hacking exp/h with the Gift against without.

## Observed in fresh-BN13 copies (2026-12-12 build session, docs/evidence/bn13-rehearsal-2026-12-12/)

- Entry by the real finish_node.py from a doctored-ready BN9 copy: BitNode 13, profile bn13, $200k, home 32GB, city
  Sector-12, World Daemon hacking 9000 (matches the bundle).
- **No travel is needed**: acceptGift worked from Sector-12 (bundle: it checks only BN13/SF13 and augmentations). Item 3
  of "Wanted" (travel first) is therefore dropped.
- **The fresh start earned nothing** until fixed: the five core residents used 23.95GB of 32GB, so early_crime.js and
  mcp.js never started and there are no hashes; the player idled at $200k. Fix: capital_policy `bootstrapScripts`
  (bn13: crime_start.js, 7.2GB). Then Shoplift paid about $6m/h at first; 64GB at 41 min, 128GB at about 2h33m.
- **The Gift setup could not find RAM** at 64GB (residents 61.7GB). Fix: capital_policy `homeHoldFiles`; stanek_manager.js
  publishes `homeHoldGb`. At 128GB the Gift was accepted, 6 fragments placed (ids 0, 1 Hacking; 25 Rep; 5 HackingSpeed;
  6 HackingMoney; 7 HackingGrow) on the 6x5 grid, and a 16-thread charger started, all with no manual step.
- Power formula checked: entry hacking-exp mult 1.4564, Gift x0.9 = 1.3108, two Hacking fragments at charge 16 give
  1.0956 each (formula above, x2 node), computed 1.5735, observed 1.5736.
- Script RAM (game's count): stanek_manager 8.45, stanek_setup 15.9, stanek_charge 2/thread, crime_start 7.2,
  capital_manager 18.95, mcp 16.95, player_activity_controller 41.95, augmentation_readiness 35.35, aug_install 54.65.

## Limits for the build session

Same as BN9's: work in a clone under `build/`, rehearse on a disposable copy on its own ports, never touch the real
game's ports, push only to this repository's remote, no merge between :05 and :25 of an odd hour.
