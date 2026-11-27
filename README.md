# Merry Christmas Animation

A procedural pixel-art Christmas scene built with Python, pygame-ce, and NumPy.
A rotating Christmas tree lights up in a snowy winter landscape, gifts assemble
at its base, and fireworks celebrate overhead. The scene includes an aurora,
shooting stars, a glowing forest, falling sparkles, and optional synthesized bells.
Artwork and audio are generated in code; no external assets are required to run it.

![Christmas animation preview](preview.png)

## Installation

Use Python 3.10 or newer with compatible pygame-ce and NumPy wheels.
The project has been checked with Python 3.13.

Download the source and open a terminal in the project folder. Create a virtual environment:

```sh
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Or on macOS / Linux:

```sh
source .venv/bin/activate
```

Install dependencies and start the animation:

```sh
python -m pip install -r requirements.txt
python main.py
```

## Controls

| Key | Action |
| --- | --- |
| M | Toggle music |
| F | Toggle fullscreen |
| R | Restart the animation sequence |
| Esc | Exit |

The window can also be resized or closed normally. Music starts muted unless
enabled at launch:

```sh
python main.py --music
```

Audio is optional; the animation continues if an audio device is unavailable.

## Preview rendering

Save a deterministic frame at nine seconds without opening a window:

```sh
python main.py --headless --snapshot preview.png --at 9
```

Use `--at` to select another time in seconds. Run `python main.py --help` to
see all command-line options.

## Implementation

The scene renders at 640 ? 360, resolves to a 320 ? 180 pixel grid, and scales
to a resizable 960 ? 540 window with a subtle pixel raster. The animation targets
60 FPS and uses delta-time physics, cached scenery, and cached glow sprites.
Performance depends on hardware.

All animation code lives in `main.py`. Dependencies are listed in
`requirements.txt`; `preview.png` is documentation artwork only.
