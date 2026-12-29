--!strict
-- The rules of money that don't need Roblox. The server decides with these, and the
-- client uses them to show what a player can buy.

local Config = require("./Config")

local MoneyRules = {}

-- Returns why something can't be bought, or nil if it can. `spent` is what the player
-- already paid this round.
function MoneyRules.problem(price: number, money: number, spent: number): string?
	if price > money then
		return `You need ${price - money} more`
	elseif spent + price > Config.Money.MaxSpend then
		return `That's over the ${Config.Money.MaxSpend} limit for one round`
	end
	return nil
end

-- Splits an amount into whole dollars to pay out and what is left for next time.
function MoneyRules.split(amount: number): (number, number)
	-- Adding up fractions can end just short of a whole dollar.
	local whole = math.floor(amount + 1e-6)
	return whole, amount - whole
end

-- The most that a weapon that moves rafts can earn in one round, if every shot it has pays.
function MoneyRules.mostShovePay(def: Config.GunDef): number
	return (def.pay or 0) * (def.magazine + def.spare)
end

return MoneyRules
