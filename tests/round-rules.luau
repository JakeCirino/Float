--!strict
-- Run with: lune run tests/round-rules
local Config = require("../src/shared/Config")
local RoundRules = require("../src/shared/RoundRules")

local Round = Config.Round
assert(Round.RiseSeconds > 0 and Round.RiseSeconds < Round.FloodSeconds, "the water should finish rising before the round ends")
assert(Round.WaterDamage > 0, "water should hurt")
assert(Round.MinPlayers >= 1, "a round needs someone in it")
assert(Round.LobbySeconds > 0 and Round.BuildSeconds > 0, "every phase should last a while")
assert(Round.AllReadySeconds > 0 and Round.AllReadySeconds < Round.BuildSeconds, "being ready should save time")
assert(Config.Build.ToggleInterval > 0, "buttons can't be spammed")

assert(RoundRules.readyDeadline(1000, 900) == 900 + Round.AllReadySeconds, "everyone being ready should shorten the build phase")
assert(RoundRules.readyDeadline(1000, 1000 - Round.AllReadySeconds / 2) == 1000, "being ready should never add time")
assert(RoundRules.readyDeadline(1000, 1000 - Round.AllReadySeconds) == 1000, "being ready right on time changes nothing")

assert(RoundRules.waterHeight(0, 28) == 0, "the flood should start dry")
assert(RoundRules.waterHeight(Round.RiseSeconds / 2, 28) == 14, "water should rise at a steady rate")
assert(RoundRules.waterHeight(Round.RiseSeconds * 3, 28) == 28, "water should stop at full depth")

assert(not RoundRules.isDecided(1, 1), "a solo round should keep going")
assert(RoundRules.isDecided(1, 0), "a solo round should end when the player dies")
assert(not RoundRules.isDecided(3, 2), "two players left should keep fighting")
assert(RoundRules.isDecided(3, 1), "the last one alive should win")
assert(RoundRules.isDecided(3, 0), "a round with nobody left should end")

assert(RoundRules.isWon(3, 1), "the last one alive should win")
assert(not RoundRules.isWon(1, 1), "nobody should win alone")
assert(not RoundRules.isWon(3, 2) and not RoundRules.isWon(3, 0), "only one player can win")

assert(RoundRules.describeResult(3, { "Ana" }) == "Ana wins!")
assert(RoundRules.describeResult(1, { "Ana" }) == "Ana survived")
assert(RoundRules.describeResult(3, { "Ana", "Bo" }) == "Time's up: 2 players survived")
assert(RoundRules.describeResult(3, {}) == "Nobody survived")

print("round-rules: OK")
