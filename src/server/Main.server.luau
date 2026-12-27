local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Balls = require(script.Parent.Balls)
local Guns = require(script.Parent.Guns)
local RaftBuilder = require(script.Parent.RaftBuilder)
local Rounds = require(script.Parent.Rounds)
local Shoves = require(script.Parent.Shoves)
local Wallet = require(script.Parent.Wallet)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

WaveMotion.start(workspace:WaitForChild("Rafts"))
RaftBuilder.start()
Shoves.start()
Balls.start()
Guns.start()
Rounds.start()

Players.PlayerAdded:Connect(Wallet.join)
for _, player in Players:GetPlayers() do
	Wallet.join(player)
end

local function leave(player: Player)
	-- First, as both can give them money.
	Shoves.leave(player)
	RaftBuilder.reset(player)
	Wallet.leave(player)
end
Players.PlayerRemoving:Connect(leave)
game:BindToClose(function()
	for _, player in Players:GetPlayers() do
		task.spawn(leave, player)
	end
	Wallet.waitForSaves()
end)

print("[float] server started")
