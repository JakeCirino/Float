local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WaveMotion = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WaveMotion"))

WaveMotion.start(workspace:WaitForChild("Rafts"))

print("[float] client started")
