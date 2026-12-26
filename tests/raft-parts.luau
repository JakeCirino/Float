--!strict
-- Run with: lune run tests/raft-parts
local Config = require("../src/shared/Config")
local Floatability = require("../src/shared/Floatability")

local function score(shape: "Block" | "Cylinder" | "Ball", density: number): number
	return Floatability.ofPart({
		id = "Test", name = "Test", price = 1, density = density, health = 1,
		size = { 4, 2, 2 }, shape = shape, material = "Wood", color = "#FFFFFF",
	})
end

assert(score("Block", 0.25) == 12, "floatability should be the weight a part can carry")
assert(score("Block", 1) == 0, "a part as dense as water should score 0")
assert(score("Block", 1.5) == -8, "a part denser than water should score below 0")
assert(math.abs(score("Cylinder", 0.25) - 3 * math.pi) < 1e-9, "cylinders should use their own volume")
assert(math.abs(score("Ball", 0.25) - 2 * math.pi) < 1e-9, "balls should use their own volume")

for score, rating in { [-0.1] = "Poor", [0] = "Fair", [9.9] = "Fair", [10] = "Good", [25] = "Great", [50] = "Excellent" } do
	assert(Floatability.rate(score) == rating, `{score} should rate {rating}`)
end
for i = 2, #Config.FloatRatings do
	assert(Config.FloatRatings[i].min > Config.FloatRatings[i - 1].min, "float ratings must go from worst to best")
end

local seen: { [string]: boolean } = {}
for _, def in Config.RaftParts do
	assert(not seen[def.id], `{def.id}: duplicate id`)
	seen[def.id] = true
	assert(def.price > 0, `{def.id}: price must be positive`)
	assert(def.health > 0, `{def.id}: health must be positive`)
	assert(def.density > 0, `{def.id}: density must be positive`)
	assert(#def.size == 3, `{def.id}: size needs X, Y and Z`)
	for _, studs in def.size do
		assert(studs > 0, `{def.id}: size must be positive`)
	end
	if def.shape == "Cylinder" then
		assert(def.size[2] == def.size[3], `{def.id}: cylinder Y and Z must match`)
	elseif def.shape == "Ball" then
		assert(def.size[1] == def.size[2] and def.size[2] == def.size[3], `{def.id}: ball X, Y and Z must match`)
	end
	if def.colliders then
		assert(def.shape == "Block", `{def.id}: only blocks can be hollow`)
		local volume = 0
		for _, collider in def.colliders do
			for i = 1, 3 do
				assert(
					math.abs(collider.offset[i]) + collider.size[i] / 2 <= def.size[i] / 2 + 1e-9,
					`{def.id}: a collider sticks out of its size`
				)
			end
			volume += collider.size[1] * collider.size[2] * collider.size[3]
		end
		assert(volume > Floatability.ofPart(def), `{def.id}: colliders are too thin to float this well`)
	end
end

-- Every part should be worth buying: nothing else may be at least as good on
-- price, floatability and health all at once.
for _, a in Config.RaftParts do
	for _, b in Config.RaftParts do
		if a ~= b then
			local outclassed = b.price <= a.price
				and Floatability.ofPart(b) >= Floatability.ofPart(a)
				and b.health >= a.health
			assert(not outclassed, `{a.id} is outclassed by {b.id}`)
		end
	end
end

print(`raft-parts: {#Config.RaftParts} parts OK`)
