--!strict
-- What the simulator needs to know about the place, copied from Studio on 2026-12-28.
-- Nothing keeps this in step: copy it again when Workspace.Arena or the rafts change.

export type RaftPlan = {
	name: string,
	-- Id, where its middle is (X, Y, Z in studs) and which way its own X and Y axes point.
	parts: { { any } },
}

-- The example rafts in Workspace.Rafts, as far as players could build them: without parts that
-- aren't in the shop, stand inside another one, or come loose without those. Moving Day and Up the
-- Creek are missing because little was left of them.
local Rafts: { RaftPlan } = {
	{ name = "Old Salt", parts = {
		{ "MooringBuoy", 0, 1.375, 0, "-X+Y" },
		{ "Rowboat", 4.5, 0.375, 0, "-X+Y" },
		{ "MooringBuoy", 9, 1.375, 0, "-X+Y" },
	} },
	{ name = "Dumpster Fire", parts = {
		{ "FuelDrum", 9, 0.15, 2.7, "+Z+Y" },
		{ "PropaneTank", 0, 2.65, 6.7, "+Z+Y" },
		{ "FuelDrum", 9, 0.15, 6.7, "+Z+Y" },
		{ "PropaneTank", 9, 2.65, 6.7, "+Z+Y" },
		{ "Dumpster", 4.5, 1.75, 5.5, "-X+Y" },
		{ "FuelDrum", 0, 0.15, 2.7, "+Z+Y" },
		{ "Tire", 4.5, 1.75, 0, "+Z+Y" },
		{ "FuelDrum", 0, 0.15, 6.7, "+Z+Y" },
	} },
	{ name = "Last Resort", parts = {
		{ "Pallet", 0, 0, 3, "-X+Y" },
		{ "WaterJug", 4, 0.5, 0, "-X+Y" },
		{ "WoodenChair", 2, 2.5, 2.5, "-X+Y" },
		{ "Pallet", 4, 0, 3, "-X+Y" },
		{ "WaterJug", 4, 0.5, 6, "-X+Y" },
		{ "WaterJug", 0, 0.5, 6, "-X+Y" },
	} },
	{ name = "Bathroom Break", parts = {
		{ "PlasticDrum", 0, 0.2, 1.9, "+Z+Y" },
		{ "Toilet", 3.5, 2.5, 0, "-X+Y" },
		{ "PlasticDrum", 7, 0.2, 1.9, "+Z+Y" },
		{ "Pallet", 3.5, 0.5, 0, "-X+Y" },
		{ "GardenGnome", 5, 2, 1.1, "-X+Y" },
		{ "Bathtub", 3.5, 0.5, 5.5, "-X+Y" },
	} },
	{ name = "Main Stage", parts = {
		{ "PlasticDrum", 12, 0, 12, "-X+Y" },
		{ "PlasticDrum", 4, 0, 12, "-X+Y" },
		{ "DockSection", 8, 2, 4.5, "+Z+Y" },
		{ "FuelDrum", 0, 0, 3, "-X+Y" },
		{ "PlasticDrum", 12, 0, 3, "-X+Y" },
		{ "PlasticDrum", 4, 0, 3, "-X+Y" },
		{ "Piano", 8, 5, 8.3, "-X+Y" },
		{ "OldTV", 12.4, 4, 11.9, "-X+Y" },
		{ "PlasticDrum", 12, 0, 0, "-X+Y" },
		{ "PlasticDrum", 4, 0, 0, "-X+Y" },
		{ "OldTV", 3.6, 4, 11.9, "-X+Y" },
		{ "PlasticDrum", 12, 0, 15, "-X+Y" },
		{ "PlasticDrum", 4, 0, 15, "-X+Y" },
		{ "DockSection", 8, 2, 10.5, "+Z+Y" },
		{ "FuelDrum", 16, 0, 3, "-X+Y" },
	} },
	{ name = "Spring Break", parts = {
		{ "AirMattress", 0, 0, 2.4, "-X+Y" },
		{ "Watermelon", 0, 1.5, 1.2, "-X+Y" },
		{ "AirMattress", 4, 0, 2.4, "-X+Y" },
		{ "BeachBall", 0, 2.5, 4.4, "-X+Y" },
		{ "SwimRing", 4, 1, 4.4, "+Y+X" },
		{ "Cooler", 3, 1.5, 0, "-X+Y" },
	} },
	{ name = "Kitchen Nightmare", parts = {
		{ "DockFloat", 7.4, 0, 1.2, "-X+Y" },
		{ "DockFloat", 1.4, 0, 1.2, "-X+Y" },
		{ "Stove", 5.5, 3, 0, "-X+Y" },
		{ "ChestFreezer", 4.4, 0.5, 11.7, "-X+Y" },
		{ "DockFloat", 7.4, 0, 7.2, "-X+Y" },
		{ "Fridge", 8.6, 4.5, 0, "-X+Y" },
		{ "DockFloat", 1.4, 0, 7.2, "-X+Y" },
		{ "WashingMachine", 0, 3, 5.7, "+Z+Y" },
	} },
	{ name = "Dock Fortress", parts = {
		{ "DockFloat", 19.9, 0, 2.4, "-X+Y" },
		{ "DockFloat", 7.9, 0, 2.4, "-X+Y" },
		{ "Sandbags", 21.8, 2, 5.4, "+Z+Y" },
		{ "DockFloat", 19.9, 0, 8.4, "-X+Y" },
		{ "DockFloat", 7.9, 0, 8.4, "-X+Y" },
		{ "BlastDoor", 10.9, 5, 0, "-X+Y" },
		{ "Sandbags", 0, 2, 5.4, "+Z+Y" },
		{ "DockFloat", 13.9, 0, 2.4, "-X+Y" },
		{ "DockFloat", 1.9, 0, 2.4, "-X+Y" },
		{ "ConcreteBarrier", 16.9, 2.5, 10.3, "-X+Y" },
		{ "DockFloat", 13.9, 0, 8.4, "-X+Y" },
		{ "DockFloat", 1.9, 0, 8.4, "-X+Y" },
	} },
	{ name = "Out of Office", parts = {
		{ "DockFloat", 6, 0, 7.4, "-X+Y" },
		{ "PhoneBooth", 7, 5, 0.4, "-X+Y" },
		{ "TrafficCone", 4, 2.5, 9.3, "-X+Y" },
		{ "DockFloat", 6, 0, 1.4, "-X+Y" },
		{ "Desk", 0.1, 2.5, 0, "-X+Y" },
		{ "DockFloat", 0, 0, 7.4, "-X+Y" },
		{ "OfficeChair", 0.1, 3, 2.6, "+X+Y" },
		{ "DockFloat", 0, 0, 1.4, "-X+Y" },
		{ "PicnicTable", 0, 2.5, 7.2, "-X+Y" },
	} },
	{ name = "Cargo Cult", parts = {
		{ "TractorTube", 15, 0, 10.5, "+Y+X" },
		{ "SteelIBeam", 12, 1.5, 9.7, "+Z+Y" },
		{ "ShippingContainer", 7.5, 4, 8.5, "-X+Y" },
		{ "TractorTube", 0, 0, 3.4, "+Y+X" },
		{ "Trampoline", 7.5, 8.5, 11.5, "+Y+X" },
		{ "TractorTube", 0, 0, 10.5, "+Y+X" },
		{ "Ladder", 7.5, 5, 0, "+X+Y" },
		{ "TractorTube", 15, 0, 3.4, "+Y+X" },
		{ "SteelIBeam", 3, 1.5, 9.7, "+Z+Y" },
		{ "ChainLinkFence", 7.5, 11, 1.1, "-X+Y" },
	} },
	{ name = "Game Night", parts = {
		{ "VendingMachine", 1, 4.5, 8.8, "+X+Y" },
		{ "DockFloat", 6, 0, 1.4, "-X+Y" },
		{ "ArcadeCabinet", 9.4, 4.5, 0, "-X+Y" },
		{ "DockFloat", 12, 0, 7.4, "-X+Y" },
		{ "DockFloat", 0, 0, 7.4, "-X+Y" },
		{ "OfficeChair", 13.2, 3, 3.2, "+X+Y" },
		{ "DockFloat", 12, 0, 1.4, "-X+Y" },
		{ "DockFloat", 0, 0, 1.4, "-X+Y" },
		{ "PingPongTable", 2.5, 1.5, 3.4, "+Z+Y" },
		{ "DockFloat", 6, 0, 7.4, "-X+Y" },
		{ "ArcadeCabinet", 13.2, 4.5, 0, "-X+Y" },
	} },
	{ name = "Couch Surfer", parts = {
		{ "PlasticDrum", 4, 0.5, 0, "-X+Y" },
		{ "Couch", 5.5, 2, 3, "-X+Y" },
		{ "PlasticDrum", 4, 0.5, 9, "-X+Y" },
		{ "DockSection", 4, 0, 4.5, "+Z+Y" },
		{ "PlasticDrum", 8, 0.5, 0, "-X+Y" },
		{ "PlasticDrum", 0, 0.5, 0, "-X+Y" },
		{ "PlasticDrum", 8, 0.5, 9, "-X+Y" },
		{ "PlasticDrum", 0, 0.5, 9, "-X+Y" },
		{ "OldTV", 1, 2, 6, "+X+Y" },
	} },
	{ name = "Spa Day", parts = {
		{ "HotTub", 0, 0.75, 7.8, "-X+Y" },
		{ "TractorTube", 7.5, 0.25, 7.8, "+Y+X" },
		{ "Cooler", 0, 3.25, 0, "-X+Y" },
		{ "CableSpool", 0, 0.25, 0.8, "+Y+X" },
		{ "WaterJug", 0, 3.25, 2.1, "-X+Y" },
	} },
}

return {
	Rafts = Rafts,
	Rooms = { -- the middle of each BuildArea, in the order that players get them: X, Z
		{ -66, -66 }, { -22, -66 }, { 22, -66 }, { 66, -66 },
		{ -66, -22 }, { -22, -22 }, { 22, -22 }, { 66, -22 },
		{ -66, 22 }, { -22, 22 }, { 22, 22 }, { 66, 22 },
		{ -66, 66 }, { -22, 66 }, { 22, 66 }, { 66, 66 },
	},
	FloorY = 1, -- the top of a BuildArea, from the bottom of WaterVolume
	WaterDepth = 28, -- the height of WaterVolume
	WallsX = { -88, -44, 0, 44, 88 }, -- the middle of the room walls that run along Z
	WallsZ = { -88, -44, 0, 44, 88 }, -- and along X
	WallHeight = 12,
}
