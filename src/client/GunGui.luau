--!strict
-- The crosshair, the mark that shows a hit, the ammo count, and the touch buttons. The
-- layouts are StarterGui.CrosshairGui, AmmoGui and ShootGui in the place. ShootGui has an
-- ammo count of its own, because the thumbstick is where the other one goes.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local GunRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("GunRules"))

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
local crosshairGui = playerGui:WaitForChild("CrosshairGui") :: any
local ammoGui = playerGui:WaitForChild("AmmoGui") :: any
local shootGui = playerGui:WaitForChild("ShootGui") :: any
local hitMarker = crosshairGui.HitMarker

local HIT_SECONDS = 0.12
local DAMAGED_COLOR = Color3.fromHex("#F2F2EC")
local DESTROYED_COLOR = Color3.fromHex("#FF6B62")
local EMPTY_COLOR = DESTROYED_COLOR

local shown = false
local hits = 0
local ammoLabels = { ammoGui.Ammo, shootGui.Ammo }
local ammoColor = ammoGui.Ammo.TextColor3 :: Color3

local GunGui = {}

GunGui.shootButton = shootGui.Shoot :: GuiButton
GunGui.reloadButton = shootGui.Reload :: GuiButton

local function update()
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	crosshairGui.Enabled = shown
	ammoGui.Enabled = shown and not touch
	shootGui.Enabled = shown and touch
	UserInputService.MouseIconEnabled = not shown -- it would cover the crosshair
end

function GunGui.setShown(on: boolean)
	shown = on
	update()
end

function GunGui.setAmmo(loaded: number, spare: number)
	for _, label in ammoLabels do
		label.Text = `{loaded} / {spare}`
		label.TextColor3 = if loaded == 0 then EMPTY_COLOR else ammoColor
	end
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
