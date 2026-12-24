--!strict
-- Run with: lune run tests/waves
local Config = require("../src/shared/Config")
local Waves = require("../src/shared/Waves")

local maxHeight = 0
for i, wave in Config.Waves do
	assert(wave.height > 0, `wave {i}: height must be positive`)
	assert(wave.length > 0, `wave {i}: length must be positive`)
	assert(wave.period > 0, `wave {i}: period must be positive`)
	maxHeight += wave.height
end

local STEP = 1e-4
local total, count = 0, 0
for time = 0, 60, 0.7 do
	for x = -60, 60, 13 do
		local offset, velocity = Waves.sample(x, x * 0.6, time)
		local later = Waves.sample(x, x * 0.6, time + STEP)
		assert(math.abs(offset) <= maxHeight + 1e-9, "offset is higher than the waves add up to")
		assert(math.abs((later - offset) / STEP - velocity) < 1e-2, "velocity doesn't match the offset")
		total += offset
		count += 1
	end
end
-- Otherwise waves would raise or lower rafts overall instead of rocking them.
assert(math.abs(total / count) < 0.05 * maxHeight, "waves should average out to calm water")

print(`waves: {#Config.Waves} waves OK`)
