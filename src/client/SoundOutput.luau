--!strict
-- Lets the player hear 3D sounds, through SoundService.Limiter in the place. Without it, a
-- Barrett or a few guns at once are louder than full volume, and crackle.
--
-- This stands in for the listener Roblox would make, which can't have effects after it, so
-- SoundService.DefaultListenerLocation has to stay on None.

local SoundService = game:GetService("SoundService")

local SoundOutput = {}

function SoundOutput.start()
	local listener = Instance.new("AudioListener")
	local wire = Instance.new("Wire")
	wire.SourceInstance = listener
	wire.TargetInstance = SoundService:WaitForChild("Limiter")
	wire.Parent = listener

	local function follow()
		listener.Parent = workspace.CurrentCamera
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(follow)
	follow()
end

return SoundOutput
