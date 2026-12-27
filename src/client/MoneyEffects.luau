--!strict
-- Shows money coming in during the flood. Pay for hits and shoves pops out of the raft that
-- earned it, as some bills and a number that grows while more keeps coming. Then the number
-- flies to the counter, and only makes a sound when it lands. Pay for surviving goes to the counter by itself: see MoneyGui.
-- The effects are ReplicatedStorage.MoneyEffects in the place.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))
local MoneyGui = require(script.Parent:WaitForChild("MoneyGui"))

local remotes = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Remotes") :: any
local settings = Config.MoneyEffects
local templates = ReplicatedStorage:WaitForChild("MoneyEffects")

local PUNCH = TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local PUNCH_SCALE = 1.4
local BILL_SPEED = 20 -- studs per second
local BILL_SPIN = 12 -- radians per second
local COIN_VARIETY = 0.06 -- how far the coins stray from their speed each time, so that repeats don't grate

type Pop = { at: any, amount: number, paidAt: number }
local pops: { Pop } = {} -- the ones that still take more money
local billsOut = 0
local coins = templates:WaitForChild("Coins") :: any
local coinSpeed = coins.PlaybackSpeed

local MoneyEffects = {}

local function playCoins()
	coins.PlaybackSpeed = coinSpeed * (1 + (math.random() * 2 - 1) * COIN_VARIETY)
	coins.TimePosition = coins.PlaybackRegion.Min
	coins:Play()
end

local function throwBills(position: Vector3, amount: number)
	local count = math.clamp(math.ceil(amount / settings.DollarsPerBill), 1, settings.MaxBills)
	for _ = 1, math.min(count, settings.MaxBillsOut - billsOut) do
		local bill = templates.Bill:Clone() :: BasePart
		bill.CFrame = CFrame.new(position) * CFrame.Angles(0, math.random() * 2 * math.pi, 0)
		bill.Parent = workspace
		local out = bill.CFrame.LookVector * (0.2 + 0.4 * math.random()) + Vector3.yAxis * (0.7 + 0.3 * math.random())
		bill:ApplyImpulse(out * BILL_SPEED * bill.AssemblyMass)
		local spin = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 2 * BILL_SPIN
		bill.AssemblyAngularVelocity = spin
		billsOut += 1
		bill.Destroying:Once(function()
			billsOut -= 1
		end)
		Debris:AddItem(bill, settings.BillSeconds)
	end
end

local function findPop(position: Vector3): Pop?
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, pop in pops do
		local at: Vector3 = pop.at.WorldPosition
		local degrees = math.deg((at - eye):Angle(position - eye))
		if (at - position).Magnitude <= settings.MergeStuds or degrees <= settings.MergeDegrees then
			return pop
		end
	end
	return nil
end

-- Sends a number to the counter once nothing has been added to it for a while.
local function waitToLeave(pop: Pop)
	while true do
		local left = pop.paidAt + settings.MergeSeconds - os.clock()
		if left <= 0 then
			break
		end
		task.wait(left)
	end
	table.remove(pops, table.find(pops, pop))
	local offset = workspace.CurrentCamera.CFrame:VectorToWorldSpace(pop.at.Billboard.StudsOffset)
	MoneyGui.collect(pop.amount, pop.at.WorldPosition + offset, pop.at.Billboard.Amount.TextSize, playCoins)
	pop.at:Destroy()
end

local function popOut(position: Vector3, amount: number)
	local pop = findPop(position)
	if pop then
		pop.amount += amount
		pop.paidAt = os.clock()
	else
		local new: Pop = { at = templates.Pop:Clone(), amount = amount, paidAt = os.clock() }
		new.at.Parent = workspace.Terrain
		table.insert(pops, new)
		task.spawn(waitToLeave, new)
		pop = new
	end
	assert(pop)
	pop.at.WorldPosition = position
	local label = pop.at.Billboard.Amount
	label.Text = `+${pop.amount}`
	label.UIScale.Scale = PUNCH_SCALE
	TweenService:Create(label.UIScale, PUNCH, { Scale = 1 }):Play()
end

function MoneyEffects.start()
	MoneyGui.start()
	remotes.Paid.OnClientEvent:Connect(function(amount: number, reason: string, position: Vector3?)
		if not position then
			MoneyGui.survive(amount)
			return
		end
		MoneyGui.hold(amount)
		if reason == "Shove" then
			position += Vector3.yAxis * settings.ShoveHeight
		end
		popOut(position, amount)
		throwBills(position, amount)
	end)
end

return MoneyEffects
