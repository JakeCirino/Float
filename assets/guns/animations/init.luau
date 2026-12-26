--!strict
-- Builds the gun rigs and their animations in the open place. Run from Studio's edit
-- mode: see "Animations as built" in .kiro/specs/gun-models/design.md.
--
-- Rigs go in Workspace.PropShowcase.GunRigs. Clips go where the Animation Editor keeps
-- its own, so it can load and edit them. Running this again replaces both, including any
-- changes made to them by hand.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local ClipBuilder = require(script.ClipBuilder)
local GunClips = require(script.GunClips)
local GunRig = require(script.GunRig)

local GunAnimations = {}

GunAnimations.Defs = GunClips
GunAnimations.Preview = require(script.Preview)
GunAnimations.install = require(script.Install)

local function replace(parent: Instance, name: string, class: string): Instance
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local new = Instance.new(class)
	new.Name = name
	new.Parent = parent
	return new
end

-- Writes only some of a gun's clips, and leaves its rig and other clips alone.
function GunAnimations.buildClips(id: string, names: { string })
	local folder = (ServerStorage :: any).RBX_ANIMSAVES[id]
	local def = GunClips[id]
	local data = require((script :: any).data[id]) :: any
	for _, clip in def.clips do
		if table.find(names, clip.name) then
			local old = folder:FindFirstChild(clip.name)
			if old then
				old:Destroy()
			end
			ClipBuilder.build(clip, def.gun, data).Parent = folder
		end
	end
end

-- `eyes` says where each rig's camera goes. Guns that aren't in it are left alone.
function GunAnimations.build(eyes: { [string]: CFrame })
	local showcase = (workspace :: any).PropShowcase
	local rigs = showcase:FindFirstChild("GunRigs") or replace(showcase, "GunRigs", "Folder")
	local saves = ServerStorage:FindFirstChild("RBX_ANIMSAVES") or replace(ServerStorage, "RBX_ANIMSAVES", "Model")
	for id, eye in eyes do
		local def = GunClips[id]
		local data = require((script :: any).data[id]) :: any
		local pieces = showcase.Guns:FindFirstChild(id, true)
		local old = rigs:FindFirstChild(id)
		if old then
			old:Destroy()
		end
		local rig = GunRig.build(id, def.gun, data, pieces, showcase.Guns["Shells and clips"], ReplicatedStorage.Viewmodel, eye)
		rig.Parent = rigs

		local folder = replace(saves, id, "Model")
		for _, clip in def.clips do
			ClipBuilder.build(clip, def.gun, data).Parent = folder
		end
		local link = Instance.new("ObjectValue") -- how the Animation Editor finds them
		link.Name = "AnimSaves"
		link.Value = folder
		link.Parent = rig
	end
end

return GunAnimations
