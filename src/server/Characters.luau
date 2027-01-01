--!strict
-- Finds players' characters and moves them, for everything on the server that has to put
-- someone somewhere.

local STANDING_HEIGHT = 4 -- studs from the ground to the middle of a tall avatar, and a little over

-- The last move each player was sent on, so that one which had to wait for a character can tell
-- that it was overtaken.
local lastMoves: { [Player]: {} } = setmetatable({}, { __mode = "k" }) :: any

local Characters = {}

function Characters.getLivingHumanoid(player: Player): Humanoid?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return if humanoid and humanoid.Health > 0 and humanoid.RootPart then humanoid else nil
end

-- Stands the player on a spot, giving them a new character first if they need one. That takes a
-- moment, and if they are sent somewhere else meanwhile, they go there instead.
function Characters.standAt(player: Player, spot: Vector3, facing: Vector3)
	local move = {}
	lastMoves[player] = move
	if not Characters.getLivingHumanoid(player) and player.Parent then
		-- Fails if the player leaves meanwhile.
		local loaded = pcall(function()
			player:LoadCharacterAsync()
		end)
		if not loaded or lastMoves[player] ~= move then
			return
		end
	end
	if player.Character then
		local position = spot + Vector3.yAxis * STANDING_HEIGHT
		player.Character:PivotTo(CFrame.lookAlong(position, facing))
	end
end

return Characters
