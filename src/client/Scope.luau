--!strict
-- Zooms the camera in while the player looks through a scope, and slows their aim to match.
--
-- Only this machine knows about it: a shot goes where the camera looks, zoomed in or not.
-- GunController says when to zoom. What the scope looks like is up to GunGui.

local StarterPlayer = game:GetService("StarterPlayer")

local EASE = 18 -- how fast the view zooms in and out, per second
local KICK = 0.02 -- how much wider the view jumps for each stud per second of a gun's kick

local restFov = workspace.CurrentCamera.FieldOfView
local fov = restFov
local zoomed = false
local aimSpeed = 1

local Scope = {}

-- Roblox's camera scripts turn by what these bindings say, on every device. They keep the
-- player's own sensitivity in Scale, and only ever flip the sign of Vector2Scale.
local function setAimSpeed(speed: number)
	if speed == aimSpeed then
		return
	end
	local rotation: Instance? = StarterPlayer
	for _, name in { "PlayerModule", "InputContexts", "CameraContext", "CameraRotationAction" } do
		rotation = rotation and rotation:FindFirstChild(name)
	end
	if not rotation then
		return -- they have changed, so aim at full speed instead of breaking the scope
	end
	for _, binding in rotation:GetChildren() do
		if binding:IsA("InputBinding") then
			binding.Vector2Scale *= speed / aimSpeed
		end
	end
	aimSpeed = speed
end

-- Call this every frame. `zoom` is how many times closer things should look, or nil for none.
function Scope.update(zoom: number?, dt: number)
	local times = zoom or 1
	zoomed = zoom ~= nil
	setAimSpeed(1 / times)
	local target = math.deg(2 * math.atan(math.tan(math.rad(restFov / 2)) / times))
	if fov == target then
		return
	end
	fov += (target - fov) * (1 - math.exp(-EASE * dt))
	if math.abs(target - fov) < 0.01 then
		fov = target
	end
	workspace.CurrentCamera.FieldOfView = fov
end

-- Jolts the view through the scope, since the gun is out of sight. The aim stays put.
function Scope.kick(speed: number)
	if zoomed then
		fov *= 1 + speed * KICK
	end
end

return Scope
