# 4-colour filament changer for the Elegoo Neptune 3 Pro

A 4-colour filament changer for the **Elegoo Neptune 3 Pro**. Four spools sit on a printed rack beside the printer, four motors push filament through four tubes, and a small joiner on the tool head merges them into the stock extruder.

![The rack beside a Neptune 3 Pro](images/full_setup.png)

> **Status: v0.1, designed and checked in CAD, not printed or run yet.** Print the joiner test piece before you buy everything. Expect changes.

## How it works

It uses the [3MS](https://github.com/3DCoded/3MS) idea (one motor per filament, a joiner, Klipper with Happy Hare). The difference is where the joiner sits.

```
4 spools -> 4 feeders -> 4 PTFE tubes -> joiner + filament switch -> stock extruder -> nozzle
  rack        rack        about 0.9 m         on the tool head
```

With the joiner on the tool head, the way Bambu's A1 does it, a colour change only pulls the old filament back about 45 mm from the extruder gears. With a joiner at the end of a long tube, that is usually several hundred millimetres, and the slack has to go somewhere.

![Joiner on the tool head](images/tool_head.png)

The joiner bracket shares the two screws that hold the stock fan shroud. Nothing is drilled or glued, and the extruder lever still opens.

## Size

362 x 218 mm (14.3 x 8.6 in), 227 mm (8.9 in) tall with full spools. Takes spools up to 200 mm in diameter and 72 mm wide.

![Dimensioned drawing](images/drawing.png)

## Print

PLA or PETG for the rack. PETG is safer for the joiner because it sits above the hotend. 0.2 mm layers, 4 walls, 25 % infill. No part needs supports; the files are already the right way up. The rack is about 40 hours and 500 g in total on a Neptune 3 Pro.

| File | Qty |
|---|---|
| `frame` | 3 |
| `feeder_shelf` | 2 |
| `tray` | 2 |
| `wheel` | 16 |
| `spacer_long` | 8 |
| `spacer_short` | 16 |
| `hub_test` (joiner test piece, print this first) | 1 |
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
| M3 x 12 and M3 nut | 2 | joiner to bracket |
| M2 x 10 | 2 | switch |
| M2.5 x 5 | 4 | SKR Pico |
| M3 screws for the feeders | 12 | length = feeder depth + 3.5 mm shelf + 4 mm |

The 3MS kit from West3D covers the motors, feeders, SKR Pico and power supply.

## Build

1. **Test piece.** Drop the ball in its hole, screw the switch in front of it. It should click when 1.75 mm filament goes through and click back when it leaves. If not, change `SW_X` in `cad/build_parts.py` by 0.2 mm and print it again.
2. **Rack.** Push a bearing into each wheel. On each lower rod, for each spool: short spacer, wheel, long spacer, wheel, short spacer, with the wheel flanges facing out. Shelves and trays slot into the frames. The nuts on the rod ends hold it all together.
3. **Feeders.** The motor goes up into the shelf pocket from below, the feeder sits on top, and three M3 screws go down through both. The filament enters on the spool side.
4. **Tool head.** Swap the two shroud screws for M3 x 14 with the bracket under them, then bolt the joiner on from the front. The cup under the joiner sits over the extruder inlet.
5. **Tubes.** One from each feeder to each joiner inlet, with the combs keeping them together. Check that the head reaches every corner and full height without pulling a tube.
6. **Wiring.** Motors to the X, Y, Z1 and E sockets on the SKR Pico, the switch to X-STOP (GPIO4 and GND). Switch the power off before plugging or unplugging a motor.

![Rack](images/rack_front.png)

## Klipper

The printer has to run [Klipper](https://www.klipper3d.org/). The Neptune 3 Pro's stock screen does not work with it. Start from Klipper's own [Neptune 3 Pro config](https://github.com/Klipper3d/klipper/blob/master/config/printer-elegoo-neptune3-pro-2023.cfg), then install [Happy Hare](https://github.com/moggieuk/Happy-Hare) and choose **3MS** and **BTT SKR Pico**. These are starting values from the CAD, not tested on a printer:

| Setting | Value |
|---|---|
| Joiner switch | GPIO4 on the SKR Pico, with pull-up, as the shared gate sensor |
| Switch to extruder gears | 22 mm |
| Parking distance behind the switch | 23 mm |
| Extruder inlet to nozzle | 82.5 mm |

There is no filament cutter, so Happy Hare's tip forming has to be tuned for each filament. That is the part most likely to need patience.

## Change it

The parts are built by one Python script that drives [SolidCraft](https://github.com/bherbruck/solidcraft). Edit a number at the top of `cad/build_parts.py` and run it:

```
python cad/build_parts.py            # everything
python cad/build_parts.py hub frame  # only these
```

STEP files are in `step/` if you prefer other CAD software.

## What was checked

Against [Elegoo's published CAD of the printer](https://github.com/elegooofficial/neptune3pro): the joiner and bracket do not touch the tool head, the lever opens, and the joiner clears the top beam at full height. In the parts: filament passes all four inlets, tubes and fittings fit, and a screwdriver reaches the tool head screws. The feeder is modelled as a simple block, so check its fit on yours.

## Credits

[3MS](https://github.com/3DCoded/3MS) by 3DCoded for the concept, [Happy Hare](https://github.com/moggieuk/Happy-Hare) for the software, and Elegoo for publishing the printer's CAD, which also appears in the pictures. All parts here were drawn from scratch. Not affiliated with Elegoo, Bambu Lab or 3DCoded.

[MIT license](../../../LICENSE).
