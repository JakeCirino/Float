local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RaftBuilder = require(script.Parent.RaftBuilder)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

WaveMotion.start(workspace:WaitForChild("Rafts"))
RaftBuilder.start()

print("[float] server started")
