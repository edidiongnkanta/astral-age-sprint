#!/usr/bin/env python3
"""
Astral Age Sprint: render the original four-scene vertical pilot.
Usage: python3 build/assemble.py
Requires: Python 3, numpy, ffmpeg, ffprobe.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"

SHOTS = [
    ("assets/scene-1.webp", "opening-wide", "1.00", "1.10",
     "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    ("assets/scene-1.webp", "traveller-close", "1.12", "1.02",
     "(iw-iw/zoom)/2", "(ih-ih/zoom)/2+ih/zoom*0.02"),
    ("assets/scene-2.webp", "cavern-wide", "1.00", "1.11",
     "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    ("assets/scene-2.webp", "crystal-close", "1.14", "1.04",
     "(iw-iw/zoom)/2+iw/zoom*0.08", "(ih-ih/zoom)/2"),
    ("assets/scene-3.webp", "spell-wide", "1.00", "1.12",
     "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    ("assets/scene-3.webp", "sigil-close", "1.13", "1.03",
     "(iw-iw/zoom)/2", "(ih-ih/zoom)/2-ih/zoom*0.05"),
    ("assets/scene-4.webp", "portal-wide", "1.00", "1.10",
     "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    ("assets/scene-4.webp", "traveller-finale", "1.14", "1.02",
     "(iw-iw/zoom)/2-ih/zoom*0.03", "(ih-ih/zoom)/2+ih/zoom*0.04"),
]


def run(args):
    subprocess.run(args, cwd=ROOT, check=True)


def render_shots():
    list_path = BUILD / "shots.txt"
    with list_path.open("w", encoding="ascii") as manifest:
        for index, (asset, name, z_start, z_end, x_expr, y_expr) in enumerate(SHOTS):
            output = BUILD / f"shot-{index + 1}.mp4"
            zoom = f"{z_start}+({z_end}-{z_start})*on/179"
            vf = (
                f"scale=720:1280,zoompan=z='{zoom}':"
                f"x='{x_expr}':y='{y_expr}':d=180:s=720x1280:fps=24,"
                "format=yuv420p"
            )
            run([
                "ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", asset,
                "-t", "7.5", "-vf", vf, "-an", "-r", "24",
                "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                "-pix_fmt", "yuv420p", str(output.relative_to(ROOT)),
            ])
            manifest.write(f"file '{output.name}'\n")

    return list_path


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    run(["python3", "build/score.py", "build/score.wav"])
    manifest = render_shots()

    run([
        "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
        "-i", str(manifest.relative_to(ROOT)),
        "-i", "build/score.wav",
        "-map", "0:v:0", "-map", "1:a:0", "-t", "60",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "video.mp4",
    ])


if __name__ == "__main__":
    main()
