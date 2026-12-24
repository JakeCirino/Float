local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

WaveMotion.start(workspace:WaitForChild("Rafts"))

print("[float] server started")
