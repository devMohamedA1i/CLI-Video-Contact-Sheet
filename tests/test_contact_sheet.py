import subprocess

from PIL import Image

from cli_video_contact_sheet import (
    build_scene_command,
    make_contact_sheet,
    parse_scene_timestamps,
    scan_scenes,
    write_scene_report,
)
from cli_video_contact_sheet.cli import main


def frame(path, color):
    Image.new("RGB", (20, 10), color).save(path)
    return path


def test_parse_scene_timestamps():
    text = "showinfo pts_time:1.5 x\npts_time:1.5 again\npts_time:4"
    assert parse_scene_timestamps(text) == [1.5, 4.0]


def test_contact_sheet(tmp_path):
    frames = [frame(tmp_path / "a.png", (255, 0, 0)), frame(tmp_path / "b.png", (0, 255, 0))]
    out = tmp_path / "sheet.jpg"
    result = make_contact_sheet(frames, out, columns=2, thumb_width=20)
    assert result["frames"] == 2
    with Image.open(out) as img:
        assert img.size[0] == 40


def test_scene_command_and_scan():
    assert "gt(scene,0.4)" in " ".join(build_scene_command("v.mp4"))

    def fake(cmd, **kw):
        return subprocess.CompletedProcess(cmd, 0, "pts_time:2.5", "")

    assert scan_scenes("v.mp4", runner=fake) == [2.5]


def test_write_report(tmp_path):
    payload = write_scene_report([1, 2], tmp_path / "scenes.json")
    assert payload == {"scenes": [1, 2], "count": 2}


def test_cli_sheet(tmp_path, capsys):
    frame(tmp_path / "a.png", (1, 2, 3))
    out = tmp_path / "sheet.jpg"
    assert main(["sheet", str(tmp_path / "a.png"), "--output", str(out), "--columns", "1"]) == 0
    assert out.exists()
