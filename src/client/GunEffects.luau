--!strict
-- Draws shots and plays their sounds. The effects are ReplicatedStorage.GunEffects in
-- the place, and each gun has its own flash and sound on its Handle.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local settings = Config.GunEffects
local templates = ReplicatedStorage:WaitForChild("GunEffects")

local FLASH_SECONDS = 0.05
local TRACER_SECONDS = 0.07
local CASING_SECONDS = 1.5
local CASING_SPEED = 9 -- studs per second

local shots: { [Instance]: number } = setmetatable({}, { __mode = "k" }) :: any -- from each handle
local thudAt = 0 -- when something last sounded hit

local GunEffects = {}

-- `handle` is the gun's, in view or in another player's hand.
function GunEffects.fire(handle: any)
	handle.Fired.TimePosition = 0
	handle.Fired:Play()
	local flash = handle.Flash -- the gun can be gone before its flash is
	flash.Enabled = true
	local shot = (shots[handle] or 0) + 1
	shots[handle] = shot
	task.delay(FLASH_SECONDS, function()
		-- Or on fast guns, this would put out the flash of the next shot.
		if shots[handle] == shot then
			flash.Enabled = false
		end
	end)
end

-- The trigger of a gun with nothing left to load.
function GunEffects.click()
	templates.Click:Play()
end

-- Throws a casing out of the gun in view, along the X axis of its Eject attachment.
function GunEffects.eject(handle: any, casing: string, thrower: Model?)
	local from = handle.Eject.WorldCFrame :: CFrame
	local part = templates.Casings[casing]:Clone() :: BasePart
	part.CFrame = from
	part.Parent = workspace
	-- It starts out moving with the player, or they would run into it.
	local root = thrower and thrower.PrimaryPart
	local carried = if root then root.AssemblyLinearVelocity else Vector3.zero
	local throw = from.XVector + from.YVector * 0.5 + from.ZVector * (0.4 * math.random())
	part:ApplyImpulse((carried + throw * CASING_SPEED) * part.AssemblyMass)
	part:ApplyAngularImpulse(from.YVector * -20 * part.AssemblyMass * part.Size.Z ^ 2)
	Debris:AddItem(part, CASING_SECONDS)
end

function GunEffects.tracer(from: Vector3, to: Vector3)
	local start, finish = Instance.new("Attachment"), Instance.new("Attachment")
	start.WorldPosition, finish.WorldPosition = from, to
	local beam = templates.Tracer:Clone() :: Beam
	beam.Attachment0, beam.Attachment1 = start, finish
	beam.Parent = start
	start.Parent, finish.Parent = workspace.Terrain, workspace.Terrain
	Debris:AddItem(start, TRACER_SECONDS)
	Debris:AddItem(finish, TRACER_SECONDS)
end

-- Plays "Impact" or "Break" where something was hit, facing away from the surface.
function GunEffects.burst(name: string, position: Vector3, normal: Vector3, silent: boolean?)
	if name == "Impact" and not silent then
		local now = os.clock()
		silent = now - thudAt < settings.ThudGap
		thudAt = if silent then thudAt else now
	end
	local burst = templates[name]:Clone() :: Attachment
	burst.CFrame = CFrame.fromRotationBetweenVectors(Vector3.yAxis, normal) + position
	burst.Parent = workspace.Terrain
	for _, item in burst:GetChildren() do
		if item:IsA("ParticleEmitter") then
			item:Emit(item:GetAttribute("EmitCount"))
		elseif item:IsA("AudioPlayer") and not silent then
			item:Play()
		end
	end
	Debris:AddItem(burst, if silent then settings.QuietBurstSeconds else settings.BurstSeconds)
end

return GunEffects
