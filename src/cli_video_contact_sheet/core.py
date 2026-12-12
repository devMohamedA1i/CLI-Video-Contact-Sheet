"""Contact-sheet grids and scene-change timestamps."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

_PTS = re.compile(r"pts_time:([0-9.]+)")


def parse_scene_timestamps(text):
    values = []
    for match in _PTS.finditer(text or ""):
        values.append(float(match.group(1)))
    return sorted(set(values))


def build_scene_command(input_path, threshold=0.4):
    filt = f"select='gt(scene,{threshold})',showinfo"
    return ["ffmpeg", "-hide_banner", "-i", str(input_path), "-vf", filt, "-f", "null", "-"]


def scan_scenes(input_path, threshold=0.4, runner=subprocess.run):
    result = runner(
        build_scene_command(input_path, threshold), capture_output=True, text=True, check=False
    )
    return parse_scene_timestamps(result.stderr or result.stdout or "")


def make_contact_sheet(image_paths, output_path, columns=4, thumb_width=320, label=True):
    paths = [Path(p) for p in image_paths]
    if not paths:
        raise ValueError("at least one frame is required")
    if columns < 1:
        raise ValueError("columns must be positive")
    thumbs = []
    for path in paths:
        with Image.open(path) as image:
            rgb = image.convert("RGB")
            ratio = thumb_width / rgb.width
            height = max(1, int(rgb.height * ratio))
            thumbs.append(rgb.resize((thumb_width, height)))
    rows = (len(thumbs) + columns - 1) // columns
    cell_h = max(t.height for t in thumbs) + (22 if label else 0)
    sheet = Image.new("RGB", (columns * thumb_width, rows * cell_h), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    for index, thumb in enumerate(thumbs):
        x = (index % columns) * thumb_width
        y = (index // columns) * cell_h
        sheet.paste(thumb, (x, y))
        if label:
            draw.text((x + 6, y + thumb.height + 4), paths[index].name, fill=(255, 255, 255))
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)
    return {"frames": len(paths), "rows": rows, "columns": columns, "output": str(output)}


def write_scene_report(timestamps, output_path):
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {"scenes": list(timestamps), "count": len(list(timestamps))}
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload
