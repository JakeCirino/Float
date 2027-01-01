--!strict
-- Runs the game: lobby, build, flood, and back to the lobby.
--
-- Everyone who has loaded when the build phase starts gets a room and plays. Anyone
-- who joins later, or dies in the flood, waits in the lobby for the next round.
-- Clients read what is going on from the attributes on Shared.RoundState. A player's
-- InRound attribute is true while they are alive in the flood.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Balls = require(script.Parent.Balls)
local Characters = require(script.Parent.Characters)
local Flood = require(script.Parent.Flood)
local Harpoons = require(script.Parent.Harpoons)
local RaftBuilder = require(script.Parent.RaftBuilder)
local RaftTests = require(script.Parent.RaftTests)
local RoomDoors = require(script.Parent.RoomDoors)
local RoundRules = require(ReplicatedStorage.Shared.RoundRules)
local Wallet = require(script.Parent.Wallet)

local state = ReplicatedStorage.Shared.RoundState

-- What players would notice is in Config.Round. These only keep the loop working.
local TICK = 0.1 -- seconds between checks of who the water hurts
local BOARD_SECONDS = 5 -- longest wait for characters to load before the flood starts without them

type Rooms = { [Player]: BasePart } -- the build area each player was given

local Rounds = {}

-- Sets what clients show. Without `seconds` there is no countdown.
local function setPhase(phase: string, seconds: number?)
	state:SetAttribute("EndsAt", if seconds then workspace:GetServerTimeNow() + seconds else nil)
	state:SetAttribute("Phase", phase)
end

local function getReadyPlayers(): { Player }
	local ready = {}
	for _, player in Players:GetPlayers() do
		if player.Presence == Enum.PlayerPresence.Connected and Wallet.isLoaded(player) then
			table.insert(ready, player)
		end
	end
	return ready
end

-- Waits up to `seconds`, or until `isDone` says to stop.
local function waitUntil(seconds: number, isDone: () -> boolean)
	local deadline = os.clock() + seconds
	while os.clock() < deadline and not isDone() do
		task.wait(TICK)
	end
end

-- Waits for enough players and counts down, starting over if too many of them leave.
local function runLobby()
	local function isShort(): boolean
		return #getReadyPlayers() < Config.Round.MinPlayers
	end
	repeat
		while isShort() do
			setPhase("Lobby")
			task.wait(0.5)
		end
		setPhase("Lobby", Config.Round.LobbySeconds)
		waitUntil(Config.Round.LobbySeconds, isShort)
	until not isShort()
end

-- Roblox puts new characters in the lobby. Whoever gets one during the build phase goes back to
-- their room instead.
local function returnToRoom(player: Player, character: Model)
	while character.Parent == nil and player.Character == character do
		task.wait()
	end
	task.wait() -- it is moved to the lobby right after it appears
	if player.Character == character then
		RaftBuilder.enterRoom(player)
	end
end

local function isEveryoneReady(rooms: Rooms): boolean
	for player in rooms do
		if player.Parent and not RaftBuilder.isReady(player) then
			return false
		end
	end
	return true
end

local function isAnyoneLeft(rooms: Rooms): boolean
	for player in rooms do
		if player.Parent then
			return true
		end
	end
	return false
end

-- Returns the room of everyone who is playing this round.
local function runBuild(): Rooms
	local rooms: Rooms = {}
	local respawns: { RBXScriptConnection } = {}
	setPhase("Build", Config.Round.BuildSeconds)
	for _, player in Players:GetPlayers() do
		Wallet.startRound(player)
	end
	for _, player in getReadyPlayers() do
		local area = RaftBuilder.begin(player)
		if not area then
			warn(`[float] no room left for {player.Name}`)
			continue
		end
		rooms[player] = area
		Wallet.earn(player, Config.Money.PerRound)
		RoomDoors.setOwner(area, player)
		RaftTests.setOwner(area, player)
		RaftBuilder.setBuilding(player, true)
		table.insert(respawns, player.CharacterAdded:Connect(function(character)
			returnToRoom(player, character)
		end))
	end

	-- Once everyone is ready the end moves closer, and stays there if someone changes their mind.
	local endsAt = state:GetAttribute("EndsAt") :: number
	local hurried = false
	while workspace:GetServerTimeNow() < endsAt and isAnyoneLeft(rooms) do
		if not hurried and isEveryoneReady(rooms) then
			hurried = true
			endsAt = RoundRules.readyDeadline(endsAt, workspace:GetServerTimeNow())
			state:SetAttribute("EndsAt", endsAt)
		end
		task.wait(TICK)
	end
	for _, connection in respawns do
		connection:Disconnect()
	end
	return rooms
end

-- Puts everyone on top of their raft, or on their empty build area. Returns the ones
-- who made it.
local function boardRafts(rooms: Rooms): { [Player]: true }
	local alive: { [Player]: true } = {}
	local waiting = 0
	for player, area in rooms do
		if player.Parent then
			RaftTests.finish(player)
			RaftBuilder.finish(player)
			waiting += 1
			task.spawn(function()
				local spot = RaftBuilder.findDeck(player) or area.Position + Vector3.yAxis * area.Size.Y / 2
				Characters.standAt(player, spot, area.CFrame.LookVector)
				if Characters.getLivingHumanoid(player) then
					alive[player] = true
					player:SetAttribute("InRound", true)
				end
				waiting -= 1
			end)
		end
	end
	waitUntil(BOARD_SECONDS, function()
		return waiting == 0
	end)
	return alive
end

local function getFeet(humanoid: Humanoid): Vector3
	local root = humanoid.RootPart :: BasePart
	local legs = if humanoid.RigType == Enum.HumanoidRigType.R6 then 2 else humanoid.HipHeight
	return root.Position - Vector3.yAxis * (root.Size.Y / 2 + legs)
end

-- Raises the water until time runs out or the round is decided, taking out of
-- `alive` whoever dies or leaves. Returns how it ended.
local function runFlood(alive: { [Player]: true }): string
	local function getNames(): { string }
		local names = {}
		for player in alive do
			table.insert(names, player.DisplayName)
		end
		return names
	end

	setPhase("Flood", Config.Round.FloodSeconds)
	local started = #getNames()
	local startTime = os.clock()
	local elapsed, sinceCheck = 0, 0
	while elapsed < Config.Round.FloodSeconds and not RoundRules.isDecided(started, #getNames()) do
		-- Every frame, so that rafts rise smoothly. Flood decides how often to redraw
		-- the water.
		sinceCheck += task.wait()
		elapsed = os.clock() - startTime
		Flood.setHeight(RoundRules.waterHeight(elapsed, Flood.depth))
		if sinceCheck < TICK then
			continue
		end
		for player in alive do
			local humanoid = Characters.getLivingHumanoid(player)
			if humanoid and Flood.getDepthAt(getFeet(humanoid)) > Config.Round.WetDepth then
				humanoid:TakeDamage(Config.Round.WaterDamage * sinceCheck)
			end
			if not humanoid or humanoid.Health <= 0 or not player.Parent then
				alive[player] = nil
				player:SetAttribute("InRound", nil)
			else
				Wallet.earn(player, Config.Money.PerSecond * sinceCheck, "Survival")
			end
		end
		sinceCheck = 0
	end
	local winner = next(alive)
	if winner and RoundRules.isWon(started, #getNames()) then
		Wallet.earn(winner, Config.Money.Win)
	end
	return RoundRules.describeResult(started, getNames())
end

local function cleanUp(rooms: Rooms, alive: { [Player]: true })
	Balls.clear()
	Harpoons.clear()
	for player in rooms do
		RaftBuilder.reset(player)
		player:SetAttribute("InRound", nil)
	end
	Flood.drain()
	-- A new character starts in the lobby with full health. Whoever died gets one
	-- on their own.
	for player in alive do
		if player.Parent then
			task.spawn(function()
				player:LoadCharacterAsync()
			end)
		end
	end
end

-- With rounds off, pays players as the flood would, so that it can be tried on the example
-- rafts. Only in Studio, or players could collect real money for doing nothing.
local function runPractice()
	for _, raft in workspace.Rafts:GetChildren() do
		if raft:IsA("Model") and not raft:GetAttribute("OwnerId") then
			raft:SetAttribute("OwnerId", 0) -- nobody's, but hitting rafts without an owner pays nothing
		end
	end
	while true do
		task.wait(1)
		for _, player in Players:GetPlayers() do
			if Characters.getLivingHumanoid(player) then
				Wallet.earn(player, Config.Money.PerSecond, "Survival")
			end
		end
	end
end

function Rounds.start()
	Flood.drain() -- in case the place was saved with water in the arena
	if not Config.Round.Enabled then
		warn("[float] rounds are off: see Round.Enabled in Config")
		local function join(player: Player)
			player:SetAttribute("InRound", true)
		end
		Players.PlayerAdded:Connect(join)
		for _, player in Players:GetPlayers() do
			join(player)
		end
		if RunService:IsStudio() then
			task.spawn(runPractice)
		end
		return
	end
	task.spawn(function()
		while true do
			runLobby()
			state:SetAttribute("Result", nil)
			local rooms = runBuild()
			local alive = boardRafts(rooms)
			local result = runFlood(alive)
			cleanUp(rooms, alive)
			state:SetAttribute("Result", result)
		end
	end)
end

return Rounds
