--!strict
-- Runs each player's raft from an empty build area to a finished, floating raft.
--
-- While building, parts are anchored where they were put. finish() welds the ones that
-- touch and lets go, and physics takes over. Rounds calls begin() when the build
-- phase starts, finish() for everyone when it ends, and reset() after the flood.
--
-- The raft's model also carries what the player bought for the round: Spent, and an
-- attribute for each gun (see Guns). It all goes away with the raft.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Config = require(ReplicatedStorage.Shared.Config)
local RaftPart = require(ReplicatedStorage.Shared.RaftPart)
local Wallet = require(script.Parent.Wallet)

local remotes = ReplicatedStorage.Shared.Remotes
local rafts = workspace:WaitForChild("Rafts")

local MAX_SIZE = Config.Build.MaxRaftSize
local STEEP_PENALTY = 40 -- studs a spot counts as further away for being vertical

type Placed = { part: Part, shape: BuildRules.Shape, price: number }
type Session = {
	area: BasePart,
	origin: CFrame, -- corner of the build area, where offsets start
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

local function getShapes(session: Session): { BuildRules.Shape }
	local shapes = {}
	for i, placed in session.placed do
		shapes[i] = placed.shape
	end
	return shapes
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

-- Gives the player a build area and an empty raft. Returns the area, or nil if
-- they are all taken.
function RaftBuilder.begin(player: Player): BasePart?
	RaftBuilder.reset(player)
	local area = findFreeArea()
	if not area then
		return nil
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
	raft:SetAttribute("Spent", 0)
	raft.Parent = rafts

	sessions[player] = {
		area = area,
		origin = origin,
		raft = raft,
		placed = {},
		finished = false,
		lastRequest = 0,
	}
	return area
end

-- Adds a part to the player's raft. Every argument comes from the client, so
-- nothing about them can be assumed. `offset` is where the middle of the part goes
-- and how it is turned, from the corner of the build area. Returns why it failed,
-- or nil if it worked.
local function place(player: Player, id: unknown, offset: unknown): string?
	local session = getOpenSession(player)
	if not session then
		return "You can't build right now"
	end
	if typeof(id) ~= "string" or typeof(offset) ~= "CFrame" then
		return "That part can't go there"
	end
	local def = RaftPart.getDef(id)
	if not def then
		return "That part can't go there"
	end
	local shape = RaftPart.shape(def, offset)
	if not BuildRules.isRotation(shape.axes) then
		return "That part can't go there"
	end
	-- Charge last, once nothing else can stop it.
	local problem = BuildRules.problem(shape, getShapes(session)) or Wallet.buy(player, session.raft, def.price)
	if problem then
		return problem
	end

	local part = RaftPart.create(id)
	part.Anchored = true
	part:PivotTo(session.origin * offset)
	part:SetAttribute("Offset", offset) -- the client checks its next part against this
	part.Parent = session.raft
	table.insert(session.placed, { part = part, shape = shape, price = def.price })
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
			Wallet.refund(player, session.raft, placed.price)
			return
		end
	end
end

-- Welds the parts that touch and lets the raft go. Parts that touch nothing are
-- left loose. The player can't build after this, even if they placed nothing.
function RaftBuilder.finish(player: Player)
	local session = sessions[player]
	if not session or session.finished then
		return
	end
	session.finished = true

	-- Weld every touching pair, not just enough to hold the raft together. When
	-- a part is destroyed, whatever still touches the rest then stays on.
	for _, pair in BuildRules.touchingPairs(getShapes(session)) do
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

function RaftBuilder.getRaft(player: Player): Model?
	local session = sessions[player]
	return if session then session.raft else nil
end

-- Returns the player's raft if they may buy something for it right now.
function RaftBuilder.getOpenRaft(player: Player): Model?
	local session = getOpenSession(player)
	return if session then session.raft else nil
end

function RaftBuilder.isFinished(player: Player): boolean
	local session = sessions[player]
	return session ~= nil and session.finished
end

-- Finds where to stand on top of the player's raft: a flat spot open to the sky, as
-- close to the middle of its weight as possible, so arriving doesn't tip it. Returns
-- nil if they have no raft.
function RaftBuilder.findDeck(player: Player): Vector3?
	local session = sessions[player]
	if not session then
		return nil
	end
	local mass, moment = 0, Vector3.zero
	for _, placed in session.placed do
		mass += placed.part.Mass
		moment += placed.part.Mass * placed.part.Position
	end
	local middle = moment / mass

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { session.raft }
	local best: Vector3?, bestScore = nil, math.huge
	for x = 0.5, MAX_SIZE[1] do
		for z = 0.5, MAX_SIZE[3] do
			local above = session.origin * Vector3.new(x, MAX_SIZE[2] + 1, z)
			local hit = workspace:Raycast(above, Vector3.yAxis * -(MAX_SIZE[2] + 2), params)
			if hit then
				local away = hit.Position - middle
				local score = Vector2.new(away.X, away.Z).Magnitude + STEEP_PENALTY * (1 - hit.Normal.Y)
				if score < bestScore then
					best, bestScore = hit.Position, score
				end
			end
		end
	end
	return best
end

-- Removes the player's raft and frees their build area. Whoever leaves before the raft
-- is finished gets their money back.
function RaftBuilder.reset(player: Player)
	local session = sessions[player]
	if session then
		sessions[player] = nil
		if not session.finished then
			Wallet.refundAll(player, session.raft)
		end
		session.raft:Destroy()
	end
end

function RaftBuilder.start()
	remotes.PlacePart.OnServerInvoke = place
	remotes.RemovePart.OnServerEvent:Connect(remove)
	-- Ignores anything else the client sends along.
	remotes.FinishRaft.OnServerEvent:Connect(function(player)
		local session = sessions[player]
		if session and #session.placed > 0 then
			RaftBuilder.finish(player)
		end
	end)
end

return RaftBuilder
