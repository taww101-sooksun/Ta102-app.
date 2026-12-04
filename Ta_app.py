import streamlit as st
import streamlit.components.v1 as components
import os
import re
import base64
import json
import urllib.parse

st.set_page_config(
    page_title="Space Audio Player",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ลบขอบและแถบของ Streamlit ออกให้หมดเพื่อให้เต็มจอเวลาอัดคลิป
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
    background: #02030a;
    color: #ffffff;
  }}

  .stage {{
    position: relative;
    width: 100%;
    height: 100vh;
    max-width: 500px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 16px 16px 18px 16px;
    overflow: hidden;
  }}

  /* พื้นหลังอวกาศเต็มจอ */
  canvas#spaceBg {{
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: 0;
    background: radial-gradient(circle at 50% 35%, #121036 0%, #060718 50%, #02030a 100%);
  }}

  .layer {{
    position: relative;
    z-index: 2;
  }}

  /* แถบบน */
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    letter-spacing: 1.4px;
    color: #93c5fd;
  }}

  .live-badge {{
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 240, 255, 0.12);
    border: 1px solid rgba(0, 240, 255, 0.4);
    color: #00f0ff;
    padding: 4px 10px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 10px;
  }}

  .pulse-dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #39ff14;
    box-shadow: 0 0 8px #39ff14;
    animation: blink 1.2s infinite;
  }}

  @keyframes blink {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.3; }}
  }}

  /* โลโก้ลอยขยับได้ + วงแหวนหมุน */
  .logo-area {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    margin: 4px 0;
  }}

  .logo-float {{
    animation: floatY 3.6s ease-in-out infinite;
  }}

  @keyframes floatY {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-9px); }}
  }}

  .logo-orbit {{
    position: relative;
    width: 168px;
    height: 168px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.05s ease-out;
  }}

  .orbit-ring {{
    position: absolute;
    inset: -5px;
    border-radius: 50%;
    background: conic-gradient(from 0deg, #00f0ff, #7c3aed, #ff00cc, #39ff14, #00f0ff);
    animation: spinRing 6s linear infinite;
    filter: blur(1px);
  }}

  @keyframes spinRing {{
    to {{ transform: rotate(360deg); }}
  }}

  .logo-inner {{
    position: relative;
    width: 158px;
    height: 158px;
    border-radius: 50%;
    padding: 4px;
    background: #050714;
    z-index: 2;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .logo-inner img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 50%;
  }}

  .logo-fallback {{
    color: #94a3b8;
    font-size: 13px;
  }}

  /* ชื่อเพลง */
  .track-info {{
    text-align: center;
    margin-top: 8px;
    padding: 0 8px;
  }}

  .track-title {{
    font-size: 19px;
    font-weight: 800;
    color: #ffffff;
    text-shadow: 0 0 14px rgba(0, 240, 255, 0.55);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  .track-sub {{
    font-size: 11px;
    color: #94a3b8;
    margin-top: 3px;
  }}

  /* กราฟเสียงซ้าย-ขวา พุ่งตรงกลาง */
  .viz-wrap {{
    width: 100%;
    height: 135px;
    position: relative;
    margin: 4px 0;
  }}

  canvas#visualizer {{
    width: 100%;
    height: 100%;
    display: block;
  }}

  /* แถบเวลา */
  .seek-wrap {{
    width: 100%;
  }}

  input[type="range"] {{
    -webkit-appearance: none;
    width: 100%;
    height: 4px;
    background: rgba(255, 255, 255, 0.16);
    border-radius: 999px;
    outline: none;
    cursor: pointer;
  }}

  input[type="range"]::-webkit-slider-thumb {{
    -webkit-appearance: none;
    width: 13px;
    height: 13px;
    border-radius: 50%;
    background: #00f0ff;
    box-shadow: 0 0 10px #00f0ff;
  }}

  .time-row {{
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #94a3b8;
    margin-top: 5px;
    font-variant-numeric: tabular-nums;
  }}

  /* ปุ่มควบคุม */
  .controls {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 14px;
    margin: 6px 0;
  }}

  .btn {{
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #f8fafc;
    width: 42px;
    height: 42px;
    border-radius: 50%;
    font-size: 15px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .btn.active {{
    border-color: #39ff14;
    color: #39ff14;
    box-shadow: 0 0 12px rgba(57, 255, 20, 0.35);
  }}

  .btn-play {{
    width: 58px;
    height: 58px;
    background: linear-gradient(135deg, #00f0ff, #7c3aed);
    border: none;
    color: #ffffff;
    font-size: 22px;
    box-shadow: 0 0 22px rgba(0, 240, 255, 0.55);
  }}

  /* แผงล่างแบบกระชับ (EQ + เลือกเพลงในหน้าเดียว) */
  .bottom-deck {{
    background: rgba(10, 14, 30, 0.65);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(0, 240, 255, 0.2);
    border-radius: 16px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}

  .eq-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }}

  .preset-btn {{
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.1);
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

  .track-select {{
    width: 100%;
    background: rgba(2, 6, 20, 0.85);
    color: #e2e8f0;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 10px;
    padding: 8px 10px;
    font-size: 12px;
    outline: none;
  }}
</style>
</head>
<body>

<canvas id="spaceBg"></canvas>

<div class="stage">
  <!-- แถบบน -->
  <div class="top-bar layer">
    <span>COSMIC AUDIO DSP</span>
    <span class="live-badge"><span class="pulse-dot"></span> HD AUDIO</span>
  </div>

  <!-- โลโก้ขยับได้ + ชื่อเพลง -->
  <div class="logo-area layer">
    <div class="logo-float">
      <div class="logo-orbit" id="logoOrbit">
        <div class="orbit-ring"></div>
        <div class="logo-inner">
          {logo_html}
        </div>
      </div>
    </div>
    <div class="track-info">
      <div class="track-title" id="trackTitle">กำลังโหลดเพลง...</div>
      <div class="track-sub" id="trackSub">Auto-Play Continuous</div>
    </div>
  </div>

  <!-- กราฟเสียงแนวเส้นซ้ายขวา ช่วงแรงพุ่งตรงกลาง -->
  <div class="viz-wrap layer">
    <canvas id="visualizer"></canvas>
  </div>

  <!-- แถบเวลา + ปุ่มควบคุม -->
  <div class="layer">
    <div class="seek-wrap">
      <input type="range" id="seekBar" value="0" min="0" max="100" step="0.1">
      <div class="time-row">
        <span id="curTime">0:00</span>
        <span id="durTime">0:00</span>
      </div>
    </div>

    <div class="controls">
      <button class="btn" id="shuffleBtn" title="สุ่มเพลง">🔀</button>
      <button class="btn" id="prevBtn" title="ก่อนหน้า">⏮</button>
      <button class="btn btn-play" id="playBtn" title="เล่น/หยุด">▶</button>
      <button class="btn" id="nextBtn" title="ถัดไป">⏭</button>
      <button class="btn" id="loopBtn" title="วนซ้ำ">🔁</button>
    </div>
  </div>

  <!-- แผงปรับเสียง + เลือกเพลงแบบกระชับ -->
  <div class="bottom-deck layer">
    <div class="eq-row">
      <button class="preset-btn active" data-preset="studio">Studio</button>
      <button class="preset-btn" data-preset="bass">เบสแน่น</button>
      <button class="preset-btn" data-preset="vocal">เสียงร้องใส</button>
      <button class="preset-btn" data-preset="flat">ปกติ</button>
    </div>
    <select id="trackSelect" class="track-select"></select>
  </div>

  <audio id="audioEl" crossorigin="anonymous" preload="metadata"></audio>
</div>

<script>
  const tracks = {tracks_json};
  const audio = document.getElementById('audioEl');
  const logoOrbit = document.getElementById('logoOrbit');
  const trackTitle = document.getElementById('trackTitle');
  const trackSub = document.getElementById('trackSub');
  const seekBar = document.getElementById('seekBar');
  const curTimeEl = document.getElementById('curTime');
  const durTimeEl = document.getElementById('durTime');
  const playBtn = document.getElementById('playBtn');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  const loopBtn = document.getElementById('loopBtn');
  const shuffleBtn = document.getElementById('shuffleBtn');
  const trackSelect = document.getElementById('trackSelect');
  const presetBtns = document.querySelectorAll('.preset-btn');

  const vizCanvas = document.getElementById('visualizer');
  const vCtx = vizCanvas.getContext('2d');
  const spaceCanvas = document.getElementById('spaceBg');
  const sCtx = spaceCanvas.getContext('2d');

  let currentIndex = 0;
  let isShuffle = false;
  let isSeeking = false;
  let bassEnergy = 0;

  // Web Audio API
  let audioCtx = null, sourceNode = null, bassFilter = null, midFilter = null, trebleFilter = null, compressor = null, analyser = null, dataArray = null;

  // สร้างดวงดาวอวกาศ 3 มิติ
  const stars = [];
  const STAR_COUNT = 130;
  function initStars() {{
    stars.length = 0;
    for (let i = 0; i < STAR_COUNT; i++) {{
      stars.push({{
        x: (Math.random() - 0.5) * 1200,
        y: (Math.random() - 0.5) * 1200,
        z: Math.random() * 1000 + 1,
        color: Math.random() > 0.75 ? '#00f0ff' : (Math.random() > 0.5 ? '#c084fc' : '#ffffff')
      }});
    }}
  }}

  function resizeAll() {{
    const dpr = window.devicePixelRatio || 1;
    spaceCanvas.width = window.innerWidth * dpr;
    spaceCanvas.height = window.innerHeight * dpr;
    sCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const rect = vizCanvas.getBoundingClientRect();
    vizCanvas.width = rect.width * dpr;
    vizCanvas.height = rect.height * dpr;
    vCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}
  window.addEventListener('resize', resizeAll);
  initStars();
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
    midFilter.Q.value = 1.0;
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

  function formatTime(sec) {{
    if (isNaN(sec) || !isFinite(sec)) return '0:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${{m}}:${{s < 10 ? '0' : ''}}${{s}}`;
  }}

  function populateSelect() {{
    trackSelect.innerHTML = '';
    tracks.forEach((t, idx) => {{
      const opt = document.createElement('option');
      opt.value = idx;
      opt.textContent = `🎵 ${{idx + 1}}. ${{t.name}}`;
      trackSelect.appendChild(opt);
    }});
  }}

  function loadTrack(index, autoPlay = true) {{
    currentIndex = (index + tracks.length) % tracks.length;
    const t = tracks[currentIndex];
    audio.crossOrigin = "anonymous";
    audio.src = t.src;
    trackTitle.textContent = t.name;
    trackSub.textContent = `เพลงที่ ${{currentIndex + 1}} / ${{tracks.length}} • เล่นต่อเนื่องอัตโนมัติ`;
    trackSelect.value = currentIndex;
    seekBar.value = 0;
    curTimeEl.textContent = '0:00';
    durTimeEl.textContent = '0:00';

    if (autoPlay) {{
      initAudioEngine();
      audio.play().catch(() => {{ playBtn.textContent = '▶'; }});
    }}
  }}

  function nextTrack() {{
    if (isShuffle && tracks.length > 1) {{
      let nextIdx;
      do {{ nextIdx = Math.floor(Math.random() * tracks.length); }} while (nextIdx === currentIndex);
      loadTrack(nextIdx, true);
    }} else {{
      loadTrack(currentIndex + 1, true);
    }}
  }}

  trackSelect.addEventListener('change', (e) => loadTrack(parseInt(e.target.value), true));

  playBtn.addEventListener('click', () => {{
    initAudioEngine();
    if (audio.paused) audio.play();
    else audio.pause();
  }});

  prevBtn.addEventListener('click', () => loadTrack(currentIndex - 1, true));
  nextBtn.addEventListener('click', nextTrack);

  loopBtn.addEventListener('click', () => {{
    audio.loop = !audio.loop;
    loopBtn.classList.toggle('active', audio.loop);
  }});

  shuffleBtn.addEventListener('click', () => {{
    isShuffle = !isShuffle;
    shuffleBtn.classList.toggle('active', isShuffle);
  }});

  audio.addEventListener('play', () => playBtn.textContent = '⏸');
  audio.addEventListener('pause', () => playBtn.textContent = '▶');
  audio.addEventListener('ended', () => {{ if (!audio.loop) nextTrack(); }});

  audio.addEventListener('loadedmetadata', () => {{
    seekBar.max = audio.duration;
    durTimeEl.textContent = formatTime(audio.duration);
  }});

  audio.addEventListener('timeupdate', () => {{
    if (!isSeeking) seekBar.value = audio.currentTime;
    curTimeEl.textContent = formatTime(audio.currentTime);
  }});

  seekBar.addEventListener('input', () => {{
    isSeeking = true;
    curTimeEl.textContent = formatTime(seekBar.value);
  }});
  seekBar.addEventListener('change', () => {{
    audio.currentTime = seekBar.value;
    isSeeking = false;
  }});

  const presets = {{
    studio: [3, 1, 3],
    bass: [8, 0, 2],
    vocal: [-1, 5, 4],
    flat: [0, 0, 0]
  }};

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

  // ลูปวาดพื้นหลังอวกาศ + กราฟเสียงซ้ายขวาพุ่งตรงกลาง
  function animate() {{
    requestAnimationFrame(animate);

    // 1. อ่านค่าความถี่เสียงจริง
    if (analyser) {{
      analyser.getByteFrequencyData(dataArray);
      let bSum = 0;
      for (let i = 0; i < 6; i++) bSum += dataArray[i];
      bassEnergy = (bSum / 6) / 255;
    }} else {{
      bassEnergy = 0;
    }}

    // ขับโลโก้ให้เด้งตามจังหวะเบส
    const scale = 1 + bassEnergy * 0.11;
    logoOrbit.style.transform = `scale(${{scale.toFixed(3)}})`;

    // 2. วาดพื้นหลังอวกาศ
    const sw = window.innerWidth;
    const sh = window.innerHeight;
    sCtx.clearRect(0, 0, sw, sh);
    const cx = sw / 2;
    const cy = sh * 0.36;
    const speed = 1.4 + bassEnergy * 7.5;

    for (let i = 0; i < stars.length; i++) {{
      const s = stars[i];
      s.z -= speed;
      if (s.z <= 1) {{
        s.x = (Math.random() - 0.5) * 1200;
        s.y = (Math.random() - 0.5) * 1200;
        s.z = 1000;
      }}
      const k = 280 / s.z;
      const px = s.x * k + cx;
      const py = s.y * k + cy;
      if (px >= 0 && px <= sw && py >= 0 && py <= sh) {{
        const size = Math.max(0.8, (1 - s.z / 1000) * 2.8);
        sCtx.fillStyle = s.color;
        sCtx.globalAlpha = Math.min(1, 1.1 - s.z / 1000);
        sCtx.beginPath();
        sCtx.arc(px, py, size, 0, Math.PI * 2);
        sCtx.fill();
      }}
    }}
    sCtx.globalAlpha = 1;

    // 3. วาดกราฟเสียงแนวเส้นซ้าย-ขวา (ช่วงแรงพุ่งอยู่ตรงกลาง)
    const vw = vizCanvas.getBoundingClientRect().width;
    const vh = vizCanvas.getBoundingClientRect().height;
    vCtx.clearRect(0, 0, vw, vh);

    const midX = vw / 2;
    const midY = vh / 2;
    const halfBars = 28; // ข้างละ 28 เส้น (รวม 56 เส้น)
    const step = (vw / 2) / halfBars;

    // เส้นแกนกลางเรืองแสง
    vCtx.strokeStyle = 'rgba(0, 240, 255, 0.25)';
    vCtx.lineWidth = 1;
    vCtx.beginPath();
    vCtx.moveTo(0, midY);
    vCtx.lineTo(vw, midY);
    vCtx.stroke();

    for (let i = 0; i < halfBars; i++) {{
      // ดึงความถี่ต่ำ (ช่วงแรง) ไว้ตรงกลาง i=0 แล้วไล่ออกซ้ายขวา
      const rawVal = analyser ? (dataArray[i] / 255) : 0.04;
      // เสริมให้ช่วงกลางพุ่งเด่นชัด
      const boost = 1 - (i / halfBars) * 0.25;
      const amp = Math.max(3, rawVal * boost * (vh * 0.46));

      const xRight = midX + i * step;
      const xLeft = midX - i * step;

      // ไล่สีนีออนจากตรงกลาง (เขียว/ฟ้า) ออกด้านข้าง (ม่วง/ชมพู)
      const hue = 175 + (i / halfBars) * 125;
      const grad = vCtx.createLinearGradient(0, midY - amp, 0, midY + amp);
      grad.addColorStop(0, `hsla(${{hue}}, 100%, 65%, 0.95)`);
      grad.addColorStop(0.5, `#ffffff`);
      grad.addColorStop(1, `hsla(${{hue}}, 100%, 65%, 0.95)`);

      vCtx.strokeStyle = grad;
      vCtx.lineWidth = Math.max(2, step * 0.55);
      vCtx.lineCap = 'round';

      // เส้นฝั่งขวา
      vCtx.beginPath();
      vCtx.moveTo(xRight, midY - amp);
      vCtx.lineTo(xRight, midY + amp);
      vCtx.stroke();

      // เส้นฝั่งซ้าย (สมมาตร)
      if (i > 0) {{
        vCtx.beginPath();
        vCtx.moveTo(xLeft, midY - amp);
        vCtx.lineTo(xLeft, midY + amp);
        vCtx.stroke();
      }}
    }}
  }}

  populateSelect();
  loadTrack(0, false);
  animate();
</script>
</body>
</html>
"""

components.html(html_code, height=780, scrolling=False)
