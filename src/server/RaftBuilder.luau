--!strict
-- Runs each player's raft from an empty build area to a finished, floating raft.
--
-- While building, parts are anchored on the grid. finish() welds the ones that
-- touch and lets go, and physics takes over. The round system should call
-- begin() when the build phase starts, finish() for everyone when it ends, and
-- reset() between rounds.
--
-- Money isn't decided yet, so parts are free: charge for them in place().

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Config = require(ReplicatedStorage.Shared.Config)
local RaftPart = require(ReplicatedStorage.Shared.RaftPart)

local remotes = ReplicatedStorage.Shared.Remotes
local rafts = workspace:WaitForChild("Rafts")

local MAX_SIZE = Config.Build.MaxRaftSize

type Placed = { part: Part, box: BuildRules.Box }
type Session = {
	area: BasePart,
	origin: CFrame, -- corner of the build area, where grid positions start
	raft: Model,
	placed: { Placed },
	finished: boolean,
	lastRequest: number,
}
local sessions: { [Player]: Session } = {}

local RaftBuilder = {}

local function findFreeArea(): BasePart?
	local taken: { [Instance]: true } = {}
	for _, session in sessions do
		taken[session.area] = true
	end
	local areas = CollectionService:GetTagged("BuildArea")
	-- GetTagged has no set order, so sort for the same pads to fill up first.
	table.sort(areas, function(a, b)
		return a.Name < b.Name
	end)
	for _, area in areas do
		if area:IsA("BasePart") and area:IsDescendantOf(workspace) and not taken[area] then
			return area
		end
	end
	return nil
end

local function getBoxes(session: Session): { BuildRules.Box }
	local boxes = {}
	for i, placed in session.placed do
		boxes[i] = placed.box
	end
	return boxes
end

-- Returns the player's session if they may change their raft right now.
local function getOpenSession(player: Player): Session?
	local session = sessions[player]
	if not session or session.finished then
		return nil
	end
	local now = os.clock()
	if now - session.lastRequest < Config.Build.RequestInterval then
		return nil
	end
	session.lastRequest = now
	return session
end

-- Gives the player a build area and an empty raft.
function RaftBuilder.begin(player: Player)
	if sessions[player] then
		return
	end
	local area = findFreeArea()
	if not area then
		warn(`[float] no free BuildArea for {player.Name}`)
		return
	end
	if area.Size.X ~= MAX_SIZE[1] or area.Size.Z ~= MAX_SIZE[3] then
		warn(`[float] {area:GetFullName()} should be {MAX_SIZE[1]} x {MAX_SIZE[3]} studs to match MaxRaftSize`)
	end

	local origin = area.CFrame * CFrame.new(-MAX_SIZE[1] / 2, area.Size.Y / 2, -MAX_SIZE[3] / 2)
	local raft = Instance.new("Model")
	raft.Name = `{player.Name}'s Raft`
	raft:SetAttribute("OwnerId", player.UserId)
	raft:SetAttribute("Origin", origin)
	raft:SetAttribute("Finished", false)
	raft.Parent = rafts

	sessions[player] = {
		area = area,
		origin = origin,
		raft = raft,
		placed = {},
		finished = false,
		lastRequest = 0,
	}
end

-- Adds a part to the player's raft. Every argument comes from the client, so
-- nothing about them can be assumed. Returns why it failed, or nil if it worked.
local function place(player: Player, id: unknown, corner: unknown, orientation: unknown): string?
	local session = getOpenSession(player)
	if not session then
		return "You can't build right now"
	end
	if typeof(id) ~= "string" or typeof(corner) ~= "Vector3" or typeof(orientation) ~= "number" then
		return "That part can't go there"
	end
	local def = RaftPart.getDef(id)
	local position = { corner.X, corner.Y, corner.Z }
	if not def or not BuildRules.axes(orientation) or not BuildRules.isOnGrid(position) then
		return "That part can't go there"
	end

	local box = BuildRules.box(def, position, orientation)
	local problem = BuildRules.problem(box, getBoxes(session))
	if problem then
		return problem
	end

	local part = RaftPart.create(id)
	part.Anchored = true
	part:PivotTo(RaftPart.cframe(session.origin, box, orientation))
	-- The client works out the box again from these to preview the next part.
	part:SetAttribute("Corner", corner)
	part:SetAttribute("Orientation", orientation)
	part.Parent = session.raft
	table.insert(session.placed, { part = part, box = box })
	return nil
end

local function remove(player: Player, part: unknown)
	local session = getOpenSession(player)
	if not session then
		return
	end
	for i, placed in session.placed do
		if placed.part == part then
			table.remove(session.placed, i)
			placed.part:Destroy()
			return
		end
	end
end

-- Welds the parts that touch and lets the raft go. Parts that touch nothing are
-- left loose. An empty raft stays open, since there is nothing to finish.
function RaftBuilder.finish(player: Player)
	local session = sessions[player]
	if not session or session.finished or #session.placed == 0 then
		return
	end
	session.finished = true

	-- Weld every touching pair, not just enough to hold the raft together. When
	-- a part is destroyed, whatever still touches the rest then stays on.
	for _, pair in BuildRules.touchingPairs(getBoxes(session)) do
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = session.placed[pair[1]].part
		weld.Part1 = session.placed[pair[2]].part
		weld.Parent = weld.Part0
	end
	for _, placed in session.placed do
		placed.part.Anchored = false
	end
	session.raft:SetAttribute("Finished", true)
end

-- Removes the player's raft and frees their build area.
function RaftBuilder.reset(player: Player)
	local session = sessions[player]
	if session then
		sessions[player] = nil
		session.raft:Destroy()
	end
end

function RaftBuilder.start()
	remotes.PlacePart.OnServerInvoke = place
	remotes.RemovePart.OnServerEvent:Connect(remove)
	-- Ignores anything else the client sends along.
	remotes.FinishRaft.OnServerEvent:Connect(function(player)
		RaftBuilder.finish(player)
	end)

	-- Until rounds exist, players can build as soon as they join.
	Players.PlayerAdded:Connect(RaftBuilder.begin)
	Players.PlayerRemoving:Connect(RaftBuilder.reset)
	for _, player in Players:GetPlayers() do
		RaftBuilder.begin(player)
	end
end

return RaftBuilder
