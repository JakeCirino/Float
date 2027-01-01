--!strict
-- Tunable numbers. Keep this file free of Roblox APIs so Lune can load it.

export type RaftPartDef = {
	id: string,
	name: string,
	price: number,
	-- Density of the physical part, where water is 1. Also the share of the part
	-- that sits underwater: 0.1 rides high, 1 barely floats, and above 1 sinks.
	-- The float rating players see also depends on size: see Floatability.luau.
	-- For hollow parts this is as if they were solid: see RaftPart.create.
	density: number,
	health: number,
	size: { number }, -- X, Y, Z in studs
	shape: "Block" | "Cylinder" | "Ball", -- cylinders run along X
	material: string, -- Enum.Material name
	mesh: string?, -- name in ReplicatedStorage.PropMeshes, if it isn't the id
	color: string?, -- hex, only for meshes without a texture
	-- Boxes that stand in for `shape` on hollow parts, floor first.
	colliders: { ColliderDef }?,
}

export type ColliderDef = {
	size: { number }, -- X, Y, Z in studs
	offset: { number }, -- from the middle of the part's size to the middle of the box
}

export type WaveDef = {
	height: number, -- studs from calm water to crest
	length: number, -- studs from crest to crest
	period: number, -- seconds for one crest to pass
	direction: number, -- degrees the wave travels, 0 is +X and 90 is +Z
}

export type GunDef = {
	id: string, -- name in ReplicatedStorage.Guns
	name: string,
	price: number,
	damage: number, -- to one raft part, per pellet; 0 for ball launchers and harpoon guns
	pellets: number, -- per shot; 0 for the same ones
	cooldown: number, -- seconds between shots
	cycles: number?, -- seconds after a shot until a gun worked by hand is; its clip's Eject marker
	automatic: boolean, -- keeps shooting while the button is held
	windUp: number?, -- seconds it has to spin before the first shot; the length of its SpinUp clip
	spread: number, -- degrees a pellet can stray from the crosshair
	range: number, -- studs; 0 for ball launchers, whose balls go until they land
	kick: number, -- how hard the gun jumps in the player's hands
	zoom: number?, -- how many times closer its scope makes things look, if it has one
	magazine: number, -- shots before it has to reload
	spare: number, -- more rounds it gets for the whole flood
	equip: number, -- seconds before it can shoot after being picked; the length of its clip
	reload: ReloadDef,
	locksOpen: boolean?, -- the slide or bolt stays back when empty: needs Early reload clips
	casing: string?, -- what it throws out, from ReplicatedStorage.GunEffects.Casings
	ball: BallDef?, -- what it launches, for guns that push rafts instead of hurting them
	harpoon: HarpoonDef?, -- for guns that pull rafts instead; `range` is how long the line is
	pay: number?, -- dollars for each ball that hits another player's raft, once however often it bounces, or each pull
}

-- A ball's mass comes from its size and density, and how hard it pushes from that and its speed.
export type BallDef = {
	mesh: string, -- name in ReplicatedStorage.BallMeshes; only the look
	size: number, -- studs across
	density: number, -- water is 1, so above that it sinks
	bounce: number, -- 0 to 1
	speed: number, -- studs per second
}

-- The first shot fires the harpoon and the next one pulls, with the same force whatever the raft
-- weighs, unless it is so light that `limit` holds it back. The magazine has to be 1, as there is
-- only one line.
export type HarpoonDef = {
	speed: number, -- studs per second
	drop: number, -- studs per second it falls faster every second; 196 is like everything else
	pull: number, -- force on the part it is stuck in; it takes 196 to lift a weight of 1
	limit: number, -- studs per second it speeds a raft up by every second at most, or light ones would fly
	pullSeconds: number, -- how long the pull goes on; the length of its Pull clip
	holdSeconds: number, -- until it comes loose if the player doesn't pull
}

-- These are the lengths of the gun's clips, so change both together.
export type ReloadDef = {
	time: number, -- seconds to load the whole magazine, or each round if there is a `start`
	counts: number, -- seconds into that when the rounds are in the gun
	start: number?, -- seconds before the first round, for guns loaded one at a time
	finish: number?, -- and after the last one
}

-- Things sold for Robux. The price is set in Creator Hub, not here.
export type ProductDef = {
	id: number, -- of the developer product
	name: string,
	money: number, -- what it gives, in whole dollars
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

-- What players can build with, cheapest first within each group. The numbers come
-- from .kiro/specs/raft-props.
local RaftParts: { RaftPartDef } = {
	-- Floats: lots of lift, mostly easy to destroy
	{ id = "PoolFloat", name = "Pool Float", price = 12, density = 0.2, health = 5, size = { 4, 1, 4 }, shape = "Block", material = "SmoothPlastic" },
	{ id = "WaterJug", name = "Water Jug", price = 20, density = 0.15, health = 12, size = { 3, 2, 2 }, shape = "Cylinder", material = "Plastic" },
	{ id = "SwimRing", name = "Swim Ring", price = 25, density = 0.2, health = 10, size = { 1, 4, 4 }, shape = "Cylinder", material = "SmoothPlastic" },
	{ id = "Cooler", name = "Cooler", price = 35, density = 0.2, health = 45, size = { 4, 2, 2 }, shape = "Block", material = "Plastic" },
	{ id = "FuelDrum", name = "Fuel Drum", price = 50, density = 0.25, health = 30, size = { 4, 3, 3 }, shape = "Cylinder", material = "Metal", mesh = "Drum", color = "#D13B34" },
	{ id = "Barrel", name = "Barrel", price = 60, density = 0.2, health = 50, size = { 4, 3, 3 }, shape = "Cylinder", material = "Plastic", mesh = "Drum", color = "#2F6FB5" },
	{ id = "PlasticDrum", name = "Plastic Drum", price = 60, density = 0.15, health = 40, size = { 4, 3, 3 }, shape = "Cylinder", material = "Plastic", mesh = "Drum", color = "#8CCBE8" },
	{ id = "BeachBall", name = "Beach Ball", price = 65, density = 0.05, health = 5, size = { 4, 4, 4 }, shape = "Ball", material = "SmoothPlastic" },
	{ id = "AirMattress", name = "Air Mattress", price = 65, density = 0.2, health = 10, size = { 4, 1, 8 }, shape = "Block", material = "SmoothPlastic" },
	{ id = "MooringBuoy", name = "Mooring Buoy", price = 80, density = 0.15, health = 90, size = { 4, 4, 4 }, shape = "Ball", material = "Plastic" },
	{ id = "DockFloat", name = "Dock Float", price = 140, density = 0.25, health = 120, size = { 6, 2, 6 }, shape = "Block", material = "Plastic" },
	{ id = "TractorTube", name = "Tractor Tube", price = 150, density = 0.1, health = 50, size = { 2, 7, 7 }, shape = "Cylinder", material = "Rubber" },
	{ id = "Pontoon", name = "Pontoon", price = 260, density = 0.25, health = 200, size = { 12, 4, 4 }, shape = "Cylinder", material = "Metal" },

	-- Hulls and big pieces: expensive centerpieces, open so players can get in
	{ id = "Canoe", name = "Canoe", price = 120, density = 0.35, health = 110, size = { 3, 2, 12 }, shape = "Block", material = "Wood", colliders = {
		{ size = { 3, 1.25, 12 }, offset = { 0, -0.375, 0 } },
		{ size = { 0.5, 0.75, 12 }, offset = { -1.25, 0.625, 0 } },
		{ size = { 0.5, 0.75, 12 }, offset = { 1.25, 0.625, 0 } },
		{ size = { 2, 0.75, 0.5 }, offset = { 0, 0.625, -5.75 } },
		{ size = { 2, 0.75, 0.5 }, offset = { 0, 0.625, 5.75 } },
	} },
	{ id = "PhoneBooth", name = "Phone Booth", price = 125, density = 0.65, health = 150, size = { 4, 8, 4 }, shape = "Block", material = "Glass", colliders = {
		{ size = { 4, 1, 4 }, offset = { 0, -3.5, 0 } },
		{ size = { 4, 1, 4 }, offset = { 0, 3.5, 0 } },
		{ size = { 0.5, 6, 4 }, offset = { -1.75, 0, 0 } },
		{ size = { 0.5, 6, 4 }, offset = { 1.75, 0, 0 } },
		{ size = { 3, 6, 0.5 }, offset = { 0, 0, 1.75 } },
	} },
	{ id = "Bathtub", name = "Bathtub", price = 130, density = 0.5, health = 180, size = { 4, 3, 7 }, shape = "Block", material = "CeramicTiles", colliders = {
		{ size = { 4, 2, 7 }, offset = { 0, -0.5, 0 } },
		{ size = { 0.5, 0.83, 7 }, offset = { -1.75, 0.915, 0 } },
		{ size = { 0.5, 0.83, 7 }, offset = { 1.75, 0.915, 0 } },
		{ size = { 3, 0.66, 0.5 }, offset = { 0, 0.83, -3.25 } },
		{ size = { 3, 1, 0.5 }, offset = { 0, 1, 3.25 } },
	} },
	{ id = "Rowboat", name = "Rowboat", price = 190, density = 0.4, health = 180, size = { 5, 2, 12 }, shape = "Block", material = "WoodPlanks", colliders = {
		{ size = { 5, 1.25, 12 }, offset = { 0, -0.375, 0 } },
		{ size = { 0.5, 0.5, 12 }, offset = { -2.25, 0.5, 0 } },
		{ size = { 0.5, 0.5, 12 }, offset = { 2.25, 0.5, 0 } },
		{ size = { 4, 0.5, 0.5 }, offset = { 0, 0.5, -5.75 } },
		{ size = { 4, 0.5, 0.5 }, offset = { 0, 0.5, 5.75 } },
	} },
	{ id = "HotTub", name = "Hot Tub", price = 240, density = 0.55, health = 260, size = { 8, 3, 8 }, shape = "Block", material = "Plastic", colliders = {
		{ size = { 8, 1.5, 8 }, offset = { 0, -0.75, 0 } },
		{ size = { 0.5, 1.5, 8 }, offset = { -3.75, 0.75, 0 } },
		{ size = { 0.5, 1.5, 8 }, offset = { 3.75, 0.75, 0 } },
		{ size = { 7, 1.5, 0.5 }, offset = { 0, 0.75, -3.75 } },
		{ size = { 7, 1.5, 0.5 }, offset = { 0, 0.75, 3.75 } },
	} },
	{ id = "Dumpster", name = "Dumpster", price = 305, density = 0.7, health = 500, size = { 6, 5, 10 }, shape = "Block", material = "CorrodedMetal", colliders = {
		{ size = { 6, 1.5, 10 }, offset = { 0, -1.75, 0 } },
		{ size = { 0.5, 2.5, 10 }, offset = { -2.75, 0.25, 0 } },
		{ size = { 0.5, 2.5, 10 }, offset = { 2.75, 0.25, 0 } },
		{ size = { 5, 2, 0.5 }, offset = { 0, 0, -4.75 } },
		{ size = { 5, 3, 0.5 }, offset = { 0, 0.5, 4.75 } },
	} },
	{ id = "ShippingContainer", name = "Shipping Container", price = 735, density = 0.75, health = 900, size = { 8, 8, 16 }, shape = "Block", material = "CorrodedMetal", colliders = {
		{ size = { 8, 1, 16 }, offset = { 0, -3.5, 0 } },
		{ size = { 8, 0.5, 16 }, offset = { 0, 3.75, 0 } },
		{ size = { 0.5, 6.5, 16 }, offset = { -3.75, 0.25, 0 } },
		{ size = { 0.5, 6.5, 16 }, offset = { 3.75, 0.25, 0 } },
		{ size = { 7, 6.5, 0.5 }, offset = { 0, 0.25, 7.75 } },
	} },

	-- Decks: flat pieces to stand on
	{ id = "Pallet", name = "Pallet", price = 25, density = 0.55, health = 45, size = { 4, 1, 4 }, shape = "Block", material = "WoodPlanks" },
	{ id = "Trampoline", name = "Trampoline", price = 45, density = 0.7, health = 60, size = { 1, 8, 8 }, shape = "Cylinder", material = "Fabric" },
	{ id = "Mattress", name = "Mattress", price = 50, density = 0.5, health = 50, size = { 5, 1, 7 }, shape = "Block", material = "Fabric" },
	{ id = "PingPongTable", name = "Ping Pong Table", price = 55, density = 0.6, health = 70, size = { 5, 1, 9 }, shape = "Block", material = "Wood" },
	{ id = "GarageDoor", name = "Garage Door", price = 85, density = 0.9, health = 280, size = { 10, 1, 8 }, shape = "Block", material = "Metal" },
	{ id = "PicnicTable", name = "Picnic Table", price = 105, density = 0.65, health = 110, size = { 6, 3, 6 }, shape = "Block", material = "WoodPlanks" },
	{ id = "DockSection", name = "Dock Section", price = 120, density = 0.6, health = 240, size = { 6, 1, 12 }, shape = "Block", material = "WoodPlanks" },

	-- Furniture: mid-price, odd shapes
	{ id = "OfficeChair", name = "Office Chair", price = 15, density = 0.9, health = 50, size = { 2, 4, 2 }, shape = "Block", material = "Plastic" },
	{ id = "WoodenChair", name = "Wooden Chair", price = 20, density = 0.6, health = 25, size = { 2, 4, 2 }, shape = "Block", material = "Wood" },
	{ id = "Armchair", name = "Armchair", price = 40, density = 0.55, health = 60, size = { 3, 3, 3 }, shape = "Block", material = "Leather" },
	{ id = "ParkBench", name = "Park Bench", price = 40, density = 0.7, health = 80, size = { 6, 3, 2 }, shape = "Block", material = "WoodPlanks" },
	{ id = "Bookcase", name = "Bookcase", price = 45, density = 0.65, health = 100, size = { 4, 7, 1 }, shape = "Block", material = "Wood" },
	{ id = "Desk", name = "Desk", price = 60, density = 0.65, health = 90, size = { 6, 3, 3 }, shape = "Block", material = "Wood" },
	{ id = "BedFrame", name = "Bed Frame", price = 65, density = 0.7, health = 100, size = { 5, 2, 7 }, shape = "Block", material = "Wood" },
	{ id = "Piano", name = "Piano", price = 80, density = 0.85, health = 220, size = { 6, 5, 3 }, shape = "Block", material = "Wood" },
	{ id = "Couch", name = "Couch", price = 95, density = 0.55, health = 120, size = { 8, 3, 3 }, shape = "Block", material = "Fabric" },
	{ id = "Wardrobe", name = "Wardrobe", price = 100, density = 0.6, health = 140, size = { 4, 7, 3 }, shape = "Block", material = "Wood" },

	-- Appliances: sturdy boxes that barely float or slowly sink
	{ id = "Toilet", name = "Toilet", price = 15, density = 1.3, health = 90, size = { 2, 3, 3 }, shape = "Block", material = "CeramicTiles" },
	{ id = "OldTV", name = "Old TV", price = 20, density = 0.7, health = 10, size = { 3, 3, 3 }, shape = "Block", material = "Plastic" },
	{ id = "ArcadeCabinet", name = "Arcade Cabinet", price = 50, density = 0.9, health = 150, size = { 3, 7, 3 }, shape = "Block", material = "Wood" },
	{ id = "WashingMachine", name = "Washing Machine", price = 55, density = 1.1, health = 240, size = { 3, 4, 3 }, shape = "Block", material = "Metal" },
	{ id = "Stove", name = "Stove", price = 65, density = 1.2, health = 280, size = { 3, 4, 3 }, shape = "Block", material = "Metal" },
	{ id = "VendingMachine", name = "Vending Machine", price = 70, density = 1.1, health = 320, size = { 4, 7, 3 }, shape = "Block", material = "Metal" },
	{ id = "Fridge", name = "Fridge", price = 85, density = 0.8, health = 230, size = { 3, 7, 3 }, shape = "Block", material = "Metal" },
	{ id = "ChestFreezer", name = "Chest Freezer", price = 90, density = 0.65, health = 200, size = { 6, 3, 3 }, shape = "Block", material = "Metal" },

	-- Walls and armor: tough, but drags the raft down
	{ id = "ChainLinkFence", name = "Chain-Link Fence", price = 20, density = 1.1, health = 100, size = { 8, 6, 1 }, shape = "Block", material = "Metal" },
	{ id = "RoadSign", name = "Road Sign", price = 25, density = 1.2, health = 120, size = { 4, 4, 1 }, shape = "Block", material = "Metal" },
	{ id = "CarDoor", name = "Car Door", price = 40, density = 1.2, health = 170, size = { 4, 4, 1 }, shape = "Block", material = "Metal" },
	{ id = "Sandbags", name = "Sandbags", price = 60, density = 1.6, health = 300, size = { 6, 2, 2 }, shape = "Block", material = "Fabric" },
	{ id = "ConcreteBarrier", name = "Concrete Barrier", price = 100, density = 1.8, health = 550, size = { 8, 3, 2 }, shape = "Block", material = "Concrete" },
	{ id = "BlastDoor", name = "Blast Door", price = 180, density = 1.7, health = 900, size = { 8, 8, 1 }, shape = "Block", material = "DiamondPlate" },

	-- Frames and connectors: joins floats and walls
	{ id = "Ladder", name = "Ladder", price = 25, density = 0.8, health = 60, size = { 2, 10, 1 }, shape = "Block", material = "Metal" },
	{ id = "Truss", name = "Truss", price = 50, density = 0.95, health = 180, size = { 8, 2, 2 }, shape = "Block", material = "Metal" },
	{ id = "SteelIBeam", name = "Steel I-Beam", price = 80, density = 1.6, health = 350, size = { 12, 1, 1 }, shape = "Block", material = "Metal" },
	{ id = "CableSpool", name = "Cable Spool", price = 125, density = 0.65, health = 180, size = { 4, 6, 6 }, shape = "Cylinder", material = "WoodPlanks" },

	-- Junk and hazards: cheap filler
	{ id = "Watermelon", name = "Watermelon", price = 5, density = 0.9, health = 5, size = { 2, 2, 2 }, shape = "Ball", material = "SmoothPlastic" },
	{ id = "GardenGnome", name = "Garden Gnome", price = 5, density = 1.5, health = 20, size = { 1, 2, 1 }, shape = "Block", material = "Plaster" },
	{ id = "TrafficCone", name = "Traffic Cone", price = 15, density = 0.5, health = 15, size = { 2, 3, 2 }, shape = "Block", material = "Plastic" },
	{ id = "ShoppingCart", name = "Shopping Cart", price = 20, density = 1.1, health = 110, size = { 3, 4, 5 }, shape = "Block", material = "Metal" },
	{ id = "PropaneTank", name = "Propane Tank", price = 25, density = 0.4, health = 40, size = { 4, 2, 2 }, shape = "Cylinder", material = "Metal" },
	{ id = "Door", name = "Old Door", price = 35, density = 0.65, health = 80, size = { 4, 1, 7 }, shape = "Block", material = "Wood" },
	{ id = "TrashCan", name = "Trash Can", price = 40, density = 0.6, health = 70, size = { 4, 3, 3 }, shape = "Cylinder", material = "Metal" },
	{ id = "Tire", name = "Tire", price = 45, density = 0.7, health = 140, size = { 1, 4, 4 }, shape = "Cylinder", material = "Rubber" },
	{ id = "Crate", name = "Crate", price = 50, density = 0.4, health = 60, size = { 3, 3, 3 }, shape = "Block", material = "WoodPlanks" },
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

-- The folder in Workspace that rounds are played in: "ArenaHallways", or "Arena" for the first
-- one. Arena.luau is the only thing that reads this.
local Arena = "ArenaHallways"

-- Limits on what a player can build. MaxRaftSize is also the space above a build
-- area that parts can be placed in, so its X and Z must match the BuildArea pads.
local Build = {
	MaxRaftSize = { 24, 16, 24 }, -- X, Y, Z in studs
	MaxParts = 30,
	TouchGap = 0.1, -- studs apart two parts can be and still get joined
	RequestInterval = 0.05, -- least seconds between build requests from one player
	ToggleInterval = 0.25, -- least seconds between presses of the same button above the build panel that count
}

-- The main game loop: who it waits for, how long each phase lasts, and what the flood
-- does. Rounds.luau runs it. How high the water gets is the size of the arena's
-- WaterVolume, and the arena has one room for each BuildArea in it.
local Round = {
	-- Turn off to work on the first person view: players then stay in the lobby, with
	-- every gun, in the view they get during the flood.
	Enabled = true,
	MinPlayers = 1, -- the lobby countdown waits for this many; 1 lets people play alone
	LobbySeconds = 10,
	BuildSeconds = 120,
	AllReadySeconds = 10, -- what is left of that at most once everyone is ready
	FloodSeconds = 60, -- includes the time the water takes to rise
	RiseSeconds = 20, -- until the water is at its highest
	HurrySeconds = 5, -- the countdown turns red for the last few of every phase
	WaterDamage = 5, -- health lost per second in the water, out of 100; it never comes back
	WetDepth = 0.5, -- studs the water has to cover their feet by, so damp decks don't hurt
}

-- What players earn and can spend, in dollars. The reasons for these amounts are in
-- .kiro/specs/weapon-shop.
local Money = {
	Start = 300, -- a new player's first money, on top of PerRound
	PerRound = 500, -- for playing, paid before building so that nobody goes broke
	PerSecond = 3, -- for each second alive in the flood
	PerHealth = 0.15, -- for damage to other rafts; much higher and friends could farm each other's
	Win = 250, -- for the last one alive
	MaxSpend = 2000, -- in one round, however much they have
}

-- Nothing is for sale yet. Add a product here before it goes on sale, as players don't get what
-- they paid for until it is: see .kiro/specs/saving-and-receipts.
local Products: { ProductDef } = {}

-- Cheapest first. The numbers and what they are for come from .kiro/specs/gun-stats: keep
-- its tables in step. The more a gun costs, the more damage it does per second with its
-- reloads counted. The ball launchers come from .kiro/specs/ball-launchers, and the harpoon gun
-- from .kiro/specs/harpoon-gun.
local Guns: { GunDef } = {
	{
		id = "M1911", name = "M1911", price = 60,
		damage = 16, pellets = 1, cooldown = 0.3, automatic = false,
		spread = 0.5, range = 200, kick = 4.5,
		magazine = 7, spare = 49, equip = 0.4, reload = { time = 1.6, counts = 0.9 },
		locksOpen = true, casing = "PistolCasing",
	},
	{
		id = "Glock", name = "Glock", price = 75,
		damage = 10, pellets = 1, cooldown = 0.2, automatic = false,
		spread = 0.8, range = 200, kick = 3.5,
		magazine = 17, spare = 85, equip = 0.4, reload = { time = 1.6, counts = 0.9 },
		locksOpen = true, casing = "PistolCasing",
	},
	{
		id = "BeachBallLauncher", name = "Beach Ball Launcher", price = 90,
		damage = 0, pellets = 0, cooldown = 0.35, automatic = true,
		spread = 1, range = 0, kick = 4,
		magazine = 8, spare = 24, equip = 0.7, reload = { time = 2.6, counts = 1.86 },
		ball = { mesh = "BeachBall", size = 3, density = 0.3, bounce = 0.9, speed = 110 },
		pay = 2,
	},
	{
		id = "PumpShotgun", name = "Pump Shotgun", price = 140,
		damage = 8, pellets = 8, cooldown = 0.8, cycles = 0.32, automatic = false,
		spread = 4.5, range = 150, kick = 9,
		magazine = 6, spare = 18, equip = 0.5, reload = { start = 0.35, time = 0.55, counts = 0.36, finish = 0.8 },
		casing = "ShotgunShell",
	},
	{
		id = "Kar98", name = "Kar98", price = 160,
		damage = 90, pellets = 1, cooldown = 1.2, cycles = 0.56, automatic = false,
		spread = 0.1, range = 400, kick = 8, zoom = 4,
		magazine = 5, spare = 15, equip = 0.55, reload = { start = 0.75, time = 0.6, counts = 0.42, finish = 0.85 },
		casing = "RifleCasing",
	},
	{
		id = "DodgeballLauncher", name = "Dodgeball Launcher", price = 170,
		damage = 0, pellets = 0, cooldown = 0.5, automatic = false,
		spread = 0.3, range = 0, kick = 6,
		magazine = 6, spare = 18, equip = 0.7, reload = { time = 2.6, counts = 1.86 },
		ball = { mesh = "Dodgeball", size = 2.2, density = 0.92, bounce = 0.8, speed = 120 },
		pay = 6,
	},
	{
		id = "SKS", name = "SKS", price = 180,
		damage = 22, pellets = 1, cooldown = 0.25, automatic = false,
		spread = 0.5, range = 400, kick = 4,
		magazine = 10, spare = 70, equip = 0.5, reload = { time = 2.2, counts = 1.1 },
		locksOpen = true, casing = "RifleCasing",
	},
	{
		id = "HarpoonGun", name = "Harpoon Gun", price = 200,
		damage = 0, pellets = 0, cooldown = 0.5, automatic = false,
		spread = 0.2, range = 90, kick = 7,
		magazine = 1, spare = 9, equip = 0.7, reload = { time = 2.4, counts = 2 },
		harpoon = { speed = 180, drop = 40, pull = 8000, limit = 80, pullSeconds = 1, holdSeconds = 8 },
		pay = 18,
	},
	{
		id = "SemiShotgun", name = "Semi Shotgun", price = 220,
		damage = 7, pellets = 8, cooldown = 0.4, automatic = false,
		spread = 5, range = 150, kick = 6,
		magazine = 7, spare = 28, equip = 0.5, reload = { start = 0.35, time = 0.55, counts = 0.36, finish = 0.8 },
		locksOpen = true, casing = "ShotgunShell",
	},
	{
		id = "M4A4", name = "M4A4", price = 230,
		damage = 9, pellets = 1, cooldown = 0.1, automatic = true,
		spread = 0.8, range = 400, kick = 2,
		magazine = 30, spare = 180, equip = 0.45, reload = { time = 2.05, counts = 1.12 },
		casing = "RifleCasing",
	},
	{
		id = "AK47", name = "AK-47", price = 240,
		damage = 11, pellets = 1, cooldown = 0.12, automatic = true,
		spread = 1.2, range = 400, kick = 2.8,
		magazine = 30, spare = 150, equip = 0.5, reload = { time = 2.4, counts = 1.34 },
		casing = "RifleCasing",
	},
	{
		id = "BowlingBallLauncher", name = "Bowling Ball Launcher", price = 300,
		damage = 0, pellets = 0, cooldown = 1.5, automatic = false,
		spread = 0.5, range = 0, kick = 11,
		magazine = 3, spare = 9, equip = 0.7, reload = { time = 2.6, counts = 1.86 },
		ball = { mesh = "BowlingBall", size = 2, density = 6.2, bounce = 0.05, speed = 100 },
		pay = 24,
	},
	{
		id = "RPK", name = "RPK", price = 340,
		damage = 11, pellets = 1, cooldown = 0.12, automatic = true,
		spread = 1.5, range = 400, kick = 2.5,
		magazine = 75, spare = 150, equip = 0.6, reload = { time = 2.7, counts = 1.61 },
		casing = "RifleCasing",
	},
	{
		id = "Barrett50", name = "Barrett .50", price = 420,
		damage = 130, pellets = 1, cooldown = 1.2, automatic = false,
		spread = 0.1, range = 400, kick = 12, zoom = 6,
		magazine = 5, spare = 15, equip = 0.75, reload = { time = 3, counts = 1.81 },
		casing = "BigCasing",
	},
	{
		id = "M240", name = "M240", price = 450,
		damage = 12, pellets = 1, cooldown = 0.1, automatic = true,
		spread = 2, range = 400, kick = 2.5,
		magazine = 100, spare = 200, equip = 0.75, reload = { time = 3.7, counts = 2.12 },
		casing = "RifleCasing",
	},
	{
		id = "Minigun", name = "Minigun", price = 600,
		damage = 7, pellets = 1, cooldown = 0.05, automatic = true, windUp = 0.5,
		spread = 3, range = 400, kick = 1.2,
		magazine = 200, spare = 400, equip = 0.9, reload = { time = 4.5, counts = 2.8 },
		casing = "RifleCasing",
	},
}

-- The balls that launchers throw. Balls.luau on the server runs them.
local Balls = {
	Seconds = 8, -- until a ball vanishes
	Max = 40, -- at once, from everyone; the oldest goes first
	StartAhead = 3, -- studs from the shooter's eye to the back of a new ball
	ShovedSeconds = 2, -- a raft slides more easily for this long after a hit
	ShovedDrag = 0.3, -- replaces DriftDrag for that long
	TypicalRaft = 168, -- weight of the raft the shop describes a launcher's push with
}

-- Keeps the dust and thuds of shots from piling up when several fast guns hit something.
local GunEffects = {
	ThudGap = 0.08, -- least seconds between two thuds, from all guns together
	BurstSeconds = 1.6, -- until a hit's effects are removed; the longest sound is 1.5
	QuietBurstSeconds = 0.6, -- the same for hits without a sound; their dust lasts 0.5
}

-- How money shows when it comes in during the flood.
local MoneyEffects = {
	MergeSeconds = 0.7, -- a payment this soon after another nearby adds to its number; after that it flies to the counter
	MergeStuds = 12, -- how near that is
	MergeDegrees = 8, -- or how near on the screen, so that numbers of rafts behind each other don't overlap
	DollarsPerBill = 2, -- how much money each bill thrown out stands for
	MaxBills = 6, -- thrown out at once
	MaxBillsOut = 30, -- in the air, from all payments together
	BillSeconds = 1.1, -- until a bill is removed
	ShoveHeight = 3, -- studs above a shoved raft's center that its money comes out, to clear the deck
	FlySeconds = 0.6, -- for a number to get to the counter
	SurvivalSeconds = 1, -- between the payments shown for surviving, as dollars come faster than that
}

-- How the arms in first person move. They hang on springs, so they trail behind when
-- the player turns, jumps or lands. Where they rest is ReplicatedStorage.Viewmodel.
local Viewmodel = {
	ArmWidth = 0.6, -- studs across everyone's forearm, whatever the size of the player's avatar
	ArmLength = 3.6, -- studs from the palm; much shorter and the M240 shows where the left arm ends
	WristBend = 45, -- degrees a hand on a gun's grip tips down from the forearm, to sit square on it
	Stiffness = 160, -- how hard the springs pull the arms back into place
	Damping = 18, -- how fast they stop swinging; below 2 * sqrt(Stiffness) they overshoot
	TurnLag = 0.25, -- share of each turn the arms are left behind by
	MaxTurnLag = 8, -- degrees
	MoveLag = 0.03, -- share of each change in the player's speed the arms are left behind by
	MaxMoveLag = 0.25, -- studs
	StepLength = 7, -- studs walked per step
	StepSway = 0.05, -- studs the arms swing to each side while walking
}

return {
	Arena = Arena,
	Build = Build,
	Round = Round,
	Money = Money,
	Products = Products,
	Viewmodel = Viewmodel,
	RaftParts = RaftParts,
	Guns = Guns,
	Balls = Balls,
	GunEffects = GunEffects,
	MoneyEffects = MoneyEffects,
	FloatRatings = FloatRatings,
	Waves = Waves,
	WaveDamping = 5, -- how fast rafts settle into the wave's motion, per second
	DriftDrag = 5, -- how hard water resists rafts moving sideways, per stud; higher makes them harder to shove
}
