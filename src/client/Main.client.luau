local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildController = require(script.Parent:WaitForChild("BuildController"))
local RoundGui = require(script.Parent:WaitForChild("RoundGui"))
local Viewmodel = require(script.Parent:WaitForChild("Viewmodel"))
local WaveMotion = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WaveMotion"))

WaveMotion.start(workspace:WaitForChild("Rafts"))
BuildController.start()
RoundGui.start()
Viewmodel.start()

print("[float] client started")
