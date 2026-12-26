--!strict
-- Hurts raft parts. A part that runs out of health is gone, along with its lift.
-- Whatever only it was holding on floats off by itself: see RaftBuilder.finish.

local rafts = workspace:WaitForChild("Rafts")

local RaftDamage = {}

-- Returns the raft part something belongs to, or nil if it isn't on a raft. Hollow
-- parts have several colliders, but only the main one has health.
function RaftDamage.findPart(hit: Instance): BasePart?
	local part = if hit:GetAttribute("Health") then hit else hit.Parent
	if part and part:IsA("BasePart") and part:GetAttribute("Health") and part:IsDescendantOf(rafts) then
		return part
	end
	return nil
end

function RaftDamage.isOwnedBy(part: BasePart, player: Player): boolean
	local raft = part:FindFirstAncestorOfClass("Model")
	return raft ~= nil and raft:GetAttribute("OwnerId") == player.UserId
end

-- Returns whether that destroyed the part.
function RaftDamage.damage(part: BasePart, amount: number): boolean
	local health = part:GetAttribute("Health") :: number - amount
	if health > 0 then
		part:SetAttribute("Health", health)
		return false
	end
	part:Destroy()
	return true
end

return RaftDamage
