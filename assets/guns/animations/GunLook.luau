--!strict
-- What each gun looks and sounds like, and its picture in the hotbar. Install.luau puts
-- these on the guns.

export type Look = {
	sound: number, -- audio asset
	part: NumberRange?, -- which seconds of it; all if left out
	volume: number,
	pitch: number, -- 1 is as recorded, lower is deeper and longer
	handling: number, -- pitch of its Sounds
	flash: number, -- studs across, or 0 for guns without gunpowder
	icon: number, -- model asset of its Body, from the "Uploaded assets" table in gun-models
	eject: Vector3?, -- which way casings fly, in gun space; right if left out
	motor: Motor?,
}
-- A sound that goes on for as long as some clips play, and gets higher and lower with them.
export type Motor = {
	sound: Sound, -- the part to repeat
	clips: { [string]: Vector3 }, -- by name: pitch at the start, pitch at the end, seconds in between
}
export type Sound = {
	asset: number,
	from: number, -- seconds into the recording: most of them have several clicks
	to: number,
	volume: number, -- brings them all to about a third as loud as a shot
}

-- The recordings the Weapons Kit guns had. Use pitch and volume to tell guns apart.
local PISTOL, SHOTGUN, RIFLE = 3806566911, 3821792787, 3806349898
-- One low thump of air, by Pro Sound Effects. It starts with a third of a second of silence.
local AIR_BLAST, THUMP = 9125577719, NumberRange.new(0.3, 1)
local LAUNCHER_ICON = 126125894954251

-- What plays at each marker of a clip. All are by Pro Sound Effects, which Roblox lets any
-- game use. Many others in the Creator Store are taken from other games.
local PPSH, PPSH_LATCH = 9117889191, 9117889366
local BOLT_1, BOLT_2, BOLT_3, BOLT_4 = 9116357348, 9116357355, 9116357383, 9116357621
local HOLSTER = 9114701864
local MAG_OUT: Sound = { asset = PPSH, from = 1.07, to = 1.2, volume = 2.5 }
local MAG_IN: Sound = { asset = PPSH, from = 1.78, to = 1.95, volume = 1.4 }
local ROUND_IN: Sound = { asset = PPSH_LATCH, from = 0.67, to = 0.8, volume = 1.6 }
local BOLT_BACK: Sound = { asset = BOLT_3, from = 0.115, to = 0.255, volume = 0.9 }
local BOLT_FORWARD: Sound = { asset = BOLT_2, from = 0.08, to = 0.3, volume = 0.5 }
local COVER: Sound = { asset = BOLT_4, from = 0.08, to = 0.4, volume = 0.5 }
-- A cordless drill, steady all the way through this part.
local DRILL: Sound = { asset = 9114241060, from = 1, to = 3.5, volume = 0.8 }
local Sounds: { [string]: Sound } = {
	MagOut = MAG_OUT,
	MagIn = MAG_IN,
	SlideForward = { asset = HOLSTER, from = 0.045, to = 0.2, volume = 0.4 },
	ShellIn = ROUND_IN,
	ClipIn = ROUND_IN,
	RoundsIn = MAG_IN,
	ClipOut = MAG_OUT,
	BoltOpen = BOLT_BACK,
	BoltBack = BOLT_BACK,
	BoltForward = BOLT_FORWARD,
	PumpBack = { asset = BOLT_1, from = 0.115, to = 0.25, volume = 1.8 },
	PumpForward = { asset = BOLT_1, from = 0.25, to = 0.4, volume = 1.4 },
	CoverOpen = BOLT_BACK,
	CoverClosed = COVER,
	BarrelsTurned = COVER,
	HarpoonIn = ROUND_IN,
	HarpoonHome = MAG_IN,
}

local Guns: { [string]: Look } = {
	M1911 = { sound = PISTOL, volume = 0.5, pitch = 0.88, handling = 1.15, flash = 1, icon = 91265745679343 },
	Kar98 = { sound = RIFLE, volume = 0.8, pitch = 0.79, handling = 1, flash = 1.7, icon = 107749045133003 },
	Glock = { sound = PISTOL, volume = 0.45, pitch = 1.15, handling = 1.25, flash = 0.8, icon = 81129267725084 },
	M4A4 = { sound = RIFLE, volume = 0.45, pitch = 1.2, handling = 1.1, flash = 0.9, icon = 72650242629994 },
	PumpShotgun = { sound = SHOTGUN, volume = 0.6, pitch = 0.9, handling = 0.95, flash = 1.7, icon = 84880042033576 },
	SemiShotgun = { sound = SHOTGUN, volume = 0.5, pitch = 1.12, handling = 1, flash = 1.5, icon = 131429671427311 },
	SKS = { sound = RIFLE, volume = 0.6, pitch = 0.93, handling = 1.05, flash = 1.35, icon = 137897758946037 },
	AK47 = { sound = RIFLE, volume = 0.5, pitch = 1, handling = 1, flash = 1.2, icon = 111059982906015 },
	RPK = { sound = RIFLE, volume = 0.6, pitch = 0.86, handling = 0.92, flash = 1.5, icon = 135421996210190 },
	Barrett50 = { sound = RIFLE, volume = 1, pitch = 0.6, handling = 0.8, flash = 2.4, icon = 139126590828901 },
	M240 = { sound = RIFLE, volume = 0.75, pitch = 0.7, handling = 0.82, flash = 1.8, icon = 125985176970613, eject = Vector3.new(0, -1, 0) },
	Minigun = {
		sound = RIFLE, volume = 0.5, pitch = 1.1, handling = 0.78, flash = 1.5, icon = 115492701813944,
		eject = Vector3.new(0.788, -0.616, 0), -- out of its chute
		motor = {
			sound = DRILL,
			clips = {
				SpinUp = Vector3.new(0.3, 0.85, 0.5), Fire = Vector3.new(0.85, 0.85, 0.05),
				SpinDown = Vector3.new(0.85, 0.3, 0.6),
			},
		},
	},
	-- The heavier the ball, the deeper the thump.
	BeachBallLauncher = { sound = AIR_BLAST, part = THUMP, volume = 0.6, pitch = 1.35, handling = 0.85, flash = 0, icon = LAUNCHER_ICON },
	DodgeballLauncher = { sound = AIR_BLAST, part = THUMP, volume = 0.75, pitch = 1.1, handling = 0.85, flash = 0, icon = LAUNCHER_ICON },
	BowlingBallLauncher = { sound = AIR_BLAST, part = THUMP, volume = 1, pitch = 0.75, handling = 0.85, flash = 0, icon = LAUNCHER_ICON },
	HarpoonGun = {
		sound = AIR_BLAST, part = THUMP, volume = 0.8, pitch = 1.7, handling = 0.9, flash = 0, icon = 79830067689326,
		motor = { -- the reel: running out, and winding in under load
			sound = DRILL,
			clips = { Fire = Vector3.new(1.3, 0.9, 0.35), Pull = Vector3.new(0.5, 0.8, 1) },
		},
	},
}

return { Guns = Guns, Sounds = Sounds }
