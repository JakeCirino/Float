--!strict
-- Tunable numbers. Keep this file free of Roblox APIs so Lune can load it.

export type RaftPartDef = {
	id: string,
	name: string,
	price: number,
	-- Share of the part that sits above the water when it floats on its own.
	-- 0.9 rides high, 0 barely floats, and below 0 sinks. Total lift also
	-- depends on size: lift = volume * floatability.
	floatability: number,
	health: number,
	size: { number }, -- X, Y, Z in studs
	shape: "Block" | "Cylinder", -- cylinders run along X
	material: string, -- Enum.Material name
	color: string, -- hex
}

-- Placeholder parts and numbers, listed cheapest first within each group.
local RaftParts: { RaftPartDef } = {
	-- Floats: lots of lift, easy to destroy
	{ id = "PoolFloat", name = "Pool Float", price = 12, floatability = 0.95, health = 5, size = { 4, 1, 4 }, shape = "Block", material = "SmoothPlastic", color = "#FF6FAE" },
	{ id = "FoamBlock", name = "Foam Block", price = 20, floatability = 0.9, health = 15, size = { 2, 2, 2 }, shape = "Block", material = "Sand", color = "#F2F2EC" },
	{ id = "Barrel", name = "Barrel", price = 60, floatability = 0.8, health = 50, size = { 4, 3, 3 }, shape = "Cylinder", material = "Plastic", color = "#2F6FB5" },
	{ id = "FoamSlab", name = "Foam Slab", price = 70, floatability = 0.9, health = 40, size = { 8, 1, 4 }, shape = "Block", material = "Sand", color = "#F2F2EC" },
	{ id = "Pontoon", name = "Pontoon", price = 260, floatability = 0.75, health = 200, size = { 12, 4, 4 }, shape = "Cylinder", material = "Metal", color = "#D9A426" },

	-- Wood: balanced
	{ id = "Plank", name = "Plank", price = 15, floatability = 0.4, health = 40, size = { 6, 1, 2 }, shape = "Block", material = "WoodPlanks", color = "#B07B4A" },
	{ id = "Log", name = "Log", price = 30, floatability = 0.3, health = 100, size = { 8, 2, 2 }, shape = "Cylinder", material = "Wood", color = "#6E4A2C" },
	{ id = "Door", name = "Old Door", price = 35, floatability = 0.35, health = 80, size = { 4, 1, 7 }, shape = "Block", material = "Wood", color = "#8C3B2E" },
	{ id = "WoodWall", name = "Wood Wall", price = 35, floatability = 0.35, health = 90, size = { 6, 4, 1 }, shape = "Block", material = "WoodPlanks", color = "#94643A" },
	{ id = "Crate", name = "Crate", price = 50, floatability = 0.6, health = 60, size = { 3, 3, 3 }, shape = "Block", material = "WoodPlanks", color = "#C99A5B" },
	{ id = "Deck", name = "Deck", price = 75, floatability = 0.4, health = 160, size = { 8, 1, 8 }, shape = "Block", material = "WoodPlanks", color = "#A26F40" },

	-- Armor: tough, but drags the raft down
	{ id = "MetalPlate", name = "Metal Plate", price = 60, floatability = -0.5, health = 250, size = { 4, 1, 4 }, shape = "Block", material = "DiamondPlate", color = "#8A9099" },
	{ id = "MetalWall", name = "Metal Wall", price = 90, floatability = -0.5, health = 400, size = { 6, 4, 1 }, shape = "Block", material = "CorrodedMetal", color = "#7A6A5E" },
}

return {
	RaftParts = RaftParts,
}
