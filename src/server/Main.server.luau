local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Balls = require(script.Parent.Balls)
local Guns = require(script.Parent.Guns)
local Purchases = require(script.Parent.Purchases)
local RaftBuilder = require(script.Parent.RaftBuilder)
local RaftTests = require(script.Parent.RaftTests)
local RoomDoors = require(script.Parent.RoomDoors)
local Rounds = require(script.Parent.Rounds)
local Wallet = require(script.Parent.Wallet)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

WaveMotion.start(workspace:WaitForChild("Rafts"))
RaftBuilder.start()
RoomDoors.start()
RaftTests.start()
Balls.start()
Guns.start()
Rounds.start()

-- Both before anyone's money loads: receipts arrive as soon as a player joins.
Purchases.start()
Wallet.beforeLastSave(RaftBuilder.reset)

Players.PlayerAdded:Connect(Wallet.join)
for _, player in Players:GetPlayers() do
	Wallet.join(player)
end

Players.PlayerRemoving:Connect(function(player)
	RaftBuilder.reset(player) -- first, as it can give them money
	Wallet.leave(player)
end)

print("[float] server started")
