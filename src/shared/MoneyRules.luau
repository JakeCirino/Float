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

-- The most that a launcher of this price can earn in one round.
function MoneyRules.maxShovePay(price: number): number
	return price * Config.Money.MaxShoveShare
end

-- What moving another player's raft of this weight this many studs pays. `price` is what the
-- launcher that did it costs, and `paid` is what it already earned this round.
function MoneyRules.shovePay(weight: number, studs: number, price: number, paid: number): number
	-- Written so that NaN, from a raft that physics has lost, pays nothing.
	if not (studs >= Config.Money.MinShove and weight > 0) then
		return 0
	end
	return math.clamp(weight * studs * Config.Money.PerShove, 0, math.max(MoneyRules.maxShovePay(price) - paid, 0))
end

return MoneyRules
