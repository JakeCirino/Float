--!strict
-- Runs the game: lobby, build, flood, and back to the lobby.
--
-- Everyone who has loaded when the build phase starts gets a room and plays. Anyone
-- who joins later, or dies in the flood, waits in the lobby for the next round.
-- Clients read what is going on from the attributes on Shared.RoundState.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flood = require(script.Parent.Flood)
local RaftBuilder = require(script.Parent.RaftBuilder)
local RoundRules = require(ReplicatedStorage.Shared.RoundRules)

local state = ReplicatedStorage.Shared.RoundState

local TICK = 0.1 -- seconds between checks of who the water hurts
local STANDING_HEIGHT = 4 -- studs from the ground to the middle of a tall avatar, and a little over
local ROOM_CORNER = Vector3.new(-14, 0, -14) -- from the middle of a build area to a spot beside it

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
		if player.Presence == Enum.PlayerPresence.Connected then
			table.insert(ready, player)
		end
	end
	return ready
end

local function getLivingHumanoid(player: Player): Humanoid?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return if humanoid and humanoid.Health > 0 and humanoid.RootPart then humanoid else nil
end

-- Stands the player on a spot, giving them a new character if they need one.
local function standAt(player: Player, spot: Vector3, facing: Vector3)
	if not getLivingHumanoid(player) and player.Parent then
		player:LoadCharacterAsync()
	end
	if player.Character then
		local position = spot + Vector3.yAxis * STANDING_HEIGHT
		player.Character:PivotTo(CFrame.lookAlong(position, facing))
	end
end

-- Waits up to `seconds`, or until `isDone` says to stop.
local function waitUntil(seconds: number, isDone: () -> boolean)
	local deadline = os.clock() + seconds
	while os.clock() < deadline and not isDone() do
		task.wait(TICK)
	end
end

local function runLobby()
	while #getReadyPlayers() == 0 do
		setPhase("Lobby")
		task.wait(0.5)
	end
	setPhase("Lobby", Config.Round.LobbySeconds)
	task.wait(Config.Round.LobbySeconds)
end

-- Returns the room of everyone who is playing this round.
local function runBuild(): Rooms
	local rooms: Rooms = {}
	setPhase("Build", Config.Round.BuildSeconds)
	for _, player in getReadyPlayers() do
		local area = RaftBuilder.begin(player)
		if not area then
			warn(`[float] no room left for {player.Name}`)
			continue
		end
		rooms[player] = area
		local spot = area.CFrame * ROOM_CORNER
		task.spawn(standAt, player, spot, (area.Position - spot) * Vector3.new(1, 0, 1))
	end

	waitUntil(Config.Round.BuildSeconds, function()
		for player in rooms do
			if player.Parent and not RaftBuilder.isFinished(player) then
				return false
			end
		end
		return true
	end)
	return rooms
end

-- Puts everyone on top of their raft, or on their empty build area. Returns the ones
-- who made it.
local function boardRafts(rooms: Rooms): { [Player]: true }
	local alive: { [Player]: true } = {}
	local waiting = 0
	for player, area in rooms do
		if player.Parent then
			RaftBuilder.finish(player)
			waiting += 1
			task.spawn(function()
				local spot = RaftBuilder.findDeck(player) or area.Position + Vector3.yAxis * area.Size.Y / 2
				-- Loading a character fails if the player leaves meanwhile.
				pcall(standAt, player, spot, area.CFrame.LookVector)
				if getLivingHumanoid(player) then
					alive[player] = true
				end
				waiting -= 1
			end)
		end
	end
	waitUntil(5, function()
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
		-- The water moves every frame. In bigger, rarer steps it looks jerky, and each
		-- step kicks light rafts into the air.
		sinceCheck += task.wait()
		elapsed = os.clock() - startTime
		Flood.setHeight(RoundRules.waterHeight(elapsed, Flood.depth))
		if sinceCheck < TICK then
			continue
		end
		for player in alive do
			local humanoid = getLivingHumanoid(player)
			if humanoid and Flood.getDepthAt(getFeet(humanoid)) > Config.Round.WetDepth then
				humanoid:TakeDamage(Config.Round.WaterDamage * sinceCheck)
			end
			if not humanoid or humanoid.Health <= 0 or not player.Parent then
				alive[player] = nil
			end
		end
		sinceCheck = 0
	end
	return RoundRules.describeResult(started, getNames())
end

local function cleanUp(rooms: Rooms, alive: { [Player]: true })
	for player in rooms do
		RaftBuilder.reset(player)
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

function Rounds.start()
	Flood.drain() -- in case the place was saved with water in the arena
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
