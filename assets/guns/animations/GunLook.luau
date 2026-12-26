--!strict
-- What each gun looks and sounds like when it shoots, and its picture in the hotbar.
-- Install.luau puts these on the guns.

export type Look = {
	sound: number, -- audio asset
	volume: number,
	pitch: number, -- 1 is as recorded, lower is deeper and longer
	flash: number, -- studs across
	icon: number, -- model asset of its Body, from the "Uploaded assets" table in gun-models
	eject: Vector3?, -- which way casings fly, in gun space; right if left out
}

-- The recordings the Weapons Kit guns had. Use pitch and volume to tell guns apart.
local PISTOL, SHOTGUN, RIFLE = 3806566911, 3821792787, 3806349898

local GunLook: { [string]: Look } = {
	M1911 = { sound = PISTOL, volume = 0.5, pitch = 0.88, flash = 1, icon = 91265745679343 },
	Kar98 = { sound = RIFLE, volume = 0.8, pitch = 0.79, flash = 1.7, icon = 107749045133003 },
	Glock = { sound = PISTOL, volume = 0.45, pitch = 1.15, flash = 0.8, icon = 81129267725084 },
	M4A4 = { sound = RIFLE, volume = 0.45, pitch = 1.2, flash = 0.9, icon = 72650242629994 },
	PumpShotgun = { sound = SHOTGUN, volume = 0.6, pitch = 0.9, flash = 1.7, icon = 84880042033576 },
	SemiShotgun = { sound = SHOTGUN, volume = 0.5, pitch = 1.12, flash = 1.5, icon = 131429671427311 },
	SKS = { sound = RIFLE, volume = 0.6, pitch = 0.93, flash = 1.35, icon = 137897758946037 },
	AK47 = { sound = RIFLE, volume = 0.5, pitch = 1, flash = 1.2, icon = 111059982906015 },
	RPK = { sound = RIFLE, volume = 0.6, pitch = 0.86, flash = 1.5, icon = 135421996210190 },
	Barrett50 = { sound = RIFLE, volume = 1, pitch = 0.6, flash = 2.4, icon = 139126590828901 },
	M240 = { sound = RIFLE, volume = 0.75, pitch = 0.7, flash = 1.8, icon = 125985176970613, eject = Vector3.new(0, -1, 0) },
}

return GunLook
