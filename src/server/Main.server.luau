local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Guns = require(script.Parent.Guns)
local RaftBuilder = require(script.Parent.RaftBuilder)
local Rounds = require(script.Parent.Rounds)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

WaveMotion.start(workspace:WaitForChild("Rafts"))
RaftBuilder.start()
Guns.start()
Rounds.start()

print("[float] server started")
