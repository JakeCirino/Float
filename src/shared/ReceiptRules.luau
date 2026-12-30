--!strict
-- The rules of receipts that don't need Roblox: what a product is, and giving each purchase
-- only once.

local Config = require("./Config")

-- Roblox only sends a receipt again if it didn't hear that it was done, so old ones can go.
local MAX_PURCHASES = 100

local ReceiptRules = {}

-- Returns the product with this ID, or nil if the game doesn't have it.
function ReceiptRules.find(products: { Config.ProductDef }, productId: number): Config.ProductDef?
	for _, product in products do
		if product.id == productId then
			return product
		end
	end
	return nil
end

-- Whether a purchase is in the list. The oldest comes first.
function ReceiptRules.has(purchases: { string }, purchaseId: string): boolean
	return table.find(purchases, purchaseId) ~= nil
end

-- Adds a purchase to the list. Returns false if it was there already, so it must not be given
-- again. This must never yield, or a save could have the receipt without what it paid for.
function ReceiptRules.record(purchases: { string }, purchaseId: string): boolean
	if ReceiptRules.has(purchases, purchaseId) then
		return false
	end
	table.insert(purchases, purchaseId)
	while #purchases > MAX_PURCHASES do
		table.remove(purchases, 1)
	end
	return true
end

return ReceiptRules
