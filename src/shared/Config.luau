--!strict
-- Tunable numbers. Keep this file free of Roblox APIs so Lune can load it.

export type RaftPartDef = {
	id: string,
	name: string,
	price: number,
	-- Density of the physical part, where water is 1. Also the share of the part
	-- that sits underwater: 0.1 rides high, 1 barely floats, and above 1 sinks.
	-- The float rating players see also depends on size: see Floatability.luau.
	density: number,
	health: number,
	size: { number }, -- X, Y, Z in studs
	shape: "Block" | "Cylinder" | "Ball", -- cylinders run along X
	material: string, -- Enum.Material name
	color: string, -- hex
}

export type WaveDef = {
	height: number, -- studs from calm water to crest
	length: number, -- studs from crest to crest
	period: number, -- seconds for one crest to pass
	direction: number, -- degrees the wave travels, 0 is +X and 90 is +Z
}

-- Waves that push rafts around, added together. Lengths and directions that
-- don't line up keep the motion from looking like a loop. Height sets the bob;
-- height / length sets the tilt. The look of the water surface is separate:
-- WaterWaveSize and WaterWaveSpeed on Workspace.Terrain. If either gets much
-- taller, water covers the decks of low rafts and they look sunk.
local Waves: { WaveDef } = {
	{ height = 0.25, length = 46, period = 4.3, direction = 20 },
	{ height = 0.15, length = 27, period = 3.1, direction = 75 },
	{ height = 0.08, length = 17, period = 2.3, direction = -40 },
}

-- Placeholder parts and numbers, listed cheapest first within each group.
local RaftParts: { RaftPartDef } = {
	-- Floats: lots of lift, easy to destroy
	{ id = "PoolFloat", name = "Pool Float", price = 12, density = 0.05, health = 5, size = { 4, 1, 4 }, shape = "Block", material = "SmoothPlastic", color = "#FF6FAE" },
	{ id = "FoamBlock", name = "Foam Block", price = 20, density = 0.1, health = 15, size = { 2, 2, 2 }, shape = "Block", material = "Sand", color = "#F2F2EC" },
	{ id = "Barrel", name = "Barrel", price = 60, density = 0.2, health = 50, size = { 4, 3, 3 }, shape = "Cylinder", material = "Plastic", color = "#2F6FB5" },
	{ id = "FoamSlab", name = "Foam Slab", price = 70, density = 0.1, health = 40, size = { 8, 1, 4 }, shape = "Block", material = "Sand", color = "#F2F2EC" },
	{ id = "Pontoon", name = "Pontoon", price = 260, density = 0.25, health = 200, size = { 12, 4, 4 }, shape = "Cylinder", material = "Metal", color = "#D9A426" },

	-- Wood: balanced
	{ id = "Plank", name = "Plank", price = 15, density = 0.6, health = 40, size = { 6, 1, 2 }, shape = "Block", material = "WoodPlanks", color = "#B07B4A" },
	{ id = "Log", name = "Log", price = 30, density = 0.7, health = 100, size = { 8, 2, 2 }, shape = "Cylinder", material = "Wood", color = "#6E4A2C" },
	{ id = "Door", name = "Old Door", price = 35, density = 0.65, health = 80, size = { 4, 1, 7 }, shape = "Block", material = "Wood", color = "#8C3B2E" },
	{ id = "WoodWall", name = "Wood Wall", price = 35, density = 0.65, health = 90, size = { 6, 4, 1 }, shape = "Block", material = "WoodPlanks", color = "#94643A" },
	{ id = "Crate", name = "Crate", price = 50, density = 0.4, health = 60, size = { 3, 3, 3 }, shape = "Block", material = "WoodPlanks", color = "#C99A5B" },
	{ id = "Deck", name = "Deck", price = 75, density = 0.6, health = 160, size = { 8, 1, 8 }, shape = "Block", material = "WoodPlanks", color = "#A26F40" },

	-- Armor: tough, but drags the raft down
	{ id = "MetalPlate", name = "Metal Plate", price = 60, density = 1.5, health = 250, size = { 4, 1, 4 }, shape = "Block", material = "DiamondPlate", color = "#8A9099" },
	{ id = "MetalWall", name = "Metal Wall", price = 90, density = 1.5, health = 400, size = { 6, 4, 1 }, shape = "Block", material = "CorrodedMetal", color = "#7A6A5E" },
}

-- The words players see instead of a floatability score, worst first. A part
-- gets the last one whose minimum it reaches. Below 0 it sinks.
local FloatRatings: { { name: string, min: number } } = {
	{ name = "Poor", min = -math.huge },
	{ name = "Fair", min = 0 },
	{ name = "Good", min = 10 },
	{ name = "Great", min = 25 },
	{ name = "Excellent", min = 50 },
}

return {
	RaftParts = RaftParts,
	FloatRatings = FloatRatings,
	Waves = Waves,
	WaveDamping = 5, -- how fast rafts settle into the wave's motion, per second
}
