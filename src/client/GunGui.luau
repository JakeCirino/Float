--!strict
-- The crosshair, the mark that shows a hit, and the touch Shoot button. The layouts are
-- StarterGui.CrosshairGui and StarterGui.ShootGui in the place.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local GunRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("GunRules"))

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
local crosshairGui = playerGui:WaitForChild("CrosshairGui") :: any
local shootGui = playerGui:WaitForChild("ShootGui") :: any
local hitMarker = crosshairGui.HitMarker

local HIT_SECONDS = 0.12
local DAMAGED_COLOR = Color3.fromHex("#F2F2EC")
local DESTROYED_COLOR = Color3.fromHex("#FF6B62")

local shown = false
local hits = 0

local GunGui = {}

GunGui.shootButton = shootGui.Shoot :: GuiButton

local function update()
	crosshairGui.Enabled = shown
	shootGui.Enabled = shown and UserInputService.PreferredInput == Enum.PreferredInput.Touch
	UserInputService.MouseIconEnabled = not shown -- it would cover the crosshair
end

function GunGui.setShown(on: boolean)
	shown = on
	update()
end

-- Marks what a shot did, going by its best pellet.
function GunGui.showHit(result: number)
	hits += 1
	local hit = hits
	local color = if result == GunRules.Result.Destroyed then DESTROYED_COLOR else DAMAGED_COLOR
	for _, tick in hitMarker:GetChildren() do
		tick.BackgroundColor3 = color
	end
	hitMarker.Visible = true
	task.delay(HIT_SECONDS, function()
		if hit == hits then
			hitMarker.Visible = false
		end
	end)
end

function GunGui.start()
	hitMarker.Visible = false
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(update)
	update()
end

return GunGui
