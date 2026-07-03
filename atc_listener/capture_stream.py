#!/usr/bin/env python3
"""Stage 1: get a few minutes of ATC audio onto disk as a WAV file.

Two modes:
  - live stream:  python capture_stream.py --url <stream-url> --seconds 300
  - local file:   python capture_stream.py --input path/to/existing.mp3

Both modes shell out to ffmpeg, which must be on PATH. See README.md for
Windows install instructions and how to find a LiveATC stream URL.
"""
import argparse
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

AUDIO_DIR = Path(__file__).parent / "audio"


def check_ffmpeg():
    if shutil.which("ffmpeg") is None:
        sys.exit(
            "ffmpeg not found on PATH.\n"
            "Windows: download the 'essentials' build from "
            "https://www.gyan.dev/ffmpeg/builds/, unzip it, and add its bin\\ "
            "folder to your PATH environment variable. Open a new terminal and "
            "run 'ffmpeg -version' to confirm before retrying.\n"
            "See README.md for the full walkthrough."
        )


def build_output_path(prefix: str) -> Path:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return AUDIO_DIR / f"{prefix}_{stamp}.wav"


def run_ffmpeg(cmd):
    subprocess.run(cmd, check=True)


def capture_stream(url: str, seconds: int, out_path: Path):
    print(f"Recording {seconds}s from {url}\n-> {out_path}")
    run_ffmpeg([
        "ffmpeg", "-y",
        "-i", url,
        "-t", str(seconds),
        "-ar", "16000",
        "-ac", "1",
        str(out_path),
    ])


def convert_local(input_path: Path, out_path: Path):
    print(f"Converting {input_path}\n-> {out_path}")
    run_ffmpeg([
        "ffmpeg", "-y",
        "-i", str(input_path),
        "-ar", "16000",
        "-ac", "1",
        str(out_path),
    ])


def main():
    parser = argparse.ArgumentParser(description="Stage 1: capture or prepare ATC audio")
    parser.add_argument("--url", help="Stream URL to record from (e.g. a LiveATC feed)")
    parser.add_argument("--input", help="Path to an existing local audio file, used instead of --url")
    parser.add_argument("--seconds", type=int, default=300, help="Recording length in seconds (default: 300)")
    args = parser.parse_args()

    if not args.url and not args.input:
        parser.error("pass --url <stream-url> or --input <local file>")
    if args.url and args.input:
        parser.error("pass only one of --url or --input")

    check_ffmpeg()

    try:
        if args.input:
            input_path = Path(args.input)
            if not input_path.exists():
                sys.exit(f"Input file not found: {input_path}")
            out_path = build_output_path(input_path.stem)
            convert_local(input_path, out_path)
        else:
            out_path = build_output_path("atc")
            capture_stream(args.url, args.seconds, out_path)
    except subprocess.CalledProcessError as exc:
        sys.exit(f"ffmpeg failed (exit code {exc.returncode}). Check the URL/file and try again.")

    print(f"Done: {out_path}")


if __name__ == "__main__":
    main()
