--!strict
-- The player's money during the flood, under the clock. What they get for surviving drops
-- out of the clock into it, and what they get for hits and shoves flies in from the raft it came
-- from: see MoneyEffects. The layout is StarterGui.MoneyGui in the place.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("MoneyGui") :: any
local counter = gui.Counter
local gain = gui.Gain -- copied for each payment, and never shown itself

local DROP = TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local FLY = TweenInfo.new(Config.MoneyEffects.FlySeconds, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
local PUNCH = TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local PUNCH_SCALE = 1.15

local coming = 0 -- paid, but not in the counter yet
local waiting = 0 -- the part of that for surviving which hasn't started to drop

local MoneyGui = {}

local function update()
	counter.Amount.Text = `${(player:GetAttribute("Money") or 0) - coming}`
end

local function punch()
	counter.UIScale.Scale = PUNCH_SCALE
	TweenService:Create(counter.UIScale, PUNCH, { Scale = 1 }):Play()
end

-- Moves a number into the counter, which only goes up once it's there.
local function send(label: any, amount: number, info: TweenInfo, landed: (() -> ())?)
	label.Text = `+${amount}`
	label.Visible = true
	label.Parent = gui
	local goal = { Position = counter.Position + UDim2.fromOffset(0, 6), TextSize = gain.TextSize }
	local tween = TweenService:Create(label, info, goal)
	tween.Completed:Once(function()
		label:Destroy()
		coming -= amount
		update()
		if gui.Enabled then
			punch()
			if landed then
				landed()
			end
		end
	end)
	tween:Play()
end

-- Where a point in the world is in this gui. Points out of view go to the nearest edge, and
-- ones behind the player to the bottom.
local function toGui(position: Vector3): Vector2
	local size = gui.AbsoluteSize
	local point = workspace.CurrentCamera:WorldToScreenPoint(position)
	if point.Z <= 0 then
		return Vector2.new(size.X / 2, size.Y)
	end
	local at = Vector2.new(point.X, point.Y) - gui.AbsolutePosition
	return Vector2.new(math.clamp(at.X, 0, size.X), math.clamp(at.Y, 0, size.Y))
end

-- Call when the player has been paid for surviving.
function MoneyGui.survive(amount: number)
	coming += amount
	waiting += amount
end

-- Call when the player has been paid something that `collect` brings in later.
function MoneyGui.hold(amount: number)
	coming += amount
end

-- Flies money that was held from a point in the world to the counter. Calls `landed` when it
-- gets there, unless the player is out of the round by then.
function MoneyGui.collect(amount: number, from: Vector3, textSize: number, landed: () -> ())
	local label = gain:Clone()
	local at = toGui(from)
	label.TextSize = textSize
	label.Position = UDim2.fromOffset(at.X, at.Y - textSize / 2)
	send(label, amount, FLY, landed)
end

function MoneyGui.start()
	local function show()
		local on = player:GetAttribute("InRound") == true
		if on and not gui.Enabled then
			update()
		end
		gui.Enabled = on
	end
	player:GetAttributeChangedSignal("InRound"):Connect(show)
	show()

	task.spawn(function()
		while true do
			task.wait(Config.MoneyEffects.SurvivalSeconds)
			if waiting > 0 then
				send(gain:Clone(), waiting, DROP)
				waiting = 0
			end
		end
	end)
end

return MoneyGui
