--!strict
-- Receives receipts for things bought with Robux, and gives players what they paid for.
--
-- Roblox keeps a receipt pending and sends it again until it hears Processed, so that is only
-- said once the purchase is known to be saved. See .kiro/specs/saving-and-receipts.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ReceiptRules = require(ReplicatedStorage.Shared.ReceiptRules)
local Wallet = require(script.Parent.Wallet)

-- The fields used here. Roblox sends more.
type Receipt = {
	PurchaseId: string,
	PlayerId: number,
	ProductId: number,
}

local Purchases = {}

local function handle(receipt: Receipt): Enum.ReceiptDecision
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local product = ReceiptRules.find(Config.Products, receipt.ProductId)
	if not product then
		warn(`[float] no product {receipt.ProductId} in Config, so its receipt stays pending`)
	elseif player and Wallet.redeem(player, receipt.PurchaseId, product.money) then
		return Enum.ReceiptDecision.Processed
	end
	return Enum.ReceiptDecision.NotProcessedYet
end

-- Call this before any player's data loads, as pending receipts arrive when a player joins.
function Purchases.start()
	-- Without a list of products to filter by, it gets the receipts of all of them. Any that
	-- nothing handles would be marked as done.
	MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handle)
end

return Purchases
