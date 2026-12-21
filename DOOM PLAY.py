import os
import re
from flask import Flask, jsonify, render_template_string, send_from_directory, request

app = Flask(__name__)

# Folder where your music files are stored
MUSIC_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
os.makedirs(MUSIC_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = (".mp3", ".wav", ".ogg", ".m4a", ".flac")

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DOOM PLAY — Studio Deck</title>
    <style>
        :root {
            --bg-base: #06070a;
            --bg-panel: rgba(18, 19, 27, 0.72);
            --bg-card: rgba(255, 255, 255, 0.035);
            --bg-hover: rgba(255, 255, 255, 0.085);
            --border: rgba(255, 255, 255, 0.1);
            --accent: #1db954;
            --accent-2: #00e5ff;
            --glow: rgba(29, 185, 84, 0.34);
            --bg-grad-1: radial-gradient(circle at 16% 20%, rgba(29, 185, 84, 0.35), transparent 42%);
            --bg-grad-2: radial-gradient(circle at 84% 72%, rgba(0, 229, 255, 0.25), transparent 44%);
            --bg-grad-3: linear-gradient(160deg, #050908 0%, #06070a 55%, #041016 100%);
            --grid-color: rgba(29, 229, 160, 0.05);
            --text-main: #f7f8fc;
            --text-muted: #9aa2b8;
            --text-dim: #5c647b;
        }
        [data-theme="sunset"] { --accent: #ff4d6d; --accent-2: #ff9e00; --glow: rgba(255, 77, 109, 0.35); --bg-grad-1: radial-gradient(circle at 18% 22%, rgba(255, 77, 109, 0.38), transparent 44%); --bg-grad-2: radial-gradient(circle at 84% 70%, rgba(255, 158, 0, 0.28), transparent 46%); --bg-grad-3: linear-gradient(160deg, #14060d 0%, #08070c 55%, #190d05 100%); --grid-color: rgba(255, 130, 100, 0.05); }
        [data-theme="violet"] { --accent: #a855f7; --accent-2: #38bdf8; --glow: rgba(168, 85, 247, 0.35); --bg-grad-1: radial-gradient(circle at 20% 18%, rgba(168, 85, 247, 0.38), transparent 44%); --bg-grad-2: radial-gradient(circle at 82% 76%, rgba(56, 189, 248, 0.25), transparent 46%); --bg-grad-3: linear-gradient(160deg, #0d0618 0%, #06070d 55%, #05111d 100%); --grid-color: rgba(168, 130, 255, 0.05); }
        [data-theme="gold"] { --accent: #f59e0b; --accent-2: #fde047; --glow: rgba(245, 158, 11, 0.34); --bg-grad-1: radial-gradient(circle at 18% 20%, rgba(245, 158, 11, 0.34), transparent 44%); --bg-grad-2: radial-gradient(circle at 82% 74%, rgba(253, 224, 71, 0.22), transparent 44%); --bg-grad-3: linear-gradient(160deg, #140f04 0%, #070709 55%, #141205 100%); --grid-color: rgba(250, 204, 21, 0.05); }
        [data-theme="crimson"] { --accent: #ef4444; --accent-2: #fb7185; --glow: rgba(239, 68, 68, 0.36); --bg-grad-1: radial-gradient(circle at 22% 20%, rgba(239, 68, 68, 0.4), transparent 44%); --bg-grad-2: radial-gradient(circle at 78% 78%, rgba(153, 27, 27, 0.36), transparent 48%); --bg-grad-3: linear-gradient(160deg, #170406 0%, #070608 55%, #120508 100%); --grid-color: rgba(248, 113, 113, 0.05); }
        [data-theme="cyber"] { --accent: #00f5d4; --accent-2: #f15bb5; --glow: rgba(0, 245, 212, 0.34); --bg-grad-1: radial-gradient(circle at 18% 22%, rgba(0, 245, 212, 0.32), transparent 44%); --bg-grad-2: radial-gradient(circle at 82% 72%, rgba(241, 91, 181, 0.32), transparent 45%); --bg-grad-3: linear-gradient(160deg, #041316 0%, #08060e 55%, #170614 100%); --grid-color: rgba(0, 245, 212, 0.06); }

        * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif; }
        body { background: var(--bg-grad-3); color: var(--text-main); height: 100vh; overflow: hidden; display: flex; flex-direction: column; position: relative; transition: background 0.6s ease; }

        .aurora { position: fixed; inset: -25%; z-index: 0; pointer-events: none; background: var(--bg-grad-1), var(--bg-grad-2); filter: blur(68px); animation: drift 16s ease-in-out infinite alternate; }
        .theme-scene { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
        .orb { position: absolute; border-radius: 50%; filter: blur(44px); opacity: 0.24; animation: floatOrb 18s ease-in-out infinite alternate; }
        .orb.one { width: 350px; height: 350px; top: 8%; left: 8%; background: var(--accent); }
        .orb.two { width: 290px; height: 290px; bottom: 16%; right: 10%; background: var(--accent-2); animation-delay: -6s; }
        @keyframes floatOrb { 0% { transform: translate(0, 0) scale(1); } 100% { transform: translate(38px, -28px) scale(1.12); } }
        .theme-flash { position: fixed; inset: 0; z-index: 1; pointer-events: none; opacity: 0; background: radial-gradient(circle at var(--fx, 50%) var(--fy, 50%), var(--accent), transparent 65%); transition: opacity 0.55s ease; }
        .theme-flash.active { opacity: 0.26; }
        .bg-grid { position: fixed; inset: 0; z-index: 0; pointer-events: none; background-image: linear-gradient(var(--grid-color) 1px, transparent 1px), linear-gradient(90deg, var(--grid-color) 1px, transparent 1px); background-size: 42px 42px; mask-image: radial-gradient(circle at center, black 42%, transparent 94%); }
        @keyframes drift { 0% { transform: translate(0, 0) scale(1); } 100% { transform: translate(3%, -3%) scale(1.08); } }

        .topbar { position: relative; z-index: 3; display: flex; justify-content: space-between; align-items: center; padding: 13px 28px; border-bottom: 1px solid var(--border); background: rgba(10, 10, 15, 0.6); backdrop-filter: blur(18px); gap: 12px; flex-wrap: wrap; }
        .brand { display: flex; align-items: center; gap: 12px; }
        .brand-logo { width: 40px; height: 40px; border-radius: 13px; background: linear-gradient(135deg, var(--accent), var(--accent-2)); display: flex; align-items: center; justify-content: center; box-shadow: 0 0 26px var(--glow); }
        .brand-text h1 { font-size: 19px; font-weight: 800; letter-spacing: -0.4px; background: linear-gradient(90deg, #fff, var(--accent-2)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .brand-text span { font-size: 11px; color: var(--text-muted); }

        .topbar-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
        .status-pill { display: flex; align-items: center; gap: 7px; font-size: 11.5px; font-weight: 600; color: var(--text-muted); background: rgba(255,255,255,0.04); border: 1px solid var(--border); padding: 6px 12px; border-radius: 999px; }
        .status-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--text-dim); }
        .status-pill.live .status-dot { background: var(--accent); box-shadow: 0 0 10px var(--accent); animation: pulseDot 1.4s ease-in-out infinite; }
        @keyframes pulseDot { 0%, 100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.35); opacity: 0.65; } }

        .hud-btn { background: rgba(255,255,255,0.05); border: 1px solid var(--border); color: var(--text-muted); height: 32px; padding: 0 11px; border-radius: 999px; font-weight: 700; font-size: 11.5px; cursor: pointer; transition: all 0.15s ease; }
        .hud-btn:hover, .hud-btn.active { color: #fff; border-color: var(--accent-2); background: color-mix(in srgb, var(--accent) 18%, transparent); }

        .theme-switcher { display: flex; align-items: center; gap: 6px; background: rgba(255,255,255,0.05); padding: 6px 10px; border-radius: 999px; border: 1px solid var(--border); }
        .theme-dot { width: 16px; height: 16px; border-radius: 50%; border: 2px solid transparent; cursor: pointer; transition: transform 0.18s ease, border-color 0.2s; }
        .theme-dot:hover { transform: scale(1.22); }
        .theme-dot.active { border-color: #fff; transform: scale(1.18); box-shadow: 0 0 12px var(--accent); }

        .workspace { position: relative; z-index: 2; flex: 1; display: grid; grid-template-columns: minmax(300px, 360px) minmax(0, 1fr); align-items: start; gap: 18px; padding: 18px 24px 122px; overflow-y: auto; overflow-x: hidden; max-width: 1520px; width: 100%; margin: 0 auto; min-height: 0; }
        .workspace > * { min-width: 0; }

        .deck-card { background: var(--bg-panel); border: 1px solid var(--border); border-radius: 26px; padding: 18px 20px; backdrop-filter: blur(24px); display: flex; flex-direction: column; align-items: center; justify-content: flex-start; gap: 12px; box-shadow: 0 24px 60px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.08); position: relative; overflow: hidden; }
        .deck-top-strip { width: 100%; display: flex; justify-content: space-between; align-items: center; font-size: 11px; gap: 6px; }
        .telemetry-pill { background: rgba(0,0,0,0.32); border: 1px solid var(--border); padding: 3px 9px; border-radius: 999px; font-variant-numeric: tabular-nums; color: var(--accent-2); font-weight: 700; }
        .viz-cycle-btn { background: rgba(255,255,255,0.06); border: 1px solid var(--border); color: #fff; font-size: 10.5px; font-weight: 700; padding: 4px 10px; border-radius: 999px; cursor: pointer; }

        .vinyl-stage { position: relative; width: 190px; height: 190px; flex: 0 0 auto; display: flex; align-items: center; justify-content: center; margin: 2px 0 0; }
        .vinyl-glow { position: absolute; inset: 2px; border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,0.25), var(--glow) 55%, transparent 76%); opacity: 0.6; }
        .vinyl-ring { position: absolute; inset: 0; border-radius: 50%; border: 1px dashed rgba(255,255,255,0.16); pointer-events: none; }
        .vinyl-disc { width: 166px; height: 166px; border-radius: 50%; position: relative; display: flex; align-items: center; justify-content: center; background: conic-gradient(from 0deg, #f1f5ff 0deg, var(--accent-2) 55deg, #f0abfc 120deg, var(--accent) 185deg, #fde68a 245deg, #a78bfa 305deg, #f1f5ff 360deg); border: 3px solid rgba(255,255,255,0.85); box-shadow: 0 0 0 5px rgba(8,9,14,0.9), 0 20px 46px rgba(0,0,0,0.7); animation: cd-spin 3.8s linear infinite; animation-play-state: paused; cursor: grab; touch-action: none; }
        .vinyl-disc.dragging { cursor: grabbing; animation: none !important; }
        .vinyl-disc.boost { animation-duration: 0.8s !important; }
        .vinyl-disc.spinning { animation-play-state: running; }
        @keyframes cd-spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        .vinyl-label { width: 72px; height: 72px; border-radius: 50%; background: radial-gradient(circle at 30% 30%, #24293d, #080a10); border: 3px solid #fff; display: flex; align-items: center; justify-content: center; }
        .vinyl-hole { width: 14px; height: 14px; border-radius: 50%; background: var(--bg-base); border: 3px solid var(--accent-2); }
        .tonearm { position: absolute; top: 4px; right: 8px; width: 12px; height: 100px; transform-origin: top center; transform: rotate(-30deg); transition: transform 0.45s ease; cursor: pointer; z-index: 3; }
        .tonearm.engaged { transform: rotate(22deg); }
        .tonearm::before { content: ""; position: absolute; top: -8px; left: -7px; width: 26px; height: 26px; border-radius: 50%; background: #2b2e3d; border: 2px solid rgba(255,255,255,0.28); }
        .tonearm-rod { position: absolute; top: 12px; left: 4px; width: 4px; height: 76px; background: linear-gradient(to bottom, #e2e8f0, #64748b); border-radius: 2px; }
        .tonearm-head { position: absolute; bottom: 2px; left: -1px; width: 14px; height: 18px; background: var(--accent); border-radius: 3px; }

        .deck-meta { text-align: center; width: 100%; margin-bottom: 6px; }
        .deck-title { font-size: 17.5px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .deck-sub { font-size: 11.5px; color: var(--text-muted); margin-top: 2px; }
        .deck-actions { display: flex; align-items: center; justify-content: center; gap: 7px; margin-top: 9px; flex-wrap: wrap; width: 100%; }
        .chip-btn { background: rgba(255,255,255,0.05); border: 1px solid var(--border); color: var(--text-muted); font-size: 11px; font-weight: 600; padding: 5px 9px; border-radius: 999px; cursor: pointer; }
        .chip-btn:hover { background: rgba(255,255,255,0.1); color: #fff; }
        .chip-btn.active { background: color-mix(in srgb, var(--accent) 18%, transparent); color: var(--accent); border-color: color-mix(in srgb, var(--accent) 45%, transparent); }
        .vibe-row { display: flex; gap: 6px; justify-content: center; margin-top: 6px; }
        .vibe-btn { background: rgba(255,255,255,0.04); border: 1px solid var(--border); color: var(--text-muted); font-size: 11px; padding: 3px 9px; border-radius: 999px; cursor: pointer; }
        .vibe-btn.active { border-color: var(--accent-2); color: #fff; background: color-mix(in srgb, var(--accent-2) 16%, transparent); }
        .deck-note-preview { width: 100%; margin-top: 7px; padding: 6px 11px; border-radius: 12px; background: rgba(0,0,0,0.28); border: 1px dashed rgba(255,255,255,0.12); font-size: 11.5px; color: var(--text-muted); cursor: pointer; text-align: left; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        #visualizer { width: 100%; height: 72px; border-radius: 14px; background: rgba(0,0,0,0.34); border: 1px solid rgba(255,255,255,0.06); }

        .library-panel { background: var(--bg-panel); border: 1px solid var(--border); border-radius: 26px; backdrop-filter: blur(24px); display: flex; flex-direction: column; overflow: hidden; min-height: 620px; }
        .library-toolbar { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px 10px; gap: 12px; flex-wrap: wrap; }
        .tabs { display: flex; gap: 5px; background: rgba(0,0,0,0.3); padding: 4px; border-radius: 11px; border: 1px solid var(--border); }
        .tab-btn { background: transparent; border: none; color: var(--text-muted); padding: 7px 13px; border-radius: 8px; font-size: 12.5px; font-weight: 600; cursor: pointer; }
        .tab-btn.active { background: linear-gradient(135deg, var(--accent), var(--accent-2)); color: #050608; }
        .toolbar-actions { display: flex; align-items: center; gap: 8px; flex: 1; justify-content: flex-end; min-width: 240px; }
        .search-wrap { position: relative; flex: 1; max-width: 260px; }
        .search-box { width: 100%; padding: 8px 14px; border-radius: 999px; border: 1px solid var(--border); background: rgba(0,0,0,0.36); color: var(--text-main); font-size: 13px; outline: none; }
        .sort-select { padding: 7px 10px; border-radius: 999px; border: 1px solid var(--border); background: rgba(0,0,0,0.36); color: var(--text-main); font-size: 12px; cursor: pointer; }
        .action-pill-btn { background: color-mix(in srgb, var(--accent) 18%, transparent); border: 1px solid color-mix(in srgb, var(--accent) 48%, transparent); color: #fff; padding: 8px 13px; border-radius: 999px; font-size: 12px; font-weight: 600; cursor: pointer; white-space: nowrap; }

        .sub-strip { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 0 20px 11px; border-bottom: 1px solid var(--border); flex-wrap: wrap; }
        .playlist-bar { display: flex; align-items: center; gap: 7px; overflow-x: auto; flex: 1; }
        .pl-pill { display: inline-flex; align-items: center; gap: 6px; padding: 5px 11px; border-radius: 999px; background: rgba(255,255,255,0.045); border: 1px solid var(--border); color: var(--text-muted); font-size: 12px; font-weight: 600; cursor: pointer; white-space: nowrap; }
        .pl-pill.active { background: color-mix(in srgb, var(--accent-2) 18%, transparent); border-color: color-mix(in srgb, var(--accent-2) 55%, transparent); color: var(--accent-2); }
        .pl-mini-btn { background: none; border: none; color: var(--text-dim); cursor: pointer; font-size: 11px; padding: 0 2px; }
        .session-meta { font-size: 11px; color: var(--text-muted); white-space: nowrap; font-variant-numeric: tabular-nums; }

        .list-header { display: grid; grid-template-columns: 42px 1fr 64px 132px; padding: 8px 26px; font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.9px; color: var(--text-dim); border-bottom: 1px solid rgba(255,255,255,0.04); }
        .song-list { flex: 1; overflow-y: auto; padding: 10px 14px 16px; display: flex; flex-direction: column; gap: 5px; }
        .song-row { display: grid; grid-template-columns: 42px 1fr 64px 132px; align-items: center; padding: 10px 14px; border-radius: 13px; background: var(--bg-card); cursor: pointer; border: 1px solid transparent; }
        .song-row:hover { background: var(--bg-hover); border-color: rgba(255,255,255,0.08); }
        .song-row.active { background: color-mix(in srgb, var(--accent) 16%, transparent); border-color: color-mix(in srgb, var(--accent) 42%, transparent); }
        .song-row.active .song-title { color: var(--accent-2); font-weight: 600; }
        .song-title { font-size: 13.8px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding-right: 10px; }
        .dur-col { font-size: 11.5px; color: var(--text-muted); font-variant-numeric: tabular-nums; }
        .row-actions { display: flex; align-items: center; justify-content: flex-end; gap: 5px; }
        .play-count-tag { font-size: 10.5px; color: var(--text-dim); font-variant-numeric: tabular-nums; }
        .action-icon-btn { background: none; border: none; color: var(--text-dim); cursor: pointer; padding: 5px; border-radius: 50%; }
        .action-icon-btn:hover, .fav-btn.faved { color: #ff4d6d; }
        .eq { display: flex; align-items: flex-end; gap: 2.5px; height: 15px; }
        .eq span { width: 3px; background: linear-gradient(to top, var(--accent), var(--accent-2)); border-radius: 2px; animation: eq 0.8s ease-in-out infinite; }
        .eq span:nth-child(2) { animation-delay: 0.2s; }
        .eq span:nth-child(3) { animation-delay: 0.4s; }
        .eq.paused span { animation: none; height: 4px !important; opacity: 0.6; }
        @keyframes eq { 0%, 100% { height: 4px; } 50% { height: 15px; } }

        .modal-backdrop { position: fixed; inset: 0; z-index: 40; background: rgba(0,0,0,0.65); backdrop-filter: blur(8px); display: none; align-items: center; justify-content: center; padding: 16px; }
        .modal-backdrop.open { display: flex; }
        .modal-card { width: 100%; max-width: 440px; background: #12141e; border: 1px solid var(--border); border-radius: 20px; padding: 22px; }
        .modal-sub { font-size: 12.5px; color: var(--text-muted); margin: 4px 0 14px; }
        .modal-input { width: 100%; padding: 10px 14px; border-radius: 12px; border: 1px solid var(--border); background: rgba(0,0,0,0.4); color: #fff; font-size: 14px; margin-bottom: 14px; }
        .eq-sliders { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 12px 0 16px; text-align: center; }
        .eq-box { background: rgba(255,255,255,0.04); border: 1px solid var(--border); border-radius: 12px; padding: 12px 8px; }
        .eq-box label { display: block; font-size: 11px; color: var(--text-muted); margin-bottom: 8px; }
        .eq-box input[type="range"] { writing-mode: vertical-lr; direction: rtl; height: 115px; accent-color: var(--accent-2); cursor: pointer; }
        .eq-val { font-size: 11.5px; color: var(--accent-2); font-weight: 700; margin-top: 6px; font-variant-numeric: tabular-nums; }
        .preset-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
        .picker-list { display: flex; flex-direction: column; gap: 8px; max-height: 240px; overflow-y: auto; margin-bottom: 14px; }
        .picker-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 12px; border-radius: 12px; background: rgba(255,255,255,0.04); border: 1px solid var(--border); cursor: pointer; font-size: 13px; }
        .picker-item.in-pl { border-color: color-mix(in srgb, var(--accent) 55%, transparent); color: var(--accent-2); }
        .modal-footer { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
        .btn-ghost { background: rgba(255,255,255,0.06); border: 1px solid var(--border); color: var(--text-muted); padding: 8px 13px; border-radius: 10px; font-size: 12.5px; font-weight: 600; cursor: pointer; }
        .btn-primary { background: linear-gradient(135deg, var(--accent), var(--accent-2)); border: none; color: #050608; padding: 8px 16px; border-radius: 10px; font-size: 12.5px; font-weight: 700; cursor: pointer; }

        .toast { position: fixed; top: 74px; right: 28px; z-index: 50; background: rgba(15,17,26,0.94); border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent); color: #fff; padding: 9px 15px; border-radius: 999px; font-size: 12.5px; font-weight: 600; opacity: 0; pointer-events: none; transition: opacity 0.25s ease; }
        .toast.show { opacity: 1; }

        .player-bar { position: fixed; bottom: 0; left: 0; right: 0; height: 98px; background: rgba(11,11,16,0.88); backdrop-filter: blur(26px); border-top: 1px solid var(--border); display: grid; grid-template-columns: 260px 1fr 240px; align-items: center; padding: 0 28px; gap: 24px; z-index: 10; }
        .mini-now { display: flex; align-items: center; gap: 12px; min-width: 0; }
        .mini-disc { width: 42px; height: 42px; flex-shrink: 0; border-radius: 50%; background: conic-gradient(from 0deg, #e0f2fe, var(--accent-2), #fde68a, var(--accent), #e0f2fe); border: 2px solid #fff; animation: cd-spin 3.8s linear infinite; animation-play-state: paused; }
        .mini-disc.spinning { animation-play-state: running; }
        .mini-title { font-size: 14px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .mini-sub { font-size: 11.5px; color: var(--text-muted); }
        .controls-center { display: flex; flex-direction: column; align-items: center; gap: 6px; }
        .buttons { display: flex; align-items: center; gap: 14px; }
        .icon-btn { background: none; border: none; color: var(--text-muted); cursor: pointer; padding: 7px; border-radius: 50%; position: relative; }
        .icon-btn.active-toggle { color: var(--accent-2); }
        .repeat-badge { position: absolute; top: 2px; right: 2px; width: 12px; height: 12px; font-size: 8px; font-weight: 800; background: var(--accent-2); color: #000; border-radius: 50%; display: none; align-items: center; justify-content: center; }
        .repeat-one .repeat-badge { display: flex; }
        .play-btn { width: 44px; height: 44px; border-radius: 50%; border: none; background: linear-gradient(135deg, var(--accent), var(--accent-2)); color: #050507; cursor: pointer; display: flex; align-items: center; justify-content: center; }
        .wave-wrap { width: 100%; max-width: 600px; display: flex; align-items: center; gap: 10px; font-size: 11px; color: var(--text-muted); font-variant-numeric: tabular-nums; }
        .waveform { flex: 1; height: 28px; display: flex; align-items: center; gap: 2.5px; cursor: pointer; }
        .wave-bar { flex: 1; border-radius: 2px; background: rgba(255,255,255,0.16); }
        .wave-bar.played { background: linear-gradient(to top, var(--accent), var(--accent-2)); }
        .volume-controls { display: flex; align-items: center; justify-content: flex-end; gap: 8px; }
        input[type="range"].vol-slider { width: 110px; accent-color: var(--accent-2); cursor: pointer; }

        .ai-dj-panel { margin:0 0 10px; padding:13px 16px; border:1px solid color-mix(in srgb,var(--accent-2) 30%,var(--border)); border-radius:20px; background:linear-gradient(135deg,rgba(0,229,255,.075),rgba(29,185,84,.055)),rgba(10,12,20,.78); box-shadow:0 14px 34px rgba(0,0,0,.2); }
        .ai-head { display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:13px; }
        .ai-title { font-size:15px; font-weight:850; letter-spacing:.1px; } .ai-sub { color:var(--text-muted); font-size:11px; margin-top:4px; }
        .ai-tag { color:var(--accent-2); border:1px solid color-mix(in srgb,var(--accent-2) 40%,transparent); background:rgba(0,229,255,.07); border-radius:999px; padding:6px 10px; font-size:10px; font-weight:800; white-space:nowrap; }
        .dna-grid { display:grid; grid-template-columns:1fr 1fr; gap:14px; align-items:center; }
        .dna-meters { display:grid; gap:9px; }
        .dna-meter-head { display:flex; justify-content:space-between; color:var(--text-muted); font-size:10px; margin-bottom:4px; }
        .dna-track { height:6px; border-radius:99px; background:rgba(255,255,255,.09); overflow:hidden; }
        .dna-fill { height:100%; width:8%; border-radius:99px; background:linear-gradient(90deg,var(--accent),var(--accent-2)); transition:width .25s ease; }
        .dna-side { display:flex; flex-direction:column; gap:9px; }
        .dna-current { color:var(--text-muted); font-size:10px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
        .dna-actions { display:flex; gap:7px; flex-wrap:wrap; }
        .ai-prompt-row { display:flex; gap:8px; margin-top:11px; }
        .ai-prompt-input { flex:1; min-width:0; padding:8px 13px; border-radius:11px; border:1px solid var(--border); background:rgba(0,0,0,0.36); color:var(--text-main); font-size:12px; outline:none; }
        .ai-prompt-input:focus { border-color:var(--accent-2); }
        .ai-mood { border:1px solid var(--border); background:rgba(255,255,255,.045); color:var(--text-main); border-radius:999px; padding:7px 11px; cursor:pointer; font-size:11px; font-weight:700; transition:.18s ease; }
        .ai-mood:hover,.ai-mood.selected { border-color:var(--accent-2); color:var(--accent-2); background:rgba(0,229,255,.09); }
        .ai-mood:disabled { opacity:.65; cursor:wait; }
        .ai-primary { border:0; border-radius:11px; padding:9px 13px; color:#061014; font-weight:850; font-size:11px; background:linear-gradient(135deg,var(--accent),var(--accent-2)); cursor:pointer; box-shadow:0 6px 18px var(--glow); white-space:nowrap; }
        .ai-result { margin-top:12px; padding:10px 12px; border-radius:12px; background:rgba(0,0,0,.22); border:1px solid var(--border); color:var(--text-muted); font-size:11.5px; }
        .ai-track-list { display:flex; flex-direction:column; gap:5px; margin-top:8px; }
        .ai-track { display:flex; justify-content:space-between; align-items:center; gap:10px; padding:8px 9px; border-radius:9px; background:rgba(255,255,255,.04); cursor:pointer; color:var(--text-main); }
        .ai-track:hover { background:rgba(255,255,255,.09); } .ai-track small { color:var(--text-dim); white-space:nowrap; }

        html { min-height:100%; height:auto; overflow-x:hidden; scroll-behavior:smooth; }
        body { min-height:100vh; height:auto; overflow-x:hidden; overflow-y:auto; display:flex; flex-direction:column; }
        .topbar { flex:0 0 auto; }
        .workspace { flex:0 0 auto; min-height:0; height:auto; overflow:visible; display:grid; grid-template-columns:minmax(280px,360px) minmax(0,1fr); grid-auto-rows:auto; align-items:start; padding-bottom:145px; overscroll-behavior:auto; }
        .deck-card { min-width:0; }
        .library-panel { min-width:0; width:100%; height:auto; min-height:0; overflow:visible; display:flex; flex-direction:column; align-self:start; }
        .ai-dj-panel,.library-toolbar,.sub-strip,.list-header { flex:0 0 auto; }
        .song-list { display:flex; flex:0 0 auto; flex-direction:column; min-height:0; max-height:none; height:auto; overflow:visible; padding:10px 14px 24px; touch-action:auto; }
        .song-row { flex:0 0 auto; min-height:48px; }
        .song-title { min-width:0; }
        .player-bar { position:fixed; z-index:50; }
        @media (max-width:560px) {
          .dna-grid{grid-template-columns:1fr}.ai-head{align-items:flex-start}.ai-tag{font-size:9px}.workspace{padding:12px 10px 150px}.deck-card,.library-panel{border-radius:18px}.library-toolbar{padding:12px}.toolbar-actions{min-width:0;flex-wrap:wrap}.search-wrap{min-width:100%;max-width:none}.list-header,.song-row{grid-template-columns:30px minmax(0,1fr) 48px 76px}.player-bar{padding:8px 12px;gap:6px}.wave-wrap{max-width:none}
        }
        @media (max-width:960px) {
          body { overflow-y:auto; }
          .workspace { display:grid; grid-template-columns:minmax(0,1fr); overflow:visible; padding:12px 14px 160px; gap:14px; }
          .library-panel { height:auto; min-height:0; overflow:visible; }
          .song-list { height:auto; max-height:none; overflow:visible; }
          .player-bar { position:fixed; grid-template-columns:minmax(0,1fr); height:auto; min-height:78px; padding:8px 14px; }
          .mini-now, .volume-controls { display:none; }
        }
    </style>
</head>
<body data-theme="emerald">
<div class="aurora" id="aurora"></div>
<div class="theme-scene" aria-hidden="true"><div class="orb one"></div><div class="orb two"></div></div>
<div class="theme-flash" id="theme-flash"></div>
<div class="bg-grid"></div>
<div class="toast" id="toast"></div>

<header class="topbar">
    <div class="brand">
        <div class="brand-logo"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#050507" stroke-width="2.5"><path d="M9 18V5l12-2v13"></path><circle cx="6" cy="18" r="3"></circle><circle cx="18" cy="16" r="3"></circle></svg></div>
        <div class="brand-text"><h1>DOOM PLAY</h1><span id="lib-count">Loading library...</span></div>
    </div>
    <div class="topbar-right">
        <div class="status-pill" id="status-pill"><span class="status-dot"></span><span id="status-text">Standby</span></div>
        <div class="theme-switcher">
            <button class="theme-dot active" data-theme="emerald" data-label="Neon Emerald" style="background: linear-gradient(135deg,#1db954,#00e5ff);"></button>
            <button class="theme-dot" data-theme="sunset" data-label="Cyber Sunset" style="background: linear-gradient(135deg,#ff4d6d,#ff9e00);"></button>
            <button class="theme-dot" data-theme="violet" data-label="Midnight Violet" style="background: linear-gradient(135deg,#a855f7,#38bdf8);"></button>
            <button class="theme-dot" data-theme="gold" data-label="Solar Gold" style="background: linear-gradient(135deg,#f59e0b,#fde047);"></button>
            <button class="theme-dot" data-theme="crimson" data-label="Blood Moon" style="background: linear-gradient(135deg,#ef4444,#fb7185);"></button>
            <button class="theme-dot" data-theme="cyber" data-label="Cyberpunk 2099" style="background: linear-gradient(135deg,#00f5d4,#f15bb5);"></button>
        </div>
        <button class="hud-btn" id="sleep-btn" onclick="cycleSleepTimer()" title="Sleep Timer">⏱ Off</button>
        <button class="hud-btn" onclick="surpriseSpin()">🎲 Spin</button>
        <button class="hud-btn" onclick="openQueueModal()">Queue</button>
        <button class="hud-btn" onclick="openEqModal()">EQ</button>
        <button class="hud-btn" onclick="openModal('shortcuts-modal')">?</button>
    </div>
</header>

<main class="workspace">
    <section class="deck-card" id="deck-card">
        <div class="deck-top-strip">
            <span class="telemetry-pill" id="energy-pill">PWR 0%</span>
            <button class="viz-cycle-btn" id="viz-mode-btn" onclick="cycleVizMode()">VIZ: BARS</button>
        </div>
        <div class="vinyl-stage">
            <div class="vinyl-glow" id="vinyl-glow"></div>
            <div class="vinyl-ring"></div>
            <div class="vinyl-disc" id="vinyl-disc"><div class="vinyl-label"><div class="vinyl-hole"></div></div></div>
            <div class="tonearm" id="tonearm" onclick="togglePlay()"><div class="tonearm-rod"></div><div class="tonearm-head"></div></div>
        </div>
        <div class="deck-meta">
            <div class="deck-title" id="deck-title">Select a Track</div>
            <div class="deck-sub" id="deck-sub">Local Library • Drag disc to scrub</div>
            <div class="deck-actions">
                <button class="chip-btn" id="speed-btn" onclick="cycleSpeed()">1.0x</button>
                <button class="chip-btn" id="eq-btn" onclick="openEqModal()">EQ: Flat</button>
                <button class="chip-btn" id="karaoke-chip" onclick="toggleKaraoke()">🎤 Vocal Cut</button>
                <button class="chip-btn" id="tap-btn" onclick="tapTempo()">BPM: --</button>
                <button class="chip-btn" id="loop-a-btn" onclick="setLoopPoint('A')">A</button>
                <button class="chip-btn" id="loop-b-btn" onclick="setLoopPoint('B')">B</button>
                <button class="chip-btn" id="deck-fav-btn" onclick="favoriteCurrent()">♥ Save</button>
                <button class="chip-btn" onclick="openPickerForCurrent()">+ List</button>
            </div>
            <div class="vibe-row" id="vibe-row">
                <button class="vibe-btn" data-vibe="🔥">🔥 Hype</button>
                <button class="vibe-btn" data-vibe="🌙">🌙 Chill</button>
                <button class="vibe-btn" data-vibe="⚡">⚡ Focus</button>
            </div>
            <button class="deck-note-preview" id="deck-note-btn" onclick="openNoteModal()">✎ Add a studio note or cue for this track...</button>
        </div>
        <canvas id="visualizer" width="540" height="140"></canvas>
    </section>

    <section class="library-panel">
        <div class="ai-dj-panel">
            <div class="ai-head"><div><div class="ai-title">✦ SOUND DNA <span style="color:var(--accent-2)">/ SMART LISTENING</span></div><div class="ai-sub">A live snapshot of the sound playing right now.</div></div><span class="ai-tag">● OFFLINE ENGINE</span></div>
            <div class="dna-grid">
                <div class="dna-meters">
                    <div><div class="dna-meter-head"><span>LOW / BASS</span><b id="dna-bass-value">—</b></div><div class="dna-track"><div class="dna-fill" id="dna-bass"></div></div></div>
                    <div><div class="dna-meter-head"><span>MID / BODY</span><b id="dna-mid-value">—</b></div><div class="dna-track"><div class="dna-fill" id="dna-mid"></div></div></div>
                    <div><div class="dna-meter-head"><span>HIGH / DETAIL</span><b id="dna-high-value">—</b></div><div class="dna-track"><div class="dna-fill" id="dna-high"></div></div></div>
                </div>
                <div class="dna-side"><div class="dna-current" id="dna-current">No track playing yet</div><div class="dna-actions"><button class="ai-primary" onclick="findSimilarSongs()">Find similar songs ↗</button><button class="ai-mood" onclick="getPersonalPicks()">Made for me</button><button class="ai-mood" onclick="autoTagVibes()">✦ Auto-Tag Vibes</button></div></div>
            </div>
            <div class="dna-actions" id="ai-moods" style="margin-top:13px">
                <button class="ai-mood" onclick="makeMoodMix('happy',this)">☀ Happy mix</button>
                <button class="ai-mood" onclick="makeMoodMix('chill',this)">☾ Chill mix</button>
                <button class="ai-mood" onclick="makeMoodMix('focus',this)">◎ Focus mix</button>
                <button class="ai-mood" onclick="makeMoodMix('energetic',this)">ϟ Energy mix</button>
                <button class="ai-mood" id="clear-mix-btn" onclick="clearMixFilter()" style="display:none">✕ Show all tracks</button>
            </div>
            <div class="ai-prompt-row">
                <input type="text" id="ai-prompt" class="ai-prompt-input" placeholder="Ask DJ: e.g. gym hype bass, late night chill, study focus..." onkeydown="if(event.key==='Enter')askDJPrompt()">
                <button class="ai-primary" onclick="askDJPrompt()">Build Mix</button>
            </div>
            <div class="ai-result" id="ai-result">Play a song to see its live Sound DNA, ask the DJ prompt, or choose a mix.</div>
        </div>
        <div class="library-toolbar">
            <div class="tabs">
                <button class="tab-btn active" id="tab-all" onclick="setTab('all')">All Tracks</button>
                <button class="tab-btn" id="tab-fav" onclick="setTab('fav')">Favorites ♥</button>
            </div>
            <div class="toolbar-actions">
                <div class="search-wrap"><input type="text" id="search" class="search-box" placeholder="Search tracks ( / )" oninput="renderSongs()"></div>
                <select id="sort-select" class="sort-select" onchange="renderSongs()">
                    <option value="name">Sort: A–Z</option>
                    <option value="plays">Sort: Most Played</option>
                    <option value="favs">Sort: Favorites</option>
                </select>
                <button class="action-pill-btn" onclick="openCreatePlaylistModal()">+ Playlist</button>
            </div>
        </div>
        <div class="sub-strip">
            <div class="playlist-bar" id="playlist-bar"></div>
            <div class="session-meta" id="session-meta">0 tracks • Session 0:00</div>
        </div>
        <div class="list-header" id="list-header"><span>#</span><span>Title</span><span>Time</span><span>Plays & Actions</span></div>
        <div id="song-list" class="song-list"></div>
    </section>
</main>

<!-- Equalizer & Studio Modal -->
<div class="modal-backdrop" id="eq-modal">
    <div class="modal-card">
        <h3>3-Band Studio Equalizer</h3>
        <div class="modal-sub">Live Web Audio filters + library backup</div>
        <div class="preset-row" id="preset-row"></div>
        <div class="eq-sliders">
            <div class="eq-box"><label>Bass 60Hz</label><input type="range" id="eq-bass" min="-12" max="12" step="0.5" value="0" oninput="onEqSlider()"><div class="eq-val" id="eq-bass-val">0 dB</div></div>
            <div class="eq-box"><label>Mids 1kHz</label><input type="range" id="eq-mid" min="-12" max="12" step="0.5" value="0" oninput="onEqSlider()"><div class="eq-val" id="eq-mid-val">0 dB</div></div>
            <div class="eq-box"><label>Treble 6kHz</label><input type="range" id="eq-treble" min="-12" max="12" step="0.5" value="0" oninput="onEqSlider()"><div class="eq-val" id="eq-treble-val">0 dB</div></div>
        </div>
        <div class="modal-footer">
            <div>
                <button class="btn-ghost" onclick="exportBackup()">Export JSON</button>
                <button class="btn-ghost" onclick="document.getElementById('import-file').click()">Import</button>
                <input type="file" id="import-file" accept=".json" style="display:none" onchange="importBackup(event)">
            </div>
            <button class="btn-primary" onclick="closeModal('eq-modal')">Done</button>
        </div>
    </div>
</div>

<!-- Existing Modals -->
<div class="modal-backdrop" id="create-pl-modal"><div class="modal-card"><h3 id="pl-modal-title">Create New Playlist</h3><input type="text" id="new-pl-name" class="modal-input" placeholder="e.g., Late Night Drive" maxlength="40"><div class="modal-footer"><span></span><div><button class="btn-ghost" onclick="closeModal('create-pl-modal')">Cancel</button><button class="btn-primary" id="pl-modal-submit" onclick="submitPlaylistModal()">Create</button></div></div></div></div>
<div class="modal-backdrop" id="note-modal"><div class="modal-card"><h3>Track Studio Note</h3><div class="modal-sub" id="note-song-name"></div><input type="text" id="note-input" class="modal-input" placeholder="Drop cue, lyrics line, or mood note..." maxlength="140"><div class="modal-footer"><button class="btn-ghost" onclick="clearTrackNote()">Clear</button><button class="btn-primary" onclick="saveTrackNote()">Save Note</button></div></div></div>
<div class="modal-backdrop" id="picker-modal"><div class="modal-card"><h3>Add to Playlist</h3><div class="modal-sub" id="picker-song-name"></div><div class="picker-list" id="picker-list"></div><div class="modal-footer"><span></span><button class="btn-primary" onclick="closeModal('picker-modal')">Done</button></div></div></div>
<div class="modal-backdrop" id="queue-modal"><div class="modal-card"><h3>Up Next Queue</h3><div class="picker-list" id="queue-list"></div><div class="modal-footer"><span></span><button class="btn-primary" onclick="closeModal('queue-modal')">Close</button></div></div></div>
<div class="modal-backdrop" id="shortcuts-modal"><div class="modal-card"><h3>Shortcuts</h3><div class="modal-sub">Space: Play/Pause • N/P: Next/Prev • ←/→: Seek • /: Search • F: Fav • M: Mute</div><div class="modal-footer"><span></span><button class="btn-primary" onclick="closeModal('shortcuts-modal')">Close</button></div></div></div>

<div class="player-bar">
    <div class="mini-now"><div class="mini-disc" id="mini-disc"></div><div><div class="mini-title" id="mini-title">No track selected</div><div class="mini-sub" id="mini-sub">DOOM PLAY Local</div></div></div>
    <div class="controls-center">
        <div class="buttons">
            <button id="shuffle-btn" class="icon-btn" onclick="toggleShuffle()">⇄</button>
            <button class="icon-btn" onclick="prevSong()">⏮</button>
            <button id="play-btn" class="play-btn" onclick="togglePlay()">▶</button>
            <button class="icon-btn" onclick="nextSong()">⏭</button>
            <button id="repeat-btn" class="icon-btn" onclick="toggleRepeat()">↻<span class="repeat-badge">1</span></button>
        </div>
        <div class="wave-wrap"><span id="current-time">0:00</span><div class="waveform" id="waveform" onclick="seekWaveform(event)"></div><span id="duration">0:00</span></div>
    </div>
    <div class="volume-controls"><button id="mute-btn" class="icon-btn" onclick="toggleMute()">🔊</button><input type="range" id="volume-bar" class="vol-slider" min="0" max="1" step="0.01" value="0.8" oninput="changeVolume()"></div>
</div>

<audio id="audio" crossorigin="anonymous"></audio>

<script>
let allSongs = [], durations = {};
let favorites = new Set(JSON.parse(localStorage.getItem("waveplay_favs") || "[]"));
let vibes = JSON.parse(localStorage.getItem("doomplay_vibes") || "{}");
let notes = JSON.parse(localStorage.getItem("doomplay_notes") || "{}");
let playCounts = JSON.parse(localStorage.getItem("doomplay_plays") || "{}");
let playlists = JSON.parse(localStorage.getItem("doomplay_playlists") || "{}");
let eqState = JSON.parse(localStorage.getItem("doomplay_eq") || '{"preset":"Flat","bass":0,"mid":0,"treble":0}');

const EQ_PRESETS = [
    { name: "Flat", bass: 0, mid: 0, treble: 0 },
    { name: "Bass", bass: 8, mid: -1, treble: -1 },
    { name: "Air", bass: -2, mid: 1, treble: 7 },
    { name: "Vocal", bass: -3, mid: 6, treble: 3 },
    { name: "Doom", bass: 10, mid: -3, treble: 5 }
];

let activeTab = "all", activePlaylist = null, pickerSong = null, renamingPlaylist = null;
let activeMixTracks = null, activeMixLabel = "";
let currentSong = null, activeQueue = [], isShuffle = false, repeatMode = 0, lastVolume = 0.8;
let loopA = null, loopB = null, karaokeOn = false, sleepMinutes = 0, sleepRemaining = 0, tapTimes = [];
const speeds = [1.0, 1.25, 1.5, 2.0, 0.75]; let speedIdx = 0;
const vizModes = ["BARS", "MIRROR", "ORBIT"]; let vizIdx = 0;
let sessionSeconds = 0, countedCurrentPlay = false;

const WAVE_BARS = 58, waveformEl = document.getElementById("waveform"), audio = document.getElementById("audio");
const canvas = document.getElementById("visualizer"), ctx = canvas.getContext("2d"), disc = document.getElementById("vinyl-disc");
let audioCtx = null, analyser = null, bassFilter = null, midFilter = null, trebleFilter = null, dataArray = null, toastTimer = null;

function showToast(msg) { const t = document.getElementById("toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2000); }
function stripExt(n) { return n.replace(/\.[^/.]+$/, ""); }
function fmt(s) { return isNaN(s) ? "0:00" : `${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,"0")}`; }
function openModal(id) { document.getElementById(id).classList.add("open"); }
function closeModal(id) { document.getElementById(id).classList.remove("open"); }
function savePlaylists() { localStorage.setItem("doomplay_playlists", JSON.stringify(playlists)); }

function buildWaveform(seed = 1) {
    waveformEl.innerHTML = "";
    for (let i = 0; i < WAVE_BARS; i++) {
        const b = document.createElement("div"); b.className = "wave-bar";
        b.style.height = `${Math.round(20 + Math.abs(Math.sin((i + seed * 3) * 0.42) * Math.cos(i * 0.19)) * 80)}%`;
        waveformEl.appendChild(b);
    }
}
buildWaveform(1);

function initAudio() {
    if (audioCtx) return;
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    audioCtx = new AC();
    analyser = audioCtx.createAnalyser(); analyser.fftSize = 128;
    bassFilter = audioCtx.createBiquadFilter(); bassFilter.type = "lowshelf"; bassFilter.frequency.value = 60;
    midFilter = audioCtx.createBiquadFilter(); midFilter.type = "peaking"; midFilter.frequency.value = 1000; midFilter.Q.value = 1.1;
    trebleFilter = audioCtx.createBiquadFilter(); trebleFilter.type = "highshelf"; trebleFilter.frequency.value = 6000;
    const src = audioCtx.createMediaElementSource(audio);
    src.connect(bassFilter); bassFilter.connect(midFilter); midFilter.connect(trebleFilter); trebleFilter.connect(analyser); analyser.connect(audioCtx.destination);
    applyEq(); dataArray = new Uint8Array(analyser.frequencyBinCount); drawVisualizer();
}

function applyEq() {
    const midAdj = eqState.mid + (karaokeOn ? -12 : 0);
    if (bassFilter) bassFilter.gain.value = eqState.bass;
    if (midFilter) midFilter.gain.value = midAdj;
    if (trebleFilter) trebleFilter.gain.value = eqState.treble;
    localStorage.setItem("doomplay_eq", JSON.stringify(eqState));
    document.getElementById("eq-btn").textContent = `EQ: ${eqState.preset}`;
    document.getElementById("eq-bass").value = eqState.bass;
    document.getElementById("eq-mid").value = eqState.mid;
    document.getElementById("eq-treble").value = eqState.treble;
    document.getElementById("eq-bass-val").textContent = `${eqState.bass} dB`;
    document.getElementById("eq-mid-val").textContent = `${eqState.mid} dB`;
    document.getElementById("eq-treble-val").textContent = `${eqState.treble} dB`;
    renderPresets();
}

function onEqSlider() {
    initAudio();
    eqState = {
        preset: "Custom",
        bass: parseFloat(document.getElementById("eq-bass").value),
        mid: parseFloat(document.getElementById("eq-mid").value),
        treble: parseFloat(document.getElementById("eq-treble").value)
    };
    applyEq();
}

function renderPresets() {
    document.getElementById("preset-row").innerHTML = EQ_PRESETS.map(p =>
        `<button class="chip-btn ${eqState.preset === p.name ? "active" : ""}" onclick="setPreset('${p.name}')">${p.name}</button>`
    ).join("");
}
function setPreset(name) {
    initAudio();
    const p = EQ_PRESETS.find(x => x.name === name); if (!p) return;
    eqState = { preset: p.name, bass: p.bass, mid: p.mid, treble: p.treble };
    applyEq(); showToast(`EQ: ${p.name}`);
}
function openEqModal() { renderPresets(); applyEq(); openModal("eq-modal"); }

function toggleKaraoke() {
    initAudio(); karaokeOn = !karaokeOn; applyEq();
    document.getElementById("karaoke-chip").classList.toggle("active", karaokeOn);
    showToast(karaokeOn ? "Vocal Cut ON" : "Vocal Cut OFF");
}

function tapTempo() {
    const now = performance.now();
    tapTimes = tapTimes.filter(t => now - t < 3000);
    tapTimes.push(now);
    if (tapTimes.length >= 2) {
        const avg = (tapTimes[tapTimes.length - 1] - tapTimes[0]) / (tapTimes.length - 1);
        const bpm = Math.round(60000 / avg);
        document.getElementById("tap-btn").textContent = `BPM: ${bpm}`;
        showToast(`Tempo locked: ${bpm} BPM`);
    }
}

function cycleSleepTimer() {
    const steps = [0, 15, 30, 60];
    sleepMinutes = steps[(steps.indexOf(sleepMinutes) + 1) % steps.length];
    sleepRemaining = sleepMinutes * 60;
    const btn = document.getElementById("sleep-btn");
    btn.textContent = sleepMinutes ? `⏱ ${sleepMinutes}m` : "⏱ Off";
    btn.classList.toggle("active", sleepMinutes > 0);
    showToast(sleepMinutes ? `Sleep timer: ${sleepMinutes} min` : "Sleep timer off");
}

function exportBackup() {
    const blob = new Blob([JSON.stringify({ favorites: [...favorites], vibes, notes, playCounts, playlists, eqState }, null, 2)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "doom-play-backup.json"; a.click();
    showToast("Backup exported");
}
function importBackup(e) {
    const f = e.target.files[0]; if (!f) return;
    const r = new FileReader();
    r.onload = () => {
        try {
            const d = JSON.parse(r.result);
            if (Array.isArray(d.favorites)) { favorites = new Set(d.favorites); localStorage.setItem("waveplay_favs", JSON.stringify([...favorites])); }
            if (d.vibes) { vibes = d.vibes; localStorage.setItem("doomplay_vibes", JSON.stringify(vibes)); }
            if (d.notes) { notes = d.notes; localStorage.setItem("doomplay_notes", JSON.stringify(notes)); }
            if (d.playCounts) { playCounts = d.playCounts; localStorage.setItem("doomplay_plays", JSON.stringify(playCounts)); }
            if (d.playlists) { playlists = d.playlists; savePlaylists(); }
            if (d.eqState) { eqState = d.eqState; applyEq(); }
            renderPlaylistBar(); renderSongs(); showToast("Backup restored");
        } catch { showToast("Invalid backup JSON"); }
    };
    r.readAsText(f);
}

// Offline AI-style Smart DJ
function aiTrackRows(items) {
    if (!items || !items.length) {
        return '<div style="padding:8px 0">No matching tracks found for this mix yet. Click Auto-Tag Vibes or add a studio note.</div>';
    }
    return '<div class="ai-track-list">' + items.map((x,i)=>`
        <div class="ai-track" role="button" tabindex="0"
             onclick="playSongByName(${JSON.stringify(x.filename)})"
             onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();playSongByName(${JSON.stringify(x.filename)})}">
            <span>${i+1}. ${escapeHtml(x.title || stripExt(x.filename))}</span>
            <small>${Math.round(x.score || 0)}% match ▶ Play</small>
        </div>`).join('') + '</div>';
}
function escapeHtml(v) {
    return String(v).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
async function requestDJ(path, body={}) {
    if (!Array.isArray(allSongs) || allSongs.length === 0) {
        const libraryResponse = await fetch('/api/songs');
        if (!libraryResponse.ok) throw new Error('Could not load your music library. Refresh the page and try again.');
        allSongs = await libraryResponse.json();
        renderSongs();
    }
    if (!allSongs.length) throw new Error('Your music library is empty. Put MP3, WAV, M4A, OGG or FLAC files in the music folder first.');
    const res = await fetch(path, {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({
            songs:allSongs, favorites:[...favorites], vibes, playCounts, notes,
            currentSong, ...body
        })
    });
    let data = {};
    try { data = await res.json(); } catch (_) {}
    if (!res.ok) throw new Error(data.error || `Smart DJ request failed (${res.status}).`);
    return data;
}
function clearMixFilter() {
    activeMixTracks = null;
    activeMixLabel = "";
    document.querySelectorAll('#ai-moods .ai-mood').forEach(b => b.classList.remove('selected'));
    document.getElementById('clear-mix-btn').style.display = 'none';
    renderSongs(); updateSessionMeta();
    showToast('Showing all tracks');
}
function showDJResults(data, label) {
    const tracks = Array.isArray(data.tracks) ? data.tracks : [];
    const box = document.getElementById('ai-result');
    const replyLine = data.reply ? `<div style="margin-bottom:6px;color:var(--text-main)">${escapeHtml(data.reply)}</div>` : '';
    box.innerHTML = `<b>${escapeHtml(data.title || label)}</b>${replyLine}${escapeHtml(data.explanation || '')}${aiTrackRows(tracks)}`;
    const validTracks = tracks.map(x => x.filename).filter(name => allSongs.includes(name));
    if (validTracks.length) {
        activeMixTracks = validTracks;
        activeMixLabel = data.title || label;
        activeQueue = [...validTracks];
        document.getElementById('clear-mix-btn').style.display = '';
        renderSongs(); updateSessionMeta();
        showToast(`${validTracks.length} matching tracks in ${activeMixLabel}`);
    } else {
        activeMixTracks = [];
        activeMixLabel = data.title || label;
        document.getElementById('clear-mix-btn').style.display = '';
        renderSongs(); updateSessionMeta();
        showToast('No tracks matched this mix yet');
    }
    if (data.eq && data.eq.name) {
        setPreset(data.eq.name);
    }
}
async function makeMoodMix(mood, button) {
    document.querySelectorAll('#ai-moods .ai-mood').forEach(b => {
        b.classList.remove('selected');
        b.disabled = false;
    });
    if (button) { button.classList.add('selected'); button.disabled = true; }
    const box = document.getElementById('ai-result');
    box.textContent = `Building your ${mood} mix from your local songs...`;
    try {
        const data = await requestDJ('/api/ai/mood', {mood});
        showDJResults(data, `${mood} mix`);
    } catch (e) {
        box.textContent = e.message || 'Could not build this mix. Please try again.';
    } finally {
        if (button) button.disabled = false;
    }
}
async function askDJPrompt() {
    const input = document.getElementById('ai-prompt');
    const prompt = input.value.trim();
    if (!prompt) { showToast('Type a mood or session prompt first'); return; }
    const box = document.getElementById('ai-result');
    box.textContent = `Thinking through "${prompt}"...`;
    try {
        const data = await requestDJ('/api/ai/chat', {prompt});
        showDJResults(data, `DJ: ${prompt}`);
    } catch (e) {
        box.textContent = e.message || 'Could not build a prompt mix.';
    }
}
async function autoTagVibes() {
    const box = document.getElementById('ai-result');
    box.textContent = 'Auto-tagging untagged tracks from names, notes, and play counts...';
    try {
        const data = await requestDJ('/api/ai/autotag');
        const tags = data.tags || {};
        let added = 0;
        Object.entries(tags).forEach(([song, vibe]) => {
            if (!vibes[song]) { vibes[song] = vibe; added++; }
        });
        localStorage.setItem("doomplay_vibes", JSON.stringify(vibes));
        syncDeck();
        box.innerHTML = `<b>Auto-Tag Complete</b><br>Tagged <b>${added}</b> untagged track(s) across 🔥 Hype, 🌙 Chill, and ⚡ Focus.`;
        showToast(`Auto-tagged ${added} tracks`);
    } catch (e) {
        box.textContent = e.message || 'Auto-tagging failed.';
    }
}
async function getPersonalPicks() {
    const box = document.getElementById('ai-result');
    box.textContent = 'Finding tracks that match your listening habits...';
    try {
        const data = await requestDJ('/api/ai/recommend');
        showDJResults(data, 'Made for me');
    } catch (e) {
        box.textContent = e.message || 'Could not find your personal picks. Please try again.';
    }
}
async function findSimilarSongs() {
    const box = document.getElementById('ai-result');
    if (!currentSong) {
        box.textContent = 'Play a song first. Then click Find similar songs to use it as the reference track.';
        return;
    }
    box.textContent = `Finding songs similar to ${stripExt(currentSong)}...`;
    try {
        const data = await requestDJ('/api/ai/similar', {reference:currentSong});
        showDJResults(data, 'Similar songs');
    } catch (e) {
        box.textContent = e.message || 'Could not find similar songs. Please try again.';
    }
}

// Themes & Visualizer
document.querySelectorAll(".theme-dot").forEach(dot => dot.addEventListener("click", (e) => {
    document.body.dataset.theme = dot.dataset.theme;
    document.querySelectorAll(".theme-dot").forEach(d => d.classList.toggle("active", d === dot));
    localStorage.setItem("waveplay_theme", dot.dataset.theme);
    const r = e.target.getBoundingClientRect(), fl = document.getElementById("theme-flash");
    fl.style.setProperty("--fx", `${r.left + r.width/2}px`); fl.style.setProperty("--fy", `${r.top + r.height/2}px`);
    fl.classList.add("active"); setTimeout(() => fl.classList.remove("active"), 420);
    showToast(`Theme: ${dot.dataset.label}`);
}));
const savedTheme = localStorage.getItem("waveplay_theme");
if (savedTheme) { document.body.dataset.theme = savedTheme; document.querySelectorAll(".theme-dot").forEach(d => d.classList.toggle("active", d.dataset.theme === savedTheme)); }

function cycleVizMode() { vizIdx = (vizIdx + 1) % vizModes.length; document.getElementById("viz-mode-btn").textContent = `VIZ: ${vizModes[vizIdx]}`; }
function updateSoundDNA() {
    if (!dataArray) return;
    const bands=[dataArray.slice(0,6),dataArray.slice(6,20),dataArray.slice(20,48)];
    const ids=['bass','mid','high'];
    bands.forEach((band,i)=>{
        const avg=band.length?band.reduce((a,b)=>a+b,0)/band.length:0;
        const value=Math.round(avg/255*100);
        const fill=document.getElementById('dna-'+ids[i]);
        const label=document.getElementById('dna-'+ids[i]+'-value');
        if(fill) fill.style.width=value+'%';
        if(label) label.textContent=value+'%';
    });
    const title=document.getElementById('dna-current');
    if(title) title.textContent=audio.paused?'Paused • '+(currentSong?stripExt(currentSong):'No track playing'):'LIVE • '+(currentSong?stripExt(currentSong):'Playing');
}
function drawVisualizer() {
    requestAnimationFrame(drawVisualizer); ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!analyser) return; analyser.getByteFrequencyData(dataArray);
    updateSoundDNA();
    const c1 = getComputedStyle(document.body).getPropertyValue("--accent").trim(), c2 = getComputedStyle(document.body).getPropertyValue("--accent-2").trim();
    let sum = 0; for (let i = 0; i < dataArray.length; i++) sum += dataArray[i];
    document.getElementById("energy-pill").textContent = `PWR ${audio.paused ? 0 : Math.min(100, Math.round((sum / (dataArray.length * 165)) * 100))}%`;
    const mode = vizModes[vizIdx];
    if (mode === "BARS") {
        const bars = 34, gap = 5, w = (canvas.width - gap * (bars - 1)) / bars;
        const grad = ctx.createLinearGradient(0, 0, 0, canvas.height); grad.addColorStop(0, c2); grad.addColorStop(1, c1);
        for (let i = 0; i < bars; i++) { const h = Math.max(3, ((dataArray[i] || 0) / 255) * (canvas.height / 2 - 8)); ctx.fillStyle = audio.paused ? "rgba(154,162,184,0.22)" : grad; ctx.beginPath(); ctx.roundRect(i * (w + gap), canvas.height / 2 - h, w, h * 2, 4); ctx.fill(); }
    } else if (mode === "MIRROR") {
        ctx.strokeStyle = c2; ctx.lineWidth = 2.5; ctx.beginPath();
        for (let i = 0; i < 48; i++) { const x = (i / 47) * canvas.width, y = canvas.height / 2 + Math.sin(i * 0.45 + performance.now() * 0.004) * (((dataArray[i] || 0) / 255) * 48); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
        ctx.stroke();
    } else {
        ctx.strokeStyle = c1; ctx.lineWidth = 2; ctx.beginPath();
        for (let i = 0; i <= 36; i++) { const a = (i / 36) * Math.PI * 2, r = 22 + ((dataArray[i % 24] || 0) / 255) * 40, x = canvas.width/2 + Math.cos(a)*r*2.2, y = canvas.height/2 + Math.sin(a)*r; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
        ctx.stroke();
    }
}

// Library & Playback
async function loadSongs() {
    const res = await fetch("/api/songs"); allSongs = await res.json();
    document.getElementById("lib-count").textContent = `${allSongs.length} local tracks`;
    allSongs.forEach(s => { const p = new Audio(`/music/${encodeURIComponent(s)}`); p.preload = "metadata"; p.onloadedmetadata = () => { durations[s] = fmt(p.duration); renderSongs(); }; });
    renderPlaylistBar(); renderSongs(); updateSessionMeta();
}
function getBaseList() {
    let base = allSongs;
    if (activeTab === "fav") base = allSongs.filter(s => favorites.has(s));
    else if (activeTab === "playlist" && activePlaylist) base = (playlists[activePlaylist] || []).filter(s => allSongs.includes(s));
    if (Array.isArray(activeMixTracks)) {
        const mixSet = new Set(activeMixTracks);
        base = base.filter(s => mixSet.has(s));
    }
    return base;
}
function getFilteredList() {
    const q = document.getElementById("search").value.trim().toLowerCase();
    const list = getBaseList().filter(s => s.toLowerCase().includes(q));
    const sort = document.getElementById("sort-select").value;
    if (sort === "plays") return [...list].sort((a, b) => (playCounts[b] || 0) - (playCounts[a] || 0));
    if (sort === "favs") return [...list].sort((a, b) => (favorites.has(b) ? 1 : 0) - (favorites.has(a) ? 1 : 0));
    return list;
}
function renderSongs() {
    const list = getFilteredList(), box = document.getElementById("song-list");
    if (!list.length) {
        const hasLibrary = allSongs.length > 0;
        const msg = Array.isArray(activeMixTracks)
            ? `No tracks matched <b>${escapeHtml(activeMixLabel || "this mix")}</b>. Click <b>Auto-Tag Vibes</b> or <b>Show all tracks</b>.`
            : (hasLibrary ? "Try another search or switch to All Tracks." : "Add your MP3, WAV, M4A, OGG or FLAC files to the <b>music</b> folder beside app.py, then refresh this page.");
        box.innerHTML = `<div style="margin:24px 12px;padding:22px 16px;border:1px dashed var(--border);border-radius:14px;color:var(--text-muted);text-align:center;line-height:1.7">
            <strong style="display:block;color:var(--text-main);margin-bottom:6px">${hasLibrary ? "No matching songs" : "Your music library is empty"}</strong>
            ${msg}
        </div>`;
        return;
    }
    box.innerHTML = list.map((song, i) => {
        const idx = allSongs.indexOf(song), isActive = song === currentSong, isFav = favorites.has(song), pc = playCounts[song] || 0;
        return `<div class="song-row ${isActive ? "active" : ""}" onclick="playSongByName(allSongs[${idx}])">
            <div>${isActive ? `<div class="eq ${audio.paused ? "paused" : ""}"><span></span><span></span><span></span></div>` : i + 1}</div>
            <div class="song-title">${stripExt(song)}</div>
            <div class="dur-col">${durations[song] || "—"}</div>
            <div class="row-actions" onclick="event.stopPropagation()">
                ${pc ? `<span class="play-count-tag">${pc}×</span>` : ""}
                <button class="action-icon-btn fav-btn ${isFav ? "faved" : ""}" onclick="toggleFavorite(allSongs[${idx}])">♥</button>
                <button class="action-icon-btn" onclick="openPicker(allSongs[${idx}])">+</button>
            </div>
        </div>`;
    }).join("");
}

function renderPlaylistBar() {
    const names = Object.keys(playlists);
    document.getElementById("playlist-bar").innerHTML = names.map(name => `<div class="pl-pill ${activeTab==="playlist"&&activePlaylist===name?"active":""}" onclick="selectPlaylist('${name.replace(/'/g,"\\'")}')">${name} <span class="pl-mini-btn" onclick="event.stopPropagation();renamePl('${name.replace(/'/g,"\\'")}')">✎</span><span class="pl-mini-btn" onclick="event.stopPropagation();deletePl('${name.replace(/'/g,"\\'")}')">×</span></div>`).join("");
}
function selectPlaylist(name) { activeTab = "playlist"; activePlaylist = name; document.getElementById("tab-all").classList.remove("active"); document.getElementById("tab-fav").classList.remove("active"); renderPlaylistBar(); renderSongs(); updateSessionMeta(); }
function setTab(tab) { activeTab = tab; activePlaylist = null; document.getElementById("tab-all").classList.toggle("active", tab==="all"); document.getElementById("tab-fav").classList.toggle("active", tab==="fav"); renderPlaylistBar(); renderSongs(); updateSessionMeta(); }
function openCreatePlaylistModal() { renamingPlaylist = null; document.getElementById("new-pl-name").value = ""; openModal("create-pl-modal"); }
function renamePl(name) { renamingPlaylist = name; document.getElementById("new-pl-name").value = name; openModal("create-pl-modal"); }
function submitPlaylistModal() {
    const name = document.getElementById("new-pl-name").value.trim(); if (!name) return;
    if (renamingPlaylist) { playlists[name] = playlists[renamingPlaylist]; delete playlists[renamingPlaylist]; if (activePlaylist === renamingPlaylist) activePlaylist = name; }
    else playlists[name] = playlists[name] || [];
    savePlaylists(); closeModal("create-pl-modal"); renderPlaylistBar(); renderSongs();
}
function deletePl(name) { delete playlists[name]; if (activePlaylist === name) setTab("all"); else renderPlaylistBar(); savePlaylists(); }
function openPicker(song) { pickerSong = song; document.getElementById("picker-song-name").textContent = stripExt(song); document.getElementById("picker-list").innerHTML = Object.keys(playlists).map(n => `<div class="picker-item ${(playlists[n]||[]).includes(song)?"in-pl":""}" onclick="toggleInPl('${n.replace(/'/g,"\\'")}')"><span>${n}</span><span>${(playlists[n]||[]).includes(song)?"✓ Added":"+ Add"}</span></div>`).join(""); openModal("picker-modal"); }
function openPickerForCurrent() { if (currentSong) openPicker(currentSong); }
function toggleInPl(n) { const a = playlists[n] || [], i = a.indexOf(pickerSong); if (i === -1) a.push(pickerSong); else a.splice(i, 1); playlists[n] = a; savePlaylists(); openPicker(pickerSong); renderPlaylistBar(); }
function toggleFavorite(song) { favorites.has(song) ? favorites.delete(song) : favorites.add(song); localStorage.setItem("waveplay_favs", JSON.stringify([...favorites])); renderSongs(); syncDeck(); }
function favoriteCurrent() { if (currentSong) toggleFavorite(currentSong); }
function openNoteModal() { if (!currentSong) return; document.getElementById("note-song-name").textContent = stripExt(currentSong); document.getElementById("note-input").value = notes[currentSong] || ""; openModal("note-modal"); }
function saveTrackNote() { notes[currentSong] = document.getElementById("note-input").value.trim(); localStorage.setItem("doomplay_notes", JSON.stringify(notes)); closeModal("note-modal"); syncDeck(); }
function clearTrackNote() { delete notes[currentSong]; localStorage.setItem("doomplay_notes", JSON.stringify(notes)); closeModal("note-modal"); syncDeck(); }
function openQueueModal() { const q = activeQueue.length ? activeQueue : getBaseList(); document.getElementById("queue-list").innerHTML = q.map((s,i)=>`<div class="picker-item ${s===currentSong?"in-pl":""}" onclick="playSongByName(allSongs[${allSongs.indexOf(s)}]);closeModal('queue-modal')"><span>${i+1}. ${stripExt(s)}</span><span>${s===currentSong?"▶":""}</span></div>`).join(""); openModal("queue-modal"); }
function surpriseSpin() { const l = getFilteredList(); if (l.length) playSongByName(l[Math.floor(Math.random()*l.length)]); }

async function playSongByName(filename) {
    initAudio(); if (audioCtx && audioCtx.state === "suspended") await audioCtx.resume();
    currentSong = filename; countedCurrentPlay = false; activeQueue = [...getFilteredList()];
    audio.src = `/music/${encodeURIComponent(filename)}`; audio.playbackRate = speeds[speedIdx];
    document.getElementById("deck-title").textContent = stripExt(filename); document.getElementById("mini-title").textContent = stripExt(filename);
    buildWaveform(allSongs.indexOf(filename) + 2); syncDeck(); await audio.play().catch(() => {});
}
function togglePlay() { if (!currentSong && allSongs.length) return playSongByName(allSongs[0]); initAudio(); audio.paused ? audio.play().catch(()=>{}) : audio.pause(); }
function nextSong() { const q = activeQueue.length ? activeQueue : allSongs; if (!q.length) return; playSongByName(q[isShuffle ? Math.floor(Math.random()*q.length) : (q.indexOf(currentSong)+1)%q.length]); }
function prevSong() { const q = activeQueue.length ? activeQueue : allSongs; if (!q.length) return; playSongByName(q[(q.indexOf(currentSong)-1+q.length)%q.length]); }
function cycleSpeed() { speedIdx = (speedIdx+1)%speeds.length; audio.playbackRate = speeds[speedIdx]; document.getElementById("speed-btn").textContent = `${speeds[speedIdx]}x`; }
function setLoopPoint(p) { if (!audio.duration) return; if (p==="A") loopA = loopA===null?audio.currentTime:null; else loopB = loopB===null?audio.currentTime:null; document.getElementById("loop-a-btn").classList.toggle("active", loopA!==null); document.getElementById("loop-b-btn").classList.toggle("active", loopB!==null); }
function toggleShuffle() { isShuffle = !isShuffle; document.getElementById("shuffle-btn").classList.toggle("active-toggle", isShuffle); }
function toggleRepeat() { repeatMode = (repeatMode+1)%3; audio.loop = repeatMode===2; document.getElementById("repeat-btn").classList.toggle("active-toggle", repeatMode>0); }
function seekWaveform(e) { if (!audio.duration) return; const r = waveformEl.getBoundingClientRect(); audio.currentTime = ((e.clientX-r.left)/r.width)*audio.duration; }

let discScrubbing = false, lastDiscAngle = 0, discRotation = 0;
function getDiscPointerAngle(e) {
    const r = disc.getBoundingClientRect();
    return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) * 180 / Math.PI;
}
disc.addEventListener("pointerdown", (e) => {
    if (!currentSong || !Number.isFinite(audio.duration) || audio.duration <= 0) {
        showToast("Play a track first, then drag the disc to scrub");
        return;
    }
    e.preventDefault();
    discScrubbing = true;
    lastDiscAngle = getDiscPointerAngle(e);
    disc.classList.add("dragging");
    disc.setPointerCapture(e.pointerId);
});
disc.addEventListener("pointermove", (e) => {
    if (!discScrubbing || !audio.duration) return;
    const angle = getDiscPointerAngle(e);
    let delta = angle - lastDiscAngle;
    if (delta > 180) delta -= 360;
    if (delta < -180) delta += 360;
    lastDiscAngle = angle;
    discRotation += delta;
    audio.currentTime = Math.max(0, Math.min(audio.duration, audio.currentTime + (delta / 360) * audio.duration));
    disc.style.transform = `rotate(${discRotation}deg)`;
});
function stopDiscScrub(e) {
    if (!discScrubbing) return;
    discScrubbing = false;
    disc.classList.remove("dragging");
    if (e && disc.hasPointerCapture && disc.hasPointerCapture(e.pointerId)) disc.releasePointerCapture(e.pointerId);
    disc.style.transform = "";
}
disc.addEventListener("pointerup", stopDiscScrub);
disc.addEventListener("pointercancel", stopDiscScrub);
disc.addEventListener("lostpointercapture", () => { discScrubbing = false; disc.classList.remove("dragging"); disc.style.transform = ""; });
function changeVolume() { audio.volume = parseFloat(document.getElementById("volume-bar").value); }
function toggleMute() { audio.muted = !audio.muted; }

function syncDeck() {
    const playing = !audio.paused && !audio.ended;
    disc.classList.toggle("spinning", playing); document.getElementById("mini-disc").classList.toggle("spinning", playing);
    document.getElementById("tonearm").classList.toggle("engaged", playing); document.getElementById("play-btn").textContent = playing ? "❚❚" : "▶";
    document.getElementById("status-pill").classList.toggle("live", playing); document.getElementById("status-text").textContent = playing ? "Playing" : "Standby";
    const isFav = currentSong && favorites.has(currentSong);
    document.getElementById("deck-fav-btn").classList.toggle("active", !!isFav); document.getElementById("deck-fav-btn").textContent = isFav ? "♥ Saved" : "♥ Save";
    document.getElementById("deck-note-btn").textContent = currentSong && notes[currentSong] ? `✎ ${notes[currentSong]}` : "✎ Add a studio note or cue for this track...";
    document.querySelectorAll(".vibe-btn").forEach(b => b.classList.toggle("active", currentSong && vibes[currentSong] === b.dataset.vibe));
}
document.getElementById("vibe-row").addEventListener("click", (e) => { const b = e.target.closest(".vibe-btn"); if (!b || !currentSong) return; vibes[currentSong] = vibes[currentSong] === b.dataset.vibe ? "" : b.dataset.vibe; localStorage.setItem("doomplay_vibes", JSON.stringify(vibes)); syncDeck(); });
function updateSessionMeta() {
    const mixSuffix = Array.isArray(activeMixTracks) ? ` • Mix: ${activeMixLabel || "Active"}` : "";
    document.getElementById("session-meta").textContent = `${getBaseList().length} tracks • Session ${fmt(sessionSeconds)}${mixSuffix}`;
}

setInterval(() => {
    if (!audio.paused && !audio.ended) {
        sessionSeconds++; updateSessionMeta();
        if (!countedCurrentPlay && currentSong && audio.currentTime >= 6) { countedCurrentPlay = true; playCounts[currentSong] = (playCounts[currentSong]||0)+1; localStorage.setItem("doomplay_plays", JSON.stringify(playCounts)); renderSongs(); }
        if (sleepRemaining > 0) { sleepRemaining--; if (sleepRemaining === 0) { audio.pause(); sleepMinutes = 0; document.getElementById("sleep-btn").textContent = "⏱ Off"; showToast("Sleep timer paused playback"); } }
    }
}, 1000);

audio.addEventListener("play", () => { syncDeck(); renderSongs(); });
audio.addEventListener("pause", () => { syncDeck(); renderSongs(); });
audio.addEventListener("ended", () => { if (repeatMode !== 2) nextSong(); });
audio.addEventListener("timeupdate", () => {
    if (!audio.duration) return;
    if (loopA !== null && loopB !== null && audio.currentTime >= loopB) audio.currentTime = loopA;
    const bars = waveformEl.children, active = Math.floor((audio.currentTime / audio.duration) * bars.length);
    for (let i = 0; i < bars.length; i++) bars[i].classList.toggle("played", i <= active);
    document.getElementById("current-time").textContent = fmt(audio.currentTime); document.getElementById("duration").textContent = fmt(audio.duration);
});
document.querySelectorAll(".modal-backdrop").forEach(bd => bd.addEventListener("click", (e) => { if (e.target === bd) bd.classList.remove("open"); }));
document.addEventListener("keydown", (e) => {
    if (["INPUT","SELECT"].includes(e.target.tagName)) return;
    if (e.code === "Space") { e.preventDefault(); togglePlay(); }
    else if (e.key === "/") { e.preventDefault(); document.getElementById("search").focus(); }
    else if (e.key.toLowerCase() === "n") nextSong(); else if (e.key.toLowerCase() === "p") prevSong();
    else if (e.key.toLowerCase() === "f") favoriteCurrent(); else if (e.key.toLowerCase() === "m") toggleMute();
});

applyEq(); loadSongs();
</script>
</body>
</html>
"""


# --- API-free Smart DJ engine -------------------------------------------------
MOOD_TERMS = {
    "happy": {
        "terms": ["happy", "sun", "summer", "party", "love", "dance", "fun", "smile", "pop", "feel good", "bhangra", "jatt", "vibe"],
        "eq": "Air",
        "desc": "bright, upbeat and feel-good tracks",
    },
    "chill": {
        "terms": ["chill", "lofi", "slow", "acoustic", "relax", "calm", "ambient", "night", "soft", "rain", "sukoon", "raat"],
        "eq": "Flat",
        "desc": "calm, mellow and laid-back tracks",
    },
    "focus": {
        "terms": ["focus", "study", "instrumental", "piano", "classical", "ambient", "coding", "work", "lofi", "deep", "beats"],
        "eq": "Vocal",
        "desc": "low-distraction tracks for concentration",
    },
    "energetic": {
        "terms": ["rock", "metal", "edm", "workout", "gym", "dance", "remix", "bass", "energy", "hype", "fast", "bars", "boom", "drill"],
        "eq": "Doom",
        "desc": "high-energy tracks to lift your pace",
    },
    "sad": {
        "terms": ["sad", "heartbreak", "alone", "pain", "miss", "cry", "blue", "slow", "acoustic", "emotional", "dard"],
        "eq": "Vocal",
        "desc": "softer, emotional tracks",
    },
}

def _dj_context(data):
    songs = data.get("songs", [])
    if not isinstance(songs, list):
        songs = []
    songs = [
        os.path.basename(str(x))
        for x in songs
        if isinstance(x, str) and os.path.splitext(x)[1].lower() in ALLOWED_EXTENSIONS
    ]
    favorites = set(x for x in data.get("favorites", []) if isinstance(x, str))
    vibes = data.get("vibes", {}) if isinstance(data.get("vibes", {}), dict) else {}
    plays = data.get("playCounts", {}) if isinstance(data.get("playCounts", {}), dict) else {}
    notes = data.get("notes", {}) if isinstance(data.get("notes", {}), dict) else {}
    return songs, favorites, vibes, plays, notes

def _dj_score(song, mood, favorites, vibes, plays, notes, current):
    name = os.path.splitext(song)[0].lower()
    profile = MOOD_TERMS.get(mood, MOOD_TERMS["chill"])
    score = 0
    matched = False

    hits = sum(1 for term in profile["terms"] if term in name)
    if hits:
        matched = True
        score += min(65, hits * 25)

    vibe = str(vibes.get(song, "")).lower()
    wanted = {
        "happy": ("🔥", "hype"),
        "energetic": ("🔥", "hype"),
        "chill": ("🌙", "chill"),
        "focus": ("⚡", "focus"),
        "sad": ("🌙", "chill"),
    }.get(mood, ())
    if any(token in vibe for token in wanted):
        matched = True
        score += 40

    note = str(notes.get(song, "")).lower()
    if any(t in note for t in profile["terms"]) or mood in note:
        matched = True
        score += 25

    if not matched:
        return 0

    if song in favorites:
        score += 8
    score += min(10, int(plays.get(song, 0) or 0) * 2)
    if song == current:
        score -= 15
    return max(10, min(99, score))

def _dj_rank(data, mood="chill", limit=8):
    songs, favorites, vibes, plays, notes = _dj_context(data)
    current = data.get("currentSong")
    scored = [
        (song, _dj_score(song, mood, favorites, vibes, plays, notes, current))
        for song in songs
    ]
    matched = [(s, sc) for s, sc in scored if sc > 0]
    matched.sort(key=lambda item: (item[1], int(plays.get(item[0], 0) or 0)), reverse=True)
    return [
        {"filename": s, "title": os.path.splitext(s)[0], "score": sc}
        for s, sc in matched[:limit]
    ]

def _infer_vibe(song, notes, plays):
    name = os.path.splitext(song)[0].lower()
    note = str(notes.get(song, "")).lower()
    text = f"{name} {note}"
    scores = {"🔥": 0, "🌙": 0, "⚡": 0}
    for term in MOOD_TERMS["energetic"]["terms"] + MOOD_TERMS["happy"]["terms"]:
        if term in text:
            scores["🔥"] += 2
    for term in MOOD_TERMS["chill"]["terms"] + MOOD_TERMS["sad"]["terms"]:
        if term in text:
            scores["🌙"] += 2
    for term in MOOD_TERMS["focus"]["terms"]:
        if term in text:
            scores["⚡"] += 2
    if max(scores.values()) == 0:
        return "🔥" if int(plays.get(song, 0) or 0) >= 3 else "🌙"
    return max(scores, key=scores.get)

@app.route("/api/ai/autotag", methods=["POST"])
def ai_autotag():
    data = request.get_json(silent=True) or {}
    songs, _, vibes, plays, notes = _dj_context(data)
    tags = {}
    for song in songs:
        if vibes.get(song):
            tags[song] = vibes[song]
        else:
            tags[song] = _infer_vibe(song, notes, plays)
    return jsonify({"tags": tags})

@app.route("/api/ai/mood", methods=["POST"])
def ai_mood_mix():
    data = request.get_json(silent=True) or {}
    mood = str(data.get("mood", "chill")).lower()
    if mood not in MOOD_TERMS:
        return jsonify({"error": "Unknown mood"}), 400
    info = MOOD_TERMS[mood]
    tracks = _dj_rank(data, mood)
    explanation = (
        f"Matched {len(tracks)} track(s) using mood keywords, saved vibes, and notes for {info['desc']}."
        if tracks
        else f"No tracks matched {mood} yet. Click Auto-Tag Vibes or add a studio note to include them in this mix."
    )
    return jsonify({
        "title": f"{mood.title()} Mix • Smart Playlist",
        "explanation": explanation,
        "tracks": tracks,
        "eq": {"name": info["eq"]},
    })

@app.route("/api/ai/recommend", methods=["POST"])
def ai_recommend():
    data = request.get_json(silent=True) or {}
    songs, favorites, vibes, plays, notes = _dj_context(data)
    if not songs:
        return jsonify({"title": "Your personal picks", "explanation": "Your local library is empty. Add a few songs first.", "tracks": []})
    counts = {"happy": 0, "chill": 0, "focus": 0, "energetic": 0, "sad": 0}
    for song in songs:
        v = str(vibes.get(song, "")).lower()
        if "hype" in v or "🔥" in v:
            counts["energetic"] += 2
        if "chill" in v or "🌙" in v:
            counts["chill"] += 2
        if "focus" in v or "⚡" in v:
            counts["focus"] += 2
        for mood, profile in MOOD_TERMS.items():
            if any(t in song.lower() for t in profile["terms"]):
                counts[mood] += 1
        if song in favorites:
            for mood, profile in MOOD_TERMS.items():
                if any(t in song.lower() for t in profile["terms"]):
                    counts[mood] += 2
    mood = max(counts, key=counts.get)
    tracks = _dj_rank(data, mood)
    if not tracks:
        fav_songs = [s for s in songs if s in favorites] or sorted(songs, key=lambda s: int(plays.get(s, 0) or 0), reverse=True)
        tracks = [{"filename": s, "title": os.path.splitext(s)[0], "score": 70} for s in fav_songs[:6]]
    return jsonify({
        "title": "Picked for your taste",
        "explanation": f"Your library currently leans {mood}. Ranked using your favorites, vibe tags, play counts, and track names.",
        "tracks": tracks,
    })

@app.route("/api/ai/similar", methods=["POST"])
def ai_similar():
    data = request.get_json(silent=True) or {}
    songs, favorites, vibes, plays, notes = _dj_context(data)
    reference = os.path.basename(str(data.get("reference", data.get("currentSong", ""))))
    if reference not in songs:
        return jsonify({"title": "Play a track first", "explanation": "Choose a song from your library so the DJ has a sound reference.", "tracks": []})
    def words(filename):
        ignored = {"official", "audio", "video", "lyrics", "lyric", "remix", "mp3", "wav", "music", "song", "the", "and", "with"}
        return {w for w in re.findall(r"[a-z0-9]+", os.path.splitext(filename)[0].lower()) if len(w) > 2 and w not in ignored}
    base = words(reference)
    ranked = []
    for song in songs:
        if song == reference:
            continue
        other = words(song)
        overlap = len(base & other)
        union = len(base | other) or 1
        score = round(100 * overlap / union)
        if vibes.get(song) and vibes.get(song) == vibes.get(reference):
            score += 45
        if song in favorites:
            score += 8
        score += min(8, int(plays.get(song, 0) or 0))
        if score > 0:
            ranked.append((min(99, score), song))
    ranked.sort(reverse=True)
    picks = [{"filename": song, "title": os.path.splitext(song)[0], "score": max(15, score)} for score, song in ranked[:6]]
    return jsonify({
        "title": "Your next-sound matches",
        "explanation": "Matched shared words, saved vibe tags, likes, and play history from your own library.",
        "tracks": picks,
    })

@app.route("/api/ai/chat", methods=["POST"])
def ai_chat():
    data = request.get_json(silent=True) or {}
    prompt = str(data.get("prompt", ""))[:300].lower()
    mood = "chill"
    if any(w in prompt for w in ["happy", "cheerful", "party", "good mood"]):
        mood = "happy"
    elif any(w in prompt for w in ["focus", "study", "coding", "work"]):
        mood = "focus"
    elif any(w in prompt for w in ["energy", "energetic", "gym", "workout", "hype", "bass"]):
        mood = "energetic"
    elif any(w in prompt for w in ["sad", "emotional", "heartbroken"]):
        mood = "sad"
    elif any(w in prompt for w in ["relax", "calm", "chill", "sleep"]):
        mood = "chill"
    info = MOOD_TERMS[mood]
    return jsonify({
        "title": f"DJ Prompt • {mood.title()} Session",
        "reply": f"Built a {mood} mix for \"{prompt}\" and tuned EQ to {info['eq']}.",
        "explanation": f"Filtered tracks matching {info['desc']}.",
        "tracks": _dj_rank(data, mood),
        "eq": {"name": info["eq"], "reason": f"A {mood} listening profile."},
    })


@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/songs")
def list_songs():
    files = [f for f in os.listdir(MUSIC_FOLDER) if os.path.isfile(os.path.join(MUSIC_FOLDER, f)) and f.lower().endswith(ALLOWED_EXTENSIONS)]
    files.sort()
    return jsonify(files)

@app.route("/music/<path:filename>")
def serve_music(filename):
    return send_from_directory(MUSIC_FOLDER, filename)

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")