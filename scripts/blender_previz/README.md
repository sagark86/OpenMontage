# Blender previz

A grey-box scene, built in Python and rendered on the CPU, that fixes the layout
and camera of a shot before a video model draws the final picture. Every shot
uses the same set, so buildings, boats and distances match from clip to clip.

`lothal_dock.py` is the first set: the Lothal dockyard, with one five-second
camera move along the wharf. It needs no GPU, no API key and nothing else from
this repository.

## Run it

You need 64-bit Python 3.13, about 1.5 GB of free disk space and about 1.2 GB of
free memory. This version of the `bpy` package has builds for Linux, Windows
and Apple Silicon Macs, and only for Python 3.13.

Linux:

```bash
python3.13 -m venv blender-env
blender-env/bin/pip install bpy==5.3.1
blender-env/bin/python lothal_dock.py --out out --size 480
```

Windows (PowerShell):

```powershell
py -3.13 -m venv blender-env
blender-env\Scripts\pip install bpy==5.3.1
blender-env\Scripts\python lothal_dock.py --out out --size 480
```

If you already have Blender 4.0 or later, you can skip the install:

```bash
blender -b --factory-startup -P lothal_dock.py -- --out out --size 480
```

Drop `--size 480` for the full 720 x 1280 render. That took under 4 minutes on a
4-core cloud CPU. Expect an i3 to be slower.

## What you get

| File | Use |
|---|---|
| `first_frame.png` | Restyle this with an image model, keeping the layout, to set the look |
| `depth.mp4` | Guide for a depth-guided video model. Near is white, far is black |
| `clay.mp4` | Review the camera move. Also the input for models that take a normal video |
| `scene.blend` | Open in Blender to look around |
| `shot.json` | The settings used |

## Options

| Option | Default | Notes |
|---|---|---|
| `--orientation` | `vertical` | or `horizontal` |
| `--size` | `720` | or `480`, the short side in pixels |
| `--frames`, `--fps` | `81`, `16` | about 5 seconds, the default length of Wan VACE |
| `--only` | all three | any of `still`, `depth`, `clay` |
| `--depth-mode` | `inverse` | `linear` if a model needs plain distance |
| `--near`, `--far` | measured | set both to the same values across shots that will be cut together |
| `--threads` | all | use fewer to keep the laptop usable |

To add a shot, add an entry to `SHOTS` in the script and pick it with `--shot`.

## From previz to a finished clip

1. Watch `clay.mp4` and adjust the camera until the move is right. This is free.
2. Restyle `first_frame.png` with an image model. Ask it to keep the layout.
3. Send `depth.mp4`, the restyled frame and a prompt to a video model.
4. Use the same prompt wording and the same style image for every shot.

A depth video fixes all movement, including people. Anything that should move
has to move in Blender, which is why the figures on the wharf walk.

Prices are from fal.ai's own pages as read on 2026-12-23, for one 5-second
720p clip. Check them again before a paid run.

| Model | Takes | Price per clip | In OpenMontage |
|---|---|---|---|
| [Wan VACE 14B](https://fal.ai/models/fal-ai/wan-vace-14b/llms.txt) | `depth.mp4` and first frame | about $0.40 | No |
| [Wan 2.2 VACE Fun, depth](https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/depth/llms.txt) | `depth.mp4` and first frame | about $0.51 | No |
| [Kling O3 Standard, video edit](https://fal.ai/models/fal-ai/kling-video/o3/standard/video-to-video/edit/playground) | `clay.mp4` and style images | about $0.63 | Yes, `kling_o3_fal_video` |

Restyling the first frame costs about $0.04 with
[Nano Banana edit](https://fal.ai/models/fal-ai/nano-banana/edit/playground).

## How accurate the set is

The basin, wharf, warehouse and acropolis sizes are the excavation figures given
on [Wikipedia](https://en.wikipedia.org/wiki/Lothal). They are marked
`published` in the script. The boats, roof, houses, river position, trees and
people are guesses. Some scholars argue the basin was an irrigation tank and not
a dock, so label the scene as a reconstruction.
