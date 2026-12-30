--!strict
-- Run with: lune run tests/receipts
local Config = require("../src/shared/Config")
local ReceiptRules = require("../src/shared/ReceiptRules")

-- Made up, as nothing is for sale yet.
local products: { Config.ProductDef } = {
	{ id = 111, name = "Test Money", money = 500 },
	{ id = 222, name = "More Test Money", money = 1500 },
}
assert(ReceiptRules.find(products, 222) == products[2], "a product should be found by its ID")
assert(ReceiptRules.find(products, 333) == nil, "unknown products shouldn't be found")
assert(ReceiptRules.find({}, 111) == nil, "nothing should be found in an empty list")

local purchases: { string } = {}
assert(not ReceiptRules.has(purchases, "a"), "a new receipt shouldn't be there yet")
assert(ReceiptRules.record(purchases, "a"), "a new receipt should be recorded")
assert(ReceiptRules.has(purchases, "a"), "a recorded receipt should be found")
assert(ReceiptRules.record(purchases, "b"), "a second purchase should be recorded too")
assert(not ReceiptRules.record(purchases, "a"), "the same receipt shouldn't count twice")
assert(table.concat(purchases, " ") == "a b", "recording a receipt again should change nothing")

-- The list is saved with the player, so it can't grow forever.
local many: { string } = {}
for i = 1, 100 do
	assert(ReceiptRules.record(many, `purchase {i}`))
end
assert(#many == 100 and ReceiptRules.has(many, "purchase 1"), "100 receipts should all be kept")
assert(not ReceiptRules.record(many, "purchase 1"), "a full list should still know its oldest receipt")
assert(#many == 100 and many[1] == "purchase 1", "a receipt it knows shouldn't push out another")
assert(ReceiptRules.record(many, "purchase 101"))
assert(#many == 100, `the list should stop at 100 receipts, not {#many}`)
assert(not ReceiptRules.has(many, "purchase 1"), "the oldest receipt should go first")
assert(many[1] == "purchase 2" and many[100] == "purchase 101", "the rest should stay, with the newest last")

-- Two entries with one ID would give whichever comes first, whatever the player paid for.
local seen: { [number]: boolean } = {}
for _, def in Config.Products do
	assert(not seen[def.id], `{def.name}: another product has the ID {def.id}`)
	seen[def.id] = true
	assert(def.money > 0 and def.money % 1 == 0, `{def.name}: has to give a whole, positive amount`)
end

print("receipts: OK")
