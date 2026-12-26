--!strict
-- Turns a short description of a gun animation into a KeyframeSequence.
--
-- Clips say where things are in gun space (see GunRig) and this works out the joints.
-- Only parts that are keyed get poses, so clips stay easy to edit by hand.

local GunRig = require(script.Parent.GunRig)

export type Ease = "InOut" | "In" | "Out" | "Linear" | "Hold" -- Hold stays put until the next key
-- A point in gun space, a point from the camera, or a point on a piece, given as where that
-- point is in gun space while the piece is at rest.
export type Spot = Vector3 | { eye: Vector3 } | { on: string, at: Vector3 }
-- How far a piece is from rest, or a point from the camera to bring `grab` to.
export type Placement = CFrame | { eye: Vector3, grab: Vector3, turn: CFrame? }
-- For hands, `shoulder` is where the arm comes from, if that isn't the gun's usual place. It
-- swings the elbow out of the way.
export type Key<T> = { t: number, to: T, ease: Ease?, shoulder: Vector3? }
export type Clip = {
	name: string,
	length: number,
	looped: boolean?,
	gun: { Key<CFrame> }, -- the whole gun, turning around the grip
	right: { Key<Spot?> }, -- hands; no spot means where they normally hold the gun
	left: { Key<Spot?> },
	pieces: { [string]: { Key<Placement> } },
	marks: { [string]: number }, -- moments the game can react to, by name
}

local ClipBuilder = {}

function ClipBuilder.new(name: string, length: number): Clip
	return { name = name, length = length, gun = {}, right = {}, left = {}, pieces = {}, marks = {} }
end

-- Keys a piece together with the hand moving it, so that they stay together.
function ClipBuilder.carry(clip: Clip, piece: string, hand: "left" | "right", grab: Vector3, keys: { Key<Placement> })
	local track = clip.pieces[piece] or {}
	clip.pieces[piece] = track
	for _, key in keys do
		table.insert(track, key)
		table.insert((clip :: any)[hand], { t = key.t, to = { on = piece, at = grab }, ease = key.ease, shoulder = key.shoulder })
	end
end

local function eased(ease: Ease?, x: number): number
	if ease == "Hold" then
		return if x < 1 then 0 else 1
	elseif ease == "Linear" then
		return x
	elseif ease == "In" then
		return x ^ 3
	elseif ease == "Out" then
		return 1 - (1 - x) ^ 3
	end
	return if x < 0.5 then 4 * x ^ 3 else 1 - 4 * (1 - x) ^ 3
end

local function sample(keys: { Key<CFrame> }, t: number): CFrame
	local before: Key<CFrame>? = nil
	for _, key in keys do
		if key.t <= t then
			before = key
		elseif not before then
			return key.to
		else
			return before.to:Lerp(key.to, eased(before.ease, (t - before.t) / (key.t - before.t)))
		end
	end
	return if before then before.to else CFrame.identity
end

local STYLES: { [string]: { any } } = {
	InOut = { Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.InOut },
	In = { Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.In },
	Out = { Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out },
	Linear = { Enum.PoseEasingStyle.Linear, Enum.PoseEasingDirection.In },
	Hold = { Enum.PoseEasingStyle.Constant, Enum.PoseEasingDirection.Out },
}

-- A hand that stays on the gun while it tilts has to be keyed along with it, for its arm
-- to keep pointing at the shoulder.
local function withGunKeys(keys: { Key<any> }, gunKeys: { Key<CFrame> }): { Key<any> }
	local all = {}
	local function add(key: Key<any>)
		table.insert(all, key)
	end
	for _, key in keys do
		add(key)
	end
	for _, gunKey in gunKeys do
		local before: Key<any>?, after: Key<any>? = nil, nil
		local taken = false
		for _, key in keys do
			if math.abs(key.t - gunKey.t) < 0.02 then
				taken = true
			elseif key.t < gunKey.t then
				before = key
			elseif not after then
				after = key
			end
		end
		local onGun = not (before and before.to) and not (after and after.to)
		if onGun and not taken then
			add({ t = gunKey.t, to = nil, ease = gunKey.ease } :: any)
		end
	end
	table.sort(all, function(a, b)
		return a.t < b.t
	end)
	return all
end

function ClipBuilder.build(clip: Clip, gun: GunRig.Gun, data: GunRig.Data): KeyframeSequence
	local function sorted<T>(keys: { Key<T> }): { Key<T> }
		local copy = table.clone(keys)
		table.sort(copy, function(a, b)
			return a.t < b.t
		end)
		for i = 2, #copy do
			assert(copy[i].t - copy[i - 1].t > 1e-4, `{clip.name}: two keys for one part at {copy[i].t}`)
		end
		assert(#copy == 0 or copy[#copy].t <= clip.length + 1e-4, `{clip.name}: key after the end`)
		return copy
	end

	-- Joint tracks by part name.
	local tracks: { [string]: { Key<CFrame> } } = {}
	local gunKeys = sorted(clip.gun)
	tracks.Handle = gunKeys
	local function gunAt(t: number): CFrame -- from the camera
		return GunRig.hold(gun) * sample(gunKeys, t)
	end

	for piece, keys in clip.pieces do
		local pivot = GunRig.pivot(gun, data, piece)
		local track = {}
		for _, key in sorted(keys) do
			local to: any = key.to
			if typeof(to) ~= "CFrame" then
				-- In gun space first, then relative to the pivot's own frame.
				local target = gunAt(key.t):PointToObjectSpace(to.eye)
				local turn = to.turn or CFrame.identity
				local moved = CFrame.new(target) * turn * CFrame.new(-to.grab)
				to = pivot:Inverse() * moved * pivot
			end
			table.insert(track, { t = key.t, to = to, ease = key.ease })
		end
		tracks[piece] = track
	end

	for arm, keys in { ["Right Arm"] = clip.right, ["Left Arm"] = clip.left } do
		local rest = GunRig.restHand(gun, data, arm)
		local track = {}
		for _, key in withGunKeys(sorted(keys :: any), gunKeys) do
			local frame = gunAt(key.t)
			local spot = key.to or rest.Position
			local to: CFrame
			do
				local position: Vector3
				if typeof(spot) == "Vector3" then
					position = frame * spot
				elseif spot.eye then
					position = spot.eye
				else
					local pivot = GunRig.pivot(gun, data, spot.on)
					position = frame * (pivot * sample(tracks[spot.on], key.t) * pivot:Inverse() * spot.at)
				end
				to = rest:Inverse() * frame:Inverse() * GunRig.aimHand(gun, arm, position, key.shoulder)
			end
			table.insert(track, { t = key.t, to = to, ease = key.ease })
		end
		tracks[arm] = track
	end

	local sequence = Instance.new("KeyframeSequence")
	sequence.Name = clip.name
	sequence.Loop = clip.looped == true
	sequence.Priority = Enum.AnimationPriority.Action
	local frames: { [number]: Keyframe } = {}
	local function frameAt(t: number): Keyframe
		local id = math.round(t * 1000)
		local frame = frames[id]
		if not frame then
			frame = Instance.new("Keyframe")
			frame.Time = t
			frame.Parent = sequence
			frames[id] = frame
		end
		return frame
	end
	local function poseFor(parent: Instance, name: string): Pose
		local pose = parent:FindFirstChild(name) :: Pose?
		if not pose then
			pose = Instance.new("Pose");
			(pose :: Pose).Name = name;
			(pose :: Pose).Weight = 0; -- only here to hold other poses until it gets a key
			(pose :: Pose).Parent = parent
		end
		return pose :: Pose
	end
	frameAt(0)
	frameAt(clip.length)
	for part, track in tracks do
		for _, key in track do
			local pose = poseFor(poseFor(frameAt(key.t), "Root"), "Handle")
			if part == "Right Arm" then
				pose = poseFor(pose, part)
			elseif part ~= "Handle" then
				pose = poseFor(poseFor(pose, "Body"), part)
			end
			pose.Weight = 1
			pose.CFrame = key.to
			local style = STYLES[key.ease or "InOut"]
			pose.EasingStyle, pose.EasingDirection = style[1], style[2]
		end
	end
	for name, t in clip.marks do
		assert(t <= clip.length, `{clip.name}: marker {name} after the end`)
		local marker = Instance.new("KeyframeMarker")
		marker.Name = name
		marker.Parent = frameAt(t)
	end
	return sequence
end

return ClipBuilder
