"""CLI for cli-video-contact-sheet."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_scene_command, make_contact_sheet, scan_scenes, write_scene_report


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-video-contact-sheet",
        description="Build tiled thumbnail grids and scene-change reports.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    sheet = sub.add_parser("sheet", help="tile frame images into a contact sheet")
    sheet.add_argument("frames", type=Path, help="directory containing frame images or one image")
    sheet.add_argument("--output", "-o", type=Path, required=True)
    sheet.add_argument("--columns", type=int, default=4)
    sheet.add_argument("--thumb-width", type=int, default=320)
    sheet.add_argument("--no-labels", action="store_true")
    sheet.add_argument("--json", action="store_true")
    scenes = sub.add_parser("scenes", help="detect scene changes in a video")
    scenes.add_argument("video", type=Path)
    scenes.add_argument("--threshold", type=float, default=0.4)
    scenes.add_argument("--output", "-o", type=Path)
    scenes.add_argument("--dry-run", action="store_true")
    scenes.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _frames(path):
    if path.is_file():
        return [path]
    return sorted(
        p for p in path.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
    )


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "sheet":
            result = make_contact_sheet(
                _frames(args.frames),
                args.output,
                args.columns,
                args.thumb_width,
                label=not args.no_labels,
            )
            print(
                json.dumps(result)
                if args.json
                else f"wrote {result['frames']} frames to {result['output']}"
            )
            return 0
        if args.dry_run:
            command = build_scene_command(args.video, args.threshold)
            print(json.dumps({"command": command}) if args.json else " ".join(command))
            return 0
        timestamps = scan_scenes(args.video, args.threshold)
        if args.output:
            print(json.dumps(write_scene_report(timestamps, args.output)))
        elif args.json:
            print(json.dumps({"scenes": timestamps, "count": len(timestamps)}))
        else:
            for ts in timestamps:
                print(ts)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
