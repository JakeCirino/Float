--!strict
-- Puts copies of a character's own arms on a first person model, with its shirt. Layered
-- clothing, such as 3D jackets, is left out: it is a single piece for the whole body.
--
-- The model has a plain part for each arm, "Right Arm" and "Left Arm", which is what
-- animations move. Its bottom end is where the hand goes, and it runs up the arm from
-- there. The copies are welded to that part, and it is hidden.
--
-- Everyone's arms are scaled to the same width, so that guns look alike to big and small
-- avatars and hands fit around them.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local settings = Config.Viewmodel
-- Some hands are modeled leaning forward from the wrist. The line from their wrist to their
-- palm leans too, but by more: this is the share of it that the fingers do.
local FINGER_LEAN = 0.7
local GRIP_REACH = 0.6 -- studs from a gun's grip within which a hand is holding it

-- From the hand up, with the joint between each piece and the next.
local PIECES = { "Hand", "LowerArm", "UpperArm" }
local JOINTS = { "Wrist", "Elbow" }
-- What a copy keeps from the character. The rest is joints, scripts and the like.
local LOOKS = { "Attachment", "SurfaceAppearance", "DataModelMesh", "FaceInstance" }

local TAG = "CharacterArm" -- on everything that came from the character

local CharacterArms = {}

local function isLook(item: Instance): boolean
	for _, class in LOOKS do
		if item:IsA(class) then
			return true
		end
	end
	return false
end

local function copy(original: BasePart): BasePart
	local part = original:Clone()
	for _, item in part:GetDescendants() do
		if not isLook(item) then
			item:Destroy()
		end
	end
	part.Anchored = false
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.CastShadow = false
	part.Massless = true
	part.LocalTransparencyModifier = 0 -- first person hides the original
	return part
end

-- Returns the originals from the hand up, or nil if the character isn't all there. R6
-- characters have a single part for the whole arm.
local function findArm(character: Model, side: string): { BasePart }?
	local whole = character:FindFirstChild(side .. " Arm")
	if whole and whole:IsA("BasePart") then
		return { whole }
	end
	local parts = {}
	for i, piece in PIECES do
		local part = character:FindFirstChild(side .. piece)
		if not part or not part:IsA("BasePart") then
			return nil
		end
		parts[i] = part
	end
	return parts
end

local function getPoint(part: BasePart, name: string): CFrame
	local point = part:FindFirstChild(name)
	return if point and point:IsA("Attachment") then point.CFrame else CFrame.identity
end

-- Makes a part longer, along with the places of its attachments.
local function stretch(part: BasePart, by: number)
	local scale = Vector3.new(1, by, 1)
	part.Size *= scale
	for _, point in part:GetChildren() do
		if point:IsA("Attachment") then
			point.Position *= scale
		end
	end
end

-- Whether this hand holds the gun by its grip when nothing is happening. The right one
-- always does, and the left one joins it on pistols.
local function holdsGrip(model: Model, side: string): boolean
	local handle = model:FindFirstChild("Handle")
	local left = handle and handle:FindFirstChild("LeftHand") :: Attachment?
	return left ~= nil and (side == "Right" or left.Position.Magnitude < GRIP_REACH)
end

local function build(model: Model, guide: BasePart, side: string, originals: { BasePart })
	local scaler = Instance.new("Model")
	local parts = {}
	for i, original in originals do
		parts[i] = copy(original)
		parts[i].Parent = scaler
	end
	local forearm = parts[2] or parts[1]
	local width = (forearm.Size.X + forearm.Size.Z) / 2
	scaler:ScaleTo(settings.ArmWidth / width) -- moves attachments too

	-- The joints of each piece: the one below it, and the one above or else its top end.
	-- The hand hangs from the one above, and an arm of one piece starts at its palm.
	local function getJoints(i: number): (CFrame, CFrame)
		local part = parts[i]
		local below = if #parts == 1
			then CFrame.new(getPoint(part, `{side}GripAttachment`).Position)
			else getPoint(part, `{side}{JOINTS[math.max(i - 1, 1)]}RigAttachment`)
		local top = CFrame.new(below.X, part.Size.Y / 2, below.Z)
		return below, if parts[i + 1] then getPoint(part, `{side}{JOINTS[i]}RigAttachment`) else top
	end

	-- Everything but the hand is made longer, to keep the end of the arm out of view.
	local wrist = getJoints(1)
	local palm = wrist:PointToObjectSpace(getPoint(parts[1], `{side}GripAttachment`).Position)
	local length = 0
	for i = math.min(2, #parts), #parts do
		local below, above = getJoints(i)
		length += above.Y - below.Y
	end
	local by = math.max((settings.ArmLength + palm.Y) / length, 1)
	for i = math.min(2, #parts), #parts do
		stretch(parts[i], by)
	end

	-- Works up from the hand, in a straight line. `at` is the joint below each piece, from
	-- the guide. The palm goes where the guide ends, and the wrist bends around it. Hands on
	-- a bar across the gun have a guide that says which way is square to it.
	local square = guide:GetAttribute("Wrist") :: CFrame?
	local wristTurn = CFrame.identity
	if #parts > 1 and square then
		wristTurn = square * CFrame.Angles(-math.atan2(-palm.Z, -palm.Y) * FINGER_LEAN, 0, 0)
	elseif #parts > 1 and holdsGrip(model, side) then
		wristTurn = CFrame.Angles(-math.rad(settings.WristBend), 0, 0)
	end
	local at = CFrame.new(0, -guide.Size.Y / 2, 0) * wristTurn * CFrame.new(-palm)
	for i, part in parts do
		if i == 2 then
			at = CFrame.new(at.Position) -- the forearm runs along the guide again
		end
		local below, above = getJoints(i)
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1 = guide, part
		weld.C0, weld.C1 = at, below
		weld.Parent = part
		part:AddTag(TAG)
		part.Parent = model
		at *= below:ToObjectSpace(above)
	end
	guide.Transparency = 1
	scaler:Destroy()
end

-- Gives a model with a Humanoid the character's arms and shirt, instead of any that it
-- had. Returns false, and changes nothing, if the character has no arms yet.
function CharacterArms.wear(model: Model, character: Model): boolean
	local right, left = findArm(character, "Right"), findArm(character, "Left")
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not right or not left or not humanoid then
		return false
	end
	for _, item in model:GetChildren() do
		if item:HasTag(TAG) then
			item:Destroy()
		end
	end
	local wearer = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	wearer.RigType = humanoid.RigType -- or the shirt wouldn't fit
	build(model, model:FindFirstChild("Right Arm") :: BasePart, "Right", right)
	build(model, model:FindFirstChild("Left Arm") :: BasePart, "Left", left)
	local shirt = character:FindFirstChildOfClass("Shirt")
	if shirt then
		local worn = shirt:Clone()
		worn:AddTag(TAG)
		worn.Parent = model
	end
	return true
end

return CharacterArms
