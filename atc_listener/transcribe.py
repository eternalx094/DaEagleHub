#!/usr/bin/env python3
"""Stage 2: transcribe a saved audio file with openai-whisper.

Usage:
    python transcribe.py audio/atc_20260703_120000.wav

Requires: pip install -r requirements.txt, and ffmpeg on PATH (whisper uses
it internally to decode audio). First run downloads the 'small' model
(~500 MB) and caches it under ~/.cache/whisper (Windows:
%USERPROFILE%\\.cache\\whisper).

Expect rough, sometimes wrong transcripts of aviation phraseology out of the
box (e.g. "downwind" or runway numbers mangled) -- that's expected at this
stage and not something to chase yet.
"""
import argparse
import sys
from pathlib import Path

import whisper

TRANSCRIPTS_DIR = Path(__file__).parent / "transcripts"


def main():
    parser = argparse.ArgumentParser(description="Stage 2: transcribe an audio file")
    parser.add_argument("audio_file", help="Path to a WAV/MP3 file to transcribe")
    parser.add_argument("--model", default="small", help="Whisper model size (default: small)")
    args = parser.parse_args()

    audio_path = Path(args.audio_file)
    if not audio_path.exists():
        sys.exit(f"Audio file not found: {audio_path}")

    print(f"Loading whisper model '{args.model}' (first run downloads it, can take a while)...")
    model = whisper.load_model(args.model)

    print(f"Transcribing {audio_path} ...")
    result = model.transcribe(str(audio_path), language="en")
    text = result["text"].strip()

    print("\n--- TRANSCRIPT ---")
    print(text)

    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = TRANSCRIPTS_DIR / (audio_path.stem + ".txt")
    out_path.write_text(text, encoding="utf-8")
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
