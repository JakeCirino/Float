--!strict
-- Shows what phase the round is in and how long is left. The layout is
-- StarterGui.RoundGui in the place.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local state = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("RoundState")
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("RoundGui") :: any
local status = gui.Status
local result = gui.Result

local TITLES = {
	Lobby = "Next round",
	Build = "Build your raft",
	Flood = "Survive the flood",
}
local HURRY_SECONDS = 5 -- the countdown turns red for the last few
local HURRY_COLOR = Color3.fromHex("#FF6B62")

local timeColor = status.Time.TextColor3

local RoundGui = {}

local function update()
	local endsAt = state:GetAttribute("EndsAt") :: number?
	status.Title.Text = if endsAt then TITLES[state:GetAttribute("Phase")] or "" else "Waiting for players"
	status.Time.Visible = endsAt ~= nil
	if endsAt then
		local left = math.max(0, math.ceil(endsAt - workspace:GetServerTimeNow()))
		status.Time.Text = string.format("%d:%02d", left // 60, left % 60)
		status.Time.TextColor3 = if left <= HURRY_SECONDS then HURRY_COLOR else timeColor
	end
	local text = state:GetAttribute("Result") :: string?
	result.Visible = text ~= nil
	local earned = player:GetAttribute("Earned") :: number? -- nil for whoever sat the round out
	result.Text = if text and earned then `{text:gsub("%w$", "%0.")} You earned ${earned}` else text or ""
end

function RoundGui.start()
	gui.Enabled = Config.Round.Enabled
	if not Config.Round.Enabled then
		return
	end
	task.spawn(function()
		while true do
			update()
			task.wait(0.1)
		end
	end)
end

return RoundGui
