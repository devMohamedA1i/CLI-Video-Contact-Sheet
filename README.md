# cli-video-contact-sheet

Generate tiled thumbnail preview grids from extracted frames and scene-change timestamp JSON from long videos.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Reviewing hours of video frame-by-frame is slow. Contact sheets give an at-a-glance visual index, and scene timestamps provide navigable cut points.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

ffmpeg must be available on `PATH` for scene detection.

2. Build a sheet from frames:

```bash
cli-video-contact-sheet sheet ./frames --output sheet.jpg --columns 4 --thumb-width 320
```

3. Detect scenes:

```bash
cli-video-contact-sheet scenes lecture.mp4 --output scenes.json --threshold 0.4
```

## Architecture

`make_contact_sheet` normalizes frame sizes with Pillow and pastes labelled thumbnails into a grid. Scene detection runs ffmpeg's `select` scene filter with `showinfo`, parses `pts_time` values, deduplicates, and writes JSON.

## Usage

```python
from cli_video_contact_sheet import parse_scene_timestamps

print(parse_scene_timestamps("pts_time:1.5 ... pts_time:4"))
```

CLI commands: `sheet FRAMES --output PATH [--columns N] [--thumb-width N] [--no-labels] [--json]` and `scenes VIDEO [--threshold N] [--output PATH] [--dry-run] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
