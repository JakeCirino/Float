--!strict
-- Puts a finished gun where the game uses it, from its rig in PropShowcase.GunRigs, its
-- clips in ServerStorage.RBX_ANIMSAVES and its look in GunLook:
--
--   ReplicatedStorage.GunRigs.<id>  the gun and arms in first person, with its Clips and Sounds
--   ReplicatedStorage.Guns.<id>     the Tool other players see
--
-- Installing a gun again replaces both. Its clips have to be published again too: that is
-- the only way to be sure that they are the ones in the place. To change only what a gun
-- sounds like, use installSounds, which leaves the clips alone.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GunLook = require(script.Parent.GunLook)

local FLASH_TEXTURE = "rbxassetid://872910628"
local FLASH_COLOR = ColorSequence.new(Color3.new(1, 0.839216, 0.670588), Color3.new(1, 0.917647, 0.435294))
-- Attributes of a clip that make no sound: its markers for other things, and its length.
local SILENT = { Eject = true, MagDrop = true, Length = true }

local function create(class: string, name: string, parent: Instance, properties: { [string]: any }): any
	local instance = Instance.new(class) :: any
	instance.Name = name
	for property, value in properties do
		instance[property] = value
	end
	instance.Parent = parent
	return instance
end

-- The sound of a shot.
local function addShot(handle: any, look: GunLook.Look)
	local player = create("AudioPlayer", "Fired", handle, { Asset = `rbxassetid://{look.sound}`, Volume = look.volume })
	create("Wire", "FiredWire", handle, { SourceInstance = player, TargetInstance = handle.FiredEmitter })
end

-- The muzzle flash and the sound, which GunEffects plays.
local function addEffects(handle: any, look: GunLook.Look)
	local muzzle = handle.Muzzle.Position
	local side = Vector3.xAxis * look.flash / 2
	local left = create("Attachment", "Flash0", handle, { Position = muzzle - side })
	local right = create("Attachment", "Flash1", handle, { Position = muzzle + side })
	create("Beam", "Flash", handle, {
		Attachment0 = left, Attachment1 = right, Width0 = look.flash, Width1 = look.flash,
		Texture = FLASH_TEXTURE, TextureSpeed = 0, Color = FLASH_COLOR, Transparency = NumberSequence.new(0),
		LightEmission = 1, FaceCamera = true, Segments = 5, Enabled = false,
	})
	create("AudioEmitter", "FiredEmitter", handle, {})
	addShot(handle, look)
	if look.eject then
		local at = handle.Eject.Position
		local up = if math.abs(look.eject.Unit.Y) > 0.9 then Vector3.zAxis else Vector3.yAxis
		handle.Eject.CFrame = CFrame.lookAlong(at, look.eject, up) * CFrame.Angles(0, math.rad(90), 0)
	end
end

local function addClips(rig: Instance, saves: Instance)
	local clips = create("Folder", "Clips", rig, {})
	for _, saved in saves:GetChildren() do
		local source = saved:Clone() :: KeyframeSequence
		local clip = create("Animation", saved.Name, clips, {})
		local length = 0
		for _, frame in source:GetChildren() :: { any } do
			length = math.max(length, frame.Time)
			for _, mark in frame:GetChildren() do
				if mark:IsA("KeyframeMarker") then
					clip:SetAttribute(mark.Name, frame.Time)
				end
			end
		end
		clip:SetAttribute("Length", length)
		source.Name = "Source"
		source.Parent = clip
	end
end

-- One AudioPlayer for each marker that makes a sound, which Viewmodel plays.
local function addSounds(rig: any, look: GunLook.Look)
	-- Checked first, so that a gun that is wrong keeps the sounds it has.
	local parts = look.handling.parts
	local marked = {}
	for _, clip in rig.Clips:GetChildren() do
		for mark in clip:GetAttributes() do
			assert(parts[mark] or SILENT[mark], `{rig.Name} has no sound for {mark} in {clip.Name}`)
			marked[mark] = true
		end
	end
	for mark in parts do
		assert(marked[mark], `{rig.Name} has a sound for {mark}, but no clip with that marker`)
	end
	local motor = look.motor
	for clip in if motor then motor.clips else {} do
		assert(rig.Clips:FindFirstChild(clip), `{rig.Name} has a motor for {clip}, but no such clip`)
	end

	local folder = create("Folder", "Sounds", rig, {})
	local function add(name: string, part: NumberRange, volume: number): any
		local player = create("AudioPlayer", name, folder, {
			Asset = `rbxassetid://{look.handling.asset}`, Volume = volume, PlaybackRegion = part,
		})
		create("Wire", "Wire", player, { SourceInstance = player, TargetInstance = rig.Handle.FiredEmitter })
		return player
	end
	for mark, part in parts do
		add(mark, part, look.handling.volume)
	end
	if motor then
		-- The only one that repeats. It has the pitches of each clip as attributes.
		local player = add("Motor", motor.part, motor.volume)
		player.Looping = true
		player.LoopRegion = motor.part
		for clip, pitches in motor.clips do
			player:SetAttribute(clip, pitches)
		end
	end
end

local function buildTool(id: string, rig: any, look: GunLook.Look): Tool
	local tool = Instance.new("Tool")
	tool.Name = id
	tool.CanBeDropped = false
	tool.ManualActivationOnly = true
	tool.TextureId = `rbxthumb://type=Asset&id={look.icon}&w=150&h=150`
	local handle: any = nil
	for _, part in rig:GetChildren() do
		-- Without the arms, or the rounds and clips that hide in the stock.
		local isSpare = part.Name == "Shell" or part.Name == "Round" or part.Name == "Clip" or part.Name == "Rounds"
		if part:IsA("BasePart") and part.Name ~= "Root" and not part.Name:find("Arm") and not isSpare then
			local copy = part:Clone()
			for _, joint in copy:GetChildren() do
				if joint:IsA("Motor6D") then
					joint:Destroy()
				end
			end
			copy.Parent = tool
			if part.Name == "Handle" then
				handle = copy
			end
		end
	end
	for _, part in tool:GetChildren() do
		if part ~= handle then
			create("WeldConstraint", "WeldConstraint", part, { Part0 = handle, Part1 = part })
		end
	end
	return tool
end

local function install(id: string)
	local look = assert(GunLook.Guns[id], `{id} has no look`)
	local shown = (workspace :: any).PropShowcase.GunRigs[id]
	local rigs = ReplicatedStorage:FindFirstChild("GunRigs") or create("Folder", "GunRigs", ReplicatedStorage, {})
	local guns = (ReplicatedStorage :: any).Guns
	for _, parent in { rigs, guns } do
		local old = parent:FindFirstChild(id)
		if old then
			old:Destroy()
		end
	end

	local rig = shown:Clone()
	local saves = rig.AnimSaves.Value
	rig.AnimSaves:Destroy()
	rig:PivotTo(CFrame.identity) -- the Root is the primary part, so the camera is at zero
	rig.Root.CFrame = CFrame.identity
	addEffects(rig.Handle, look)
	addClips(rig, saves)
	addSounds(rig, look)
	rig.Parent = rigs
	buildTool(id, rig, look).Parent = guns
end

-- Replaces only the sounds of a gun that is already installed.
local function installSounds(id: string)
	local look = assert(GunLook.Guns[id], `{id} has no look`)
	local rig = (ReplicatedStorage :: any).GunRigs[id]
	local tool = (ReplicatedStorage :: any).Guns[id]
	local old = rig.Sounds
	addSounds(rig, look)
	old:Destroy()
	for _, handle in { rig.Handle, tool.Handle } do
		handle.Fired:Destroy()
		handle.FiredWire:Destroy()
		addShot(handle, look)
	end
end

return { install = install, installSounds = installSounds }
