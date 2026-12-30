# Saving and receipts

Saving player data with ProfileStore, and handling receipts for things bought with Robux. How it
works inside is in [design.md](design.md), and the steps to build it are in [tasks.md](tasks.md).
Status: built on 2026-12-29. What is still untested is in
[design.md](design.md#as-built).

Decided on 2026-12-29:

- **ProfileStore replaces our own saving code** in `Wallet.luau`, because the game will sell things.
- **Receipts are handled from the start**, for developer products (things that can be bought more
  than once).
- **There are no products yet.** The list is empty, and nothing in the game offers a purchase.

## What changes for players

Nothing they would notice in a normal visit. Money works as it does now, but moving quickly
between servers can no longer show or spend an old balance.

## Saving

1. Money is still there when a player comes back, on any server.
2. Only one server can use a player's data at a time. A new server waits for the old one to save.
   If the old one crashed, that can take about 45 seconds. The player waits in the lobby, and rounds
   start without them.
3. If the data can't be loaded within 60 seconds, the player gets a new player's money for that visit,
   is told so, and nothing is saved over their real money. This is how it works today, with a
   longer wait.
4. If another server takes over a player's data while they are still playing, they are kicked with a
   message asking them to rejoin. Nothing they did from then on could be saved.
5. A player who leaves before their raft is finished gets back what they spent on it, also when the
   server shuts down.
6. A server crash loses at most the last 5 minutes of earnings. Today it is 3.

## Receipts

1. A product that was paid for is given exactly once. That has to hold when a save fails, the
   server crashes, the player leaves right after paying, or Roblox sends the same receipt again.
2. Roblox is told that a purchase is done only once the product and its receipt are both saved.
3. Someone playing with temporary money gets nothing for a receipt during that visit. It stays
   pending and is handled the next time they join.
4. A receipt for a product that isn't in the list stays pending and logs a warning. Without this,
   Roblox would mark it as delivered and the player would have paid for nothing.
5. A product that gives money can be added with one entry in `Config.luau`. Money is the only thing
   a product can give for now, because it is the only thing the game saves.

## Not included

- A shop, purchase prompts, or showing a purchase on screen
- Game passes. They have no receipts, only a check of whether the player owns one
- Products that give anything other than money

## To decide before the first product

- **What to sell.** Selling money lets a new player spend $2000 in their first round instead of
  $800, which is 2.5 times as much. The spending limit stops it from going further than that.
  Cosmetics would avoid it, but the game has none yet.
