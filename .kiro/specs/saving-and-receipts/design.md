# Saving and receipts design

How to build [requirements.md](requirements.md).

## ProfileStore

[ProfileStore](https://github.com/MadStudioRoblox/ProfileStore) is one ModuleScript with no
dependencies, under the Apache 2.0 license.

- **Copy it into the repo unchanged** as `vendor/ProfileStore.luau`, with its license next to it as
  `vendor/ProfileStore.LICENSE`. Map it to `ServerScriptService.ProfileStore` in
  `default.project.json`. Wally would add a tool and an install step for a single file.
- **Version 1.0.3**, commit `45c9847cbcf1fc260369c50eb335aba7c35aecdd`. The SHA-256 of the file is
  `ad43737203688b8e88cab34ebe8c483000c157e53bfb41e35f1b49ee89d0c95f`.

This design relies on the following. Its docs don't cover all of it, so it was read from the
source of that commit. Check it again before updating the library.

| What it does | What that means here |
| --- | --- |
| Replaces a value it didn't write with an empty profile, without an error | It can't use the old `Wallets` keys |
| Saves every profile on shutdown by itself, in its own `BindToClose` | Refunds have to happen in `OnLastSave`, not in our `BindToClose` |
| Runs `OnLastSave` listeners before it reads the data to save, up to their first yield | The refund must not yield |
| Waits about 45 seconds for a server that doesn't let go, then takes the session | The time limit for loading has to be longer |
| Has no time limit of its own when it is given a `Cancel` function, and only checks that between tries, up to 20 seconds apart | `Cancel` has to include ours, and a timer of our own has to give the temporary money on time |
| Tries `Save()` once. Only the last save repeats until it works | Receipts have to call `Save()` again themselves |
| Saves automatically every 5 minutes | Left as it is |

## Data

Data store `Players`, or `PlayersStudio` in Studio. Key `User_<UserId>`. In `Profile.Data`:

```lua
{ money = 540, purchases = { "<PurchaseId>", ... } }
```

- **New players get the template**: `Config.Money.Start` and no purchases. `Reconcile` fills in
  fields that are added later.
- **`purchases` holds the newest 100 receipts.** A receipt only comes back if Roblox didn't record
  that it was done, so old ones can go.
- **Nothing to move over.** On 2026-12-29 there was no live `Wallets` store, only `WalletsStudio` with
  test money. If the current code goes live before this is built, check again. Players would lose
  their money without a step that reads it from the old store.
- **Data deletion:** the key keeps its form, so the template to register in Creator Hub is still
  `User_{UserId}`. `AddUserId` marks the data as the player's, as today.

## Modules

| Module | Change |
| --- | --- |
| `vendor/ProfileStore.luau` (new) | The library |
| `Wallet.luau` | Keeps money in a profile. Its own saving, retries and autosave go away. Adds `redeem` and `beforeLastSave`, and drops `waitForSaves` |
| `Purchases.luau` (new) | Receives receipts and looks up the product |
| `ReceiptRules.luau` (new, shared) | Finding a product, and recording a receipt only once. No Roblox APIs, so Lune can test it |
| `Config.luau` | `Products`, which is empty |
| `Main.server.luau` | Starts `Purchases`, sets up the refund, and drops its `BindToClose` |

`Rounds`, `RaftBuilder`, `Guns` and `Shoves` keep calling `Wallet` as they do now. The client doesn't
change either: `Money`, `Earned` and `MoneyUnsaved` stay as they are.

## Wallet

```lua
type PlayerData = { money: number, purchases: { string } }

type Wallet = {
	data: PlayerData, -- the profile's, or a table that is never saved
	profile: Profile?, -- nil when the money is temporary
	fractions: { [string]: number }, -- as today
}
```

Temporary money is the same thing without a profile, so `earn`, `buy` and `refund` don't need to
tell the two apart, and it can't be saved by accident.

**Loading**

1. `StartSessionAsync` with a `Cancel` that stops when the player leaves or 60 seconds have passed. A
   timer gives temporary money at 60 seconds without waiting for it. An error counts as not loaded:
   it throws if this server still has the data open from the player's last visit.
2. With a profile: `AddUserId`, `Reconcile`, connect `OnLastSave` and `OnSessionEnd`, then set
   `Money`. If the player left in the meantime, end the session.
3. Without one, if the player is still here: temporary money, and `MoneyUnsaved` for the warning.
4. In Studio without access to data stores, ProfileStore pretends to save. Set `MoneyUnsaved` when
   `DataStoreState` isn't `Access`, so that the warning still shows.

**Leaving and shutting down**

The refund for an unfinished raft has to be in the last save. `Wallet` can't call `RaftBuilder`,
which already requires it, so `Main` connects them:

```lua
Wallet.beforeLastSave(RaftBuilder.reset)
```

`Wallet` calls it from `OnLastSave`, which covers leaving, shutting down and another server
taking over. The wallet has to exist until then, so `leave` ends the session first and forgets the
wallet after. `PlayerRemoving` still calls `RaftBuilder.reset` itself, for players with temporary
money. Resetting twice does nothing.

When `OnSessionEnd` fires, the wallet is forgotten, and a player who is still here is kicked.

## Receipts

Use `MarketplaceService:BindReceiptHandler` with `Enum.ReceiptType.DeveloperProduct` and no filter,
so it gets every product. Roblox now calls `ProcessReceipt` the legacy way. Bind it before any
player's data loads, because pending receipts arrive when a player joins.

```lua
-- Purchases.luau
local function handle(receipt): Enum.ReceiptDecision
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local product = ReceiptRules.find(Config.Products, receipt.ProductId)
	if not product then
		warn(`[float] no product {receipt.ProductId} in Config, so its receipt stays pending`)
	elseif player and Wallet.redeem(player, receipt.PurchaseId, product.money) then
		return Enum.ReceiptDecision.Processed
	end
	return Enum.ReceiptDecision.NotProcessedYet
end
```

`Wallet.redeem(player, purchaseId, money)` returns whether the purchase is saved:

1. Wait for the player's data. Return false if they leave or their money is temporary, which includes
   Studio without access to data stores, where a save only looks like it worked.
2. If `purchases` doesn't have the receipt, add it and the money together. Nothing may yield between
   the two, so that no save can have one without the other.
3. Call `Save()` until `LastSavedData.purchases` has the receipt, waiting up to 10 seconds between
   tries. Then return true.
4. If the session ends first, wait up to 10 seconds for its last save, and return whether that has the
   receipt.

| If | Then |
| --- | --- |
| The save fails | It tries again. The player already has the money for this visit |
| The server crashes before the save | Neither the money nor the receipt was saved. Roblox sends the receipt again on the next join, and the money is given then |
| The server crashes after the save | The receipt comes again and is found in `purchases`, so it is marked as done without paying twice |
| The player leaves during the save | The last save has both. It ends as in the row above |
| The same receipt arrives on two servers | Only the server with the session can give it |
| The product isn't in the list | It stays pending until a version of the game has it |

## Config

```lua
-- Things sold for Robux. The price is set in Creator Hub, not here.
export type ProductDef = {
	id: number, -- of the developer product
	name: string,
	money: number, -- what it gives, in whole dollars
}

local Products: { ProductDef } = {}
```

## Tests

`tests/receipts.luau`, with a made-up product, as the list is empty:

- a receipt is recorded once, and a second time changes nothing
- the oldest receipt goes when there are more than 100, and the newest stays
- unknown products aren't found
- every entry in `Config.Products` has its own ID and gives a whole, positive amount

## Not certain yet

- **Studio without data store access.** ProfileStore looks for "403" in the error to notice this,
  which is the code Roblox documents for it. If it doesn't notice, playtests without access would wait
  60 seconds for money. The 502 seen on 2026-12-29 was something else: the Studio MCP tools lacking a
  data store permission of their own.
- **Real receipts in Studio.** The docs don't say whether a playtest can receive a pending receipt from
  the live game. If it can, one with data store access would mark it as done and pay `PlayersStudio`
  instead. Check before the first product.
- **What Roblox does with a receipt if the handler errors.** Its docs don't say, nor whether
  `BindReceiptHandler` has a time limit. `ProcessReceipt` has none.
- **Selling outside the game.** Roblox only lists products on its own pages if receipts are
  handled correctly. Its docs mention only `ProcessReceipt` for this, so check that
  `BindReceiptHandler` counts before listing a product.

## As built

Built and playtested alone in Studio on 2026-12-29, with access to data stores:

- Money carried over between playtests.
- Stopping while building gave back what a part and a gun cost, and let go of the data.
- With a made-up server holding the data, the money loaded after 48 seconds.
- With the time limit lowered to 10 seconds, the player got temporary money and the warning, and the
  saved money didn't change.
- When another server took the data, the player was kicked at the next autosave, 5 minutes after
  loading. The other server's data was left alone.
- `Wallet.redeem`, called directly with made-up receipts: each paid once, also twice in a row, twice
  at the same time, and again in a later playtest. The receipt was in the data store each time it
  returned.

`Wallet`, `Purchases` and the real ProfileStore were also run outside Studio, on stand-ins for
Roblox's services. That covered failing saves, crashes, players leaving at any moment, and random
mixes of these. Every receipt paid exactly once.

`rojo serve` picked up the change to the project file without a restart.

Not tested yet:

- **A real purchase**, which needs a developer product. Nothing has gone through
  `BindReceiptHandler` in Roblox yet.
- **Studio with access to data stores off.**
- **A live server**: switching servers, and shutting down with several players.

Known gaps:

- **A crash, or losing the data to another server, while building** can lose what was spent on the raft,
  if a save happened after the spending. There is no last save to put the refund in.
- **Leaving while the money is still loading and rejoining the same server at once** can give temporary
  money for that visit. Nothing saved is lost.
