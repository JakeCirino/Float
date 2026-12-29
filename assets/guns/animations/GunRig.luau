--!strict
-- Builds the first person rig of a gun: its pieces and a pair of arms, joined by
-- Motor6Ds so that one animation can move all of them.
--
--   Root (the camera) -> Handle (the grip) -> Right Arm
--                                          -> Body -> Left Arm, moving pieces, spares
--
-- Hands are joined to the gun, so they follow it when it tilts. The pieces' places and
-- pivots come from data/<Gun>.json, which the Blender scripts write. Positions here are in
-- "gun space": studs from the grip, with the muzzle toward -Z.

export type Spare = { mesh: string, rest: CFrame }
export type Gun = {
	hold: Vector3, -- where the grip is, from the camera
	aim: CFrame?, -- how the gun is turned in that place; straight ahead if left out
	palm: Vector3?, -- where the right hand is, from the grip; on it if left out
	shoulders: { [string]: Vector3 }?, -- instead of Shoulders below
	rolls: { [string]: number }?, -- for a hand on a bar across the gun: degrees it is turned around its arm to be palm down
	cocked: { [string]: number }?, -- degrees a piece is turned while the gun is ready
	points: { [string]: Vector3 }?, -- more attachments for the Handle, besides those in the data
	spares: { [string]: Spare }?, -- rounds and clips, hidden inside the gun until a hand has them
}
export type Data = {
	points: { [string]: { number } },
	pieces: { [string]: { position: { number }, pivot: { number }, size: { number } } },
	label: { position: { number }, normal: { number }, up: { number } }?, -- where the picture on Body goes
}

local ARM_SIZE = Vector3.new(0.5, 5, 0.5) -- long enough that the shoulders are out of view

local GunRig = {}

-- Where the shoulders are, from the camera. Arms point from here to their hand.
GunRig.Shoulders = {
	["Right Arm"] = Vector3.new(1.5, -2.5, 0.6),
	["Left Arm"] = Vector3.new(-1.6, -2.7, 0.2),
}

local function vector(list: { number }): Vector3
	return Vector3.new(list[1], list[2], list[3])
end

function GunRig.point(data: Data, name: string): Vector3
	return vector(data.points[name])
end

-- Where the gun is when nothing is happening, from the camera.
function GunRig.hold(gun: Gun): CFrame
	return CFrame.new(gun.hold) * (gun.aim or CFrame.identity)
end

-- The frame of a hand at `position`, from the camera: Y runs up the arm.
function GunRig.aimHand(gun: Gun, arm: string, position: Vector3, shoulder: Vector3?): CFrame
	local from = shoulder or gun.shoulders and gun.shoulders[arm] or GunRig.Shoulders[arm]
	local up = (from - position).Unit
	local right = (Vector3.xAxis - up * up.X).Unit
	local roll = gun.rolls and gun.rolls[arm] or 0
	return CFrame.fromMatrix(position, right, up) * CFrame.Angles(0, math.rad(roll), 0)
end

-- Where a piece turns around, in gun space, as it is when the gun is ready.
function GunRig.pivot(gun: Gun, data: Data, piece: string): CFrame
	local spare = gun.spares and gun.spares[piece]
	if spare then
		return spare.rest
	end
	local turned = gun.cocked and gun.cocked[piece] or 0
	return CFrame.new(vector(data.pieces[piece].pivot)) * CFrame.Angles(math.rad(turned), 0, 0)
end

-- The rest frame of a hand on the gun, in gun space.
function GunRig.restHand(gun: Gun, data: Data, arm: string): CFrame
	local at = if arm == "Right Arm" then gun.palm or Vector3.zero else GunRig.point(data, "LeftHand")
	local hold = GunRig.hold(gun)
	return hold:Inverse() * GunRig.aimHand(gun, arm, hold * at)
end

-- How the wrist bends to close the hand squarely around a bar across the gun, from the hand
-- at rest. It only bends as far as it must, so the hand still points back at the arm.
function GunRig.squareHand(gun: Gun, data: Data, arm: string): CFrame
	local rest = GunRig.restHand(gun, data, arm)
	local along = Vector3.xAxis * math.sign(rest.ZVector.X)
	local up = (rest.YVector - along * rest.YVector:Dot(along)).Unit
	return rest.Rotation:Inverse() * CFrame.fromMatrix(Vector3.zero, up:Cross(along), up, along)
end

local function join(part0: BasePart, part1: BasePart, c0: CFrame, c1: CFrame)
	local motor = Instance.new("Motor6D")
	motor.Name = part1.Name
	motor.Part0, motor.Part1 = part0, part1
	motor.C0, motor.C1 = c0, c1
	motor.Parent = part0
	part1.CFrame = part0.CFrame * c0 * c1:Inverse()
end

local function prepare(part: BasePart, name: string, parent: Instance)
	part.Name = name
	part.Anchored = false
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.CastShadow = false
	part.Massless = true
	part.Parent = parent
end

local function invisible(name: string, size: Vector3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Size = size
	part.Transparency = 1
	prepare(part, name, parent)
	return part
end

-- `pieces` holds the gun's meshes and `spares` those of rounds and clips. `arms` is the
-- Viewmodel, for the look of the arms. `eye` is where the camera would be.
function GunRig.build(name: string, gun: Gun, data: Data, pieces: Instance, spares: Instance, arms: Instance, eye: CFrame): Model
	local model = Instance.new("Model")
	model.Name = name

	local root = invisible("Root", Vector3.one * 0.2, model)
	root.Anchored = true
	root.CFrame = eye
	model.PrimaryPart = root
	local handle = invisible("Handle", Vector3.new(0.2, 0.4, 0.2), model)
	join(root, handle, GunRig.hold(gun), CFrame.identity)
	for _, point in { "LeftHand", "Muzzle", "Eject" } do
		local attachment = Instance.new("Attachment")
		attachment.Name = point
		attachment.Position = GunRig.point(data, point)
		attachment.Parent = handle
	end

	for point, position in gun.points or {} :: { [string]: Vector3 } do
		local attachment = Instance.new("Attachment")
		attachment.Name = point
		attachment.Position = position
		attachment.Parent = handle
	end

	local body = (pieces :: any).Body:Clone() :: BasePart
	prepare(body, "Body", model)
	local bodyAt = vector(data.pieces.Body.position)
	join(handle, body, CFrame.identity, CFrame.new(-bodyAt))

	for piece, info in data.pieces do
		if piece ~= "Body" then
			local part = (pieces :: any)[piece]:Clone() :: BasePart
			prepare(part, piece, model)
			-- C1 is where the pivot is on the piece, however far it is turned at rest.
			local c1 = CFrame.new(vector(info.pivot) - vector(info.position))
			join(body, part, CFrame.new(-bodyAt) * GunRig.pivot(gun, data, piece), c1)
		end
	end
	if data.label then
		-- Its Front face, which has the picture, lies on the gun.
		local label = (pieces :: any).Label:Clone() :: BasePart
		prepare(label, "Label", model)
		local at = vector(data.label.position)
		local face = CFrame.lookAt(at, at + vector(data.label.normal), vector(data.label.up))
		join(body, label, CFrame.new(-bodyAt) * face, CFrame.new(0, 0, -label.Size.Z / 2))
	end
	for spare, info in gun.spares or {} :: { [string]: Spare } do
		local part = (spares :: any)[info.mesh]:Clone() :: BasePart
		prepare(part, spare, model)
		join(body, part, CFrame.new(-bodyAt) * info.rest, CFrame.identity)
	end

	for _, arm in { "Right Arm", "Left Arm" } do
		local part = (arms :: any)[arm]:Clone() :: BasePart
		part.Size = ARM_SIZE
		prepare(part, arm, model)
		local rest = GunRig.restHand(gun, data, arm)
		local hand = CFrame.new(0, -ARM_SIZE.Y / 2, 0)
		if gun.rolls and gun.rolls[arm] then
			part:SetAttribute("Wrist", GunRig.squareHand(gun, data, arm)) -- for CharacterArms
		end
		if arm == "Right Arm" then
			join(handle, part, rest, hand)
		else
			join(body, part, CFrame.new(-bodyAt) * rest, hand)
		end
	end

	-- A Humanoid, so that the arms can wear a shirt.
	local humanoid = (arms :: any).Humanoid:Clone() :: Humanoid
	humanoid.EvaluateStateMachine = false
	humanoid.RequiresNeck = false
	humanoid.BreakJointsOnDeath = false
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	if not humanoid:FindFirstChildOfClass("Animator") then
		Instance.new("Animator").Parent = humanoid
	end
	humanoid.Parent = model
	return model
end

return GunRig
