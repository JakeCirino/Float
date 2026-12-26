--!strict
-- Shoots the gun the player is holding, and shows everyone's shots.
--
-- The flash, sound and kick of the player's own gun happen right away. What it hit is
-- up to the server, so tracers, holes and hit marks wait for its answer: see Guns.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local shared = ReplicatedStorage:WaitForChild("Shared")
local GunEffects = require(script.Parent:WaitForChild("GunEffects"))
local GunGui = require(script.Parent:WaitForChild("GunGui"))
local GunRules = require(shared:WaitForChild("GunRules"))
local Viewmodel = require(script.Parent:WaitForChild("Viewmodel"))
local WaveMotion = require(shared:WaitForChild("WaveMotion"))

local remotes = shared:WaitForChild("Remotes") :: any
local player = Players.LocalPlayer
local Result = GunRules.Result

local readyAt = 0 -- os.clock() when the gun can shoot again
local pressed = false -- a press that hasn't been shot yet, so quick taps count

local GunController = {}

local function createShootAction(): (InputContext, InputAction)
	local context = Instance.new("InputContext")
	context.Name = "GunContext"
	context.Enabled = false
	local action = Instance.new("InputAction")
	action.Name = "Shoot"
	action.Type = Enum.InputActionType.Bool
	for _, key in { Enum.KeyCode.MouseLeftButton, Enum.KeyCode.ButtonR2 } do
		local binding = Instance.new("InputBinding")
		binding.Name = key.Name
		binding.KeyCode = key
		binding.Parent = action
	end
	local touch = Instance.new("InputBinding")
	touch.Name = "Button"
	touch.UIButton = GunGui.shootButton
	touch.Parent = action
	action.Parent = context
	context.Parent = ReplicatedStorage
	return context, action
end

-- The handle to show another player's shot from, or the one in view for our own.
local function findHandle(shooter: Player): BasePart?
	if shooter == player then
		return Viewmodel.getHandle()
	end
	local tool = shooter.Character and shooter.Character:FindFirstChildOfClass("Tool")
	return tool and tool:FindFirstChild("Handle") :: BasePart?
end

local function showShot(
	shooter: Player, id: string, ends: { Vector3 }, normals: { Vector3 }, parts: { BasePart? }, results: { number }
)
	local def = GunRules.getDef(id)
	if not def then
		return
	end
	local handle = findHandle(shooter) :: any
	local muzzle: Vector3? = handle and handle.Muzzle.WorldPosition
	if handle and shooter ~= player then
		GunEffects.fire(handle)
	end

	local best = Result.Missed
	for i, position in ends do
		local result = results[i]
		if muzzle then
			GunEffects.tracer(muzzle, position)
		end
		if result == Result.Destroyed then
			GunEffects.burst("Break", position, normals[i])
		elseif result ~= Result.Missed then
			GunEffects.burst("Impact", position, normals[i], best ~= Result.Missed) -- one thud per shot
		end
		best = math.max(best, result)

		-- Whichever machine simulates a raft has to push it. The server does its own.
		local part = parts[i]
		local root = part and part.AssemblyRootPart
		if part and root and muzzle and not root.Anchored and WaveMotion.isSimulatedHere(root) then
			part:ApplyImpulseAtPosition((position - muzzle).Unit * def.push, position)
		end
	end
	if shooter == player and best >= Result.Damaged then
		GunGui.showHit(best)
	end
end

function GunController.start()
	GunGui.start()
	local context, action = createShootAction()
	action.Pressed:Connect(function()
		pressed = true
	end)

	RunService.Heartbeat:Connect(function()
		local handle = Viewmodel.getHandle()
		local tool = player.Character and player.Character:FindFirstChildOfClass("Tool")
		local def = if handle and tool then GunRules.getDef(tool.Name) else nil
		if context.Enabled ~= (def ~= nil) then
			context.Enabled = def ~= nil
			GunGui.setShown(def ~= nil)
		end

		local wantsShot = pressed or (def ~= nil and def.automatic and action:GetState() :: boolean)
		pressed = false
		if not def or not wantsShot or os.clock() < readyAt then
			return
		end
		readyAt = os.clock() + def.cooldown
		local look = workspace.CurrentCamera.CFrame
		remotes.Shoot:FireServer(look.Position, look.LookVector)
		GunEffects.fire(handle)
		Viewmodel.kick(def.kick)
	end)

	remotes.ShotFired.OnClientEvent:Connect(showShot)
end

return GunController
