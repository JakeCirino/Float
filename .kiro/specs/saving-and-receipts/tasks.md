# Saving and receipts tasks

Steps to build [design.md](design.md), in order.

## 1. Saving

- [x] Add `vendor/ProfileStore.luau` and `vendor/ProfileStore.LICENSE` from the commit in the design,
      and check the SHA-256
- [x] Map it to `ServerScriptService.ProfileStore` in `default.project.json`, and check that
      `rojo build` works
- [x] Move `Wallet.luau` onto a profile: loading, temporary money, `beforeLastSave`, `leave` and
      `OnSessionEnd`. Remove the old saving code and `waitForSaves`
- [x] Update `Main.server.luau`: connect the refund before anyone joins, and remove `BindToClose`

Check in Studio, with access to data stores on:

- [x] Earn money, stop, and play again: the money is the same
- [x] With rounds on and a long build phase, buy parts and a gun, then stop before Finish: all of
      the money is back
- [x] Put another server's session on your own `PlayersStudio` key (`MetaData.ActiveSession` with a
      made-up job ID, and `LastUpdate` set to now), then play: the money loads after about 45
      seconds
- [x] The same with the time limit lowered to 10 seconds: temporary money and the warning, and
      the saved money hasn't changed
- [x] Change the session on the key during a playtest: you are kicked at the next autosave, within 5
      minutes
- [ ] With access to data stores off: the warning shows, and it doesn't take 60 seconds

## 2. Receipts

- [x] Add `ProductDef` and an empty `Products` to `Config.luau`
- [x] Add `ReceiptRules.luau` and `tests/receipts.luau`
- [x] Add `Wallet.redeem`
- [x] Add `Purchases.luau`, and start it in `Main.server.luau` before anyone joins
- [x] Run every test in `tests/`, and `rojo build`

Checking this in the game needs one developer product. **Ask the owner first**, as it is created on
their account. Purchases in Studio are mocked. Its entry in `Config.Products` is a test value: don't
commit it.

- [ ] Buy it: the money comes once, and the receipt is in `purchases`
- [ ] Buy it again: the money comes again, with a second receipt
- [ ] Return `NotProcessedYet` after saving, buy it, then rejoin with that change undone: it is
      marked as done and pays nothing more. Studio may not send receipts again. If so, check this
      on a private live server
- [ ] Take the entry out and buy it: a warning, and no money
- [ ] Take the test product off sale, and check that `Config.Products` is empty

## 3. Docs

- [x] `CLAUDE.md`: add `vendor/`, `Purchases.luau` and where player data is kept to the code layout.
      Add what to sell for Robux to "Not decided yet"
- [x] `weapon-shop`: replace the Saving sections with a link to this spec
- [x] Add an "As built" section to [design.md](design.md), with what is still untested

## 4. Before the first public release

- [ ] Check that the live `Wallets` store is still empty: see Data in the design
- [ ] On a private live server: switch servers quickly, and shut a server down while building. The
      money is right both times
- [ ] Register `User_{UserId}` in Creator Hub, under Data Stores Manager > RTBF Deletion
