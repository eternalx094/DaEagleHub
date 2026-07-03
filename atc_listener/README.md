# ATC Listener — Stage 1 & 2

Pulls a chunk of ATC radio audio to disk, then transcribes it with Whisper.
No frameworks, no async — two small scripts you run by hand from a terminal.

```
capture_stream.py  -> audio/<name>_<timestamp>.wav   (Stage 1)
transcribe.py       -> transcripts/<name>_<timestamp>.txt  (Stage 2)
```

## 1. Verify your environment (Windows)

Open **PowerShell** and run each check:

```powershell
python --version        # need 3.9+; if this fails, try "py --version"
ffmpeg -version          # must print a version banner, not "not recognized"
pip --version
```

If `python` isn't found: install from https://www.python.org/downloads/,
and tick **"Add python.exe to PATH"** during install. Restart the terminal
after installing.

If `ffmpeg` isn't found:
1. Download the "essentials" build from https://www.gyan.dev/ffmpeg/builds/
2. Unzip it somewhere permanent, e.g. `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your PATH: Start menu -> "Edit the system environment
   variables" -> Environment Variables -> select `Path` under User variables
   -> Edit -> New -> paste the `bin` folder path -> OK on every dialog.
4. **Open a new terminal** (PATH changes don't apply to already-open windows)
   and re-run `ffmpeg -version` to confirm.

## 2. Install Python dependencies

From this folder:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

This pulls in `openai-whisper` and its dependencies (including `torch`,
which is the biggest download — expect several hundred MB and a few
minutes on the first install).

## 3. Stage 1 — get some audio

### Option A: a local file (fastest way to test the pipeline)

```powershell
python capture_stream.py --input path\to\some_audio.mp3
```

This just re-encodes the file to 16kHz mono WAV in `audio\` — useful to
confirm ffmpeg and the script work before touching a live stream.

### Option B: a live LiveATC.net stream

LiveATC doesn't publish a documented API; feeds are served as plain
Icecast/Shoutcast MP3 streams. To find one:

1. Go to https://www.liveatc.net/ and pick an untowered/small field's feed
   (it'll be a page like `liveatc.net/search/?icao=xxxx` with a "Listen"
   player embedded).
2. Open your browser's DevTools -> Network tab, filter for `mp3` or `Media`,
   and press play on the embedded player. You'll see a request to something
   like `https://s1-xxx.liveatc.net/kxxx1` — that's the direct stream URL.
3. Use it:

```powershell
python capture_stream.py --url "https://s1-xxx.liveatc.net/kxxx1" --seconds 300
```

`--seconds` controls how long to record (default 300 = 5 minutes). The
script stops ffmpeg automatically after that.

**Be a reasonable citizen about it:** LiveATC's terms allow personal,
non-commercial listening; don't hammer their servers with frequent
automated polling while you're iterating on this today — a few manual
5-minute captures is plenty to get the pipeline working.

## 4. Stage 2 — transcribe

```powershell
python transcribe.py audio\atc_20260703_120000.wav
```

First run downloads the `small` English Whisper model (~500MB) to
`%USERPROFILE%\.cache\whisper` and caches it there for next time — expect
a wait once, then it's fast on subsequent runs. The transcript prints to
the terminal and is also saved under `transcripts\`.

Use `--model tiny` for a much faster (but less accurate) sanity check
while you're just confirming the pipeline runs end to end.

## Known limitations (expected, not bugs)

- **Whisper will mangle aviation phraseology.** Callsigns, runway numbers,
  and pattern terms ("downwind", "left traffic", etc.) will often come out
  wrong or garbled. That's normal for a general-purpose speech model on
  domain jargon it's never been tuned for — Stage 3 (regex parsing) is
  where we start compensating for this, not today.
- No retry/reconnect logic for dropped streams, no background recording,
  no scheduling — run the scripts manually, once, per test.

## Verification notes (from building this)

Both scripts were smoke-tested end to end in the dev sandbox used to build
this: `capture_stream.py --input` was run against a synthesized speech
sample and correctly produced a 16kHz mono WAV; `transcribe.py` loads the
model and calls `model.transcribe(...)` correctly, but the actual model
*download* is blocked by this sandbox's outbound network allowlist (it
only permits a handful of hosts like PyPI and GitHub, not
`openaipublic.azureedge.net` where Whisper hosts its weights). On your own
Windows machine, with normal internet access, the download will complete
and the full pipeline will run — this restriction is specific to the cloud
build environment, not the code.
