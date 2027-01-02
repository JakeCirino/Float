--!strict
-- What each gun looks and sounds like, and its picture in the hotbar. Install.luau puts
-- these on the guns. All of the sounds are our own: see custom-sounds.

export type Look = {
	sound: number, -- audio asset of a shot, from the "Uploaded assets" table in custom-sounds
	volume: number, -- of a shot; how loud that makes each gun is in custom-sounds
	handling: Handling,
	motor: Motor?,
	flash: number, -- studs across, or 0 for guns without gunpowder
	icon: number, -- model asset of its Body, from the "Uploaded assets" table in gun-models
	eject: Vector3?, -- which way casings fly, in gun space; right if left out
}
-- What is heard of the hands at work: reloads, bolts and pumps. All of a gun's are in one
-- recording, and its .json in assets/audio says where.
export type Handling = {
	asset: number, -- from the same table as shots
	volume: number, -- makes the loudest about a third as loud as a shot
	parts: { [string]: NumberRange }, -- seconds into the recording, by the marker that plays them
}
-- A sound that goes on for as long as some clips play, and gets higher and lower with them.
export type Motor = {
	part: NumberRange, -- of the handling recording, to repeat
	volume: number,
	clips: { [string]: Vector3 }, -- by name: pitch at the start, pitch at the end, seconds in between
}

local at = NumberRange.new

-- The ball launchers are one model in three colors.
local LAUNCHER_ICON = 126125894954251
local LAUNCHER_HANDLING: Handling = {
	asset = 123030411620553, volume = 0.26,
	parts = { MagOut = at(0, 0.36), MagIn = at(0.56, 0.86) },
}

local Guns: { [string]: Look } = {
	M1911 = {
		sound = 125698918039471, volume = 0.5, flash = 1, icon = 91265745679343,
		handling = {
			asset = 118613821853014, volume = 0.25,
			parts = { MagOut = at(0, 0.25), MagIn = at(0.45, 0.69), SlideForward = at(0.89, 1.14) },
		},
	},
	Glock = {
		sound = 76406666650387, volume = 0.45, flash = 0.8, icon = 81129267725084,
		handling = {
			asset = 136870699125011, volume = 0.2,
			parts = { MagOut = at(0, 0.22), MagIn = at(0.42, 0.61), SlideForward = at(0.81, 1.01) },
		},
	},
	Kar98 = {
		sound = 79217016467414, volume = 0.8, flash = 1.7, icon = 107749045133003,
		handling = {
			asset = 76764111437919, volume = 0.7,
			parts = { BoltBack = at(0, 0.2), BoltForward = at(0.4, 0.66), ShellIn = at(0.86, 1.01) },
		},
	},
	M4A4 = {
		sound = 128180403518256, volume = 0.45, flash = 0.9, icon = 72650242629994,
		handling = {
			asset = 76356358311116, volume = 0.26,
			parts = { MagOut = at(0, 0.2), MagIn = at(0.4, 0.6), BoltBack = at(0.8, 0.9), BoltForward = at(1.1, 1.3) },
		},
	},
	PumpShotgun = {
		sound = 132500196350021, volume = 0.6, flash = 1.7, icon = 84880042033576,
		handling = {
			asset = 126405663076414, volume = 0.44,
			parts = { PumpBack = at(0, 0.2), PumpForward = at(0.4, 0.7), ShellIn = at(0.9, 1) },
		},
	},
	SemiShotgun = {
		sound = 85856579255089, volume = 0.5, flash = 1.5, icon = 131429671427311,
		handling = {
			asset = 109438200152103, volume = 0.38,
			parts = { ShellIn = at(0, 0.17), BoltForward = at(0.37, 0.67) },
		},
	},
	SKS = {
		sound = 107371193209866, volume = 0.6, flash = 1.35, icon = 137897758946037,
		handling = {
			asset = 80630472490648, volume = 0.37,
			parts = {
				BoltOpen = at(0, 0.18), ClipIn = at(0.38, 0.52), RoundsIn = at(0.72, 0.94),
				ClipOut = at(1.14, 1.24), BoltBack = at(1.44, 1.56), BoltForward = at(1.76, 2.06),
			},
		},
	},
	AK47 = {
		sound = 77083069975190, volume = 0.5, flash = 1.2, icon = 111059982906015,
		handling = {
			asset = 134822503066318, volume = 0.29,
			parts = { MagOut = at(0, 0.28), MagIn = at(0.48, 0.76), BoltBack = at(0.96, 1.12), BoltForward = at(1.32, 1.62) },
		},
	},
	RPK = {
		sound = 107296177222923, volume = 0.6, flash = 1.5, icon = 135421996210190,
		handling = {
			asset = 93369134391568, volume = 0.36,
			parts = { MagOut = at(0, 0.36), MagIn = at(0.56, 0.96), BoltBack = at(1.16, 1.33), BoltForward = at(1.53, 1.95) },
		},
	},
	Barrett50 = {
		sound = 138229187519056, volume = 1, flash = 2.4, icon = 139126590828901,
		handling = {
			asset = 132057898934381, volume = 0.78,
			parts = { MagOut = at(0, 0.42), MagIn = at(0.62, 1.12), BoltBack = at(1.32, 1.5), BoltForward = at(1.7, 2.2) },
		},
	},
	M240 = {
		sound = 124263812700056, volume = 0.75, flash = 1.8, icon = 125985176970613,
		eject = Vector3.new(0, -1, 0),
		handling = {
			asset = 138673411523972, volume = 0.4,
			parts = {
				CoverOpen = at(0, 0.55), MagOut = at(0.75, 1.17), MagIn = at(1.37, 1.97),
				CoverClosed = at(2.17, 2.47), BoltBack = at(2.67, 2.86), BoltForward = at(3.06, 3.51),
			},
		},
	},
	Minigun = {
		sound = 139914361760866, volume = 0.5, flash = 1.5, icon = 115492701813944,
		eject = Vector3.new(0.788, -0.616, 0), -- out of its chute
		handling = {
			asset = 79509473669145, volume = 0.28,
			parts = { MagOut = at(0, 0.5), MagIn = at(0.7, 1.12), BarrelsTurned = at(1.32, 2.47) },
		},
		motor = {
			part = at(2.72, 11.22), volume = 0.14,
			clips = {
				SpinUp = Vector3.new(0.3, 0.85, 0.5), Fire = Vector3.new(0.85, 0.85, 0.05),
				SpinDown = Vector3.new(0.85, 0.3, 0.6),
			},
		},
	},
	BeachBallLauncher = {
		sound = 104001583296061, volume = 0.6, flash = 0, icon = LAUNCHER_ICON, handling = LAUNCHER_HANDLING,
	},
	DodgeballLauncher = {
		sound = 103532959264964, volume = 0.75, flash = 0, icon = LAUNCHER_ICON, handling = LAUNCHER_HANDLING,
	},
	BowlingBallLauncher = {
		sound = 122083274649724, volume = 1, flash = 0, icon = LAUNCHER_ICON, handling = LAUNCHER_HANDLING,
	},
	HarpoonGun = {
		sound = 73566842527883, volume = 0.55, flash = 0, icon = 79830067689326,
		handling = {
			asset = 117954672685056, volume = 0.29,
			parts = { HarpoonIn = at(0, 0.95), HarpoonHome = at(1.15, 1.5) },
		},
		motor = { -- the reel: running out, and winding in under load
			part = at(1.75, 5.75), volume = 0.55,
			clips = { Fire = Vector3.new(1.3, 0.9, 0.35), Pull = Vector3.new(0.5, 0.8, 1) },
		},
	},
}

return { Guns = Guns }
