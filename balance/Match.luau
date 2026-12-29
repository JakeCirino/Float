--!strict
--!native
--!optimize 2
-- Plays the flood of one round with bots, and counts what they earn.
--
-- Ammo, reloads, prices, pay and who wins come from the game's own modules. This follows
-- src/server for the rest: Guns.shoot, Harpoons, RaftDamage, Shoves, and Rounds.runFlood. When
-- those change, change this too.
--
-- Left out: rafts bumping into each other, players walking around, and balls resting on decks.

local Assume = require("./Assumptions")
local Config = require("../src/shared/Config")
local GunRules = require("../src/shared/GunRules")
local GunState = require("../src/shared/GunState")
local Place = require("./Place")
local Raft = require("./Raft")
local RoundRules = require("../src/shared/RoundRules")

local dot, cross = vector.dot, vector.cross

local TICK = 0.1 -- as in Rounds
local GRAVITY = 196.2
local BALL_STEP = 1 / 30 -- seconds of a ball's flight checked at once
local WALL_HALF = 2 -- half as thick as the room walls
local MIN_MOVE = 1 -- studs that a shove has to move a raft to be measured, as it was in Studio
local LOOK_SECONDS = 0.5 -- until a bot without anything to shoot looks again

export type Entrant = {
	skill: Assume.Skill,
	plan: Place.RaftPlan,
	guns: { Config.GunDef }, -- the one to start with first
	enemy: number?, -- the only entrant they shoot at, by index
}

export type GunResult = {
	pay: number,
	shots: number,
	pellets: number,
	hits: number, -- pellets, balls or harpoons that hit someone else's raft
	damage: number,
	destroyed: number, -- parts
	moved: number, -- weight times studs that it moved rafts, to compare with what was measured
}

export type Result = {
	entrant: Entrant,
	survived: number, -- seconds
	alive: boolean, -- when it ended
	won: boolean,
	pay: { Survival: number, Damage: number, Shove: number, Win: number },
	guns: { [string]: GunResult },
	partsLost: number,
	dry: number, -- seconds they stood on their own raft
}

type Shove = { by: Bot, gun: Config.GunDef, from: vector?, endsAt: number }
type Pull = { force: vector, endsAt: number }

type Bot = {
	result: Result,
	raft: Raft.Raft,
	-- Where they stand: on a piece of someone's raft, or in the water without one.
	home: Raft.Raft?,
	piece: Raft.Piece?,
	spot: vector?,
	place: vector, -- in the arena
	climbsAt: number, -- when someone in the water gets onto `goal`
	goal: Raft.Raft?,
	health: number,
	guns: { GunState.Gun },
	held: GunState.Gun?,
	nextAt: number, -- when they do something with it
	burstEnds: number,
	target: Bot?,
	aimedAt: Raft.Part?, -- of what the target stands on
	gaveUp: boolean, -- on their own raft, as nothing on it stays dry
	shove: Shove?, -- of this bot's raft
	pull: Pull?, -- by a harpoon in it
	loosenedUntil: number, -- how long this bot's raft slides easily
}

local Match = {}

local function gaussian(): number
	return math.sqrt(-2 * math.log(1 - math.random())) * math.cos(2 * math.pi * math.random())
end

-- Turns a direction by an angle, toward a random or given side.
local function tilt(direction: vector, angle: number, side: number): vector
	local right = vector.normalize(cross(direction, vector.create(0, 1, 0)))
	local above = cross(right, direction)
	return vector.normalize(direction + (right * math.cos(side) + above * math.sin(side)) * math.tan(angle))
end

-- Whether a room wall is between two points. Once the water is over them, none are.
local function isWalled(from: vector, to: vector): boolean
	if from.y >= Place.WallHeight and to.y >= Place.WallHeight then
		return false
	end
	local path = to - from
	local function crosses(at: number, step: number, walls: { number }, across: number, across2: number, width: number): boolean
		if math.abs(step) < 1e-6 then
			return false
		end
		for _, wall in walls do
			local share = (wall - at) / step
			if share > 0 and share < 1 then
				local y, z = from.y + path.y * share, across + across2 * share
				if y < Place.WallHeight and math.abs(z) < width + WALL_HALF then
					return true
				end
			end
		end
		return false
	end
	local endX, endZ = Place.WallsX[#Place.WallsX], Place.WallsZ[#Place.WallsZ]
	return crosses(from.x, path.x, Place.WallsX, from.z, path.z, endZ) or crosses(from.z, path.z, Place.WallsZ, from.x, path.x, endX)
end

-- The direction to throw a ball in for it to land on a point, or nil if that is too far.
local function aimBall(from: vector, to: vector, speed: number): vector?
	local flat = vector.create(to.x - from.x, 0, to.z - from.z)
	local far, up = vector.magnitude(flat), to.y - from.y
	local root = speed ^ 4 - GRAVITY * (GRAVITY * far * far + 2 * up * speed ^ 2)
	if root < 0 or far < 1 then
		return nil
	end
	local slope = (speed ^ 2 - math.sqrt(root)) / (GRAVITY * far)
	return vector.normalize(flat / far + vector.create(0, slope, 0))
end

-- Plays one flood. `seed` decides everything random, so that a change to Config can be compared on
-- the same rounds.
function Match.run(entrants: { Entrant }, seed: number): { Result }
	math.randomseed(seed)
	local bots: { Bot } = {}
	local owners: { [Raft.Raft]: Bot } = {}
	local now, level, alive = 0, 0, #entrants

	for i, entrant in entrants do
		local room = assert(Place.Rooms[i], "there are more players than rooms")
		local raft, spot = Raft.create(entrant.plan, room[1], room[2], math.random() * 2 * math.pi)
		local guns = {}
		for _, def in entrant.guns do
			table.insert(guns, GunState.create(def))
		end
		local bot: Bot = {
			result = {
				entrant = entrant,
				survived = 0,
				alive = true,
				won = false,
				pay = { Survival = 0, Damage = 0, Shove = 0, Win = 0 },
				guns = {},
				partsLost = 0,
				dry = 0,
			},
			raft = raft,
			home = if spot then raft else nil,
			piece = if spot then raft.pieces[1] else nil,
			spot = spot,
			place = vector.create(room[1], 0, room[2]),
			climbsAt = math.huge,
			goal = nil,
			health = 100,
			guns = guns,
			held = nil,
			nextAt = if guns[1] then math.random() else math.huge,
			burstEnds = 0,
			target = nil,
			aimedAt = nil,
			gaveUp = false,
			shove = nil,
			pull = nil,
			loosenedUntil = 0,
		}
		for _, def in entrant.guns do
			bot.result.guns[def.id] = { pay = 0, shots = 0, pellets = 0, hits = 0, damage = 0, destroyed = 0, moved = 0 }
		end
		if guns[1] then
			bot.held = guns[1]
			GunState.draw(guns[1], 0)
		end
		bots[i] = bot
		owners[raft] = bot
	end

	-- Adds how far a shove moved a raft. Only tests/balance.luau looks at that: the game doesn't.
	local function measureShove(raft: Raft.Raft, shove: Shove)
		local body = Raft.getBody(raft)
		local moved = if body and shove.from then vector.magnitude(body.place - shove.from) else 0
		if body and moved >= MIN_MOVE then
			shove.by.result.guns[shove.gun.id].moved += body.mass * moved
		end
	end

	-- Puts someone in the water, on the way back to a raft if they find one.
	local function fallIn(bot: Bot)
		if bot.piece and bot.spot then
			Raft.leave(bot.piece, bot.spot)
		end
		bot.home, bot.piece, bot.spot = nil, nil, nil
		bot.climbsAt, bot.goal = math.huge, nil
		if #bot.raft.pieces > 0 and not bot.gaveUp then
			bot.goal, bot.climbsAt = bot.raft, now + Assume.ClimbSeconds
			return
		end
		if math.random() >= Assume.BoardsOthers then
			return
		end
		local least = math.huge
		for _, other in bots do
			local body = Raft.getBody(other.raft)
			local away = if body then vector.magnitude(body.place - bot.place) else math.huge
			if other ~= bot and away < least then
				least, bot.goal = away, other.raft
			end
		end
		if bot.goal then
			bot.climbsAt = now + least / Assume.SwimSpeed + Assume.ClimbSeconds
		end
	end

	local function climb(bot: Bot)
		local goal = bot.goal :: Raft.Raft
		local pieces = table.clone(goal.pieces)
		table.sort(pieces, function(a, b)
			return a.mass > b.mass
		end)
		for _, piece in pieces do
			local spot = Raft.board(piece)
			if spot then
				bot.home, bot.piece, bot.spot, bot.goal = goal, piece, spot, nil
				bot.climbsAt = math.huge
				bot.nextAt = math.max(bot.nextAt, now)
				return
			end
		end
		bot.goal, bot.climbsAt = nil, math.huge
		if goal == bot.raft then
			bot.gaveUp = true
			fallIn(bot)
		end
	end

	local function hurt(raft: Raft.Raft, part: Raft.Part, amount: number): (boolean, number)
		if part.health > amount then
			part.health -= amount
			return false, amount
		end
		local removed = part.health
		local owner = owners[raft]
		owner.result.partsLost += 1
		if owner.shove then
			measureShove(raft, owner.shove)
		end
		local old = part.piece :: Raft.Piece
		local up = old.up
		Raft.lose(raft, part)
		if owner.shove then
			local body = Raft.getBody(raft)
			owner.shove.from = body and body.place
		end
		-- Whoever stood on it has to find their feet on what is left.
		for _, bot in bots do
			if bot.piece ~= old then
				continue
			end
			local stood = bot.spot :: vector
			local best: Raft.Piece? = nil
			for _, piece in raft.pieces do
				if table.find(old.parts, piece.parts[1]) and (not best or piece.mass > best.mass) then
					best = piece
				end
			end
			local spot = if best then Raft.board(best) else nil
			bot.piece, bot.spot = nil, nil
			if best and spot and dot(best.up, up) > math.cos(math.rad(Assume.FallDegrees)) then
				bot.piece, bot.spot = best, spot
			else
				if best and spot then
					Raft.leave(best, spot)
				end
				bot.place = Raft.toArena(raft, old, stood, level)
				fallIn(bot)
			end
		end
		return true, removed
	end

	-- What a shot hits first of everyone's raft but the shooter's own, which they shoot past.
	local function cast(bot: Bot, origin: vector, path: vector, size: number): (Raft.Raft?, Raft.Part?, number)
		local raft: Raft.Raft?, part: Raft.Part?, nearest = nil, nil, 1
		for _, other in bots do
			if other.raft ~= bot.raft and other.raft ~= bot.home then
				local hit, at = Raft.cast(other.raft, origin, path, size, level)
				if hit and at < nearest then
					raft, part, nearest = other.raft, hit, at
				end
			end
		end
		return raft, part, nearest
	end

	local function shootBullets(bot: Bot, def: Config.GunDef, origin: vector, aim: vector)
		local result = bot.result.guns[def.id]
		local struck: { { raft: Raft.Raft, part: Raft.Part } } = {}
		for _ = 1, def.pellets do
			-- The same spread as in Guns.
			local angle = math.rad(def.spread) * math.sqrt(math.random())
			local path = tilt(aim, angle, math.random() * 2 * math.pi) * def.range
			local raft, part, at = cast(bot, origin, path, 0)
			if raft and part and not isWalled(origin, origin + path * at) then
				table.insert(struck, { raft = raft, part = part })
			end
		end
		result.pellets += def.pellets
		result.hits += #struck
		for _, hit in struck do
			if hit.part.piece then
				local destroyed, removed = hurt(hit.raft, hit.part, def.damage)
				result.damage += removed
				result.destroyed += if destroyed then 1 else 0
				result.pay += removed * Config.Money.PerHealth
				bot.result.pay.Damage += removed * Config.Money.PerHealth
			end
		end
	end

	-- Loosens a raft and pays for it, as Shoves does, and starts measuring how far it goes.
	local function startShove(bot: Bot, def: Config.GunDef, raft: Raft.Raft, body: Raft.Piece)
		local pay = def.pay or 0
		bot.result.pay.Shove += pay
		bot.result.guns[def.id].pay += pay
		local owner = owners[raft]
		owner.loosenedUntil = now + Config.Balls.ShovedSeconds
		local shove = owner.shove
		if shove and shove.by == bot and shove.gun == def then
			shove.endsAt = owner.loosenedUntil
			return
		elseif shove then
			measureShove(raft, shove)
		end
		owner.shove = { by = bot, gun = def, from = body.place, endsAt = owner.loosenedUntil }
	end

	-- Shoots a harpoon, and pulls once it is stuck. Returns when the bot is done with that.
	local function shootHarpoon(bot: Bot, gun: GunState.Gun, origin: vector, aim: vector): number
		local def = gun.def
		local harpoon = def.harpoon :: Config.HarpoonDef
		local result = bot.result.guns[def.id]
		result.pellets += 1
		local path = tilt(aim, math.rad(def.spread) * math.sqrt(math.random()), math.random() * 2 * math.pi) * def.range
		local raft, part, at = cast(bot, origin, path, 0)
		if not raft or not part or isWalled(origin, origin + path * at) then
			GunState.recover(gun, now + def.range / harpoon.speed)
			return now
		end
		result.hits += 1
		local pullsAt = now + def.range * at / harpoon.speed + Assume.PullSeconds
		GunState.pull(gun, pullsAt)
		local body = Raft.getBody(raft)
		if body and part.piece == body then
			startShove(bot, def, raft, body)
			local toward = vector.create(origin.x - body.place.x, 0, origin.z - body.place.z)
			owners[raft].pull = {
				force = vector.normalize(toward) * (GunRules.pullForce(harpoon, body.mass) * Assume.PullPower),
				endsAt = now + harpoon.pullSeconds,
			}
		end
		return pullsAt + harpoon.pullSeconds
	end

	local function shootBall(bot: Bot, def: Config.GunDef, origin: vector, aim: vector)
		local ball = def.ball :: Config.BallDef
		local result = bot.result.guns[def.id]
		result.pellets += 1
		local radius = ball.size / 2
		local at = origin + aim * (Config.Balls.StartAhead + radius)
		local velocity = tilt(aim, math.rad(def.spread) * math.sqrt(math.random()), math.random() * 2 * math.pi) * ball.speed
		while at.y > level - radius do
			local path = velocity * BALL_STEP
			local raft, part = cast(bot, at, path, radius)
			if isWalled(at, at + path) then
				return
			elseif raft and part then
				local body = Raft.getBody(raft)
				result.hits += 1
				if not body or part.piece ~= body then
					return
				end
				local push = GunRules.push(ball, body.mass)
				body.velocity += vector.normalize(vector.create(velocity.x, 0, velocity.z)) * (push * Assume.ShovePower)
				startShove(bot, def, raft, body)
				for _, other in bots do
					if other.piece == body and math.random() < push * Assume.KnockedOff then
						other.place = Raft.toArena(raft, body, other.spot :: vector, level)
						fallIn(other)
					end
				end
				return
			end
			at += path
			velocity -= vector.create(0, GRAVITY * BALL_STEP, 0)
		end
	end

	-- Picks someone on another raft to shoot at, more likely the closer they are.
	local function findTarget(bot: Bot, reach: number): Bot?
		local choices, total = {}, 0
		for _, other in bots do
			local enemy = bot.result.entrant.enemy
			if not other.piece or other.home == bot.home or (enemy and other ~= bots[enemy]) then
				continue
			end
			local away = vector.magnitude(other.piece.place - vector.create(bot.place.x, 0, bot.place.z))
			if away <= reach then
				local weight = 1 / math.max(away, 1) ^ 2
				total += weight
				table.insert(choices, { bot = other, weight = weight })
			end
		end
		local pick = math.random() * total
		for _, choice in choices do
			pick -= choice.weight
			if pick <= 0 then
				return choice.bot
			end
		end
		return nil
	end

	local function findAim(bot: Bot, piece: Raft.Piece): Raft.Part
		local best: Raft.Part?, most = nil, 0
		if math.random() < bot.result.entrant.skill.aimsAtFloats then
			for _, part in piece.parts do
				if part.lift > most then
					best, most = part, part.lift
				end
			end
		end
		return best or piece.parts[math.random(#piece.parts)]
	end

	-- Swaps an empty gun for one with rounds in it, which is quicker than reloading.
	local function switch(bot: Bot, held: GunState.Gun): GunState.Gun?
		local best: GunState.Gun? = nil
		for _, gun in bot.guns do
			if gun ~= held and gun.loaded > 0 then
				best = gun
				break
			elseif gun.loaded + gun.spare > 0 and not best then
				best = gun
			end
		end
		if best and best ~= held then
			GunState.putAway(held, now)
			GunState.draw(best, now)
			bot.held = best
			bot.target = nil
		end
		return best
	end

	-- Does whatever a bot does next, at bot.nextAt.
	local function act(bot: Bot)
		local gun, skill = bot.held, bot.result.entrant.skill
		if not gun or not bot.spot then
			bot.nextAt = now + LOOK_SECONDS
			return
		end
		GunState.advance(gun, now)
		if gun.loaded == 0 then
			local other = switch(bot, gun)
			bot.nextAt = if other then math.max(other.readyAt, now + 0.01) else math.huge
			return
		elseif now > bot.burstEnds and bot.burstEnds > 0 then
			bot.burstEnds = 0
			bot.aimedAt = nil
			bot.nextAt = now + Assume.BurstSeconds * (1 - skill.firing) / skill.firing * (0.5 + math.random())
			return
		end

		local def = gun.def
		local ball = def.ball
		local eye = Raft.toArena(bot.home :: Raft.Raft, bot.piece :: Raft.Piece, bot.spot, level) + vector.create(0, Assume.EyeHeight, 0)
		bot.place = eye
		local target = bot.target
		if not target or not target.piece or target.home == bot.home then
			target = findTarget(bot, if ball then ball.speed ^ 2 / GRAVITY else def.range)
			bot.target, bot.aimedAt = target, nil
		end
		local aim: vector? = nil
		if target then
			local piece = target.piece :: Raft.Piece
			local part = bot.aimedAt
			if not part or part.piece ~= piece then
				part = findAim(bot, piece)
				bot.aimedAt = part
			end
			local at = Raft.toArena(target.home :: Raft.Raft, piece, (part :: Raft.Part).middle, level)
			if not isWalled(eye, at) then
				aim = if ball then aimBall(eye, at, ball.speed) else vector.normalize(at - eye)
			end
		end
		if not aim then
			bot.target, bot.aimedAt = nil, nil
			bot.nextAt = now + LOOK_SECONDS
			if ball and level > Place.WallHeight then
				switch(bot, gun) -- to something that reaches further, if they have it
			end
			return
		end

		if bot.burstEnds == 0 then
			bot.burstEnds = now + Assume.BurstSeconds
		end
		if def.windUp and not (gun.spin and not gun.spin.slowsAt) then
			GunState.windUp(gun, now, 0)
			bot.nextAt = if gun.spin then gun.spin.woundAt else gun.readyAt
			return
		end
		if not GunState.shoot(gun, now, 0) then
			bot.nextAt = math.max(gun.readyAt, now + 0.01)
			return
		end
		bot.result.guns[def.id].shots += 1
		bot.nextAt = gun.readyAt + (if def.automatic then 0 else skill.click)
		if gun.loaded == 0 then
			bot.nextAt = now -- to switch, or else to wait for the reload
		end
		local error = math.rad(skill.aim) / (def.zoom or 1) ^ Assume.ScopeHelp
		aim = tilt(aim, gaussian() * error, 0)
		aim = tilt(aim, gaussian() * error, math.pi / 2)
		if ball then
			shootBall(bot, def, eye, aim)
		elseif def.harpoon then
			bot.nextAt = shootHarpoon(bot, gun, eye, aim)
		else
			shootBullets(bot, def, eye, aim)
		end
	end

	local function drift(bot: Bot, dt: number)
		local pull, body = bot.pull, Raft.getBody(bot.raft)
		if pull and body then
			body.velocity += pull.force * (dt / body.mass)
		end
		if pull and now >= pull.endsAt then
			bot.pull = nil
		end
		for _, piece in bot.raft.pieces do
			local speed = vector.magnitude(piece.velocity)
			if speed > 0.01 then
				piece.place += piece.velocity * dt
				local drag = if now < bot.loosenedUntil then Config.Balls.ShovedDrag else Config.DriftDrag
				piece.velocity /= 1 + drag * speed * dt
			end
		end
		local shove = bot.shove
		if shove and now >= shove.endsAt then
			measureShove(bot.raft, shove)
			bot.shove = nil
		end
	end

	while now < Config.Round.FloodSeconds and not RoundRules.isDecided(#bots, alive) do
		local tickEnds = now + TICK
		-- In the order things happen, so that nobody always shoots first.
		while true do
			local nextBot: Bot? = nil
			for _, bot in bots do
				if bot.nextAt < tickEnds and bot.result.alive and (not nextBot or bot.nextAt < nextBot.nextAt) then
					nextBot = bot
				end
			end
			if not nextBot then
				break
			end
			now = math.max(now, nextBot.nextAt)
			act(nextBot)
		end
		now = tickEnds
		level = RoundRules.waterHeight(now, Place.WaterDepth)
		for _, bot in bots do
			drift(bot, TICK)
			if not bot.result.alive then
				continue
			end
			if now >= bot.climbsAt then
				climb(bot)
			end
			if not bot.spot and level > Place.FloorY + Config.Round.WetDepth then
				bot.health -= Config.Round.WaterDamage * TICK
			end
			if bot.health <= 0 then
				bot.result.alive = false -- only ever in the water
				alive -= 1
			else
				bot.result.survived = now
				bot.result.dry += if bot.home == bot.raft then TICK else 0
				bot.result.pay.Survival += Config.Money.PerSecond * TICK
			end
		end
	end

	local results = {}
	for i, bot in bots do
		if bot.shove then
			measureShove(bot.raft, bot.shove)
		end
		if bot.result.alive and RoundRules.isWon(#bots, alive) then
			bot.result.won = true
			bot.result.pay.Win = Config.Money.Win
		end
		results[i] = bot.result
	end
	return results
end

return Match
