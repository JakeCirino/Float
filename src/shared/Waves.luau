--!strict
-- The shape of the waves: how far the water is above or below its calm level.
-- A pure function of position and time, so every machine that passes in
-- workspace:GetServerTimeNow() gets the same answer.

local Config = require("./Config")

type Component = { height: number, kx: number, kz: number, speed: number }

local components: { Component } = {}
for _, wave in Config.Waves do
	local k = 2 * math.pi / wave.length
	local angle = math.rad(wave.direction)
	table.insert(components, {
		height = wave.height,
		kx = k * math.cos(angle),
		kz = k * math.sin(angle),
		speed = 2 * math.pi / wave.period,
	})
end

local Waves = {}

-- Returns the offset from calm water in studs, and how fast it is rising in
-- studs per second.
function Waves.sample(x: number, z: number, time: number): (number, number)
	local offset, velocity = 0, 0
	for _, c in components do
		local phase = c.kx * x + c.kz * z - c.speed * time
		offset += c.height * math.sin(phase)
		velocity -= c.height * c.speed * math.cos(phase)
	end
	return offset, velocity
end

return Waves
