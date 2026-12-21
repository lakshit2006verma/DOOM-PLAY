# 💀 DOOM PLAY — Studio Deck

**An offline, single-file Flask audio deck with a Smart DJ, a live Sound DNA visualizer, a real 3-band EQ, and vinyl-style scrubbing. No cloud, no accounts, no API keys. Just you and the music in a folder.**

Drop audio files into `music/`, run one Python script, and you get a full studio-style player in your browser.

---

## Why I Built This

Every "mood mix" I tried had the same problems:

- **They live in the cloud.** No connection, no mix. My own library sat there while a streaming app tried to sell me someone else's.
- **They're padded.** A "gym hype" playlist is 40 songs where maybe 12 actually fit, and the rest is filler the algorithm wants me to hear.
- **They don't know my music.** They've never seen my favorites, my notes, or what I actually replay at 2 a.m.

I wanted the opposite: a mix built **only from files I already own**, using **things I've actually told the app** (favorites, vibe tags, notes, play counts), and it should work on a laptop with the Wi-Fi off.

So I built DOOM PLAY: one Flask script, one `music/` folder, and a "Smart DJ" that runs entirely on my machine. It's a player, a mood engine, and a small DJ toy in one.

---

## Key Features

### 🧠 Offline Smart DJ (no API calls)

The DJ is a local, rule-based engine in Flask. It scores tracks using the file names, your vibe tags and studio notes, your favorites, and your play history. Nothing leaves your machine.

| Endpoint | What it does |
|---|---|
| `POST /api/ai/mood` | Builds a ranked mix for a mood: `happy`, `chill`, `focus`, `energetic`, `sad`. |
| `POST /api/ai/chat` | "Ask DJ" prompt box. Type something like *"gym hype bass"* or *"late night chill"*, and it picks a mood, builds a mix, and suggests an EQ preset. |
| `POST /api/ai/autotag` | Auto-assigns vibe tags (🔥 / 🌙 / ⚡) to your tracks. Tags you set yourself are never overwritten. |
| `POST /api/ai/recommend` | "Picked for your taste": figures out which mood your library leans toward and ranks tracks accordingly. |
| `POST /api/ai/similar` | "Find similar songs": matches on shared title words, matching vibe tags, favorites, and play counts. |

### 🧬 Live Sound DNA Visualizer (Web Audio)

A real-time `AnalyserNode` feeds a canvas visualizer plus live **Low / Mid / High** meters for whatever is playing right now. Cycle between three modes:

- **`BARS`** — classic frequency bars
- **`MIRROR`** — symmetric mirrored spectrum
- **`ORBIT`** — radial, orbiting spectrum

### 🎛️ Studio Controls

- **3-band EQ** — bass shelf (60 Hz), mid peak (1 kHz), treble shelf (6 kHz), ±12 dB, built on Web Audio `BiquadFilter` nodes.
- **EQ presets** — Flat, Bass, Air, Vocal, Doom, plus a Custom mode when you move the sliders.
- **🎤 Vocal Cut** — one-tap toggle that pulls down the mids for karaoke-style listening.
- **Speed control** — cycle through 0.75× / 1× / 1.25× / 1.5× / 2×.
- **A–B loop** — set loop points and the deck repeats that section.
- **Vinyl scrubbing** — grab the spinning disc and drag it to scrub through the track.
- **Extras** — tap-tempo BPM, sleep timer, shuffle/repeat (off / all / one), queue view, playlists, favorites, per-track studio notes, and color themes.

### 💾 Persistence + Backup

- Everything is saved in the browser's **`localStorage`**: favorites, vibe tags, notes, play counts, playlists, EQ settings, and theme.
- **Export / Import JSON** from the EQ & Studio panel to back up your library data or move it to another browser or machine.

---

## Project Structure

```
doom-play/
├── app.py        # Flask server + embedded UI + offline Smart DJ engine
└── music/        # Your audio files go here (auto-created on first run)
    ├── song-one.mp3
    └── song-two.flac
```

The whole app is one Python file. The frontend (HTML/CSS/JS) is embedded in the script and served by Flask. Supported formats: `.mp3`, `.wav`, `.ogg`, `.m4a`, `.flac`.

---

## Quick Start

**1. Install Flask**

```bash
pip install flask
```

**2. Add your audio files**

Put your tracks in the `music/` folder next to the script (it's created automatically the first time you run the app).

**3. Run the server**

```bash
python app.py
```

**4. Open the deck**

Go to **http://127.0.0.1:5000** in your browser, hit play on a track, and the visualizer and Sound DNA meters come alive.

> Optional: set `FLASK_DEBUG=1` before running if you want Flask's debug mode while hacking on it.

---

## Keyboard Shortcuts

| Key | Action |
|---|---|
| `Space` | Play / Pause |
| `N` | Next track |
| `P` | Previous track |
| `F` | Favorite the current track |
| `M` | Mute / Unmute |
| `/` | Focus the search box |

Shortcuts are paused while you're typing in an input or dropdown.

---

## Notes & Limitations

I'd rather be upfront about what this is and isn't:

- **The Smart DJ is rule-based, not audio analysis.** It ranks by file names, vibe tags, notes, favorites, and play counts. Well-named files and a few tags make the mixes much better.
- **Vocal Cut is an EQ trick, not stem separation.** It dips the mid band by 12 dB, which reduces many vocals but won't fully remove them.
- **Sound DNA is a live snapshot** of the current audio, not a stored analysis of your library.
- **Data lives in your browser.** `localStorage` is per-browser and per-profile, so clearing site data wipes it. Use Export JSON to keep a backup.
- **The library scan is flat.** Only files directly inside `music/` are picked up, not subfolders.
- **Codec support depends on your browser.** If a format won't play, that's the browser, not the app.
- **Local use only.** This runs on Flask's built-in dev server with no auth. Don't expose it to the internet as-is.
- **Web Audio starts on your first interaction**, which is a browser rule, so the visualizer wakes up when you first press play or touch a control.

---

## Built With

Python · Flask · Vanilla JS · Web Audio API · Canvas · `localStorage`

---

*Built for the hackathon. If you try it with your own library, I'd love to hear what mixes it builds you.*
