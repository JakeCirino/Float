local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildController = require(script.Parent:WaitForChild("BuildController"))
local GunController = require(script.Parent:WaitForChild("GunController"))
local RoundGui = require(script.Parent:WaitForChild("RoundGui"))
local SoundOutput = require(script.Parent:WaitForChild("SoundOutput"))
local Viewmodel = require(script.Parent:WaitForChild("Viewmodel"))
local WaveMotion = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WaveMotion"))

WaveMotion.start(workspace:WaitForChild("Rafts"))
SoundOutput.start()
BuildController.start()
RoundGui.start()
Viewmodel.start()
GunController.start()

print("[float] client started")
