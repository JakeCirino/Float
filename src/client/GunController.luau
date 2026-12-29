--!strict
-- Shoots and reloads the gun the player is holding, and shows everyone's shots.
--
-- The flash, sound, kick, ammo and animations of the player's own gun don't wait for the
-- server: GunState runs here as well as there. What a shot hit is up to the server, so
-- tracers, holes and hit marks wait for its answer: see Guns.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(shared:WaitForChild("Config"))
local GunEffects = require(script.Parent:WaitForChild("GunEffects"))
local GunGui = require(script.Parent:WaitForChild("GunGui"))
local GunRules = require(shared:WaitForChild("GunRules"))
local GunState = require(shared:WaitForChild("GunState"))
local HarpoonController = require(script.Parent:WaitForChild("HarpoonController"))
local Scope = require(script.Parent:WaitForChild("Scope"))
local Viewmodel = require(script.Parent:WaitForChild("Viewmodel"))

local remotes = shared:WaitForChild("Remotes") :: any
local player = Players.LocalPlayer
local Result = GunRules.Result

-- Every gun this machine has held, by its Tool. The server hands out new Tools with full
-- ammo, so old ones are forgotten along with theirs.
local guns: { [Tool]: GunState.Gun } = setmetatable({}, { __mode = "k" }) :: any
local held: Tool? = nil
local pressed = false -- a press that hasn't been dealt with yet, so quick taps count
local aimTapped = false -- a touch button has turned the scope or the spinning on, as fingers can't hold it
local ejectedShot: number? = nil -- the shotAt of the last shot whose casing was thrown out

local GunController = {}

local function addAction(
	context: InputContext, name: string, keys: { Enum.KeyCode }, button: GuiButton?, type: Enum.InputActionType?
): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	action.Type = type or Enum.InputActionType.Bool
	for _, key in keys do
		local binding = Instance.new("InputBinding")
		binding.Name = key.Name
		binding.KeyCode = key
		binding.Parent = action
	end
	if button then
		local touch = Instance.new("InputBinding")
		touch.Name = "Button"
		touch.UIButton = button
		touch.Parent = action
	end
	action.Parent = context
	return action
end

local function createContext(name: string): InputContext
	local context = Instance.new("InputContext")
	context.Name = name
	context.Enabled = false
	context.Parent = ReplicatedStorage
	return context
end

-- Takes out the next gun, or the one before, cheapest first. The hotbar only has
-- slots for 10 guns, so this is the way to the rest.
local function switchGun(step: number)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local backpack = player:FindFirstChildOfClass("Backpack")
	if not humanoid or not backpack then
		return
	end
	local carried: { Tool } = {}
	local current = 0
	for _, def in Config.Guns do
		local inHand = held ~= nil and held.Name == def.id
		local tool = if inHand then held else backpack:FindFirstChild(def.id) :: Tool?
		if tool then
			table.insert(carried, tool)
			current = if inHand then #carried else current
		end
	end
	if #carried == 0 then
		return
	end
	local index = if current == 0 and step < 0 then #carried else (current - 1 + step) % #carried + 1
	humanoid:EquipTool(carried[index])
end

-- The handle to show another player's shot from, or the one in view for our own.
local function findHandle(shooter: Player): BasePart?
	if shooter == player then
		return Viewmodel.getHandle()
	end
	local tool = shooter.Character and shooter.Character:FindFirstChildOfClass("Tool")
	return tool and tool:FindFirstChild("Handle") :: BasePart?
end

-- The air that comes out of a ball launcher or a harpoon gun.
local function puff(handle: any)
	local muzzle: Vector3 = handle.Muzzle.WorldPosition
	GunEffects.burst("Puff", muzzle, (muzzle - handle.Position).Unit, true)
end

local function showShot(
	shooter: Player, id: string, ends: { Vector3 }, normals: { Vector3 }, results: { number }
)
	local def = GunRules.getDef(id)
	if not def then
		return
	end
	local handle = findHandle(shooter) :: any
	local muzzle: Vector3? = handle and handle.Muzzle.WorldPosition
	if handle and shooter ~= player then
		GunEffects.fire(handle)
		if GunRules.isShover(def) then
			puff(handle)
		end
	end

	local best = Result.Missed
	for i, position in ends do
		local result = results[i]
		if muzzle then
			GunEffects.tracer(muzzle, position)
		end
		if result == Result.Destroyed then
			GunEffects.burst("Break", position, normals[i])
		elseif result ~= Result.Missed then
			GunEffects.burst("Impact", position, normals[i], best ~= Result.Missed) -- one thud per shot
		end
		best = math.max(best, result)
	end
	if shooter == player and best >= Result.Damaged then
		GunGui.showHit(best)
	end
end

-- Everything about a shot that doesn't depend on what it hits.
local function fire(gun: GunState.Gun, handle: BasePart)
	local def = gun.def
	local look = workspace.CurrentCamera.CFrame
	remotes.Shoot:FireServer(look.Position, look.LookVector)
	if GunRules.isShover(def) then
		puff(handle)
	end
	if def.harpoon then
		HarpoonController.shoot(def, look.Position, look.LookVector)
	end
	GunEffects.fire(handle)
	Viewmodel.kick(def.kick)
	Scope.kick(def.kick)
end

-- Yanks the raft that the player's harpoon is stuck in.
local function pull(gun: GunState.Gun, now: number)
	if HarpoonController.isStuck() and GunState.pull(gun, now) then
		remotes.PullHarpoon:FireServer()
		HarpoonController.pull()
		Viewmodel.kick(-gun.def.kick / 2) -- the line tugs at the gun
	end
end

local function pose(gun: GunState.Gun, handle: BasePart, now: number)
	local clip, elapsed = GunState.getClip(gun, now)
	if clip == "Fire" then
		-- Guns that are cycled by hand throw it out well after the shot, or once they are
		-- taken out again if they were put away before that. Guns that spin shoot again so soon
		-- that a frame may never land after it, so they throw it out right away. They also show
		-- this clip while they spin without shooting.
		local ejects = Viewmodel.getMark("Fire", "Eject") or 0
		local casing = gun.def.casing -- ball launchers have none
		if casing and gun.shotAt and (elapsed >= ejects or gun.def.windUp) and ejectedShot ~= gun.shotAt then
			ejectedShot = gun.shotAt
			GunEffects.eject(handle, casing, player.Character)
		end
		if gun.def.locksOpen and gun.loaded == 0 then
			elapsed = math.min(elapsed, ejects)
		end
	end
	if gun.def.harpoon then
		-- The hand brings the next one from out of view. The slack is only there once it is loaded.
		Viewmodel.showPiece("Harpoon", gun.loaded > 0 or clip == "Reload")
		Viewmodel.showPiece("Line", gun.loaded > 0)
	end
	local slowing = GunState.getSpinDown(gun, now)
	Viewmodel.pose(clip, elapsed, if slowing then "SpinDown" else nil, slowing)
end

-- `zoom` is that of the gun in view, or nil if it has no scope.
local function setScope(zoom: number?, on: boolean, dt: number)
	Scope.update(if on then zoom else nil, dt)
	Viewmodel.setScoped(on)
	GunGui.setScope(zoom ~= nil, on)
end

function GunController.start()
	GunGui.start()
	HarpoonController.start(findHandle, function()
		GunGui.showHit(Result.Damaged)
	end, function()
		for _, gun in guns do
			GunState.recover(gun, os.clock())
		end
	end)
	local gunContext = createContext("GunContext")
	local shootAction = addAction(gunContext, "Shoot", { Enum.KeyCode.MouseLeftButton, Enum.KeyCode.ButtonR2 }, GunGui.shootButton)
	local reloadAction = addAction(gunContext, "Reload", { Enum.KeyCode.R, Enum.KeyCode.ButtonX }, GunGui.reloadButton)
	-- Looks through the scope, or spins a gun that has to without shooting. None does both.
	local aimAction = addAction(gunContext, "Aim", { Enum.KeyCode.MouseRightButton, Enum.KeyCode.ButtonL2 })
	local scopeTapAction = addAction(gunContext, "ScopeTap", {}, GunGui.scopeButton)
	local spinTapAction = addAction(gunContext, "SpinTap", {}, GunGui.spinButton)
	-- On even with empty hands, to take out the first gun.
	local switchContext = createContext("GunSwitchContext")
	local wheelAction = addAction(switchContext, "Wheel", { Enum.KeyCode.MouseWheel }, nil, Enum.InputActionType.Direction1D)
	local nextAction = addAction(switchContext, "Next", { Enum.KeyCode.DPadRight })
	local previousAction = addAction(switchContext, "Previous", { Enum.KeyCode.DPadLeft })

	shootAction.Pressed:Connect(function()
		pressed = true
	end)
	reloadAction.Pressed:Connect(function()
		local gun = held and guns[held]
		if gun and GunState.startReload(gun, os.clock()) then
			remotes.Reload:FireServer()
		end
	end)
	for _, action in { scopeTapAction, spinTapAction } do
		action.Pressed:Connect(function()
			aimTapped = not aimTapped
		end)
	end
	wheelAction.StateChanged:Connect(function(value: any)
		if value ~= 0 then
			switchGun(if value > 0 then -1 else 1)
		end
	end)
	nextAction.Pressed:Connect(function()
		switchGun(1)
	end)
	previousAction.Pressed:Connect(function()
		switchGun(-1)
	end)

	-- Before animations are worked out, so that a pose shows in this very frame.
	RunService.PreAnimation:Connect(function(dt)
		local now = os.clock()
		local character = player.Character
		local tool = character and character:FindFirstChildOfClass("Tool")
		local def = if tool and player:GetAttribute("InRound") then GunRules.getDef(tool.Name) else nil
		local current = if def then tool else nil
		if current ~= held then
			local old = held and guns[held]
			if old then
				GunState.putAway(old, now)
			end
			held = current
			aimTapped = false
			if current and def then
				guns[current] = guns[current] or GunState.create(def)
				GunState.draw(guns[current], now)
			end
		end

		local gun = held and guns[held]
		local handle = gun and Viewmodel.getHandle()
		switchContext.Enabled = player:GetAttribute("InRound") == true
		if gunContext.Enabled ~= (handle ~= nil) then
			gunContext.Enabled = handle ~= nil
			GunGui.setShown(handle ~= nil)
		end
		local tapped = pressed
		pressed = false
		if not gun or not handle then
			if gun then
				GunState.release(gun, now)
			end
			setScope(nil, false, dt)
			return
		end

		GunState.advance(gun, now)
		local holding = shootAction:GetState() :: boolean
		local aiming = aimTapped or aimAction:GetState() :: boolean
		if not holding and not aiming then
			GunState.release(gun, now)
		elseif GunState.windUp(gun, now, 0) then
			remotes.WindUp:FireServer()
		end
		local wantsShot = tapped or (gun.def.automatic and holding)
		if wantsShot and GunState.shoot(gun, now, 0) then
			fire(gun, handle)
		elseif tapped and gun.out then
			pull(gun, now)
		elseif tapped then
			local rounds = GunState.stopReload(gun, now)
			if rounds then
				remotes.StopReload:FireServer(rounds)
			elseif gun.loaded == 0 and not gun.reload and now >= gun.readyAt then
				GunEffects.click()
			end
		end
		pose(gun, handle, now)
		setScope(gun.def.zoom, aiming and GunState.canScope(gun, now), dt)
		GunGui.setSpins(gun.def.windUp ~= nil)
		GunGui.setAmmo(gun.loaded, gun.spare)
		GunGui.setPulls(gun.out == true and HarpoonController.isStuck())
	end)

	remotes.ShotFired.OnClientEvent:Connect(showShot)
	remotes.SyncGun.OnClientEvent:Connect(function(tool: Tool?, packed: GunState.Packed)
		local gun = tool and guns[tool]
		if gun then
			GunState.apply(gun, packed, os.clock())
			if gun.def.harpoon and not gun.out then
				HarpoonController.remove()
			end
		end
	end)
end

return GunController
