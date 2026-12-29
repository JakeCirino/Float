# Weapon shop design

How to build [requirements.md](requirements.md).

## Panel

```text
 [ Raft ][ Weapons ]                    [ $540   Spent $260 of $2000 ]
+-----------------------------------------------------------------------+
| Turn R   Tip T   Remove X   4/30 parts                      [ Finish ] |
| +------+ +------+ +------+ +------+ +------+ +------+                  |
| | part | | part | | part | | part | | part | | part |  ...             |
| | $12  | | $20  | | $25  | | $35  | | $50  | | $60  |                  |
| +------+ +------+ +------+ +------+ +------+ +------+                  |
+-----------------------------------------------------------------------+
```

- **Tabs and money sit on top of the panel's edge**, in a new `Header` frame. The tool row is
  already full on an upright phone, and a third row inside the panel would hide more of the raft.
- On Weapons, the tool row shows "2 weapons" in place of the tools and the part count. The `Guns`
  list takes the place of `Parts`.
- **Gun cards** are made from the same `Card` as raft parts, with the gun seen from the side.
  A bought gun has a green "Bought" for its price. The yellow outline marks the gun the player
  is looking at, as it marks the held part.
- `Header`, `Guns` and `Card` are real instances in `StarterGui.BuildGui`, so they can be
  edited in Studio.

These depend on the panel's outline, so they have to count `Header` too:

- `BuildGui.isOver`, or clicking a tab also places the part in hand
- the message above the panel, for mouse and gamepad
- the touch Place button on an upright phone

| Input | Switch tab | Choose a gun |
| --- | --- | --- |
| Mouse | Click a tab, or E | Click its card |
| Gamepad | Y | D-pad left and right to move, R2 to buy or sell |
| Touch | Tap a tab | Tap its card |

## Server

| Module | Change |
| --- | --- |
| `Wallet.luau` (new) | Loads, holds and saves each player's money. `add`, and `spend`, which returns whether they could pay |
| `RaftBuilder.luau` | `place` charges and `remove` refunds. Resetting an unfinished raft refunds everything |
| `Guns.luau` | Buys and sells. `give` hands out only what was bought |
| `RaftDamage.luau` | `damage` also returns how much health it removed, and `getOwner` whose raft it was. The example rafts in the place have no owner, so they pay nothing |
| `Shoves.luau` | Pays for shoving rafts: see [ball-launchers](../ball-launchers/design.md) |
| `Rounds.luau` | Pays for playing, surviving and winning. Only takes players whose money has loaded |

- **Buying** is one RemoteFunction, `ToggleGun(id)`, which returns why it failed, like
  `PlacePart`. The server looks the price up itself. It checks for a known gun, a raft still being
  built, the request interval, and the money, in that order.
- **Bought guns are attributes on the player's raft model**, such as `Gun_AK47`. The client
  can read them, and they go away with the raft, so nothing leaks into the next round. What the
  player spent is on there too, as `Spent`.
- **Money is a `Money` attribute on the player**, in whole dollars. Fractions from damage are kept
  in `Wallet` until they add up. `Earned` next to it is what this round paid so far. The client
  only displays them.
- **With `Round.Enabled` off**, everyone still gets every gun, for testing.
- **Leaving:** the raft has to be refunded before the wallet is saved, so one `PlayerRemoving`
  handler in `Main.server.luau` calls both in order.

## Shared

- `Config.Money`: `Start`, `PerRound`, `PerSecond`, `PerHealth`, `Win` and `MaxSpend`. What a ball or
  a pull pays is the weapon's `pay` in `Config.Guns`.
- `MoneyRules.luau`: whether something can be bought, and adding up fractions. No Roblox APIs, so
  Lune can test it.
- `tests/money.luau`: the spending limit, that no part pays more than it cost, and that $500 buys a raft
  and the cheapest gun.

## Saving

Data store `Wallets`, key `User_<UserId>`, value `{ money = 540 }`.

- **Each save adds the change since the last one**, through `UpdateAsync`, instead of writing the
  total. A player can briefly be on two servers when they switch. If both wrote totals, the later
  one would erase the other's. Added changes can come in any order, so this needs no session
  locks, which are the usual fix.
- **Known gaps:** if a save fails but went through anyway, retrying counts it twice. Joining a new
  server before the old one has saved can show old money. Both are rare and worth at most one
  round's money. Before money is ever sold for Robux, this needs session locking and receipts.
- **When:** on leaving, on server shutdown (`BindToClose` waits for it), and every 3 minutes from
  a random start, as Roblox advises. A server crash loses up to 3 minutes.
- **Failures:** retry with growing waits, one save at a time per player. If loading still fails,
  the wallet is temporary and never saved.
- **Data deletion:** the key has the user ID in it, so Roblox can delete it when a player asks.
  Somebody has to register the template `User_{UserId}` in Creator Hub, under Data Stores
  Manager > RTBF Deletion. It is a beta feature.
- **In Studio**, data stores fail unless Enable Studio Access to API Services is on, so playtests
  use temporary wallets. With it on, they save to a separate store, `WalletsStudio`.

## As built

Playtested alone in Studio on 2026-12-26:

- buying and selling guns, paying for parts and getting refunds, and being turned down for
  money, for an unknown gun and after Finish
- only bought guns arriving in the flood, and none left over in the next round
- pay for playing, surviving and damage, and money carrying over between rounds
- the layout on an iPhone 17 Pro, both ways, in the Device Simulator

Not tested yet:

- **Saving**, because Studio has no access to data stores. Turn on Enable Studio Access to API
  Services, play a round, stop, and play again: the money should still be there.
- **Winning**, which needs two players. `tests/round-rules.luau` checks who wins, not the pay.
- **Leaving while building**, which should give back what was spent.
- **The spending limit** in the game. `tests/money.luau` checks the rule.
- **A gamepad**, a tablet and a real touch screen.
