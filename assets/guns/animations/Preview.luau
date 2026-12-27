--!strict
-- For looking at the animations in edit mode, as the player would see them.
-- Call clear() when done: the sheet is in StarterGui, where captures can see it.

local StarterGui = game:GetService("StarterGui")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local StarterPlayer = game:GetService("StarterPlayer")

local FIELD_OF_VIEW = 70
local ASPECT = 16 / 9

-- `wearer` is a character to take the arms from. Without one, they are plain blocks.
local Preview = { wearer = nil :: Model? }

-- Calls `visit` with the rig posed at each of `times`, by the engine's own playback.
local function play(id: string, clip: string, times: { number }, visit: (Model, number) -> ())
	local rig = (workspace :: any).PropShowcase.GunRigs[id]:Clone()
	rig.Parent = workspace
	if Preview.wearer then
		require((StarterPlayer :: any).StarterPlayerScripts.Client.CharacterArms:Clone()).wear(rig, Preview.wearer)
	end
	local animation = Instance.new("Animation")
	animation.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(rig.AnimSaves.Value[clip])
	local track = rig.Humanoid.Animator:LoadAnimation(animation) :: AnimationTrack
	while track.Length == 0 do
		task.wait() -- still loading
	end
	track:Play(0, 1, 0)
	for _, t in times do
		-- The very end counts as stopped.
		track.TimePosition = math.min(t, track.Length - 0.001)
		rig.Humanoid.Animator:StepAnimations(0)
		task.wait()
		visit(rig, t)
	end
	track:Stop(0)
	rig:Destroy()
end

local function getClips(id: string): any
	return (workspace :: any).PropShowcase.GunRigs[id].AnimSaves.Value
end

function Preview.length(id: string, clip: string): number
	local last = 0
	for _, frame in getClips(id)[clip]:GetChildren() do
		last = math.max(last, frame.Time)
	end
	return last
end

function Preview.clear()
	local old = StarterGui:FindFirstChild("GunPreview")
	if old then
		old:Destroy()
	end
end

-- Fills the screen with frames of the clips, each { gun, clip, time }. A CFrame
-- after those is a camera to look from instead, relative to the player's.
function Preview.sheet(shots: { { any } }, columns: number)
	Preview.clear()
	local gui = Instance.new("ScreenGui")
	gui.Name = "GunPreview"
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 1000
	local rows = math.ceil(#shots / columns)
	for i, shot in shots do
		local view = Instance.new("ViewportFrame")
		view.Size = UDim2.new(1 / columns, -2, 1 / rows, -2)
		view.Position = UDim2.fromScale((i - 1) % columns / columns, (i - 1) // columns / rows)
		view.BackgroundColor3 = Color3.fromRGB(120, 160, 190)
		view.Ambient = Color3.fromRGB(150, 150, 150)
		view.LightDirection = Vector3.new(-0.4, -1, -0.5)
		local label = Instance.new("TextLabel")
		label.Text = `{shot[1]} {shot[2]} {string.format("%.2f", shot[3])}`
		label.Size, label.BackgroundTransparency = UDim2.new(1, 0, 0, 16), 1
		label.TextColor3, label.TextSize = Color3.new(1, 1, 1), 14
		label.TextXAlignment = Enum.TextXAlignment.Left
		label.Parent = view
		play(shot[1], shot[2], { shot[3] }, function(rig)
			local copy = rig:Clone()
			local camera = Instance.new("Camera")
			camera.CFrame = (copy :: any).Root.CFrame * (shot[4] or CFrame.identity)
			camera.FieldOfView = FIELD_OF_VIEW
			camera.Parent = view
			view.CurrentCamera = camera
			copy.Parent = view
		end)
		view.Parent = gui
	end
	gui.Parent = StarterGui
end

-- Plays all of a gun's clips and lists every moment the shoulder end of an arm shows.
function Preview.check(id: string): { string }
	local problems = {}
	local tangent = math.tan(math.rad(FIELD_OF_VIEW / 2))
	for _, clip in getClips(id):GetChildren() do
		local times = {}
		for t = 0, Preview.length(id, clip.Name), 1 / 30 do
			table.insert(times, t)
		end
		play(id, clip.Name, times, function(rig, t)
			for _, name in { "Right Arm", "Left Arm" } do
				local arm = (rig :: any)[name] :: BasePart
				for _, x in { -0.5, 0.5 } do
					for _, z in { -0.5, 0.5 } do
						local corner = arm.CFrame * (arm.Size * Vector3.new(x, 0.5, z))
						local seen = (rig :: any).Root.CFrame:PointToObjectSpace(corner)
						local depth = -seen.Z
						if depth > 0.05 and math.abs(seen.Y) < depth * tangent and math.abs(seen.X) < depth * tangent * ASPECT then
							table.insert(problems, `{id} {clip.Name} {string.format("%.2f", t)}: the shoulder of {name} shows`)
						end
					end
				end
			end
		end)
	end
	return problems
end

return Preview
