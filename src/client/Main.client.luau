local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildController = require(script.Parent:WaitForChild("BuildController"))
local WaveMotion = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WaveMotion"))

WaveMotion.start(workspace:WaitForChild("Rafts"))
BuildController.start()

print("[float] client started")
