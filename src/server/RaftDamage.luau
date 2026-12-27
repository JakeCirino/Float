--!strict
-- Hurts raft parts. A part that runs out of health is gone, along with its lift.
-- Whatever only it was holding on floats off by itself: see RaftBuilder.finish.

local Shoves = require(script.Parent.Shoves)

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

-- Returns the UserId of whoever built the raft, or nil for the example rafts in the place.
function RaftDamage.getOwner(part: BasePart): number?
	local raft = part:FindFirstAncestorOfClass("Model")
	return if raft then raft:GetAttribute("OwnerId") :: number? else nil
end

-- Returns whether that destroyed the part, and how much health it took.
function RaftDamage.damage(part: BasePart, amount: number): (boolean, number)
	local health = part:GetAttribute("Health") :: number
	if health > amount then
		part:SetAttribute("Health", health - amount)
		return false, amount
	end
	local raft = part:FindFirstAncestorOfClass("Model")
	if raft then
		Shoves.losePart(raft)
	end
	part:Destroy()
	return true, health
end

return RaftDamage
