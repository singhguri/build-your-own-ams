# Build your own AMS

Multi-colour filament changers that people designed for their own 3D printers. This started with mine, for an Elegoo Neptune 3 Pro. Take it, change it, or add yours.

![A 4-colour changer beside a Neptune 3 Pro](builds/elegoo-neptune-3-pro/singhguri/images/full_setup.png)

## Builds

| Printer | By | Colours | Firmware | Status |
|---|---|---|---|---|
| [Elegoo Neptune 3 Pro](builds/elegoo-neptune-3-pro/singhguri) | [@singhguri](https://github.com/singhguri) | 4 | Klipper + Happy Hare | Designed, not printed yet |

Status is one of: **Idea**, **Designed**, **Printed**, **Working**. A build does not have to be finished to be here, but the status has to be honest.

## Add yours

- **With git:** copy [`builds/_template`](builds/_template) to `builds/<printer>/<your-github-name>`, add your files and open a pull request. The details are in [CONTRIBUTING.md](CONTRIBUTING.md).
- **Without git:** [open a "Share my build" issue](https://github.com/singhguri/build-your-own-ams/issues/new?template=share-my-build.yml), attach a zip and some photos, and I will add it with your name on it.

Two builds for the same printer are fine. So are ones that look nothing like mine.

## Want one for your printer?

[Open a "Help me design one" issue](https://github.com/singhguri/build-your-own-ams/issues/new?template=help-me-design.yml) with your printer model, what you want it to do, and a few photos and measurements. I will help you work it out, and the result goes in here for the next person with that printer. I do this in my spare time, so replies can take a while.

## How these things work

```
spools -> one feeder per colour -> tubes -> joiner -> your extruder -> nozzle
```

To change colour, the printer pulls the old filament back past the joiner, pushes the new one in, and flushes the old colour out of the nozzle. Most of the design work is in four questions:

1. **Where does the joiner go?** On the tool head, the pull-back is short. Further away, the tool head is lighter, but there is more loose filament to deal with.
2. **How do you know the filament arrived?** Usually a small switch near the extruder.
3. **How do you get a clean tip when it comes out?** Either cut the filament or tune how the tip is formed.
4. **What controls it?** Most open designs use Klipper with [Happy Hare](https://github.com/moggieuk/Happy-Hare) or [AFC](https://github.com/AFCProject/AFC-Klipper-Add-On).

Good projects to read first: [3MS](https://github.com/3DCoded/3MS), [BoxTurtle](https://github.com/ArmoredTurtle/BoxTurtle) and [QuattroBox](https://github.com/Batalhoti/QuattroBox).

## Safety

These run on mains-powered supplies and sit next to heaters. Unplug everything before wiring, use a proper power supply, and do not leave a new build running alone. You build these at your own risk.

## License

[MIT](LICENSE), unless a build's own folder says otherwise. "AMS" is what Bambu Lab calls its filament changer. This project is not connected to Bambu Lab or any printer maker.
