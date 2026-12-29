--!strict
-- How every gun is held, and its Fire, Reload and Equip clips. Times are in seconds.
--
-- Points are in gun space, in studs: X right, Y up, muzzle toward -Z, zero at the grip.
-- How far pieces travel is from .kiro/specs/gun-models. Recoil isn't in the clips: that
-- is up to the springs in Viewmodel.luau.

local ClipBuilder = require(script.Parent.ClipBuilder)
local GunRig = require(script.Parent.GunRig)

type Clip = ClipBuilder.Clip
export type Def = {
	model: string?, -- for guns that share one model: whose data and clips they use. Their own if left out
	gun: GunRig.Gun,
	clips: { Clip },
}

local new, carry = ClipBuilder.new, ClipBuilder.carry
local v = Vector3.new
local REST = CFrame.identity

-- Out of view, where the left and right hands get rounds and magazines from.
local POCKET = v(-0.7, -3.3, -1.7)
local RIGHT_POCKET = v(1.3, -3, -1.6)

-- Straight stocks run back along the forearm. This far down, the stock lies on top of it
-- instead of poking out through it.
local UNDER_STOCK = v(0.05, -0.2, 0)

local function move(x: number, y: number, z: number): CFrame
	return CFrame.new(x, y, z)
end

local function turn(x: number, y: number, z: number): CFrame
	return CFrame.fromOrientation(math.rad(x), math.rad(y), math.rad(z))
end

-- The gun moved by `offset` and turned: up at the muzzle, to the left, counterclockwise.
local function tilt(offset: Vector3, pitch: number, yaw: number, roll: number): CFrame
	return CFrame.new(offset) * CFrame.fromOrientation(math.rad(pitch), math.rad(yaw), math.rad(roll))
end

-- Brings the gun up from below the screen, a touch too far, and settles it.
local function equip(length: number, twoHands: boolean): Clip
	local clip = new("Equip", length)
	clip.gun = {
		{ t = 0, to = tilt(v(-0.1, -2.2, 0.5), -58, 12, -15), ease = "Out" },
		{ t = length * 0.65, to = tilt(v(0, 0.04, 0), 2.5, 0, 2) },
		{ t = length, to = REST },
	}
	if twoHands then
		clip.left = { { t = 0, to = { eye = POCKET }, ease = "InOut" }, { t = length * 0.75 } }
	end
	return clip
end

-- A piece that is thrown back by the shot and returns.
local function cycle(clip: Clip, piece: string, travel: number, back: number, forward: number)
	clip.pieces[piece] = {
		{ t = 0, to = REST, ease = "Linear" },
		{ t = back, to = move(0, 0, travel), ease = "Linear" },
		{ t = forward, to = REST },
	}
	clip.marks.Eject = back
end

-- A hand pulls a piece back and lets go of it. It can start out open already.
local function pull(clip: Clip, piece: string, hand: "left" | "right", grab: Vector3, travel: number, t: number, open: boolean?)
	local back = move(0, 0, travel)
	if open then
		carry(clip, piece, hand, grab, { { t = t, to = move(0, 0, travel - 0.03) }, { t = t + 0.12, to = back } })
	else
		carry(clip, piece, hand, grab, { { t = t, to = REST }, { t = t + 0.16, to = back } })
	end
	local release = t + if open then 0.12 else 0.16
	-- The hand stays where it let go while the piece snaps shut.
	table.insert(clip.pieces[piece], { t = release + 0.06, to = back, ease = "In" })
	table.insert(clip.pieces[piece], { t = release + 0.12, to = REST })
	table.insert((clip :: any)[hand], { t = release + 0.1, to = grab + v(0.03, 0, travel + 0.05) })
	clip.marks.BoltBack = release
	clip.marks.BoltForward = release + 0.12
	return release + 0.12
end

---------------------------------------------------------------------- pistols

type Pistol = {
	hold: Vector3,
	cocked: { [string]: number }?,
	travel: number,
	out: Vector3, -- how far the magazine slides along the grip to come clear of it
	grab: Vector3,
	fire: number,
}

-- Reload starts with the slide locked back. EarlyReload is for when rounds remain: the
-- slide stays shut, so only the magazine is swapped.
local function pistolReload(def: Pistol, early: boolean): Clip
	local reload = new(if early then "EarlyReload" else "Reload", 1.6)
	local up = tilt(v(-0.1, 0.5, 0), 16, 22, -52)
	reload.gun = {
		{ t = 0, to = REST },
		{ t = 0.22, to = up },
		{ t = 0.86, to = up, ease = "Out" },
		{ t = 0.92, to = up * tilt(v(0, 0.07, 0), 3, 0, 0) }, -- the magazine slams home
		{ t = 1.6, to = REST },
	}
	reload.marks = { MagOut = 0.14, MagDrop = 0.45, MagIn = 0.9 }
	if early then
		table.insert(reload.gun, { t = 1.25, to = tilt(v(-0.04, 0.1, 0.02), 4, 5, -7) })
	else
		local lowered = tilt(v(-0.08, 0.22, 0.03), 9, 12, -14)
		table.insert(reload.gun, { t = 1.06, to = lowered, ease = "InOut" })
		table.insert(reload.gun, { t = 1.2, to = lowered, ease = "Out" })
		table.insert(reload.gun, { t = 1.25, to = tilt(v(-0.07, 0.19, -0.03), 5, 10, -11) }) -- the slide too
		reload.pieces.Slide = {
			{ t = 0, to = move(0, 0, def.travel), ease = "Hold" },
			{ t = 1.2, to = move(0, 0, def.travel), ease = "In" },
			{ t = 1.25, to = REST },
		}
		reload.marks.SlideForward = 1.25
	end
	local clear = CFrame.new(def.out)
	reload.left = { { t = 0 }, { t = 0.3, to = { eye = POCKET } } }
	reload.pieces.Magazine = {
		{ t = 0, to = REST, ease = "Hold" },
		{ t = 0.14, to = REST, ease = "In" },
		{ t = 0.28, to = clear, ease = "Linear" },
		{ t = 0.45, to = { eye = v(0.5, -4, -1.9), grab = def.grab }, ease = "Hold" }, -- falls out of view
	}
	carry(reload, "Magazine", "left", def.grab, {
		{ t = 0.5, to = { eye = POCKET, grab = def.grab }, ease = "Out" },
		{ t = 0.76, to = clear * move(0, -0.08, 0.02), ease = "InOut" },
		{ t = 0.9, to = REST },
	})
	-- Out from under the grip, then back to holding it.
	table.insert(reload.left, { t = 1.0, to = def.grab + v(-0.15, -0.15, 0.05) })
	table.insert(reload.left, { t = 1.25 })
	return reload
end

local function pistol(def: Pistol): Def
	local fire = new("Fire", def.fire)
	local open = if def.cocked then 1 / 60 else 0 -- after the hammer has fallen
	fire.pieces.Slide = {
		{ t = 0, to = REST, ease = "Linear" },
		{ t = open + 2 / 60, to = move(0, 0, def.travel), ease = "Linear" },
		{ t = def.fire, to = REST },
	}
	if open > 0 then
		table.insert(fire.pieces.Slide, 2, { t = open, to = REST, ease = "Linear" })
		-- Ready guns are cocked. The hammer falls, and the slide pushes it back again
		-- well before it gets there.
		fire.pieces.Hammer = {
			{ t = 0, to = REST, ease = "Linear" },
			{ t = open, to = turn(-45, 0, 0), ease = "Linear" },
			{ t = open + 0.4 / 60, to = turn(-20, 0, 0), ease = "Linear" },
			{ t = open + 0.8 / 60, to = REST },
		}
	end
	fire.marks.Eject = open + 2 / 60

	return {
		gun = { hold = def.hold, cocked = def.cocked },
		clips = { fire, pistolReload(def, false), pistolReload(def, true), equip(0.4, true) },
	}
end

---------------------------------------------------------------------- box magazines

type Swap = {
	grab: Vector3, -- where the left hand holds the magazine
	rock: number, -- degrees it turns forward to unlatch
	drop: number, -- studs down to clear the gun
	pace: number, -- 1 is normal, more is slower
	tilt: CFrame,
}

-- Swaps the magazine. Returns when the new one is in.
local function swapMagazine(clip: Clip, def: Swap): number
	local s = def.pace
	local unlatched = turn(def.rock, 0, 0)
	local out = move(0, -def.drop, 0) * unlatched
	clip.gun = { { t = 0, to = REST }, { t = 0.25 * s, to = def.tilt } }
	table.insert(clip.left, { t = 0 })
	table.insert(clip.left, { t = 0.12 * s, to = def.grab + v(-0.5, -0.2, 0.1) })
	local keys: { any } = { { t = 0.26 * s, to = REST } }
	if def.rock > 0 then
		table.insert(keys, { t = 0.38 * s, to = unlatched, ease = "In" })
	end
	table.insert(keys, { t = 0.52 * s, to = out, ease = "Linear" })
	table.insert(keys, { t = 0.68 * s, to = { eye = POCKET, grab = def.grab, turn = unlatched } })
	table.insert(keys, { t = 0.82 * s, to = { eye = POCKET, grab = def.grab, turn = unlatched }, ease = "Out" })
	table.insert(keys, { t = 1.08 * s, to = out * move(-0.03, -0.05, 0) })
	if def.rock > 0 then
		table.insert(keys, { t = 1.22 * s, to = unlatched, ease = "In" })
	end
	local seated = (if def.rock > 0 then 1.34 else 1.22) * s
	table.insert(keys, { t = seated, to = REST })
	carry(clip, "Magazine", "left", def.grab, keys)
	-- The gun jumps as it clicks in.
	table.insert(clip.gun, { t = seated - 0.03, to = def.tilt, ease = "Out" })
	table.insert(clip.gun, { t = seated + 0.04, to = def.tilt * tilt(v(0, 0.06, 0), 2, 0, 1.5) })
	clip.marks.MagOut = 0.26 * s
	clip.marks.MagIn = seated
	return seated
end

-- The AK47 and RPK, whose joints are the same, and the Barrett.
local function rockIn(def: { hold: Vector3, swap: Swap, handle: Vector3, travel: number, length: number, equip: number, bolt: CFrame }): Def
	local fire = new("Fire", 0.1)
	cycle(fire, "Bolt", def.travel, 2 / 60, 0.1)

	local reload = new("Reload", def.length)
	local seated = swapMagazine(reload, def.swap)
	table.insert(reload.left, { t = seated + 0.08, to = def.swap.grab + v(-0.05, -0.08, 0) })
	table.insert(reload.left, { t = seated + 0.36 })
	-- Then the right hand lets go of the grip to pull the bolt.
	local t = seated + 0.36
	table.insert(reload.right, { t = seated + 0.06 })
	local shut = pull(reload, "Bolt", "right", def.handle, def.travel, t)
	table.insert(reload.right, { t = shut + 0.24 })
	table.insert(reload.gun, { t = t - 0.04, to = def.bolt })
	table.insert(reload.gun, { t = t + 0.18, to = def.bolt * move(0, 0, 0.07) })
	table.insert(reload.gun, { t = shut, to = def.bolt * move(0, 0, -0.03) })
	table.insert(reload.gun, { t = def.length, to = REST })
	return { gun = { hold = def.hold }, clips = { fire, reload, equip(def.equip, true) } }
end

---------------------------------------------------------------------- one round at a time

local SHELL = v(0, -0.06, 0.2) -- where a hand holds a shell, from its middle

-- Three clips: ReloadStart, ReloadLoop once per shell, and ReloadEnd, which gets the
-- gun back to rest and is given a start by this.
local function shells(def: { port: Vector3, tube: Vector3, rest: CFrame, tilt: CFrame }): (Clip, Clip, Clip)
	local start = new("ReloadStart", 0.35)
	start.gun = { { t = 0, to = REST }, { t = 0.35, to = def.tilt } }
	start.left = { { t = 0 }, { t = 0.35, to = { eye = POCKET } } }

	local function at(position: Vector3, pitch: number): CFrame
		return def.rest:Inverse() * CFrame.new(position) * turn(pitch, 0, 0)
	end
	local loop = new("ReloadLoop", 0.55)
	loop.looped = true
	loop.gun = {
		{ t = 0, to = def.tilt },
		{ t = 0.27, to = def.tilt, ease = "Out" },
		{ t = 0.36, to = def.tilt * tilt(v(0, 0.03, -0.03), 1.5, 0, 1) },
		{ t = 0.55, to = def.tilt },
	}
	local grab = def.rest * SHELL
	local pocket = { eye = POCKET, grab = grab }
	carry(loop, "Shell", "left", grab, {
		{ t = 0, to = pocket, ease = "Out" },
		{ t = 0.2, to = at(def.port + v(0, -0.24, 0.12), 24) },
		{ t = 0.28, to = at(def.port + v(0, -0.02, 0), 14), ease = "Linear" },
	})
	-- The thumb pushes it into the tube, and it hides in the stock until the next one.
	table.insert(loop.pieces.Shell, { t = 0.37, to = at(def.tube, 0), ease = "Hold" })
	table.insert(loop.pieces.Shell, { t = 0.38, to = REST, ease = "Hold" })
	table.insert(loop.pieces.Shell, { t = 0.55, to = pocket })
	table.insert(loop.left, { t = 0.37, to = def.port + v(0, -0.08, -0.12) })
	table.insert(loop.left, { t = 0.55, to = { eye = POCKET } })
	loop.marks.ShellIn = 0.36

	local finish = new("ReloadEnd", 0.8)
	finish.gun = { { t = 0, to = def.tilt } }
	finish.left = { { t = 0, to = { eye = POCKET } } }
	return start, loop, finish
end

local function pumpShotgun(): Def
	local pumpGrip = v(0, -0.07, -2.205)
	-- The left hand slides the pump back and forward again.
	local function pump(clip: Clip, t: number)
		carry(clip, "Pump", "left", pumpGrip, {
			{ t = t, to = REST, ease = "InOut" },
			{ t = t + 0.15, to = move(0, 0, 0.5) },
			{ t = t + 0.19, to = move(0, 0, 0.5), ease = "InOut" },
			{ t = t + 0.35, to = REST },
		})
		table.insert(clip.gun, { t = t, to = tilt(v(0, 0.03, 0), 2, 1, -4) })
		table.insert(clip.gun, { t = t + 0.15, to = tilt(v(-0.03, 0.02, 0.1), 5, 3, -10) })
		table.insert(clip.gun, { t = t + 0.35, to = tilt(v(-0.02, 0, -0.05), 1, 1, -5) })
		clip.marks.PumpBack = t + 0.15
		clip.marks.PumpForward = t + 0.35
	end
	local fire = new("Fire", 0.7)
	table.insert(fire.gun, { t = 0, to = REST })
	pump(fire, 0.17)
	table.insert(fire.gun, { t = 0.7, to = REST })
	table.insert(fire.left, { t = 0.7 })
	fire.marks.Eject = 0.32

	local rest = CFrame.new(0, -0.16, 0.82)
	local start, loop, finish = shells({
		port = v(0, -0.02, -0.965),
		tube = v(0, 0.075, -1.38),
		rest = rest,
		tilt = tilt(v(-0.2, 0.32, 0.1), 16, 14, -62),
	})
	pump(finish, 0.28)
	table.insert(finish.gun, { t = 0.8, to = REST })
	table.insert(finish.left, { t = 0.8 })
	return {
		gun = { hold = v(0.72, -0.95, -2.1), palm = UNDER_STOCK, spares = { Shell = { mesh = "ShotgunShell", rest = rest } } },
		clips = { fire, start, loop, finish, equip(0.5, true) },
	}
end

local function semiShotgun(): Def
	local fire = new("Fire", 0.2)
	cycle(fire, "Bolt", 0.45, 0.05, 0.2)

	local rest = CFrame.new(0, 0.47, 0.55)
	local function load(): (Clip, Clip, Clip)
		return shells({
			port = v(0, 0.23, -1.05),
			tube = v(0, 0.38, -1.55),
			rest = rest,
			tilt = tilt(v(-0.2, 0.05, 0.1), 16, 14, -62),
		})
	end
	-- With shells left the bolt is closed, so the gun just goes back to the left hand.
	local earlyStart, earlyLoop, earlyFinish = load()
	for _, clip in { earlyStart, earlyLoop, earlyFinish } do
		clip.name = "Early" .. clip.name
	end
	table.insert(earlyFinish.left, { t = 0.34 })
	table.insert(earlyFinish.gun, { t = 0.34, to = tilt(v(-0.07, 0.02, 0.03), 5, 5, -16), ease = "Out" })
	table.insert(earlyFinish.gun, { t = 0.52, to = tilt(v(0, -0.03, 0.02), -1, 0, 2) })
	table.insert(earlyFinish.gun, { t = 0.8, to = REST })

	-- Empty, so the bolt is locked open until the right hand hits its release.
	local start, loop, finish = load()
	local back = move(0, 0, 0.45)
	start.pieces.Bolt = { { t = 0, to = back, ease = "Hold" }, { t = 0.35, to = back } }
	loop.pieces.Bolt = { { t = 0, to = back, ease = "Hold" }, { t = 0.55, to = back } }
	finish.pieces.Bolt = {
		{ t = 0, to = back, ease = "Hold" },
		{ t = 0.34, to = back, ease = "In" },
		{ t = 0.39, to = REST },
	}
	local release = v(0.13, 0.32, -0.95)
	finish.right = { { t = 0 }, { t = 0.24, to = release + v(0.15, 0, 0) }, { t = 0.33, to = release }, { t = 0.42, to = release + v(0.1, -0.05, 0.05) }, { t = 0.65 } }
	table.insert(finish.left, { t = 0.3 })
	local shown = tilt(v(-0.1, 0, 0.05), 5, 8, 14)
	table.insert(finish.gun, { t = 0.26, to = shown, ease = "Out" })
	table.insert(finish.gun, { t = 0.39, to = shown * tilt(v(-0.03, 0, -0.04), 0, 1.5, 2) })
	table.insert(finish.gun, { t = 0.8, to = REST })
	finish.marks.BoltForward = 0.39
	return {
		gun = { hold = v(0.75, -1.15, -1.95), spares = { Shell = { mesh = "ShotgunShell", rest = rest } } },
		clips = { fire, start, loop, finish, earlyStart, earlyLoop, earlyFinish, equip(0.5, true) },
	}
end

local function kar98(): Def
	local knob = v(0.37, -0.09, -0.26)
	local up = turn(0, 0, 90)
	local open = move(0, 0, 0.6) * up
	local shown = tilt(v(-0.12, 0.02, 0.05), 3, 6, 16)
	local rest = CFrame.new(0, -0.1, 0.57)

	local fire = new("Fire", 1.15)
	fire.gun = {
		{ t = 0, to = REST, ease = "Hold" },
		{ t = 0.15, to = REST },
		{ t = 0.36, to = shown },
		{ t = 0.58, to = shown * move(0, 0, 0.06) },
		{ t = 0.78, to = shown * move(0, 0, -0.03) },
		{ t = 1.15, to = REST },
	}
	fire.right = { { t = 0 }, { t = 0.15 } }
	carry(fire, "Bolt", "right", knob, {
		{ t = 0.32, to = REST },
		{ t = 0.42, to = up },
		{ t = 0.56, to = open },
		{ t = 0.62, to = open },
		{ t = 0.76, to = up },
		{ t = 0.86, to = REST },
	})
	table.insert(fire.right, { t = 1.08 })
	fire.marks = { BoltBack = 0.56, Eject = 0.56, BoltForward = 0.76 }

	-- The scope is in the way of a clip, so rounds go in one by one, from the right.
	local tilted = tilt(v(-0.2, 0.05, 0.1), 6, 14, 24)
	local start = new("ReloadStart", 0.75)
	start.gun = { { t = 0, to = REST }, { t = 0.3, to = tilted } }
	start.right = { { t = 0 } }
	carry(start, "Bolt", "right", knob, {
		{ t = 0.2, to = REST },
		{ t = 0.31, to = up },
		{ t = 0.46, to = open, ease = "Hold" },
	})
	start.right[#start.right].ease = "InOut"
	table.insert(start.right, { t = 0.75, to = { eye = RIGHT_POCKET } })
	table.insert(start.gun, { t = 0.75, to = tilted })
	start.marks.BoltBack = 0.46

	local loop = new("ReloadLoop", 0.6)
	loop.looped = true
	loop.gun = {
		{ t = 0, to = tilted },
		{ t = 0.34, to = tilted, ease = "Out" },
		{ t = 0.43, to = tilted * tilt(v(0, -0.03, 0), 0, 0, -1.5) },
		{ t = 0.6, to = tilted },
	}
	loop.pieces.Bolt = { { t = 0, to = open, ease = "Hold" }, { t = 0.6, to = open } }
	local grab = rest * v(0.27, 0.08, 0.14)
	local function at(position: Vector3, pitch: number, yaw: number): CFrame
		return rest:Inverse() * CFrame.new(position) * turn(pitch, yaw, 0)
	end
	carry(loop, "Round", "right", grab, {
		{ t = 0, to = { eye = RIGHT_POCKET, grab = grab }, ease = "In" },
		{ t = 0.1, to = at(v(0.5, -0.3, -0.55), 10, 6), ease = "Out" }, -- around the stock, not through it
		{ t = 0.24, to = at(v(0.24, 0.42, -0.78), -8, 12) },
		{ t = 0.34, to = at(v(0.03, 0.27, -0.83), -8, 0), ease = "In" },
		{ t = 0.42, to = at(v(0, 0.1, -0.84), 0, 0), ease = "Hold" },
	})
	loop.right[#loop.right].ease = "InOut"
	table.insert(loop.pieces.Round, { t = 0.47, to = REST, ease = "Hold" })
	table.insert(loop.pieces.Round, { t = 0.6, to = { eye = RIGHT_POCKET, grab = grab } })
	table.insert(loop.right, { t = 0.6, to = { eye = RIGHT_POCKET } })
	loop.marks.ShellIn = 0.42

	local finish = new("ReloadEnd", 0.85)
	finish.gun = {
		{ t = 0, to = tilted },
		{ t = 0.27, to = tilted },
		{ t = 0.43, to = shown * move(0, 0, -0.04) },
		{ t = 0.85, to = REST },
	}
	finish.right = { { t = 0, to = { eye = RIGHT_POCKET } } }
	finish.pieces.Bolt = { { t = 0, to = open, ease = "Hold" } }
	carry(finish, "Bolt", "right", knob, {
		{ t = 0.27, to = open },
		{ t = 0.42, to = up },
		{ t = 0.53, to = REST },
	})
	table.insert(finish.right, { t = 0.78 })
	finish.marks.BoltForward = 0.42

	return {
		gun = { hold = v(0.72, -0.98, -2.05), palm = UNDER_STOCK, spares = { Round = { mesh = "RifleRound", rest = rest } } },
		clips = { fire, start, loop, finish, equip(0.55, true) },
	}
end

---------------------------------------------------------------------- the others

-- The SKS's clip and its rounds lie along the stock, inside it, until they are needed.
local SKS_CLIP = CFrame.new(0, -0.14, 0.7) * turn(-90, 0, 0)
local SKS_ROUNDS = CFrame.new(0, -0.16, 0.74) * turn(-102, 0, 0)

-- `early` is with rounds still in the gun: the bolt starts closed, so the right hand opens
-- it first. The left hand holds the gun until then, and has less time to get the clip.
local function sksReload(early: boolean): Clip
	local pocketAt = if early then 0.44 else 0.26
	local raisedAt = if early then 0.46 else 0.3
	local aboveAt = if early then 0.7 else 0.6
	local inAt = if early then 0.83 else 0.76

	local clipRest, roundsRest = SKS_CLIP, SKS_ROUNDS
	local clipIn, roundsIn, roundsDown = move(0, 0.665, -0.755), move(0, 0.665, -0.93), move(0, 0.022, -0.93)

	local reload = new(if early then "EarlyReload" else "Reload", 2.2)
	local down = tilt(v(-0.05, -0.05, 0.1), 0, 26, -20)
	reload.gun = {
		{ t = 0, to = REST },
		{ t = 0.3, to = down },
		{ t = 0.92, to = down },
		{ t = 1.1, to = down * tilt(v(0, -0.06, 0), -2, 0, 0) }, -- pushed down with the rounds
		{ t = 1.3, to = down },
		{ t = 1.62, to = tilt(v(-0.1, 0.02, 0.05), 3, 6, 12) },
		{ t = 1.8, to = tilt(v(-0.1, 0.02, 0), 2, 5, 10) },
		{ t = 2.2, to = REST },
	}
	local held = v(-0.27, -0.2, 0.12) -- on the clip, from its middle
	local grab = clipRest * held
	local function clipAt(place: CFrame): CFrame
		return clipRest:Inverse() * place
	end
	local function roundsAt(place: CFrame): CFrame
		return roundsRest:Inverse() * place
	end
	local above = move(-0.05, 0.55, 0)
	reload.left = { { t = 0 }, { t = pocketAt, to = { eye = POCKET } } }
	if early then
		table.insert(reload.left, 2, { t = 0.28 })
	end
	reload.pieces.Clip = { { t = 0, to = REST, ease = "Hold" } }
	carry(reload, "Clip", "left", grab, {
		{ t = raisedAt, to = { eye = POCKET, grab = grab, turn = clipRest.Rotation:Inverse() }, ease = "Out" },
		{ t = aboveAt, to = clipAt(above * clipIn) },
		{ t = inAt, to = clipAt(clipIn) },
	})
	-- The rounds come along on the clip.
	local onClip = clipIn:Inverse() * roundsIn
	reload.pieces.Rounds = {
		{ t = 0, to = REST, ease = "Hold" },
		{ t = raisedAt, to = { eye = POCKET, grab = roundsRest * (onClip:Inverse() * held), turn = roundsRest.Rotation:Inverse() }, ease = "Out" },
		{ t = aboveAt, to = roundsAt(above * roundsIn) },
		{ t = inAt, to = roundsAt(roundsIn), ease = "Hold" },
		{ t = 0.94, to = roundsAt(roundsIn), ease = "InOut" },
		{ t = 1.1, to = roundsAt(roundsDown), ease = "Hold" },
		{ t = 1.8, to = REST }, -- the bolt has just closed over them
	}
	-- The hand moves on top of the rounds and presses them down.
	table.insert(reload.left, { t = 0.92, to = v(-0.27, 0.98, -0.93) })
	table.insert(reload.left, { t = 1.1, to = v(-0.27, 0.62, -0.93) })
	-- Then it pulls the empty clip off and throws it away.
	local gone = { eye = v(-2.2, -3.2, -2), grab = grab, turn = clipRest.Rotation:Inverse() * turn(0, 0, 40) }
	carry(reload, "Clip", "left", grab, {
		{ t = 1.24, to = clipAt(clipIn) },
		{ t = 1.36, to = clipAt(move(-0.1, 0.45, 0) * clipIn), ease = "In" },
		{ t = 1.56, to = gone, ease = "Hold" },
	})
	table.insert(reload.pieces.Clip, { t = 1.6, to = REST })
	reload.left[#reload.left].ease = "InOut"
	table.insert(reload.left, { t = 1.84 })
	local handle = v(0.36, 0.33, -1.22)
	local locked = move(0, 0, 0.47)
	reload.right = { { t = 0 }, { t = 1.34 } }
	if early then
		reload.pieces.Bolt = { { t = 0, to = REST, ease = "Hold" } }
		carry(reload, "Bolt", "right", handle, { { t = 0.14, to = REST }, { t = 0.3, to = move(0, 0, 0.5) } })
		reload.marks.BoltOpen = 0.3
		table.insert(reload.pieces.Bolt, { t = 0.36, to = locked, ease = "Hold" })
		table.insert(reload.right, { t = 0.54 }) -- back to the grip
	else
		reload.pieces.Bolt = { { t = 0, to = locked, ease = "Hold" } }
	end
	local shut = pull(reload, "Bolt", "right", handle, 0.5, 1.6, true)
	table.insert(reload.right, { t = shut + 0.22 })
	reload.marks.ClipIn = inAt
	reload.marks.RoundsIn = 1.1
	reload.marks.ClipOut = 1.56
	return reload
end

local function sks(): Def
	local fire = new("Fire", 0.15)
	cycle(fire, "Bolt", 0.5, 2 / 60, 0.15)
	return {
		gun = {
			hold = v(0.72, -0.98, -2.05),
			palm = UNDER_STOCK,
			spares = { Clip = { mesh = "SksClip", rest = SKS_CLIP }, Rounds = { mesh = "SksClipRounds", rest = SKS_ROUNDS } },
		},
		clips = { fire, sksReload(false), sksReload(true), equip(0.5, true) },
	}
end

local function m4a4(): Def
	-- Nothing outside moves when it shoots.
	local fire = new("Fire", 0.1)
	fire.marks.Eject = 2 / 60

	local reload = new("Reload", 2.05)
	local seated = swapMagazine(reload, {
		grab = v(0, -0.22, -0.77), rock = 0, drop = 0.62, pace = 0.92,
		tilt = tilt(v(-0.18, 0.2, 0.1), 12, 12, -28),
	})
	table.insert(reload.left, { t = seated + 0.18, to = v(-0.45, 0.35, -0.35) })
	local t = seated + 0.34
	local shown = tilt(v(-0.15, 0.02, -0.05), 2, 8, -10)
	table.insert(reload.gun, { t = t - 0.04, to = shown })
	table.insert(reload.gun, { t = t + 0.18, to = shown * move(0, 0, 0.08) })
	local grab = v(-0.32, 0.66, 0.05)
	local back = move(0, 0, 0.45)
	carry(reload, "ChargingHandle", "left", grab, { { t = t, to = REST }, { t = t + 0.16, to = back } })
	table.insert(reload.pieces.ChargingHandle, { t = t + 0.2, to = back, ease = "In" })
	table.insert(reload.pieces.ChargingHandle, { t = t + 0.26, to = REST })
	table.insert(reload.left, { t = t + 0.24, to = grab + v(-0.08, 0.05, 0.5) })
	table.insert(reload.left, { t = t + 0.38, to = v(-0.5, 0.4, -0.6), ease = "Out" })
	table.insert(reload.left, { t = t + 0.56 })
	table.insert(reload.gun, { t = t + 0.26, to = shown * move(0, 0, -0.03) })
	table.insert(reload.gun, { t = 2.05, to = REST })
	reload.marks.BoltBack = t + 0.16
	reload.marks.BoltForward = t + 0.26
	return { gun = { hold = v(0.72, -1.12, -1.85) }, clips = { fire, reload, equip(0.45, true) } }
end

local function barrett(): Def
	local def = rockIn({
		hold = v(0.8, -1.4, -2.1),
		swap = {
			grab = v(0, 0, -1.13), rock = 20, drop = 1.1, pace = 1.35,
			tilt = tilt(v(-0.25, 0.25, 0.1), 9, 10, -24),
		},
		handle = v(0.44, 0.62, -1.38),
		travel = 0.8,
		length = 3,
		equip = 0.75,
		bolt = tilt(v(-0.22, 0.08, 0.05), 3, 10, 24),
	})
	-- The barrel recoils along with the bolt, and returns first.
	local fire = new("Fire", 0.4)
	cycle(fire, "Bolt", 0.8, 0.08, 0.3)
	fire.pieces.Barrel = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 0.05, to = move(0, 0, 0.25), ease = "InOut" },
		{ t = 0.22, to = REST },
	}
	def.clips[1] = fire
	return def
end

local function m240(): Def
	-- The belt jerks a round further into the gun.
	local fire = new("Fire", 0.1)
	fire.pieces.Belt = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 2 / 60, to = move(0.03, 0.025, 0), ease = "InOut" },
		{ t = 0.1, to = REST },
	}
	fire.marks.Eject = 2 / 60

	local reload = new("Reload", 3.7)
	local tilted = tilt(v(-0.3, 0.12, 0), 5, 10, -16)
	local shown = tilt(v(-0.22, 0.1, 0.05), 3, 10, 24)
	local coverUp = turn(-70, 0, 0)
	local latch, box, links = v(-0.3, 1.0, -0.36), v(-0.28, -0.22, -1.42), v(-0.32, 0.62, -1.42)
	local aside = v(-0.6, 0.35, 0) -- the belt, lifted out of the feed tray
	local draped = v(-0.28, 0.1, 0) -- and hanging out of the box, clear of the gun

	reload.left = { { t = 0 }, { t = 0.16, to = v(-0.5, 0.9, -1.2) } }
	carry(reload, "Cover", "left", latch, { { t = 0.34, to = REST }, { t = 0.58, to = coverUp } })
	carry(reload, "Belt", "left", links, {
		{ t = 0.86, to = REST },
		{ t = 1.0, to = CFrame.new(aside) },
		{ t = 1.1, to = CFrame.new(draped) },
	})
	local function pocketed(t: number, ease: ClipBuilder.Ease?)
		carry(reload, "Magazine", "left", box, { { t = t, to = { eye = POCKET, grab = box }, ease = ease } })
		table.insert(reload.pieces.Belt, { t = t, to = { eye = POCKET, grab = box }, ease = ease })
	end
	table.insert(reload.pieces.Belt, { t = 1.24, to = CFrame.new(draped), ease = "In" })
	carry(reload, "Magazine", "left", box, { { t = 1.24, to = REST, ease = "In" } })
	pocketed(1.56)
	pocketed(1.74, "Out")
	carry(reload, "Magazine", "left", box, { { t = 2.02, to = move(0, -0.25, 0), ease = "In" }, { t = 2.12, to = REST } })
	table.insert(reload.pieces.Belt, { t = 2.02, to = CFrame.new(draped) * move(0, -0.25, 0), ease = "In" })
	table.insert(reload.pieces.Belt, { t = 2.12, to = CFrame.new(draped), ease = "Hold" })
	carry(reload, "Belt", "left", links, {
		{ t = 2.32, to = CFrame.new(draped) },
		{ t = 2.44, to = CFrame.new(aside) },
		{ t = 2.6, to = REST },
	})
	carry(reload, "Cover", "left", latch, { { t = 2.82, to = coverUp, ease = "In" }, { t = 2.98, to = REST } })
	table.insert(reload.left, { t = 3.12, to = v(-0.5, 0.8, -1.4) })
	table.insert(reload.left, { t = 3.28 })
	reload.right = { { t = 0 }, { t = 2.9 } }
	local shut = pull(reload, "Bolt", "right", v(0.46, 0.46, -0.7), 0.7, 3.12)
	table.insert(reload.right, { t = 3.62 })
	reload.gun = {
		{ t = 0, to = REST },
		{ t = 0.3, to = tilted },
		{ t = 2.09, to = tilted, ease = "Out" },
		{ t = 2.16, to = tilted * tilt(v(0, 0.05, 0), 1, 0, 2) },
		{ t = 2.4, to = tilted },
		{ t = 2.96, to = tilted, ease = "Out" },
		{ t = 3.02, to = tilted * tilt(v(0, -0.06, 0), -2, 0, 0) }, -- the cover slams shut
		{ t = 3.14, to = shown },
		{ t = 3.3, to = shown * move(0, 0, 0.07) },
		{ t = shut, to = shown * move(0, 0, -0.03) },
		{ t = 3.7, to = REST },
	}
	reload.marks.CoverOpen = 0.58
	reload.marks.MagOut = 1.24
	reload.marks.MagIn = 2.12
	reload.marks.CoverClosed = 2.98
	return { gun = { hold = v(0.85, -1.3, -2.1) }, clips = { fire, reload, equip(0.75, true) } }
end

-- Its barrels only ever turn one way: clockwise, as the player sees them. Six barrels look the
-- same every 60 degrees, and clips start and end on a multiple of that, so any can follow any.
local function minigun(): Def
	local RATE = 1200 -- degrees per second at full speed: 60 for every shot
	local STEP = 1 / 30 -- between keys, while the speed changes. No easing is an even speed-up
	local function spun(degrees: number): CFrame
		return turn(0, 0, -degrees)
	end
	-- Keys the barrels along `angle`, which gives degrees by seconds since `from`.
	local function spin(clip: Clip, from: number, seconds: number, angle: (number) -> number)
		local track = clip.pieces.Barrels or {}
		clip.pieces.Barrels = track
		local steps = math.round(seconds / STEP)
		for i = 0, steps do
			local t = seconds * i / steps
			table.insert(track, { t = from + t, to = spun(angle(t)), ease = "Linear" })
		end
	end

	local fire = new("Fire", 0.05)
	fire.pieces.Barrels = { { t = 0, to = REST, ease = "Linear" }, { t = 0.05, to = spun(60) } }
	fire.marks.Eject = 0
	local up = new("SpinUp", 0.5)
	spin(up, 0, 0.5, function(t)
		return RATE * t ^ 2 / (2 * 0.5)
	end)
	local down = new("SpinDown", 0.6)
	spin(down, 0, 0.6, function(t)
		return RATE * (t - t ^ 2 / (2 * 0.6))
	end)

	-- The box hangs on a bracket, so it goes all the way out to the left before it goes down.
	local reload = new("Reload", 4.5)
	local box = v(-0.6, 0.32, -1.55) -- by the rim on its left, palm down
	local aside, below = move(-0.6, 0, 0), move(-0.6, -1, 0)
	local pocket = { eye = v(-1.6, -3.1, -2.9), grab = box }
	local tilted = tilt(v(-0.12, 0.22, 0.05), 3, 8, -2)
	local shown = tilt(v(-0.06, 0.1, 0.05), 2, 5, -1)
	-- Hands let go of the bar backward, the way the fingers open, and take it the same way.
	local offBar = v(-0.3, 0.98, -0.95)
	local halfOut = v(-1.1, -2.55, 0.05) -- the elbow, on its way: see below
	reload.left = {
		{ t = 0, ease = "In" },
		{ t = 0.15, to = offBar, ease = "Linear", shoulder = halfOut },
		{ t = 0.34, to = box + v(-0.25, 0.2, 0.1), ease = "Out" },
	}
	carry(reload, "Magazine", "left", box, {
		{ t = 0.5, to = REST },
		{ t = 0.6, to = REST, ease = "InOut" },
		{ t = 0.95, to = aside, ease = "InOut" },
		{ t = 1.3, to = below, ease = "In" },
		{ t = 1.5, to = pocket },
		{ t = 1.75, to = pocket, ease = "Out" },
		{ t = 2.05, to = below, ease = "InOut" },
		{ t = 2.4, to = aside },
		{ t = 2.52, to = aside, ease = "In" },
		{ t = 2.8, to = REST },
	})
	reload.marks.MagOut = 0.6
	reload.marks.MagIn = 2.8

	-- Then the hand turns the barrels over to feed the belt, and they run on for a bit.
	local TURN_AT, LET_GO, STILL = 3.2, 3.5, 4.1
	local PUSH, RUN = 100, 140 -- degrees
	local axis = v(0, 0.29, -2.62)
	reload.pieces.Barrels = { { t = 0, to = REST, ease = "Hold" } }
	spin(reload, TURN_AT, LET_GO - TURN_AT, function(t)
		return PUSH * (t / (LET_GO - TURN_AT)) ^ 2
	end)
	table.remove(reload.pieces.Barrels) -- the next one starts with the same key
	spin(reload, LET_GO, STILL - LET_GO, function(t)
		return PUSH + RUN * (1 - (1 - t / (STILL - LET_GO)) ^ 2)
	end)
	local held = axis + v(-0.24, -0.2, 0)
	table.insert(reload.left, { t = 2.9, to = box })
	table.insert(reload.left, { t = TURN_AT - 0.06, to = held + v(-0.03, -0.03, 0) })
	for i = 0, 5 do
		local share = i / 5
		table.insert(reload.left, {
			t = TURN_AT + (LET_GO - TURN_AT) * share,
			to = axis + spun(PUSH * share ^ 2) * (held - axis),
			ease = if i < 5 then "Linear" else "InOut",
		})
	end
	table.insert(reload.left, { t = LET_GO + 0.14, to = axis + v(-0.45, 0.35, 0.1) })
	table.insert(reload.left, { t = LET_GO + 0.42, to = offBar + v(-0.05, 0.05, 0.05), ease = "Out", shoulder = halfOut })
	table.insert(reload.left, { t = LET_GO + 0.62 })
	-- With the elbow further out than while it holds the bar, or the arm would go through the box.
	for _, key in reload.left do
		if key.to and not key.shoulder then
			key.shoulder = v(-2.4, -2.3, -0.5)
		end
	end
	reload.marks.BarrelsTurned = TURN_AT
	reload.gun = {
		{ t = 0, to = REST },
		{ t = 0.45, to = tilted },
		{ t = 0.6, to = tilted },
		{ t = 0.72, to = tilted * tilt(v(-0.05, 0, 0), 0, 0, 2) }, -- the pull tugs at it
		{ t = 0.98, to = tilted * tilt(v(0, 0.05, 0), 0.5, 0, 0) }, -- and it is lighter without a box
		{ t = 2.77, to = tilted, ease = "Out" },
		{ t = 2.86, to = tilted * tilt(v(0.07, -0.03, 0), -0.5, -1, -2) }, -- the new one is slammed on
		{ t = 3.12, to = shown },
		{ t = LET_GO, to = shown * tilt(v(0.02, 0.02, 0), 0, 0, -2.5) },
		{ t = 3.8, to = shown },
		{ t = 4.5, to = REST },
	}

	-- Too heavy to swing up: both hands heave it up, and it sinks back and settles.
	local draw = new("Equip", 0.9)
	draw.gun = {
		{ t = 0, to = tilt(v(-0.1, -2, 0.6), -36, 10, -12), ease = "InOut" },
		{ t = 0.52, to = tilt(v(0, 0.12, 0), 3.5, 0, 2), ease = "InOut" },
		{ t = 0.72, to = tilt(v(0, -0.07, 0.02), -1.5, 0, -1), ease = "InOut" },
		{ t = 0.9, to = REST },
	}
	draw.left = { { t = 0 } } -- by its carry handle, so the hand is on it all the way
	return {
		gun = {
			hold = v(0.9, -1.7, -1.8),
			aim = turn(2, 0, -4),
			-- The left arm comes in from right behind the bar of the carry handle, palm down. From
			-- further left, the wrist has to twist to hold the bar squarely.
			shoulders = { ["Left Arm"] = v(0.05, -2.8, 0.6) },
			rolls = { ["Left Arm"] = -90 },
		},
		clips = { fire, up, down, reload, draw },
	}
end

-- One model for all three: they only differ in the picture on the control box.
local function ballLauncher(): Def
	-- The plunger throws the ball out while the barrel is pushed back, and both return.
	local fire = new("Fire", 0.3)
	fire.pieces.Plunger = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 0.05, to = move(0, 0, -0.45), ease = "Linear" },
		{ t = 0.09, to = move(0, 0, -0.45), ease = "InOut" },
		{ t = 0.3, to = REST },
	}
	fire.pieces.Barrel = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 0.06, to = move(0, 0, 0.18), ease = "InOut" },
		{ t = 0.24, to = REST },
	}
	-- The whole launcher bucks a moment after the barrel, dips past where it was and settles.
	fire.gun = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 0.07, to = tilt(v(0, 0.05, 0.3), 5, 0, -2) },
		{ t = 0.2, to = tilt(v(0, -0.02, -0.04), -1, 0, 0.5) },
		{ t = 0.3, to = REST },
	}

	-- The canisters come out by the handle on top of them. The gun leans left to show it.
	local reload = new("Reload", 2.6)
	local handle = v(0, 1.58, 0.22)
	local over = v(-2.7, -1.1, 0) -- the elbow, out to the left, so the arm goes over the control box
	local lifted, aside = move(-0.05, 0.36, -0.1), move(-0.85, 0.36, -0.35)
	local pocket = { eye = v(-1.6, -4.1, -1.9), grab = handle }
	local beside, above = v(-0.75, 0.7, -0.9), v(-0.35, 1.85, -0.05) -- around the box and the canisters
	local tilted = tilt(v(-0.15, -0.1, -0.35), 0, 10, 42)
	reload.left = { { t = 0 }, { t = 0.15, to = beside, ease = "Linear", shoulder = over }, { t = 0.3, to = above, ease = "Out", shoulder = over } }
	carry(reload, "Magazine", "left", handle, {
		{ t = 0.4, to = REST, shoulder = over },
		{ t = 0.52, to = REST, ease = "InOut", shoulder = over },
		{ t = 0.76, to = lifted, ease = "Linear", shoulder = over },
		{ t = 0.88, to = aside, ease = "In", shoulder = over },
		{ t = 1.1, to = pocket, shoulder = over },
		{ t = 1.25, to = pocket, ease = "Out", shoulder = over },
		{ t = 1.5, to = aside, ease = "Linear", shoulder = over },
		{ t = 1.64, to = lifted, ease = "InOut", shoulder = over },
		{ t = 1.72, to = lifted, ease = "In", shoulder = over },
		{ t = 1.86, to = REST, shoulder = over },
	})
	table.insert(reload.left, { t = 1.96, to = handle, ease = "In", shoulder = over })
	table.insert(reload.left, { t = 2.08, to = above, ease = "Linear", shoulder = over })
	table.insert(reload.left, { t = 2.24, to = beside, ease = "Out", shoulder = over })
	table.insert(reload.left, { t = 2.44 })
	reload.marks.MagOut = 0.52
	reload.marks.MagIn = 1.86
	reload.gun = {
		{ t = 0, to = REST },
		{ t = 0.38, to = tilted },
		{ t = 0.52, to = tilted },
		{ t = 0.62, to = tilted * tilt(v(0, 0.05, 0), 1, 0, 0) }, -- the pull tugs at it
		{ t = 0.8, to = tilted },
		{ t = 1.83, to = tilted, ease = "Out" },
		{ t = 1.92, to = tilted * tilt(v(0, -0.08, 0), -2, 0, 1.5) }, -- the new pair is slammed in
		{ t = 2.1, to = tilted },
		{ t = 2.6, to = REST },
	}
	return {
		model = "BallLauncher",
		gun = { hold = v(1, -1.55, -1.3) },
		clips = { fire, reload, equip(0.7, true) },
	}
end

local function harpoonGun(): Def
	-- The reel turns by quarters, as poses would take the short way around for more than half a turn.
	-- Line runs off the top of it to the front, so it turns forward to let line out.
	local function spin(from: number, to: number, quarters: number): { ClipBuilder.Key<ClipBuilder.Placement> }
		local keys = {}
		for i = 0, math.abs(quarters) do
			local t = from + (to - from) * i / math.abs(quarters)
			table.insert(keys, { t = t, to = turn(90 * i * math.sign(quarters), 0, 0), ease = "Linear" })
		end
		return keys :: any
	end

	-- The game hides the harpoon as it leaves.
	local fire = new("Fire", 0.35)
	fire.pieces.Reel = spin(0, 0.35, -8)
	fire.gun = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 0.07, to = tilt(v(0, 0.04, 0.22), 4, 0, -2) },
		{ t = 0.22, to = tilt(v(0, -0.02, -0.03), -1, 0, 0.5) },
		{ t = 0.35, to = REST },
	}

	-- The line snaps tight and drags the muzzle down, and then the player heaves back.
	local yank = new("Pull", 1)
	yank.pieces.Reel = spin(0, 1, 16)
	yank.gun = {
		{ t = 0, to = REST, ease = "Out" },
		{ t = 0.07, to = tilt(v(0, -0.03, -0.2), -4, 0, 0) },
		{ t = 0.28, to = tilt(v(-0.03, 0.08, 0.35), 8, 2, 4) },
		{ t = 0.75, to = tilt(v(-0.03, 0.06, 0.3), 6, 2, 3) },
		{ t = 1, to = REST },
	}

	-- The hand puts the tail of a new harpoon in the muzzle ring, and then winds it in with the
	-- crank, as the line is tied to it. The game shows the slack of the line once it is home.
	local reload = new("Reload", 2.4)
	local tail, crank = v(0, 0.72, -1.05), v(-0.665, 0.81, -0.615)
	local ahead, inRing = move(0, 0, -2.55), move(0, 0, -1.9)
	local up = tilt(v(-0.15, 0, 0.55), 10, 10, -10)
	local pocket = { eye = POCKET, grab = tail }
	reload.gun = {
		{ t = 0, to = REST },
		{ t = 0.4, to = up },
		{ t = 0.98, to = up, ease = "Out" },
		{ t = 1.06, to = up * tilt(v(0, 0, 0.05), 1.5, 0, 0) },
		{ t = 1.25, to = up },
		{ t = 1.94, to = up, ease = "Out" },
		{ t = 2.02, to = up * tilt(v(0, 0, 0.08), 2, 0, 1) }, -- it clunks into the breech
		{ t = 2.4, to = REST },
	}
	reload.left = { { t = 0 }, { t = 0.3, to = { eye = POCKET } } }
	reload.pieces.Harpoon = { { t = 0, to = pocket, ease = "Hold" } }
	carry(reload, "Harpoon", "left", tail, {
		{ t = 0.4, to = pocket, ease = "Out" },
		{ t = 0.85, to = ahead, ease = "InOut" },
		{ t = 1.05, to = inRing, ease = "Hold" },
	})
	table.insert(reload.pieces.Harpoon, { t = 1.3, to = inRing, ease = "Linear" })
	table.insert(reload.pieces.Harpoon, { t = 2, to = REST })
	reload.left[#reload.left].ease = "InOut" -- the hand lets go, though the harpoon stays
	carry(reload, "Reel", "left", crank, spin(1.3, 2, 8))
	reload.left[#reload.left].ease = "InOut"
	table.insert(reload.left, { t = 2.3 })
	reload.marks = { HarpoonIn = 1.05, HarpoonHome = 2 }

	return {
		gun = { hold = v(0.95, -1.6, -1.45), points = { LineEye = v(-0.235, 0.78, -2.5) } },
		clips = { fire, yank, reload, equip(0.7, true) },
	}
end

local GunClips: { [string]: Def } = {
	M1911 = pistol({
		hold = v(0.45, -0.85, -2.1), cocked = { Hammer = 45 },
		travel = 0.35, out = v(0, -0.78, 0.2535), grab = v(0, -0.26, 0.11), fire = 0.15,
	}),
	Glock = pistol({
		hold = v(0.45, -0.85, -2.1),
		travel = 0.3, out = v(0, -0.8159, 0.3297), grab = v(0, -0.28, 0.12), fire = 0.12,
	}),
	PumpShotgun = pumpShotgun(),
	SemiShotgun = semiShotgun(),
	SKS = sks(),
	AK47 = rockIn({
		hold = v(0.72, -1.05, -2.1),
		swap = {
			grab = v(0, -0.3, -1.05), rock = 35, drop = 1, pace = 1,
			tilt = tilt(v(-0.2, 0.2, 0.1), 11, 12, -28),
		},
		handle = v(0.36, 0.46, -0.9), travel = 0.55, length = 2.4, equip = 0.5,
		bolt = tilt(v(-0.2, 0.08, 0.05), 4, 10, 26),
	}),
	M4A4 = m4a4(),
	Kar98 = kar98(),
	Barrett50 = barrett(),
	RPK = rockIn({
		hold = v(0.72, -1.05, -2.1),
		swap = {
			grab = v(-0.05, -0.35, -0.95), rock = 35, drop = 1, pace = 1.2,
			tilt = tilt(v(-0.2, 0.2, 0.1), 9, 12, -26),
		},
		handle = v(0.36, 0.46, -0.9), travel = 0.55, length = 2.7, equip = 0.6,
		bolt = tilt(v(-0.2, 0.08, 0.05), 4, 10, 26),
	}),
	M240 = m240(),
	Minigun = minigun(),
	BeachBallLauncher = ballLauncher(),
	DodgeballLauncher = ballLauncher(),
	BowlingBallLauncher = ballLauncher(),
	HarpoonGun = harpoonGun(),
}

return GunClips
