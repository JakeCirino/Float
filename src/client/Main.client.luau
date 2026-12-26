local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildController = require(script.Parent:WaitForChild("BuildController"))
local RoundGui = require(script.Parent:WaitForChild("RoundGui"))
local WaveMotion = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WaveMotion"))

WaveMotion.start(workspace:WaitForChild("Rafts"))
BuildController.start()
RoundGui.start()

print("[float] client started")
