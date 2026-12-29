--!strict
-- What balls and harpoons do to a raft: it slides more easily for a while, and whoever did it is
-- paid. Every ball that hits or harpoon that pulls pays the same, its weapon's `pay` in Config, however
-- far the raft goes. A ball can touch rafts many times, so Balls makes sure that it is paid once.
-- Only the raft's heaviest piece counts, and not what has broken off it.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Wallet = require(script.Parent.Wallet)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

local Shoves = {}

-- Returns the raft that a part belongs to and the root of its heaviest piece, or nil if the part
-- isn't on that piece.
local function findBody(part: BasePart): (Model?, BasePart?)
	local raft = part:FindFirstAncestorOfClass("Model")
	if not raft then
		return nil, nil
	end
	local body: BasePart?, most = nil, 0
	for _, other in raft:GetChildren() do
		local root = if other:IsA("BasePart") then other.AssemblyRootPart else nil
		if root and root.AssemblyMass > most then
			body, most = root, root.AssemblyMass
		end
	end
	if not body or part.AssemblyRootPart ~= body then
		return nil, nil
	end
	return raft, body
end

-- Lets the raft slide more easily for a while.
function Shoves.loosen(part: BasePart)
	local raft = findBody(part)
	if raft then
		WaveMotion.loosen(raft)
	end
end

-- Pays for moving the raft that a part belongs to, and returns whether it did. The player's own
-- raft pays nothing, and neither do the examples in the place, which have no owner.
function Shoves.pay(player: Player, gun: Config.GunDef, part: BasePart): boolean
	local raft, body = findBody(part)
	local owner = raft and raft:GetAttribute("OwnerId")
	if not body or not gun.pay or not owner or owner == player.UserId then
		return false
	end
	Wallet.earn(player, gun.pay, "Shove", body.AssemblyCenterOfMass)
	return true
end

return Shoves
