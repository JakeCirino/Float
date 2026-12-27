--!strict
-- The part of ball launchers that players' machines do: the thump of a hit, and letting rafts
-- slide when they are hit. The balls themselves are plain physics parts: see Balls on the server.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local shared = ReplicatedStorage:WaitForChild("Shared")
local GunEffects = require(script.Parent:WaitForChild("GunEffects"))
local WaveMotion = require(shared:WaitForChild("WaveMotion"))

local remotes = shared:WaitForChild("Remotes") :: any
local rafts = workspace:WaitForChild("Rafts")

local BallController = {}

-- Loosens each raft the ball hits, once, as the server does. The water would stop most of the
-- shove before word from the server got here.
local function watch(ball: Instance)
	if not ball:IsA("BasePart") then
		return
	end
	local hit: { [Model]: true } = {}
	ball.Touched:Connect(function(part)
		local raft = if part:IsDescendantOf(rafts) then part:FindFirstAncestorOfClass("Model") else nil
		if raft and not hit[raft] and not ball:GetAttribute("Spent") then
			hit[raft] = true
			WaveMotion.loosen(raft)
		end
	end)
end

function BallController.start()
	remotes.BallHit.OnClientEvent:Connect(function(position: Vector3, normal: Vector3)
		GunEffects.burst("Impact", position, normal)
	end)
	local balls = workspace:WaitForChild("Balls")
	balls.ChildAdded:Connect(watch)
	for _, ball in balls:GetChildren() do
		watch(ball)
	end
end

return BallController
