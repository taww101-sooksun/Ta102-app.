import streamlit as st
import streamlit.components.v1 as components
import os
import re
import base64
import json
import urllib.parse

st.set_page_config(
    page_title="SYNAPSE - Neon Music Studio",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        #MainMenu, footer, header {visibility: hidden; display: none;}
        .stApp {
            background-color: #02030a;
            overflow: hidden;
        }
        .block-container {
            padding: 0 !important;
            margin: 0 !important;
            max-width: 100% !important;
        }
        iframe {
            display: block;
            border: none;
        }
    </style>
""", unsafe_allow_html=True)

AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".ogg", ".flac")

def get_github_raw_base(base_dir):
    git_config = os.path.join(base_dir, ".git", "config")
    git_head = os.path.join(base_dir, ".git", "HEAD")
    if not os.path.exists(git_config):
        return None
    with open(git_config, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    match = re.search(r"github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?\s", content)
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    branch = "main"
    if os.path.exists(git_head):
        with open(git_head, "r", encoding="utf-8", errors="ignore") as f:
            head = f.read().strip()
            if "refs/heads/" in head:
                branch = head.split("refs/heads/")[-1].strip()
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/"

@st.cache_data
def load_playlist():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    logo_data_uri = ""
    logo_path = os.path.join(base_dir, "logo1.jpg")
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
            logo_data_uri = f"data:image/jpeg;base64,{b64}"

    raw_base = get_github_raw_base(base_dir)
    tracks = []
    for filename in sorted(os.listdir(base_dir)):
        if filename.lower().endswith(AUDIO_EXTS):
            filepath = os.path.join(base_dir, filename)
            if os.path.isfile(filepath) and raw_base:
                encoded_name = urllib.parse.quote(filename)
                tracks.append({
                    "name": os.path.splitext(filename)[0],
                    "src": raw_base + encoded_name
                })
    return logo_data_uri, tracks

logo_uri, tracks = load_playlist()

if not tracks:
    st.error("ไม่พบไฟล์เพลง (.mp3, .wav, .m4a, .ogg) ในหน้าหลักเดียวกับไฟล์ .py ครับ")
    st.stop()

tracks_json = json.dumps(tracks, ensure_ascii=False)
track_count = len(tracks)
logo_html = f"<img src='{logo_uri}' alt='Logo'>" if logo_uri else "<div class='logo-fallback'>logo1.jpg</div>"

html_code = f"""
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    user-select: none;
    -webkit-tap-highlight-color: transparent;
  }}

  html, body {{
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #02030c;
    color: #ffffff;
  }}

  /* พื้นหลังอวกาศ + ขอบโลกเรืองแสงด้านล่าง */
  canvas#spaceBg {{
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: 0;
  }}

  .planet-horizon {{
    position: fixed;
    bottom: -24vh;
    left: 50%;
    transform: translateX(-50%);
    width: 150vw;
    height: 38vh;
    border-radius: 50%;
    background: radial-gradient(ellipse at 50% 10%, #1e40af 0%, #091336 45%, #020410 80%);
    box-shadow: 0 -10px 45px rgba(0, 220, 255, 0.55), inset 0 6px 25px rgba(120, 240, 255, 0.7);
    border-top: 2px solid rgba(150, 245, 255, 0.85);
    z-index: 1;
    pointer-events: none;
  }}

  .app-shell {{
    position: relative;
    z-index: 2;
    width: 100%;
    height: 100vh;
    max-width: 560px;
    margin: 0 auto;
    padding: 10px 12px 12px 12px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  /* 1. แถบหัวข้อ SYNAPSE + สถานะ */
  .header-row {{
    display: flex;
    justify-content: space-between;
    align-items: stretch;
    gap: 8px;
  }}

  .brand-box {{
    flex: 1.25;
    background: rgba(6, 12, 32, 0.65);
    border: 1px solid rgba(0, 240, 255, 0.55);
    box-shadow: 0 0 14px rgba(0, 240, 255, 0.25), inset 0 0 12px rgba(139, 92, 246, 0.2);
    clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
    padding: 6px 10px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}

  .brand-title {{
    font-size: 22px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 2px;
    background: linear-gradient(180deg, #ffffff 10%, #38bdf8 90%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 8px rgba(0, 240, 255, 0.7));
    line-height: 1.05;
  }}

  .brand-sub {{
    font-size: 8.5px;
    letter-spacing: 2.2px;
    color: #bae6fd;
    margin-top: 2px;
  }}

  .status-box {{
    flex: 1;
    background: rgba(6, 12, 32, 0.65);
    border: 1px solid rgba(236, 72, 153, 0.55);
    box-shadow: 0 0 14px rgba(236, 72, 153, 0.2);
    clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 10px 100%, 0 calc(100% - 10px));
    padding: 6px 8px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
    font-size: 8.5px;
    letter-spacing: 0.6px;
    color: #e2e8f0;
  }}

  .stat-line {{
    display: flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
  }}

  .dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
  }}
  .dot-green {{ background: #39ff14; box-shadow: 0 0 6px #39ff14; }}
  .dot-yellow {{ background: #facc15; box-shadow: 0 0 6px #facc15; }}
  .dot-cyan {{ background: #00f0ff; box-shadow: 0 0 6px #00f0ff; }}

  /* 2. กราฟแท่งสีรุ้งด้านบน */
  .top-viz-wrap {{
    width: 100%;
    height: 62px;
    margin: 2px 0;
  }}

  canvas#topViz {{
    width: 100%;
    height: 100%;
    display: block;
  }}

  /* 3. โซนกลาง: BASS HUD | โลโก้+วงแหวนกราฟ | TREBLE HUD */
  .center-grid {{
    display: grid;
    grid-template-columns: 1fr 1.65fr 1fr;
    align-items: center;
    gap: 6px;
    margin: 2px 0;
  }}

  .hud-card {{
    background: rgba(5, 10, 28, 0.72);
    border-radius: 12px;
    padding: 8px 6px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
  }}

  .hud-bass {{
    border: 1.5px solid #00f0ff;
    box-shadow: 0 0 14px rgba(0, 240, 255, 0.35), inset 0 0 10px rgba(0, 240, 255, 0.15);
  }}

  .hud-treble {{
    border: 1.5px solid #ec4899;
    box-shadow: 0 0 14px rgba(236, 72, 153, 0.35), inset 0 0 10px rgba(236, 72, 153, 0.15);
  }}

  .hud-label {{
    font-size: 8.5px;
    font-weight: 700;
    letter-spacing: 0.8px;
    color: #cbd5e1;
  }}

  .hud-num {{
    font-size: 28px;
    font-weight: 900;
    font-style: italic;
    line-height: 1;
    font-variant-numeric: tabular-nums;
  }}

  .hud-bass .hud-num {{
    color: #22d3ee;
    text-shadow: 0 0 12px rgba(0, 240, 255, 0.8);
  }}

  .hud-treble .hud-num {{
    color: #f472b6;
    text-shadow: 0 0 12px rgba(236, 72, 153, 0.8);
  }}

  .mini-bars {{
    display: flex;
    align-items: flex-end;
    justify-content: center;
    gap: 2px;
    height: 18px;
    width: 100%;
  }}

  .mini-bar {{
    width: 4px;
    border-radius: 2px;
    transition: height 0.06s ease;
  }}

  .hud-bass .mini-bar {{ background: #00f0ff; box-shadow: 0 0 4px #00f0ff; }}
  .hud-treble .mini-bar {{ background: #ec4899; box-shadow: 0 0 4px #ec4899; }}

  /* แกนกลางโลโก้ + กราฟวงกลม */
  .core-stage {{
    position: relative;
    width: 100%;
    aspect-ratio: 1 / 1;
    max-width: 220px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  canvas#radialViz {{
    position: absolute;
    inset: -14%;
    width: 128%;
    height: 128%;
    pointer-events: none;
  }}

  .logo-portal {{
    position: relative;
    width: 66%;
    height: 66%;
    border-radius: 50%;
    padding: 4px;
    background: conic-gradient(from 0deg, #00f0ff, #7c3aed, #ec4899, #facc15, #39ff14, #00f0ff);
    box-shadow: 0 0 24px rgba(0, 240, 255, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.05s ease-out;
  }}

  .logo-inner {{
    width: 100%;
    height: 100%;
    border-radius: 50%;
    overflow: hidden;
    background: #040714;
    border: 2.5px solid #02030c;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .logo-inner img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
  }}

  /* 4. ชื่อเพลง + เส้นคั่นนีออน */
  .track-banner {{
    border-top: 1px solid rgba(0, 240, 255, 0.45);
    border-bottom: 1px solid rgba(236, 72, 153, 0.45);
    background: linear-gradient(90deg, rgba(0,240,255,0.05), rgba(124,58,237,0.12), rgba(236,72,153,0.05));
    padding: 7px 10px;
    text-align: center;
  }}

  .track-title {{
    font-size: 16px;
    font-weight: 800;
    font-style: italic;
    color: #ffffff;
    text-shadow: 0 0 12px rgba(0, 240, 255, 0.7);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  .track-sub {{
    font-size: 9.5px;
    letter-spacing: 2px;
    color: #bae6fd;
    margin-top: 2px;
  }}

  /* 5. ปุ่มควบคุมวงกลมเรืองแสง */
  .controls {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    margin: 4px 0;
  }}

  .c-btn {{
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: rgba(8, 14, 34, 0.8);
    border: 1.5px solid rgba(0, 240, 255, 0.65);
    color: #ffffff;
    font-size: 14px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 12px rgba(0, 240, 255, 0.3);
  }}

  .c-btn.pink {{
    border-color: rgba(236, 72, 153, 0.75);
    box-shadow: 0 0 12px rgba(236, 72, 153, 0.3);
  }}

  .c-btn.active {{
    background: rgba(57, 255, 20, 0.2);
    border-color: #39ff14;
    color: #39ff14;
    box-shadow: 0 0 14px rgba(57, 255, 20, 0.6);
  }}

  .c-play {{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: rgba(6, 12, 30, 0.9);
    border: 2.5px solid #00f0ff;
    color: #ffffff;
    font-size: 22px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 20px rgba(0, 240, 255, 0.65), 0 0 10px rgba(236, 72, 153, 0.5) inset;
  }}

  /* 6. แถบเวลา */
  .seek-wrap {{
    padding: 0 4px;
  }}

  input[type="range"] {{
    -webkit-appearance: none;
    width: 100%;
    height: 5px;
    background: linear-gradient(90deg, #00f0ff, #7c3aed, #ec4899);
    border-radius: 999px;
    outline: none;
    cursor: pointer;
  }}

  input[type="range"]::-webkit-slider-thumb {{
    -webkit-appearance: none;
    width: 15px;
    height: 15px;
    border-radius: 50%;
    background: #ffffff;
    box-shadow: 0 0 12px #00f0ff, 0 0 20px #ffffff;
  }}

  .time-row {{
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #e2e8f0;
    margin-top: 4px;
    font-variant-numeric: tabular-nums;
  }}

  /* 7. แถบล่าง: สโลแกน + ปุ่ม SONG LIST / FULL SCREEN */
  .motto-bar {{
    background: rgba(6, 12, 32, 0.72);
    border: 1px solid rgba(139, 92, 246, 0.55);
    border-radius: 999px;
    padding: 5px 12px;
    text-align: center;
    font-size: 10px;
    font-style: italic;
    color: #e0f2fe;
    letter-spacing: 0.6px;
  }}

  .footer-btns {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }}

  .f-btn {{
    background: rgba(6, 14, 36, 0.85);
    border: 1.5px solid #00f0ff;
    color: #ffffff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 8px 14px;
    border-radius: 999px;
    cursor: pointer;
    box-shadow: 0 0 12px rgba(0, 240, 255, 0.35);
  }}

  .f-btn.right {{
    border-color: #ec4899;
    box-shadow: 0 0 12px rgba(236, 72, 153, 0.35);
  }}

  /* หน้าต่างป๊อปอัป SONG LIST + EQ (เปิดเมื่อกดปุ่ม ไม่รกจอหลัก) */
  .modal-bg {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(2, 4, 14, 0.88);
    backdrop-filter: blur(8px);
    z-index: 20;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }}

  .modal-bg.open {{
    display: flex;
  }}

  .modal-card {{
    width: 100%;
    max-width: 420px;
    max-height: 82vh;
    background: #080d22;
    border: 1.5px solid #00f0ff;
    border-radius: 18px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: 0 0 30px rgba(0, 240, 255, 0.35);
  }}

  .modal-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 14px;
    font-weight: 700;
    color: #00f0ff;
  }}

  .close-btn {{
    background: rgba(236, 72, 153, 0.2);
    border: 1px solid #ec4899;
    color: #fff;
    padding: 4px 10px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 12px;
  }}

  .eq-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }}

  .preset-btn {{
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.15);
    color: #cbd5e1;
    font-size: 11px;
    padding: 6px 2px;
    border-radius: 8px;
    cursor: pointer;
  }}

  .preset-btn.active {{
    background: rgba(0, 240, 255, 0.2);
    border-color: #00f0ff;
    color: #00f0ff;
    font-weight: 700;
  }}

  .song-list {{
    list-style: none;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}

  .song-list li {{
    padding: 10px 12px;
    border-radius: 10px;
    background: rgba(255,255,255,0.04);
    font-size: 13px;
    color: #e2e8f0;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  .song-list li.playing {{
    background: rgba(0, 240, 255, 0.16);
    border: 1px solid #00f0ff;
    color: #00f0ff;
    font-weight: 700;
  }}
</style>
</head>
<body>

<canvas id="spaceBg"></canvas>
<div class="planet-horizon"></div>

<div class="app-shell">
  <!-- 1. หัวข้อ SYNAPSE -->
  <div class="header-row">
    <div class="brand-box">
      <div class="brand-title">SYNAPSE</div>
      <div class="brand-sub">NEON MUSIC STUDIO</div>
    </div>
    <div class="status-box">
      <div class="stat-line"><span class="dot dot-green"></span> AUDIO READY</div>
      <div class="stat-line"><span class="dot dot-yellow"></span> LIBRARY: {track_count} TRACKS</div>
      <div class="stat-line"><span class="dot dot-cyan"></span> SOUND THERAPY</div>
    </div>
  </div>

  <!-- 2. กราฟสีรุ้งด้านบน -->
  <div class="top-viz-wrap">
    <canvas id="topViz"></canvas>
  </div>

  <!-- 3. โซนกลาง: BASS | โลโก้+วงแหวนกราฟ | TREBLE -->
  <div class="center-grid">
    <div class="hud-card hud-bass">
      <div class="hud-label">BASS ENERGY</div>
      <div class="hud-num" id="bassNum">000</div>
      <div class="mini-bars" id="bassBars"></div>
    </div>

    <div class="core-stage">
      <canvas id="radialViz"></canvas>
      <div class="logo-portal" id="logoPortal">
        <div class="logo-inner">
          {logo_html}
        </div>
      </div>
    </div>

    <div class="hud-card hud-treble">
      <div class="hud-label">TREBLE ENERGY</div>
      <div class="hud-num" id="trebleNum">000</div>
      <div class="mini-bars" id="trebleBars"></div>
    </div>
  </div>

  <!-- 4. ชื่อเพลง -->
  <div class="track-banner">
    <div class="track-title" id="trackTitle">🎵 กำลังเตรียมเพลง...</div>
    <div class="track-sub">SYNAPSE MUSIC STUDIO • AUTO-PLAY</div>
  </div>

  <!-- 5. ปุ่มควบคุม -->
  <div class="controls">
    <button class="c-btn" id="prevBtn" title="เพลงก่อนหน้า">⏮</button>
    <button class="c-btn" id="restartBtn" title="เริ่มเพลงใหม่">↺</button>
    <button class="c-play" id="playBtn" title="เล่น/หยุด">▶</button>
    <button class="c-btn pink" id="nextBtn" title="เพลงถัดไป">⏭</button>
    <button class="c-btn pink" id="shuffleBtn" title="สุ่มเพลง">🔀</button>
    <button class="c-btn pink" id="loopBtn" title="วนซ้ำ">🔁</button>
  </div>

  <!-- 6. แถบเวลา -->
  <div class="seek-wrap">
    <input type="range" id="seekBar" value="0" min="0" max="100" step="0.1">
    <div class="time-row">
      <span id="curTime">00:00</span>
      <span id="durTime">00:00</span>
    </div>
  </div>

  <!-- 7. แถบล่าง -->
  <div class="motto-bar">Feel the Music • Heal Your Mind • Live in Harmony</div>

  <div class="footer-btns">
    <button class="f-btn" id="openListBtn">🎵 SONG LIST</button>
    <button class="f-btn right" id="fullScreenBtn">⛶ FULL SCREEN</button>
  </div>

  <audio id="audioEl" crossorigin="anonymous" preload="metadata"></audio>
</div>

<!-- ป๊อปอัปรายการเพลง + EQ -->
<div class="modal-bg" id="listModal">
  <div class="modal-card">
    <div class="modal-head">
      <span>🎵 SONG LIST & AUDIO EQ</span>
      <button class="close-btn" id="closeListBtn">ปิด ✕</button>
    </div>
    <div class="eq-row">
      <button class="preset-btn active" data-preset="studio">Studio</button>
      <button class="preset-btn" data-preset="bass">เบสแน่น</button>
      <button class="preset-btn" data-preset="vocal">เสียงร้องใส</button>
      <button class="preset-btn" data-preset="flat">ปกติ</button>
    </div>
    <ul class="song-list" id="songList"></ul>
  </div>
</div>

<script>
  const tracks = {tracks_json};
  const audio = document.getElementById('audioEl');
  const logoPortal = document.getElementById('logoPortal');
  const trackTitle = document.getElementById('trackTitle');
  const seekBar = document.getElementById('seekBar');
  const curTimeEl = document.getElementById('curTime');
  const durTimeEl = document.getElementById('durTime');
  const playBtn = document.getElementById('playBtn');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  const restartBtn = document.getElementById('restartBtn');
  const shuffleBtn = document.getElementById('shuffleBtn');
  const loopBtn = document.getElementById('loopBtn');

  const bassNum = document.getElementById('bassNum');
  const trebleNum = document.getElementById('trebleNum');
  const bassBarsEl = document.getElementById('bassBars');
  const trebleBarsEl = document.getElementById('trebleBars');

  const openListBtn = document.getElementById('openListBtn');
  const closeListBtn = document.getElementById('closeListBtn');
  const listModal = document.getElementById('listModal');
  const songListEl = document.getElementById('songList');
  const fullScreenBtn = document.getElementById('fullScreenBtn');
  const presetBtns = document.querySelectorAll('.preset-btn');

  const spaceCanvas = document.getElementById('spaceBg');
  const sCtx = spaceCanvas.getContext('2d');
  const topCanvas = document.getElementById('topViz');
  const tCtx = topCanvas.getContext('2d');
  const radialCanvas = document.getElementById('radialViz');
  const rCtx = radialCanvas.getContext('2d');

  // สร้างแท่ง Mini Bar ในกล่อง BASS / TREBLE
  const bassMiniBars = [], trebleMiniBars = [];
  for (let i = 0; i < 8; i++) {{
    const b = document.createElement('div');
    b.className = 'mini-bar';
    b.style.height = '4px';
    bassBarsEl.appendChild(b);
    bassMiniBars.push(b);

    const t = document.createElement('div');
    t.className = 'mini-bar';
    t.style.height = '4px';
    trebleBarsEl.appendChild(t);
    trebleMiniBars.push(t);
  }}

  let currentIndex = 0;
  let isShuffle = false;
  let isSeeking = false;
  let audioCtx = null, sourceNode = null, bassFilter = null, midFilter = null, trebleFilter = null, compressor = null, analyser = null, dataArray = null;

  // ดวงดาวอวกาศ 3 มิติ
  const stars = [];
  for (let i = 0; i < 120; i++) {{
    stars.push({{
      x: (Math.random() - 0.5) * 1200,
      y: (Math.random() - 0.5) * 1200,
      z: Math.random() * 1000 + 1,
      c: Math.random() > 0.7 ? '#00f0ff' : (Math.random() > 0.45 ? '#ec4899' : '#ffffff')
    }});
  }}

  function resizeAll() {{
    const dpr = window.devicePixelRatio || 1;
    spaceCanvas.width = window.innerWidth * dpr;
    spaceCanvas.height = window.innerHeight * dpr;
    sCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const tr = topCanvas.getBoundingClientRect();
    topCanvas.width = tr.width * dpr;
    topCanvas.height = tr.height * dpr;
    tCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const rr = radialCanvas.getBoundingClientRect();
    radialCanvas.width = rr.width * dpr;
    radialCanvas.height = rr.height * dpr;
    rCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}
  window.addEventListener('resize', resizeAll);
  resizeAll();

  function initAudioEngine() {{
    if (audioCtx) {{
      if (audioCtx.state === 'suspended') audioCtx.resume();
      return;
    }}
    const AC = window.AudioContext || window.webkitAudioContext;
    audioCtx = new AC();
    sourceNode = audioCtx.createMediaElementSource(audio);

    bassFilter = audioCtx.createBiquadFilter();
    bassFilter.type = 'lowshelf';
    bassFilter.frequency.value = 100;
    bassFilter.gain.value = 3;

    midFilter = audioCtx.createBiquadFilter();
    midFilter.type = 'peaking';
    midFilter.frequency.value = 1200;
    midFilter.gain.value = 1;

    trebleFilter = audioCtx.createBiquadFilter();
    trebleFilter.type = 'highshelf';
    trebleFilter.frequency.value = 4500;
    trebleFilter.gain.value = 3;

    compressor = audioCtx.createDynamicsCompressor();
    compressor.threshold.value = -16;
    compressor.ratio.value = 4;

    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 256;
    analyser.smoothingTimeConstant = 0.78;
    dataArray = new Uint8Array(analyser.frequencyBinCount);

    sourceNode.connect(bassFilter);
    bassFilter.connect(midFilter);
    midFilter.connect(trebleFilter);
    trebleFilter.connect(compressor);
    compressor.connect(analyser);
    analyser.connect(audioCtx.destination);
  }}

  function fmt(sec) {{
    if (isNaN(sec) || !isFinite(sec)) return '00:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${{m < 10 ? '0' : ''}}${{m}}:${{s < 10 ? '0' : ''}}${{s}}`;
  }}

  function renderList() {{
    songListEl.innerHTML = '';
    tracks.forEach((t, idx) => {{
      const li = document.createElement('li');
      li.textContent = `${{idx + 1}}. ${{t.name}}`;
      if (idx === currentIndex) li.classList.add('playing');
      li.addEventListener('click', () => {{
        loadTrack(idx, true);
        listModal.classList.remove('open');
      }});
      songListEl.appendChild(li);
    }});
  }}

  function loadTrack(index, autoPlay = true) {{
    currentIndex = (index + tracks.length) % tracks.length;
    const t = tracks[currentIndex];
    audio.crossOrigin = "anonymous";
    audio.src = t.src;
    trackTitle.textContent = `🎵 ${{t.name}}`;
    seekBar.value = 0;
    curTimeEl.textContent = '00:00';
    durTimeEl.textContent = '00:00';
    renderList();

    if (autoPlay) {{
      initAudioEngine();
      audio.play().catch(() => {{ playBtn.textContent = '▶'; }});
    }}
  }}

  function nextTrack() {{
    if (isShuffle && tracks.length > 1) {{
      let n;
      do {{ n = Math.floor(Math.random() * tracks.length); }} while (n === currentIndex);
      loadTrack(n, true);
    }} else {{
      loadTrack(currentIndex + 1, true);
    }}
  }}

  playBtn.addEventListener('click', () => {{
    initAudioEngine();
    if (audio.paused) audio.play();
    else audio.pause();
  }});

  prevBtn.addEventListener('click', () => loadTrack(currentIndex - 1, true));
  nextBtn.addEventListener('click', nextTrack);
  restartBtn.addEventListener('click', () => {{ audio.currentTime = 0; }});

  shuffleBtn.addEventListener('click', () => {{
    isShuffle = !isShuffle;
    shuffleBtn.classList.toggle('active', isShuffle);
  }});

  loopBtn.addEventListener('click', () => {{
    audio.loop = !audio.loop;
    loopBtn.classList.toggle('active', audio.loop);
  }});

  audio.addEventListener('play', () => playBtn.textContent = '⏸');
  audio.addEventListener('pause', () => playBtn.textContent = '▶');
  audio.addEventListener('ended', () => {{ if (!audio.loop) nextTrack(); }});

  audio.addEventListener('loadedmetadata', () => {{
    seekBar.max = audio.duration;
    durTimeEl.textContent = fmt(audio.duration);
  }});

  audio.addEventListener('timeupdate', () => {{
    if (!isSeeking) seekBar.value = audio.currentTime;
    curTimeEl.textContent = fmt(audio.currentTime);
  }});

  seekBar.addEventListener('input', () => {{ isSeeking = true; curTimeEl.textContent = fmt(seekBar.value); }});
  seekBar.addEventListener('change', () => {{ audio.currentTime = seekBar.value; isSeeking = false; }});

  // ปุ่มเปิด-ปิด SONG LIST และ FULL SCREEN
  openListBtn.addEventListener('click', () => listModal.classList.add('open'));
  closeListBtn.addEventListener('click', () => listModal.classList.remove('open'));
  fullScreenBtn.addEventListener('click', () => {{
    if (!document.fullscreenElement) {{
      document.documentElement.requestFullscreen().catch(() => {{}});
    }} else {{
      document.exitFullscreen().catch(() => {{}});
    }}
  }});

  const presets = {{ studio: [3, 1, 3], bass: [8, 0, 2], vocal: [-1, 5, 4], flat: [0, 0, 0] }};
  presetBtns.forEach(btn => {{
    btn.addEventListener('click', () => {{
      presetBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const [b, m, t] = presets[btn.dataset.preset];
      if (bassFilter) {{
        bassFilter.gain.value = b;
        midFilter.gain.value = m;
        trebleFilter.gain.value = t;
      }}
    }});
  }});

  function animate() {{
    requestAnimationFrame(animate);

    let bassVal = 0, trebleVal = 0;
    if (analyser) {{
      analyser.getByteFrequencyData(dataArray);
      let bSum = 0, tSum = 0;
      for (let i = 0; i < 8; i++) bSum += dataArray[i];
      for (let i = 28; i < 56; i++) tSum += dataArray[i];
      bassVal = (bSum / 8) / 255;
      trebleVal = (tSum / 28) / 255;
    }}

    // อัปเดตตัวเลขและแท่ง BASS / TREBLE จริง
    const bScore = Math.min(100, Math.round(bassVal * 100));
    const tScore = Math.min(100, Math.round(trebleVal * 100));
    bassNum.textContent = String(bScore).padStart(3, '0');
    trebleNum.textContent = String(tScore).padStart(3, '0');

    for (let i = 0; i < 8; i++) {{
      const bv = analyser ? (dataArray[i] / 255) : 0.08;
      const tv = analyser ? (dataArray[28 + i * 3] / 255) : 0.08;
      bassMiniBars[i].style.height = `${{Math.max(3, bv * 18)}}px`;
      trebleMiniBars[i].style.height = `${{Math.max(3, tv * 18)}}px`;
    }}

    // ขับโลโก้ให้เด้งตามเบส
    logoPortal.style.transform = `scale(${{(1 + bassVal * 0.1).toFixed(3)}})`;

    // 1. วาดอวกาศ + เนบิวลา
    const sw = window.innerWidth, sh = window.innerHeight;
    sCtx.fillStyle = '#02030c';
    sCtx.fillRect(0, 0, sw, sh);
    const neb = sCtx.createRadialGradient(sw * 0.5, sh * 0.42, 10, sw * 0.5, sh * 0.42, sw * 0.8);
    neb.addColorStop(0, 'rgba(88, 28, 135, 0.35)');
    neb.addColorStop(0.5, 'rgba(14, 116, 144, 0.18)');
    neb.addColorStop(1, 'rgba(2, 3, 12, 0)');
    sCtx.fillStyle = neb;
    sCtx.fillRect(0, 0, sw, sh);

    const speed = 1.2 + bassVal * 6.5;
    for (let i = 0; i < stars.length; i++) {{
      const s = stars[i];
      s.z -= speed;
      if (s.z <= 1) {{
        s.x = (Math.random() - 0.5) * 1200;
        s.y = (Math.random() - 0.5) * 1200;
        s.z = 1000;
      }}
      const k = 260 / s.z;
      const px = s.x * k + sw / 2;
      const py = s.y * k + sh * 0.42;
      if (px >= 0 && px <= sw && py >= 0 && py <= sh) {{
        sCtx.fillStyle = s.c;
        sCtx.globalAlpha = Math.min(1, 1.1 - s.z / 1000);
        sCtx.beginPath();
        sCtx.arc(px, py, Math.max(0.7, (1 - s.z / 1000) * 2.5), 0, Math.PI * 2);
        sCtx.fill();
      }}
    }}
    sCtx.globalAlpha = 1;

    // 2. วาดกราฟแท่งสีรุ้งด้านบน (ช่วงแรงพุ่งตรงกลาง)
    const tw = topCanvas.getBoundingClientRect().width;
    const th = topCanvas.getBoundingClientRect().height;
    tCtx.clearRect(0, 0, tw, th);
    const bars = 48;
    const gap = 2;
    const bw = (tw - gap * (bars - 1)) / bars;
    for (let i = 0; i < bars; i++) {{
      const distFromMid = Math.abs(i - bars / 2);
      const bin = Math.min(60, Math.floor(distFromMid * 1.6));
      const v = analyser ? (dataArray[bin] / 255) : 0.06;
      const bh = Math.max(3, v * (th - 6));
      const hue = 185 + (i / bars) * 195; // ฟ้า -> ม่วง -> ชมพู -> ส้ม -> เหลือง
      tCtx.fillStyle = `hsl(${{hue % 360}}, 100%, 60%)`;
      tCtx.fillRect(i * (bw + gap), th - bh, bw, bh);
    }}

    // 3. วาดกราฟวงกลมพุ่งรอบโลโก้
    const rw = radialCanvas.getBoundingClientRect().width;
    const rh = radialCanvas.getBoundingClientRect().height;
    rCtx.clearRect(0, 0, rw, rh);
    const cx = rw / 2, cy = rh / 2;
    const baseR = Math.min(rw, rh) * 0.30;
    const rays = 72;
    for (let i = 0; i < rays; i++) {{
      const angle = (i / rays) * Math.PI * 2 - Math.PI / 2;
      const bin = Math.floor((Math.abs(i - rays / 2) / (rays / 2)) * 42);
      const v = analyser ? (dataArray[bin] / 255) : 0.06;
      const len = 4 + v * (Math.min(rw, rh) * 0.19);

      const x1 = cx + Math.cos(angle) * baseR;
      const y1 = cy + Math.sin(angle) * baseR;
      const x2 = cx + Math.cos(angle) * (baseR + len);
      const y2 = cy + Math.sin(angle) * (baseR + len);

      const hue = 150 + (i / rays) * 230;
      rCtx.strokeStyle = `hsl(${{hue % 360}}, 100%, 60%)`;
      rCtx.lineWidth = 2.4;
      rCtx.beginPath();
      rCtx.moveTo(x1, y1);
      rCtx.lineTo(x2, y2);
      rCtx.stroke();
    }}
  }}

  loadTrack(0, false);
  animate();
</script>
</body>
</html>
"""

components.html(html_code, height=760, scrolling=False)
