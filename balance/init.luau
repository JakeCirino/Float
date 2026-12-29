--!strict
-- Plays the game with bots to see what its numbers do. It uses the config and the rules in
-- src/shared, so it always tests the game as it is now. How it works and how far to trust it is in
-- .kiro/specs/balance-simulator/design.md.
--
--   lune run balance                                  every report
--   lune run balance guns                             one of: income guns parts armor rounds economy
--   lune run balance guns --set Money.PerHealth=0.1   before and after a change, without making it
--   lune run balance rounds --set Guns.AK47.price=300 --set RaftParts.DockFloat.health=90
--
--   --rounds 300    rounds to play for each number; more is slower and steadier
--   --players 12    in a round
--   --money 800     that everyone can spend in a round; 800 is a new player's first

local process = require("@lune/process")
local serde = require("@lune/serde")
local task = require("@lune/task")

local Assume = require("@self/Assumptions")
local Config = require("./src/shared/Config") -- from init.luau, ./ is the folder that balance is in
local Place = require("@self/Place")
local Report = require("@self/Report")

local WORKER = "--worker" -- for the processes that this starts: print the tables as JSON
local AT_ONCE = 6 -- processes

local ORDER = { "income", "guns", "parts", "armor", "rounds", "economy" }
local reports: { [string]: (Report.Options) -> { Report.Table } } = {
	income = require("@self/reports/income"),
	guns = require("@self/reports/guns"),
	parts = require("@self/reports/parts"),
	armor = require("@self/reports/armor"),
	rounds = require("@self/reports/rounds"),
	economy = require("@self/reports/economy"),
}

local function fail(problem: string): never
	print(problem .. "\n\nHow to use it is at the top of balance/init.luau.")
	process.exit(1)
	error(problem)
end

-- Changes one number in the config, such as Guns.AK47.price or Assume.Skills.Low.aim.
local function set(change: string)
	local path, text = change:match("^([%w%.]+)=(.+)$")
	if not path then
		fail(`"{change}" should look like Money.PerHealth=0.1`)
	end
	local value: any = if text == "true" then true elseif text == "false" then false else tonumber(text)
	local names = (path :: string):split(".")
	local holder: any = Config
	if names[1] == "Assume" then
		holder = Assume
		table.remove(names, 1)
	end
	for i, name in names do
		local key: any = tonumber(name) or name
		if typeof(holder) == "table" and holder[key] == nil then
			for index, entry in holder do -- guns and parts are lists, so find them by id
				if typeof(entry) == "table" and entry.id == name then
					key = index
				end
			end
		end
		local found = if typeof(holder) == "table" then holder[key] else nil
		if found == nil then
			fail(`There is no {name} in "{path}"`)
		elseif i < #names then
			holder = found
		elseif typeof(found) ~= typeof(value) then
			fail(`{path} is {if typeof(found) == "table" then "a group of values" else tostring(found)}, so it can't be "{text}"`)
		else
			holder[key] = value
		end
	end
end

local options: Report.Options = { rounds = 300, players = 12, money = Config.Money.Start + Config.Money.PerRound }
local chosen: { string }, changes: { string } = {}, {}
local isWorker = false
local args = process.args
local at = 1
while args[at] do
	local arg, value = args[at], args[at + 1]
	if arg == "--set" and value then
		table.insert(changes, value)
		at += 1
	elseif arg:sub(1, 2) == "--" and (options :: any)[arg:sub(3)] and tonumber(value) then
		(options :: any)[arg:sub(3)] = tonumber(value)
		at += 1
	elseif arg == WORKER then
		isWorker = true
	elseif reports[arg] then
		table.insert(chosen, arg)
	else
		fail(`Can't read "{arg}"`)
	end
	at += 1
end
if options.players < 2 or options.players > #Place.Rooms or options.players % 1 ~= 0 then
	fail(`--players has to be from 2 to {#Place.Rooms}`)
elseif options.rounds < 30 or options.rounds % 1 ~= 0 then
	fail("--rounds has to be at least 30")
end
for _, change in changes do
	set(change)
end

if isWorker then
	print(serde.encode("json", reports[chosen[1]](options)))
	return
end

-- Every report runs in a process of its own, twice if something changed, so that they can all
-- use another processor.
local jobs: { () -> () } = {}
local function start(name: string, changed: boolean): { tables: { Report.Table }? }
	local job: { tables: { Report.Table }? } = {}
	table.insert(jobs, function()
		local params = { "run", "balance", name, WORKER }
		for key, value in options :: any do
			table.insert(params, `--{key}`)
			table.insert(params, tostring(value))
		end
		for _, change in if changed then changes else {} do
			table.insert(params, "--set")
			table.insert(params, change)
		end
		local result = process.exec("lune", params)
		if not result.ok then
			print(`The {name} report failed:\n{result.stderr}{result.stdout}`)
			process.exit(1)
		end
		job.tables = serde.decode("json", result.stdout)
	end)
	return job
end

local names = if #chosen > 0 then chosen else ORDER
local after, before = {}, {}
for i, name in names do
	after[i] = start(name, true)
	before[i] = if #changes > 0 then start(name, false) else {}
end
for _ = 1, AT_ONCE do
	task.spawn(function()
		while #jobs > 0 do
			(table.remove(jobs, 1) :: () -> ())()
		end
	end)
end

for i in names do
	while not after[i].tables or (#changes > 0 and not before[i].tables) do
		task.wait(0.05)
	end
	for j, result in after[i].tables :: { Report.Table } do
		local old = before[i].tables
		Report.print(result, old and old[j])
	end
end
if #changes > 0 then
	print(`\nBefore → after {table.concat(changes, ", ")}. Nothing was saved: to keep it, change src/shared/Config.luau.`)
end
