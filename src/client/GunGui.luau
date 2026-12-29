--!strict
-- The crosshair, the scope, the mark that shows a hit, the ammo count, and the touch buttons.
-- The layouts are StarterGui.CrosshairGui, ScopeGui, AmmoGui and ShootGui in the place.
-- ShootGui has an ammo count of its own, because the thumbstick is where the other one goes.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local GunRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("GunRules"))

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
local crosshairGui = playerGui:WaitForChild("CrosshairGui") :: any
local scopeGui = playerGui:WaitForChild("ScopeGui") :: any
local ammoGui = playerGui:WaitForChild("AmmoGui") :: any
local shootGui = playerGui:WaitForChild("ShootGui") :: any
local hitMarker = crosshairGui.HitMarker

local HIT_SECONDS = 0.12
local DAMAGED_COLOR = Color3.fromHex("#F2F2EC")
local DESTROYED_COLOR = Color3.fromHex("#FF6B62")
local EMPTY_COLOR = DESTROYED_COLOR

local shown = false
local scoped = false
local hits = 0
local ammoLabels = { ammoGui.Ammo, shootGui.Ammo }
local ammoColor = ammoGui.Ammo.TextColor3 :: Color3
local shootText = shootGui.Shoot.Text :: string

local GunGui = {}

GunGui.shootButton = shootGui.Shoot :: GuiButton
GunGui.reloadButton = shootGui.Reload :: GuiButton
GunGui.scopeButton = shootGui.Scope :: GuiButton
GunGui.spinButton = shootGui.Spin :: GuiButton

local function update()
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	crosshairGui.Enabled = shown
	crosshairGui.Center.Visible = not scoped -- the scope has its own
	scopeGui.Enabled = shown and scoped
	ammoGui.Enabled = shown and not touch
	shootGui.Enabled = shown and touch
	UserInputService.MouseIconEnabled = not shown -- it would cover the crosshair
end

function GunGui.setShown(on: boolean)
	shown = on
	update()
end

-- `has` is whether the gun has a scope at all, and `on` whether the player looks through it.
function GunGui.setScope(has: boolean, on: boolean)
	shootGui.Scope.Visible = has
	if on ~= scoped then
		scoped = on
		update()
	end
end

-- Whether the gun has to spin before it shoots.
function GunGui.setSpins(spins: boolean)
	shootGui.Spin.Visible = spins
end

function GunGui.setAmmo(loaded: number, spare: number)
	for _, label in ammoLabels do
		label.Text = `{loaded} / {spare}`
		label.TextColor3 = if loaded == 0 then EMPTY_COLOR else ammoColor
	end
end

-- Whether shooting now pulls with a harpoon. Call it after setAmmo, as it takes the count's place.
function GunGui.setPulls(pulls: boolean)
	shootGui.Shoot.Text = if pulls then "Pull" else shootText
	if pulls then
		for _, label in ammoLabels do
			label.Text = "Shoot again to pull"
			label.TextColor3 = ammoColor
		end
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
