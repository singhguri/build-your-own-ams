# Changes

## v0.2, 2026-12-25: filament cutter

The joiner now has a filament cutter built into its base. v0.1 relied on shaping a clean tip with heat, which has to be tuned for each filament and is a common cause of jams.

**How it works.** The head drives to the right end of the X axis. A stop there pushes a lever, and the lever slides a snap-off knife blade through the filament just above the extruder. A pen spring pushes the blade back. There is no extra motor.

**New parts:** `cutter_base`, `cutter_slider`, `cutter_lever`, `cutter_stop`.

**Changed parts:** `hub`, `hub_test` and `bracket`. If you printed these from v0.1, print them again. The rack has not changed.

**Also buy:** a 9 mm snap-off blade, a pen spring, three more M3 x 12 screws with nuts, and one M3 x 20 screw.

**What it costs you**
- About 90 mm of extra filament is flushed at each colour change (roughly 0.3 g).
- Multi-colour prints have to stay left of X = 215, because the lever meets the stop at X = 220.
- The tool head parts are 9 mm taller. They still clear the top beam at full height.

**Checked in CAD:** the blade is clear of the filament while waiting and goes right through at the end. Nothing else collides during the cut or over the full Z travel.

**Not tested:** nothing has been printed yet. I found no reliable figure for the force needed to cut PLA, so the lever multiplies the push by about 3. Test it by hand first (see Build, step 1).

## v0.1, 2026-12-25: first design

Four-spool rack, four feeders and a 4-into-1 joiner on the tool head with a filament switch. Designed on Elegoo's CAD of the Neptune 3 Pro.
