--!strict
-- Run with: lune run tests/money
local Config = require("../src/shared/Config")
local MoneyRules = require("../src/shared/MoneyRules")

local Money = Config.Money

assert(MoneyRules.problem(100, 100, 0) == nil, "players should be able to spend their last dollar")
assert(MoneyRules.problem(100, 60, 0) == "You need $40 more")
assert(MoneyRules.problem(100, 9999, Money.MaxSpend - 100) == nil, "players should be able to reach the limit")
assert(MoneyRules.problem(100, 9999, Money.MaxSpend - 99) ~= nil, "saved money shouldn't get past the limit")

-- Paid in small bits, such as every tick of the flood, it should come to the same.
local paid, rest = 0, 0
for _ = 1, 250 do
	local whole
	whole, rest = MoneyRules.split(rest + Money.PerSecond * 0.1)
	paid += whole
end
assert(paid == 25 * Money.PerSecond, `25 seconds should pay {25 * Money.PerSecond}, not {paid}`)

-- Or two friends could make money by shooting each other's rafts.
local cheapestPart = math.huge
for _, def in Config.RaftParts do
	assert(def.health * Money.PerHealth < def.price, `{def.id}: destroying it pays more than it costs`)
	cheapestPart = math.min(cheapestPart, def.price)
end

-- The cheapest example raft in the place costs 130.
assert(Money.PerRound >= 130 + Config.Guns[1].price, "a broke player should still get a raft and a gun")
assert(Money.Start + Money.PerRound <= Money.MaxSpend, "new players should be able to spend all they have")
for _, def in Config.Guns do
	assert(def.price + cheapestPart <= Money.MaxSpend, `{def.id}: over the limit with even the smallest raft`)
end

-- Shoving pays by distance, but never past the limit.
assert(MoneyRules.shovePay(Money.MinShove * 0.99, 0) == 0, "rocking on the spot shouldn't pay")
assert(MoneyRules.shovePay(10, 0) == 10 * Money.PerStud)
assert(MoneyRules.shovePay(10, Money.MaxShovePay - 5) == 5, "only what is left of the limit should be paid")
assert(MoneyRules.shovePay(10, Money.MaxShovePay) == 0 and MoneyRules.shovePay(1e9, 0) == Money.MaxShovePay)
assert(MoneyRules.shovePay(0 / 0, 0) == 0, "a raft that physics lost shouldn't pay")
-- Or two friends could make money by shoving each other's rafts.
for _, def in Config.Guns do
	assert(not def.ball or def.price > Money.MaxShovePay, `{def.id}: shoving pays more than it costs`)
end

print("money: OK")
