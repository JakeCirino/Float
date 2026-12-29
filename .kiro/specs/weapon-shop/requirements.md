# Weapon shop

Buying guns in the build panel, and the money to buy them with. How it works inside is in
[design.md](design.md). Gun prices are in [gun-stats](../gun-stats/requirements.md) and raft
part prices in [raft-props](../raft-props/requirements.md).
Status: built on 2026-12-26. See [As built](design.md#as-built) for what is still untested. The
amounts are a starting point, not playtested yet.

Decided on 2026-12-26:

- **Money is earned** by surviving, winning, damaging rafts and, since the
  [ball launchers](../ball-launchers/requirements.md) and the
  [harpoon gun](../harpoon-gun/design.md), moving them. It carries over between rounds
  and is saved when players leave.
- **Guns are bought in a tab of the build panel**, during the build phase.
- **One of each gun.** Choosing a gun you own sells it back for full price while you are still
  building.
- **Guns last one round.** Only money carries over.
- **There is a limit on spending each round**, and none on saving up.

## What changes for players

Today raft parts are free and everyone gets all 11 guns. After this:

- Raft parts and guns are paid for from the same money.
- Players start the flood with only the guns they bought.
- What they bought lasts one round.

## Buying guns

1. The build panel has two tabs, **Raft** and **Weapons**. It opens on Raft every round.
2. Weapons shows a card for each gun, cheapest first, with its model, name and price.
3. Choosing a card buys the gun. The card then says "Bought", and choosing it again sells it.
4. Pointing at a card, or moving to it on a gamepad, shows what the gun does: damage, shots a
   second and magazine size. For a ball launcher, how hard it shoves takes the place of damage.
   On touch, the last card tapped shows it.
5. Opening Weapons puts away the part in hand and turns Remove off. Turn, Tip and Remove are
   hidden there.
6. Prices the player can't pay are red. Trying anyway says how much more they need, or that
   they are at the spending limit.
7. Finish ends shopping as well as building.

It has to work with a mouse, a gamepad and touch, on a phone held either way.

## Paying for the raft

1. Placing a part charges its price, and removing it while building gives all of it back.
2. A part the player can't afford can still be aimed, but shows red and can't be placed.
3. Parts lost in the flood are not refunded.
4. A player who leaves before their raft is finished gets back what they spent on it.

## Earning

| For | Amount | When |
| --- | ---: | --- |
| A new player's first money | $300 | Once |
| Playing a round | $500 | Build phase starts |
| Surviving | $3 per second | While alive in the flood, up to $180 |
| Damage to other players' rafts | $0.15 per health removed | On each hit |
| Shoving other players' rafts | $2, $6 or $24 for each ball that hits, by launcher | On its first hit |
| Pulling other players' rafts | $18 for each harpoon | When the player pulls |
| Winning | $250 | Last one alive, with at least two players |

- A player can spend at most **$2000** in one round, on parts and guns together. Selling or
  removing something makes room again. They can save up as much as they like.
- Damaging your own raft pays nothing. A hit pays only for the health the part had left.
- Surviving until time runs out isn't a win, so nobody gets the $250.
- After the round, players see what they earned.
- During the flood, players see their money under the clock, and see and hear it come in:
  - **Damage and shoves:** the amount pops out of the raft that earned it, with a few bills. Hits
    close together add up in one number, without a sound. When no more come for 0.7 seconds, the
    number flies to the counter, which goes up with a low clink of coins as it lands. Only whoever
    earned it sees or hears this.
  - **Surviving:** once a second, the amount drops from the clock into the counter, without a sound.

What a round comes to:

| Round | Playing | Surviving | Damage | Win | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dies after 25 seconds, no hits | 500 | 75 | 0 | 0 | 575 |
| Lasts 40 seconds, 400 damage | 500 | 120 | 60 | 0 | 680 |
| Still alive when time runs out, 400 damage | 500 | 180 | 60 | 0 | 740 |
| Wins at 45 seconds, 800 damage | 500 | 135 | 120 | 250 | 1005 |

Why these amounts:

- **The first round has $800.** That is a typical raft ($595) and a Pump Shotgun, or a cheap
  raft and an M240.
- **Nobody goes broke.** The $500 comes before building, so losing everything still leaves
  enough for a raft and a pistol.
- **Winning is worth less than double.** Winners get ahead, but not out of reach.
- **The spending limit** keeps regulars from outspending new players by more than 2.5 times,
  however much they have saved. All 16 weapons cost $3875, so nobody can own them all.
- **Damage can't be farmed.** At $0.15, destroying a part always pays less than it cost, so two
  friends can't make money by shooting each other's rafts. The Toilet is the closest, at $13.50
  for a $15 part. A test should hold every part to this.
- **Shoving can't be farmed** either, without any limit on earning: all the ammo of a launcher or harpoon gun
  pays less than the weapon costs. The same test checks it.

## Saving

1. Money is still there when a player comes back, on any server.
2. If it can't be loaded, the player gets a new player's money for that visit, is told so, and
   nothing is saved over their real money.

## To decide

- **The amounts**, after a playtest.
- **Build time.** 20 seconds now covers shopping too. Suggested: leave it, and judge it in a
  playtest.
