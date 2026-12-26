# Gun stats

Damage, fire rate, ammo, reload and price for the 12 guns in
[gun-models](../gun-models/design.md), to build them from.
Status: all 12 are in the game since 2026-12-26. See [As built](#as-built). The balance is not
playtested yet.

They replaced the first four guns (Pistol, Submachine Gun, Shotgun and Auto Rifle), which
are gone from the config and the place.

- **Fixed by the animations:** reload and equip times, and the shortest possible cooldown.
  Changing one means changing its clip in `assets/guns/animations/GunClips.luau`.
- **Free to tune:** everything else, in `src/shared/Config.luau`. Keep the tables here in step
  with it.

Decided:

- **Guns only hurt rafts.** Shots pass through players and never cost them health.
- **One of each gun**, and no other limit than money. A second copy would get around that
  gun's ammo cap. Each gun has its own ammo, so switching guns instead of reloading is a fair
  use of the money.

## Main stats

Cheapest first. Damage is to one raft part.

| Gun | Price | Damage | Cooldown | Shots per minute | Mode | Magazine | Full reload | Burst DPS | Sustained DPS |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| M1911 | 60 | 16 | 0.3 | 200 | Semi | 7 | 1.6 | 53 | 30 |
| Glock | 75 | 10 | 0.2 | 300 | Semi | 17 | 1.6 | 50 | 34 |
| Pump Shotgun | 140 | 8 × 8 | 0.8 | 75 | Pump | 6 | 4.45 | 80 | 42 |
| Kar98 | 160 | 90 | 1.2 | 50 | Bolt | 5 | 4.6 | 75 | 42 |
| SKS | 180 | 22 | 0.25 | 240 | Semi | 10 | 2.2 | 88 | 47 |
| Semi Shotgun | 220 | 7 × 8 | 0.4 | 150 | Semi | 7 | 5.0 | 140 | 50 |
| M4A4 | 230 | 9 | 0.1 | 600 | Auto | 30 | 2.05 | 90 | 53 |
| AK47 | 240 | 11 | 0.12 | 500 | Auto | 30 | 2.4 | 92 | 55 |
| RPK | 340 | 11 | 0.12 | 500 | Auto | 75 | 2.7 | 92 | 71 |
| Barrett .50 | 420 | 130 | 1.2 | 50 | Semi | 5 | 3.0 | 108 | 72 |
| M240 | 450 | 12 | 0.1 | 600 | Auto | 100 | 3.7 | 120 | 88 |
| Minigun | 600 | 7 | 0.05 | 1200 | Auto | 200 | 4.5 | 140 | 97 |

- Times are in seconds. Shotgun damage is per pellet × pellets.
- **Burst DPS** is damage per shot ÷ cooldown: the rate until the magazine is empty.
- **Sustained DPS** counts reloading: magazine damage ÷ (magazine × cooldown + full reload).
- Both assume that every shot and pellet hits.
- **Magazines** are the real gun's, except the Barrett's: 5 instead of 10, because 10
  would put it at 87 sustained DPS, level with the M240, with far better accuracy.

## Ammo

Every gun has a cap on how much ammo it gets for the whole flood.

| Gun | Magazine | Spare | Total | Total damage | Typical rafts | Seconds of shooting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M1911 | 7 | 49 | 56 | 896 | 0.7 | 28 |
| Glock | 17 | 85 | 102 | 1020 | 0.8 | 28 |
| Pump Shotgun | 6 | 18 | 24 | 1536 | 1.3 | 33 |
| Kar98 | 5 | 15 | 20 | 1800 | 1.5 | 38 |
| SKS | 10 | 70 | 80 | 1760 | 1.4 | 35 |
| Semi Shotgun | 7 | 28 | 35 | 1960 | 1.6 | 34 |
| M4A4 | 30 | 180 | 210 | 1890 | 1.5 | 33 |
| AK47 | 30 | 150 | 180 | 1980 | 1.6 | 34 |
| RPK | 75 | 150 | 225 | 2475 | 2.0 | 32 |
| Barrett .50 | 5 | 15 | 20 | 2600 | 2.1 | 33 |
| M240 | 100 | 200 | 300 | 3600 | 3.0 | 37 |
| Minigun | 200 | 400 | 600 | 4200 | 3.4 | 39 |

- **Total** is the cap: the loaded magazine plus the spare rounds.
- **Total damage** is if every shot and pellet hits.
- **Typical rafts** is how many rafts of 610 health that destroys with half the shots
  hitting. The cheapest guns can't finish one alone, and the M240 and Minigun can finish about three.
- **Seconds of shooting** is how long the ammo lasts without a pause, reloads included.
  The flood is 60 seconds, so holding the trigger throughout runs any gun dry.

## Handling

| Gun | Spread | Always hits within | Range | Kick | Equip |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1911 | 0.5 | 200 | 200 | 4.5 | 0.4 |
| Glock | 0.8 | 143 | 200 | 3.5 | 0.4 |
| Pump Shotgun | 4.5 | 25 | 150 | 9 | 0.5 |
| Kar98 | 0.1 | Anywhere | 400 | 8 | 0.55 |
| SKS | 0.5 | 229 | 400 | 4 | 0.5 |
| Semi Shotgun | 5 | 23 | 150 | 6 | 0.5 |
| M4A4 | 0.8 | 143 | 400 | 2 | 0.45 |
| AK47 | 1.2 | 95 | 400 | 2.8 | 0.5 |
| RPK | 1.5 | 76 | 400 | 2.5 | 0.6 |
| Barrett .50 | 0.1 | Anywhere | 400 | 12 | 0.75 |
| M240 | 2 | 57 | 400 | 2.5 | 0.75 |
| Minigun | 3 | 38 | 400 | 1.2 | 0.9 |

- **Spread** is the most degrees a shot can stray from the crosshair.
- **Always hits within** is how many studs away a 4-stud-wide part can be and still catch
  every shot aimed at its middle: 2 ÷ tan(spread), up to the range. Twice as far, about a
  quarter hit.
- **Range** is in studs. The flooded area is 200 × 168, so 400 reaches everything. Rooms
  are 36 apart, middle to middle.
- **Shots never push rafts.** They only take health, whatever the gun.
- **Kick** only moves the gun on screen, not the aim.
- Damage doesn't drop with distance. Spread does that job.

## Spinning up

Only the Minigun has this, through `windUp` in `Config.luau`: 0.5 seconds.

- Holding the trigger spins the barrels up, and it shoots once `windUp` seconds have passed. It
  then shoots for as long as the trigger is held.
- **Spinning without shooting:** hold the right mouse button or L2, or tap the Spin button on touch,
  where it stays on until the next tap. At full speed the trigger shoots right away, and the barrels
  keep spinning between bursts. It costs no ammo and has no time limit.
- Letting go of both, reloading, running empty or switching guns stops them, and the next burst has
  to spin up again. After a reload they spin up again by themselves if a button is still held.
  From rest, a quick tap of the trigger doesn't shoot.
- **The server times it too.** The player's machine says when it starts to spin up, and the
  server refuses shots that come sooner than `windUp` after that.
- The DPS tables leave it out.

## Scopes

| Gun | Zoom |
| --- | ---: |
| Kar98 | 4 |
| Barrett .50 | 6 |

- **Zoom** is how many times closer things look. Turning gets slower by the same amount, on
  every device.
- **Controls:** hold the right mouse button or L2, or tap the Scope button on touch, where it
  stays on until the next tap.
- Shooting and working the bolt keep the scope up. Drawing and reloading lower it, and it comes
  back afterwards if it is still held or on. Switching guns turns it off.
- Scoping changes nothing about the shot: same spread, damage and cooldown. So the server has
  no part in it.
- In the scope, a shot jolts the view instead of the gun. It doesn't move the aim.

## Reload timing

| Gun | Loads | Full reload | Ammo counts from |
| --- | --- | ---: | ---: |
| M1911 | Magazine | 1.6 | 0.9 |
| Glock | Magazine | 1.6 | 0.9 |
| Pump Shotgun | One shell at a time | 0.35 + 0.55 per shell + 0.8 | 0.36 into each shell |
| Kar98 | One round at a time | 0.75 + 0.6 per round + 0.85 | 0.42 into each round |
| SKS | 10-round clip | 2.2 | 1.1 |
| Semi Shotgun | One shell at a time | 0.35 + 0.55 per shell + 0.8 | 0.36 into each shell |
| M4A4 | Magazine | 2.05 | 1.12 |
| AK47 | Magazine | 2.4 | 1.34 |
| RPK | Drum | 2.7 | 1.61 |
| Barrett .50 | Magazine | 3.0 | 1.81 |
| M240 | Box and belt | 3.7 | 2.12 |
| Minigun | Box and belt | 4.5 | 2.8 |

**Ammo counts from** is the clip's `MagIn`, `RoundsIn` or `ShellIn` marker.

Rules:

1. The server counts ammo and times reloads. Clients only ask to reload.
2. Every gun starts the flood with its full ammo cap. There is no way to get more.
3. An empty gun reloads by itself. Players can also reload early. Either way, it takes only
   the missing rounds from the spare ones, so none are wasted.
4. A gun can't shoot until its Equip or reload clip ends.
5. Switching guns cancels a reload. Rounds are kept only if they had already counted.
6. Shooting during a one-at-a-time reload stops it after the current round. The gun can
   shoot once `ReloadEnd` has played.
7. With too few spare rounds to fill the magazine, a reload loads what is left. With none,
   the gun can't reload, and an empty one only clicks.
8. The screen shows rounds loaded and rounds spare, such as 30 / 150.

## What the numbers mean for rafts

Shots to destroy a part, and seconds from the first shot to the last. Reloads are included
and every shot hits.

| Gun | Barrel (50) | Couch (120) | Dock Section (240) | Blast Door (900) | Typical raft (610) |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1911 | 4, 0.9 s | 8, 3.7 s | 15, 7.4 s | 57, 29.6 s | 19.4 s |
| Glock | 5, 0.8 s | 12, 2.2 s | 24, 6.2 s | 90, 25.8 s | 16.8 s |
| Pump Shotgun | 1, 0 s | 2, 0.8 s | 4, 2.4 s | 15, 20.1 s | 11.7 s |
| Kar98 | 1, 0 s | 2, 1.2 s | 3, 2.4 s | 10, 15.4 s | 11.8 s |
| SKS | 3, 0.5 s | 6, 1.2 s | 11, 4.7 s | 41, 18.8 s | 11.2 s |
| Semi Shotgun | 1, 0 s | 3, 0.8 s | 5, 1.6 s | 17, 16.4 s | 9.0 s |
| M4A4 | 6, 0.5 s | 14, 1.3 s | 27, 2.6 s | 100, 16.1 s | 10.8 s |
| AK47 | 5, 0.5 s | 11, 1.2 s | 22, 2.5 s | 82, 14.5 s | 9.0 s |
| RPK | 5, 0.5 s | 11, 1.2 s | 22, 2.5 s | 82, 12.4 s | 6.6 s |
| Barrett .50 | 1, 0 s | 1, 0 s | 2, 1.2 s | 7, 10.2 s | 4.8 s |
| M240 | 5, 0.4 s | 10, 0.9 s | 20, 1.9 s | 75, 7.4 s | 5.0 s |
| Minigun | 8, 0.4 s | 18, 0.9 s | 35, 1.7 s | 129, 6.4 s | 4.4 s |

**Typical raft** is 610 health in one lump, the median of the 15 example rafts in
`Workspace.Rafts`. They run from 85 to 3010 health and cost 130 to 1775, with a median
of 595. Real rafts take longer, since damage left over from a destroyed part is lost,
but they sink well before every part is gone.

## What each gun is for

| Gun | Point of it |
| --- | --- |
| M1911 | The cheapest way to be armed. Accurate |
| Glock | More bullets and less waiting than the M1911, but weaker hits |
| Pump Shotgun | Shoves rafts, and breaks weak floats in one shot up close |
| Kar98 | Picks off floats from anywhere: one shot destroys 11 of the 13 |
| SKS | The accurate mid-price choice for steady aim |
| Semi Shotgun | Level with the Minigun for the highest burst DPS, for 2.8 seconds, then a 5 second reload |
| M4A4 | The accurate automatic, with the quicker reload |
| AK47 | Hits harder than the M4A4, but strays more |
| RPK | An AK47 that shoots for 9 seconds without stopping |
| Barrett .50 | Destroys every float but the Pontoon in one shot |
| M240 | The most damage short of the Minigun, but it strays, and costs three quarters of a typical raft |
| Minigun | The most damage of all, up close. It has to spin up before every burst, strays the most of the automatics, and costs as much as a typical raft |

Two rules to keep when tuning, which `tests/guns.luau` enforces:

- **Sustained DPS rises with price.** Burst DPS doesn't have to: the Glock has less than the
  M1911.
- **No gun is beaten by one at the same price or less** on damage per shot, burst DPS,
  sustained DPS and spread all at once.

Past the pistols, damage per coin falls as price rises. Expensive guns pay for doing more
at once, which leaves less for the raft.

## As built

- **Rules:** `src/shared/GunState.luau` does the ammo and reload rules above, on the server and
  on the player's machine at once. `tests/gun-state.luau` checks them.
- **Carrying every gun:** the hotbar shows 10 at most, so the mouse wheel and the D-pad's left
  and right also go through all of them, cheapest first.
- **Reload** is R, X on a gamepad, or a touch button.
- **Switching away and back** doesn't skip a cooldown. The Kar98 and Pump Shotgun also have to be
  cycled by hand: put away within `cycles` seconds of a shot (0.56 and 0.32), they do it when they
  come back, so the full cooldown starts after the Equip clip. On an empty gun, that is before
  the reload.
- **Shooting stops a one-at-a-time reload** only once a round is in the gun. Before that there
  is nothing to shoot, and clicking right after the last shell would always load just one.
- **Reloading early** has its own clips on the M1911, Glock, SKS and Semi Shotgun, with the
  slide or bolt closed.
- **Fast guns** reach their full rate: a late frame is taken off the wait for the next shot.
- **Scopes:** `src/client/Scope.luau` does the zoom, and the overlay is `StarterGui.ScopeGui`. It
  is disabled in the place, or it would cover the edit view. Tested in Studio on 2026-12-26, but
  not L2 or a real touch screen.
- **Spinning up:** `GunState.luau` times it on both machines. The server isn't told when the
  player lets go, so for it the gun spins until it is reloaded, put away or spun up again. A cheater
  can use that to stay ready to shoot, but holding the right mouse button does the same. Messages can come up to 0.1 seconds early, as for every
  shot, so a cheater can cut the 0.5 seconds to 0.4 at most.
- **Spinning without shooting, tested in Studio on 2026-12-26:** after 2.3 seconds of it the first shot came
  right away, a single click shot too, and none was refused. The Spin button (`StarterGui.ShootGui.Spin`) was
  only tried with a mouse, and L2 not at all.
- **Letting go while it spins up** can take up to 0.15 seconds to show, until the barrels are where
  SpinDown can take over without a jump. Pressing again while they slow down starts SpinUp over,
  which does jump.
- **Hits** no longer pile up under fast guns: at most one thud every 0.08 seconds, and dust without a
  sound is gone after 0.6 (`GunEffects` in `Config.luau`).
- **Reloading while it spins:** the reload starts right away, and the barrels slow down while it plays.
- **Minigun, measured in Studio on 2026-12-26,** on the server: 0.52 seconds from the button to the first
  shot, 20.0 shots a second, 7 damage a hit, and 600 rounds in all. A reload takes 4.5 seconds and the
  rounds count after 2.8. None of the roughly 475 shots
  fired with the mouse was refused, and presses under 0.4 seconds didn't shoot.
- **Minigun, cheating:** a script that sent the messages itself got no shots without spinning up, while
  drawing, with the gun put away, before buying it, or in the build phase. The best it did was a first
  shot after 0.43 seconds and 20 a second.
- **Minigun on a slow connection:** with Studio's simulated 4G, 1 of about 105 shots was refused, and none
  of about 50 on simulated 3G. After a refusal the ammo counter was 3 too high, as it leaves out shots
  that are still on their way.
- **One hold of the trigger ended by itself** after 0.5 seconds, and it only shot again after a new press. It
  didn't happen again in over 20 more. The Studio window may have lost focus just then, but that is a guess.
- **Buying** is in the [weapon shop](../weapon-shop/requirements.md). With `Round.Enabled` off,
  everyone gets every gun.

Playtested in Studio on 2026-12-26. Shot timing, reload timing and damage were measured on the
AK47, M4A4, Kar98, RPK, Barrett, M240, Semi Shotgun and Minigun, and match the tables. The other four
use the same code. Nobody has judged the balance or the sounds yet, and gamepad and touch are untested.

## To decide

- **Prices** were set against raft parts, before the [weapon shop](../weapon-shop/requirements.md)
  decided how much players earn. Check them in a playtest. A typical raft costs about 595.
- **Price of the scopes:** the Kar98 and Barrett were priced without zoom, and it makes them
  stronger. Prices are unchanged until a playtest shows by how much.
- **Holding the button:** pistol cooldowns are a lot of tapping, most of all on touch. Should
  every gun keep shooting while it is held?
- **Overall damage:** if rafts sink too fast in playtests, lower all damage together. If
  players run dry too early, raise spare ammo and leave damage alone.
