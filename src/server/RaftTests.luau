--!strict
-- Lets players try their raft in the pool under their room during the build phase.
--
-- A test lets the raft go as the flood would, and turns the floor over the pool off: the pad and
-- the pool's Lid. Nothing in the arena moves. Afterwards every part goes back to where it was
-- built, so nothing that happens in a test matters. In an arena without pools none of this does
-- anything.
--
-- The raft's Testing attribute says whether it is in the pool. Rafts in rooms without one don't
-- have it, so clients know not to show the button.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Arena = require(ReplicatedStorage.Shared.Arena)
local Characters = require(script.Parent.Characters)
local RaftBuilder = require(script.Parent.RaftBuilder)

local remotes = ReplicatedStorage.Shared.Remotes

local EDGE_DISTANCE = 2 -- studs from the edge of the pool to where people are put
local RECHECK_SECONDS = 0.5 -- until whoever fell in while the floor was closing is put out too

type Room = { area: BasePart, lid: BasePart, raft: Model }
type Test = {
	room: Room,
	connections: { RBXScriptConnection },
	shown: { [any]: number }, -- how transparent everything that was hidden used to be
}
local rooms: { [Player]: Room } = {}
local tests: { [Player]: Test } = {}

local RaftTests = {}

local function openPool(room: Room): { [any]: number }
	local shown: { [any]: number } = {}
	for _, floor in { room.area, room.lid } do
		floor.CanCollide = false
		shown[floor] = floor.Transparency
		for _, child in floor:GetChildren() do
			if child:IsA("Decal") then
				shown[child] = child.Transparency
			end
		end
	end
	for thing in shown do
		thing.Transparency = 1
	end
	return shown
end

local function closePool(room: Room, shown: { [any]: number })
	room.area.CanCollide = true
	room.lid.CanCollide = true
	for thing, transparency in shown do
		thing.Transparency = transparency
	end
end

-- Moves everyone who is over the pool or in it to the nearest floor beside it. With
-- `underOnly`, just those who would be shut in.
local function clearPool(lid: BasePart, underOnly: boolean)
	local half = lid.Size / 2
	for _, player in Players:GetPlayers() do
		local humanoid = Characters.getLivingHumanoid(player)
		if not humanoid then
			continue
		end
		local at = lid.CFrame:PointToObjectSpace((humanoid.RootPart :: BasePart).Position)
		local gapX, gapZ = half.X - math.abs(at.X), half.Z - math.abs(at.Z)
		if gapX <= 0 or gapZ <= 0 or (underOnly and at.Y > 0) then
			continue
		end
		local out = if gapX < gapZ then Vector3.xAxis * math.sign(at.X) else Vector3.zAxis * math.sign(at.Z)
		if out == Vector3.zero then
			out = Vector3.zAxis -- right in the middle
		end
		local along = Vector3.new(at.X, 0, at.Z) * (Vector3.one - out:Abs())
		local spot = along + out * (half + Vector3.one * EDGE_DISTANCE) + Vector3.yAxis * half.Y
		Characters.standAt(player, lid.CFrame * spot, lid.CFrame:VectorToWorldSpace(-out))
	end
end

-- Takes everyone out and closes the pool. The raft has to be out of it, or gone.
local function endTest(player: Player)
	local test = tests[player]
	tests[player] = nil
	for _, connection in test.connections do
		connection:Disconnect()
	end
	local room = test.room
	closePool(room, test.shown)
	clearPool(room.lid, false)
	-- The server is a little behind on where players are.
	task.delay(RECHECK_SECONDS, function()
		if room.lid.CanCollide then
			clearPool(room.lid, true)
		end
	end)
end

local function stop(player: Player)
	local test = tests[player]
	if test then
		RaftBuilder.restore(player)
		endTest(player)
		test.room.raft:SetAttribute("Testing", false)
	end
end

local function stopAndBuild(player: Player)
	if tests[player] then
		stop(player)
		RaftBuilder.setBuilding(player, true)
	end
end

local function start(player: Player)
	local room = rooms[player]
	local humanoid = Characters.getLivingHumanoid(player)
	if not room or tests[player] or not humanoid then
		return
	end
	-- While the raft is still in one piece and standing still.
	local deck = RaftBuilder.findDeck(player) or room.area.Position
	if not RaftBuilder.float(player) then
		return
	end
	RaftBuilder.setBuilding(player, false)
	room.raft:SetAttribute("Ready", false)
	room.raft:SetAttribute("Testing", true)
	tests[player] = {
		room = room,
		shown = openPool(room),
		connections = {
			humanoid.Died:Connect(function()
				stopAndBuild(player)
			end),
			player.CharacterRemoving:Connect(function()
				stopAndBuild(player)
			end),
		},
	}
	Characters.standAt(player, deck, room.area.CFrame.LookVector)
end

-- Lets a player who has just got a raft in this room test it, if there is a pool.
function RaftTests.setOwner(area: BasePart, player: Player)
	local raft = RaftBuilder.getRaft(player)
	local pool = Arena.findFor(area, "RoomPool")
	if not raft or not pool then
		return
	end
	local room: Room = { area = area, lid = (pool :: any).Lid, raft = raft }
	rooms[player] = room
	raft:SetAttribute("Testing", false)
	raft.Destroying:Connect(function()
		if rooms[player] == room then
			rooms[player] = nil
			if tests[player] then
				endTest(player)
			end
		end
	end)
end

-- Ends the player's test, if they are in one, for the flood. Otherwise the editor would open.
function RaftTests.finish(player: Player)
	stop(player)
end

function RaftTests.start()
	RaftBuilder.onToggle(remotes.SetTesting, function(player, on)
		if on then
			start(player)
		else
			stopAndBuild(player)
		end
	end)
end

return RaftTests
