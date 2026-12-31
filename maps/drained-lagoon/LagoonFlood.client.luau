--!strict
-- The leaks in the wreck, the waterfalls they turn into, and the water that bubbles up through
-- the sand. Only for looks: Flood.luau moves the water itself.
--
-- It follows RoundState and the water's level, and finds what to move by its tag, so it does
-- nothing in arenas without any. Everything about one leak or spring is in its part, in
-- edit mode as it is while building:
--   FloodLeak: a part where the water gets out. Each Beam in it is a stream, from its Attachment0
--     to Attachment1, which is where a leak lands. Attachment1 has the attributes `Full`, where a
--     waterfall lands, from the part, and `Splash`, the name of the attachment that goes along.
--   FloodSpring: a part with attachments where water comes up. They rise with the water.
-- Beams, emitters and AudioPlayers have an attribute for each state: ThinWidth and FullWidth,
-- ThinRate and FullRate, ThinVolume and FullVolume. Without a thin one they are off until the flood.
-- An AudioPlayer without either plays once, when the flood starts.

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(shared:WaitForChild("Config")) :: any
local state = shared:WaitForChild("RoundState")
local player = Players.LocalPlayer

-- Shares of the time the water takes to rise.
local OPEN = 0.125 -- until leaks are waterfalls
local FALLS_FADE = { 0.7, 1 } -- when waterfalls die away
local SPRINGS_FADE = { 0.15, 0.35 } -- and springs
local START = 0.1 -- after this, whoever joins doesn't hear or feel the ship give way

local SPRING_RANGE = 80 -- studs from the camera; walls hide springs further away than the next room
local FLARE = 1.35 -- how much wider a stream is where it lands
local SHAKE_STUDS = 0.12 -- how far the camera moves at most
local SHAKE_SPEED = 9 -- shakes per second, about

type Stream = {
	beam: Beam,
	from: Attachment,
	to: Attachment,
	splash: Attachment?,
	thin: Vector3, -- where it lands, from the part
	full: Vector3,
}
type Spring = { attachment: Attachment, rest: Vector3 } -- `rest` is from the part too
type Effect = {
	part: BasePart,
	streams: { Stream },
	springs: { Spring },
	emitters: { ParticleEmitter }, -- at the crack or the springs
	splashes: { ParticleEmitter }, -- where streams land
	sounds: { AudioPlayer },
}
type Moment = {
	flood: number?, -- how far along the flood is, where 1 is when the water stops rising
	level: number, -- height of the water's surface
}

local leaks: { [Instance]: Effect } = {}
local springs: { [Instance]: Effect } = {}
-- Where attachments were before this moved them. Weak, so that ones that stream out don't pile up.
local rests: { [Attachment]: Vector3 } = setmetatable({}, { __mode = "k" }) :: any
local connection: RBXScriptConnection? = nil
local groanedFor: number? = nil -- EndsAt of the last flood that started with a groan and shake

local function smoothstep(from: number, to: number, value: number): number
	local share = math.clamp((value - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

local function get(instance: Instance, attribute: string): number
	return (instance:GetAttribute(attribute) :: number?) or 0
end

local function getMoment(): Moment
	local arena = workspace:FindFirstChild("Arena")
	local volume = arena and arena:FindFirstChild("WaterVolume")
	local level = volume and volume:GetAttribute("Level") :: number?
	local endsAt = state:GetAttribute("EndsAt") :: number?
	local flood: number? = nil
	if state:GetAttribute("Phase") == "Flood" and endsAt then
		local elapsed = workspace:GetServerTimeNow() - (endsAt - Config.Round.FloodSeconds)
		flood = math.max(0, elapsed / Config.Round.RiseSeconds)
	end
	return { flood = flood, level = level or -math.huge }
end

local function setRate(emitter: ParticleEmitter, rate: number)
	emitter.Rate = rate
	emitter.Enabled = rate > 0.1
end

-- Water falls in a parabola. Where the surface is above the end of it, the stream stops there.
local function pourStream(part: BasePart, stream: Stream, open: number, strength: number, level: number)
	local from = stream.from.WorldPosition
	local bottom = part.CFrame:PointToWorldSpace(stream.thin:Lerp(stream.full, open))
	local drop = from.Y - bottom.Y
	local share = math.clamp((from.Y - math.max(level, bottom.Y)) / drop, 0, 1)
	local out = (bottom - from) * Vector3.new(1, 0, 1) * math.sqrt(share)
	local landing = from + out - Vector3.yAxis * (drop * share)

	local beam = stream.beam
	local width = math.lerp(get(beam, "ThinWidth"), get(beam, "FullWidth"), open) * strength
	beam.Enabled = width > 0.05 and share > 0.01
	if beam.Enabled then
		beam.Width0, beam.Width1 = width, width * FLARE
		-- The same curve as a parabola with its top at `from`.
		local down = landing - (from + out / 2)
		beam.CurveSize0 = out.Magnitude / 3
		beam.CurveSize1 = down.Magnitude * 2 / 3
		stream.to.WorldCFrame = CFrame.fromMatrix(landing, down.Unit, stream.from.WorldCFrame.YVector)
	end
	if stream.splash then
		stream.splash.WorldPosition = Vector3.new(landing.X, math.max(landing.Y, level), landing.Z)
	end
end

local function showLeak(leak: Effect, moment: Moment)
	local flood = moment.flood
	local open = if flood then smoothstep(0, OPEN, flood) else 0
	local strength = if flood then 1 - smoothstep(FALLS_FADE[1], FALLS_FADE[2], flood) else 1
	for _, stream in leak.streams do
		pourStream(leak.part, stream, open, strength, moment.level)
	end
	local isUnder = moment.level > leak.part.Position.Y
	for _, emitter in leak.emitters do
		local rate = math.lerp(get(emitter, "ThinRate"), get(emitter, "FullRate"), open)
		setRate(emitter, if isUnder then 0 else rate * strength)
	end
	for _, emitter in leak.splashes do
		setRate(emitter, math.lerp(get(emitter, "ThinRate"), get(emitter, "FullRate"), open) * strength)
	end
	for _, sound in leak.sounds do
		if sound:GetAttribute("FullVolume") then
			sound.Volume = math.lerp(get(sound, "ThinVolume"), get(sound, "FullVolume"), open) * strength
			local isHeard = sound.Volume > 0.001
			if isHeard and not sound.IsPlaying then
				sound:Play()
			elseif not isHeard and sound.IsPlaying then
				sound:Stop()
			end
		end
	end
end

local function showSpring(spring: Effect, moment: Moment)
	local flood = moment.flood
	local strength = if flood then 1 - smoothstep(SPRINGS_FADE[1], SPRINGS_FADE[2], flood) else 0
	if (workspace.CurrentCamera.CFrame.Position - spring.part.Position).Magnitude > SPRING_RANGE then
		strength = 0
	end
	for _, place in spring.springs do
		local rest = spring.part.CFrame:PointToWorldSpace(place.rest)
		place.attachment.WorldPosition = Vector3.new(rest.X, math.max(rest.Y, moment.level), rest.Z)
	end
	for _, emitter in spring.emitters do
		setRate(emitter, get(emitter, "FullRate") * strength)
	end
end

-- Moves the camera a little without turning it. The camera scripts work out the position again
-- every frame but keep the direction, so turning it would add up, and spoil the player's aim.
local function shake(seconds: number)
	local startTime = os.clock()
	local name = "LagoonFloodShake"
	RunService:UnbindFromRenderStep(name)
	-- After the camera scripts, and before the gun is put in front of the camera.
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 5, function()
		local share = (os.clock() - startTime) / seconds
		if share >= 1 or not player:GetAttribute("InRound") or GuiService.ReducedMotionEnabled then
			RunService:UnbindFromRenderStep(name)
			return
		end
		local at = (os.clock() - startTime) * SHAKE_SPEED
		local strength = SHAKE_STUDS * 2 * math.min(1, share * 6) * (1 - share) ^ 2
		local camera = workspace.CurrentCamera
		local offset = Vector3.new(math.noise(at, 0.5), math.noise(at, 10.5), 0) * strength
		camera.CFrame += camera.CFrame:VectorToWorldSpace(offset)
	end)
end

local function giveWay()
	for _, leak in leaks do
		for _, sound in leak.sounds do
			if not sound:GetAttribute("FullVolume") then
				sound.TimePosition = sound.PlaybackRegion.Min
				sound:Play()
			end
		end
	end
	if player:GetAttribute("InRound") then
		shake(OPEN * Config.Round.RiseSeconds)
	end
end

local function update()
	local moment = getMoment()
	for _, leak in leaks do
		showLeak(leak, moment)
	end
	for _, spring in springs do
		showSpring(spring, moment)
	end
	local flood = moment.flood
	local endsAt = state:GetAttribute("EndsAt") :: number?
	if flood and flood < START and next(leaks) and groanedFor ~= endsAt then
		groanedFor = endsAt
		giveWay()
	end
	-- Nothing changes while building, or once the water has risen.
	if connection and (not flood or flood > 1) then
		connection:Disconnect()
		connection = nil
	end
end

local function wake()
	if not connection then
		connection = RunService.PreRender:Connect(update)
	end
end

local function getRest(attachment: Attachment): Vector3
	rests[attachment] = rests[attachment] or attachment.Position
	return rests[attachment]
end

local function read(part: BasePart): Effect
	local effect: Effect = { part = part, streams = {}, springs = {}, emitters = {}, splashes = {}, sounds = {} }
	local isSplash: { [Instance]: true } = {}
	for _, child in part:GetChildren() do
		if child:IsA("Beam") and child.Attachment0 and child.Attachment1 then
			local to = child.Attachment1
			local name = to:GetAttribute("Splash") :: string?
			local splash = if name then part:FindFirstChild(name) else nil
			if splash then
				isSplash[splash] = true
			end
			table.insert(effect.streams, {
				beam = child,
				from = child.Attachment0,
				to = to,
				splash = splash :: Attachment?,
				thin = getRest(to),
				full = (to:GetAttribute("Full") :: Vector3?) or getRest(to),
			})
		elseif child:IsA("AudioPlayer") then
			table.insert(effect.sounds, child)
		elseif child:IsA("Attachment") then
			table.insert(effect.springs, { attachment = child, rest = getRest(child) })
		end
	end
	for _, instance in part:GetDescendants() do
		if instance:IsA("ParticleEmitter") then
			local list = if isSplash[instance.Parent :: Instance] then effect.splashes else effect.emitters
			table.insert(list, instance)
		end
	end
	return effect
end

local function watch(tag: string, effects: { [Instance]: Effect })
	local function add(instance: Instance)
		if not instance:IsA("BasePart") or not instance:IsDescendantOf(workspace) then
			return
		end
		local function refresh()
			if instance:IsDescendantOf(workspace) then
				effects[instance] = read(instance)
				wake()
			end
		end
		instance.DescendantAdded:Connect(refresh) -- what is in it can stream in after it
		refresh()
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(instance)
		effects[instance] = nil
	end)
	for _, instance in CollectionService:GetTagged(tag) do
		add(instance)
	end
end

watch("FloodLeak", leaks)
watch("FloodSpring", springs)
state:GetAttributeChangedSignal("Phase"):Connect(wake)
state:GetAttributeChangedSignal("EndsAt"):Connect(wake)
wake()
