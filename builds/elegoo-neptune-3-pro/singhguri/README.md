# 4-colour filament changer for the Elegoo Neptune 3 Pro

A 4-colour filament changer for the **Elegoo Neptune 3 Pro**. Four spools sit on a printed rack beside the printer, four motors push filament through four tubes, and a small joiner on the tool head merges them into the stock extruder.

![The rack beside a Neptune 3 Pro](images/full_setup.png)

> **Status: v0.2, designed and checked in CAD, not printed or run yet.** Print the four test parts before you buy everything. Expect changes. What is new is in [CHANGELOG.md](CHANGELOG.md).

## How it works

It uses the [3MS](https://github.com/3DCoded/3MS) idea (one motor per filament, a joiner, Klipper with Happy Hare). The difference is where the joiner sits.

```
4 spools -> 4 feeders -> 4 PTFE tubes -> joiner + switch + cutter -> stock extruder -> nozzle
  rack        rack        about 0.9 m         on the tool head
```

With the joiner on the tool head, the way Bambu's A1 does it, a colour change only pulls the old filament back about 35 mm after it is cut. With a joiner at the end of a long tube, that is usually several hundred millimetres, and the slack has to go somewhere.

![Joiner on the tool head](images/tool_head.png)

The joiner bracket shares the two screws that hold the stock fan shroud. Nothing is drilled or glued, and the extruder lever still opens.

### The cutter

![Three steps of a cut, seen from above](images/cutter_steps.png)

The cut end is clean whatever the filament, so there is no tip shaping to tune. The short piece below the blade, about 90 mm, is flushed out with the old colour.

## Size

362 x 218 mm (14.3 x 8.6 in), 227 mm (8.9 in) tall with full spools. Takes spools up to 200 mm in diameter and 72 mm wide.

![Dimensioned drawing](images/drawing.png)

## Print

PLA or PETG for the rack. PETG is safer for the joiner because it sits above the hotend. 0.2 mm layers, 4 walls, 25 % infill. No part needs supports; the files are already the right way up. Everything together is about 43 hours and 530 g on a Neptune 3 Pro.

| File | Qty |
|---|---|
| `frame` | 3 |
| `feeder_shelf` | 2 |
| `tray` | 2 |
| `wheel` | 16 |
| `spacer_long` | 8 |
| `spacer_short` | 16 |
| `hub_test` (bottom of the joiner, for testing) | 1 |
| `cutter_base` | 1 |
| `cutter_slider` | 1 |
| `cutter_lever` | 1 |
| `cutter_stop` | 1 |
| `hub` (joiner) | 1 |
| `bracket` | 1 |
| `tube_comb` | 2 |

## Buy

| Part | Qty | Note |
|---|---|---|
| NEMA 17 motor | 4 | up to 40 mm long |
| BMG clone extruder, with its fittings | 4 | |
| BTT SKR Pico | 1 | USB-C cable to the Raspberry Pi |
| 24 V power supply | 1 | |
| 608 bearing (22 x 8 x 7) | 16 | |
| M8 or 5/16 in threaded rod, 385 mm | 3 | plus 6 nuts and 6 washers |
| PC4-M6 push fitting, 10 mm hex | 4 | joiner inlets |
| PTFE tube, 4 mm OD | 4 m | cut 720, 800, 880 and 960 mm, plus four 80 mm pieces |
| Omron D2F pin plunger switch (no lever) | 1 | two thin wires, about 1.5 m |
| 3/16 in (4.76 mm) steel ball | 1 | |
| M3 x 14 | 2 | replace the M3 x 8 shroud screws |
| 9 mm snap-off blade, 0.38 mm thick | 1 | one piece, two segments long |
| Pen spring, about 4.5 mm wide | 1 | trim to about 18 mm |
| M3 x 12 button head and M3 nut | 5 | 2 joiner to bracket, 3 cutter to joiner |
| M3 x 20 | 1 | adjusting screw in the stop |
| M2 x 10 | 2 | switch |
| M2.5 x 5 | 4 | SKR Pico |
| M3 screws for the feeders | 12 | length = feeder depth + 3.5 mm shelf + 4 mm |

The 3MS kit from West3D covers the motors, feeders, SKR Pico and power supply.

## Build

1. **Test parts.** Print `hub_test`, `cutter_base`, `cutter_slider` and `cutter_lever` (about 1 h 20).
   - *Blade:* wear eye protection and use pliers to snap off a piece two segments long. Lay it in the slider with the sharp edge facing the filament hole and fix it with a drop of superglue.
   - *Cutter:* put the spring in the slot under the slider, drop the slider and lever into the base, and close it with three M3 x 12 screws from below. The lever must swing freely.
   - *Cut test:* push filament through and press the end of the lever on a kitchen scale. Note the reading when it cuts. Under 3 kg is a good sign; if it takes much more, fit a new blade before trusting the X motor with it.
   - *Switch test:* drop the ball in its hole and screw the switch in front of it. It should click when filament goes through and click back when it leaves. If not, change `SW_X` in `cad/build_parts.py` by 0.2 mm and print again.
2. **Rack.** Push a bearing into each wheel. On each lower rod, for each spool: short spacer, wheel, long spacer, wheel, short spacer, with the wheel flanges facing out. Shelves and trays slot into the frames. The nuts on the rod ends hold it all together.
3. **Feeders.** The motor goes up into the shelf pocket from below, the feeder sits on top, and three M3 screws go down through both. The filament enters on the spool side.
4. **Tool head.** Swap the two shroud screws for M3 x 14 with the bracket under them, then bolt the joiner, with its cutter, on from the front. The cup under the cutter sits over the extruder inlet.
5. **Stop.** Take out the upper wheel bolt on the right end of the X axis, put `cutter_stop` under its head and tighten it again. Turn the M3 x 20 screw into the end that faces the tool head. With the motors off, push the head right by hand: the blade should go right through before the head reaches its limit. Adjust the screw if it does not.
6. **Tubes.** One from each feeder to each joiner inlet, with the combs keeping them together. Check that the head reaches every corner and full height without pulling a tube.
7. **Wiring.** Motors to the X, Y, Z1 and E sockets on the SKR Pico, the switch to X-STOP (GPIO4 and GND). Switch the power off before plugging or unplugging a motor.

![Rack](images/rack_front.png)

## Klipper

The printer has to run [Klipper](https://www.klipper3d.org/). The Neptune 3 Pro's stock screen does not work with it. Start from Klipper's own [Neptune 3 Pro config](https://github.com/Klipper3d/klipper/blob/master/config/printer-elegoo-neptune3-pro-2023.cfg), then install [Happy Hare](https://github.com/moggieuk/Happy-Hare) and choose **3MS** and **BTT SKR Pico**. These are starting values from the CAD, not tested on a printer:

| Setting | Value |
|---|---|
| Joiner switch | GPIO4 on the SKR Pico, with pull-up, as the shared gate sensor |
| Switch to extruder gears | 31 mm |
| Parking distance behind the switch | 23 mm |
| Extruder inlet to nozzle | 82.5 mm |
| `variable_cutter_before_extruder` | True |
| `variable_blade_pos` | 91.5 |
| `variable_pin_loc_xy` | X 220, any Y that is clear of the print |
| `variable_pin_loc_compressed_xy` | X 234, same Y |

Choose the tip cutting macro, not tip forming. Run the first cuts slowly with a hand on the power switch, and keep multi-colour prints left of X = 215 so the lever does not meet the stop while printing.

## Change it

The parts are built by one Python script that drives [SolidCraft](https://github.com/bherbruck/solidcraft). Edit a number at the top of `cad/build_parts.py` and run it:

```
python cad/build_parts.py            # everything
python cad/build_parts.py hub frame  # only these
```

STEP files are in `step/` if you prefer other CAD software.

## What was checked

Against [Elegoo's published CAD of the printer](https://github.com/elegooofficial/neptune3pro): the joiner and bracket do not touch the tool head, the extruder lever opens, the joiner clears the top beam at full height, and the stop only touches the plate and bolt it is mounted on. In the parts: the blade is clear while waiting and goes right through at the end of the stroke, filament passes all four inlets, tubes and fittings fit, and a screwdriver reaches the tool head screws. The feeder is modelled as a simple block, so check its fit on yours.

## Credits

[3MS](https://github.com/3DCoded/3MS) by 3DCoded for the concept, [Happy Hare](https://github.com/moggieuk/Happy-Hare) for the software, [this Neptune 3 cutter](https://www.printables.com/model/1322397-filament-cutter-for-neptune-3-pro-plus-max) for showing that the stock tool head can carry one, and Elegoo for publishing the printer's CAD, which also appears in the pictures. All parts here were drawn from scratch. Not affiliated with Elegoo, Bambu Lab or 3DCoded.

[MIT license](../../../LICENSE).
