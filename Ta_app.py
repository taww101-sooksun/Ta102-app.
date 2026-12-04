import streamlit as st
import streamlit.components.v1 as components
import os
import re
import base64
import json
import urllib.parse

st.set_page_config(
    page_title="Pro Audio Player",
    page_icon="🎵",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .stApp { background-color: #07090e; }
        .block-container {
            padding: 0.5rem;
            max-width: 520px;
        }
    </style>
""", unsafe_allow_html=True)

AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".ogg", ".flac")

def get_github_raw_base(base_dir):
    """อ่านชื่อ GitHub Repo และ Branch จากโฟลเดอร์ .git อัตโนมัติ"""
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

    # โหลด logo1.jpg (ไฟล์เดียวเล็กๆ ไม่กินแรม)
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
            if os.path.isfile(filepath):
                if raw_base:
                    encoded_name = urllib.parse.quote(filename)
                    src_url = raw_base + encoded_name
                else:
                    src_url = ""
                tracks.append({
                    "name": os.path.splitext(filename)[0],
                    "file": filename,
                    "src": src_url
                })

    return logo_data_uri, tracks, raw_base

logo_uri, tracks, raw_base = load_playlist()

if not tracks:
    st.error("ยังไม่พบไฟล์เพลง (.mp3, .wav, .m4a, .ogg) ในหน้าหลักเดียวกับไฟล์ .py ครับ")
    st.stop()

if not raw_base:
    st.error("ไม่สามารถอ่านข้อมูล GitHub Repo ได้ กรุณารันบน Streamlit Cloud ที่เชื่อมกับ GitHub Public Repo ครับ")
    st.stop()

tracks_json = json.dumps(tracks, ensure_ascii=False)

html_code = f"""
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    user-select: none;
    -webkit-tap-highlight-color: transparent;
  }}

  body {{
    background: #07090e;
    color: #ffffff;
    display: flex;
    justify-content: center;
    padding: 8px;
  }}

  .player-card {{
    width: 100%;
    max-width: 460px;
    background: linear-gradient(165deg, #111622 0%, #090c12 100%);
    border: 1px solid rgba(0, 240, 255, 0.18);
    border-radius: 24px;
    padding: 22px 18px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.75), 0 0 25px rgba(0, 240, 255, 0.08);
  }}

  .top-badge {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    font-size: 11px;
    letter-spacing: 1.2px;
    color: #8a9ab5;
    text-transform: uppercase;
  }}

  .status-pill {{
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(57, 255, 20, 0.1);
    border: 1px solid rgba(57, 255, 20, 0.35);
    color: #39ff14;
    padding: 3px 10px;
    border-radius: 999px;
    font-weight: 600;
  }}

  .dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #39ff14;
    box-shadow: 0 0 8px #39ff14;
  }}

  .logo-stage {{
    display: flex;
    justify-content: center;
    align-items: center;
    margin: 6px 0 18px 0;
  }}

  .logo-ring {{
    width: 144px;
    height: 144px;
    border-radius: 50%;
    padding: 4px;
    background: linear-gradient(135deg, #39ff14, #00f0ff, #0066ff);
    box-shadow: 0 0 24px rgba(0, 240, 255, 0.35);
    transition: transform 0.06s ease-out, box-shadow 0.06s ease-out;
    display: flex;
    justify-content: center;
    align-items: center;
  }}

  .logo-ring img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 50%;
    background: #0d1117;
    border: 3px solid #090c12;
  }}

  .logo-fallback {{
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: #141a26;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-size: 12px;
    color: #8a9ab5;
    padding: 12px;
  }}

  .track-info {{
    text-align: center;
    margin-bottom: 14px;
  }}

  .track-title {{
    font-size: 19px;
    font-weight: 700;
    color: #ffffff;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 4px;
  }}

  .track-sub {{
    font-size: 12px;
    color: #7d8da8;
  }}

  .viz-box {{
    width: 100%;
    height: 120px;
    background: rgba(5, 8, 14, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    margin-bottom: 16px;
    overflow: hidden;
  }}

  canvas#visualizer {{
    width: 100%;
    height: 100%;
    display: block;
  }}

  .progress-wrap {{ margin-bottom: 16px; }}

  input[type="range"] {{
    -webkit-appearance: none;
    width: 100%;
    height: 5px;
    background: #1f2838;
    border-radius: 999px;
    outline: none;
    cursor: pointer;
  }}

  input[type="range"]::-webkit-slider-thumb {{
    -webkit-appearance: none;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #00f0ff;
    box-shadow: 0 0 10px #00f0ff;
    cursor: pointer;
  }}

  .time-row {{
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #8a9ab5;
    margin-top: 6px;
    font-variant-numeric: tabular-nums;
  }}

  .controls {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 14px;
    margin-bottom: 18px;
  }}

  .btn {{
    background: #171e2d;
    border: 1px solid rgba(255,255,255,0.08);
    color: #e2e8f0;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    font-size: 16px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .btn.active {{
    color: #39ff14;
    border-color: #39ff14;
    box-shadow: 0 0 12px rgba(57, 255, 20, 0.25);
  }}

  .btn-play {{
    width: 58px;
    height: 58px;
    background: linear-gradient(135deg, #39ff14, #00f0ff);
    color: #05080e;
    font-size: 22px;
    font-weight: bold;
    border: none;
    box-shadow: 0 0 20px rgba(0, 240, 255, 0.4);
  }}

  .dsp-panel {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 16px;
  }}

  .dsp-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    font-size: 12px;
    font-weight: 600;
    color: #cbd5e1;
  }}

  .preset-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    margin-bottom: 12px;
  }}

  .preset-btn {{
    background: #141b29;
    border: 1px solid rgba(255,255,255,0.08);
    color: #94a3b8;
    font-size: 11px;
    padding: 6px 4px;
    border-radius: 8px;
    cursor: pointer;
  }}

  .preset-btn.active {{
    background: rgba(0, 240, 255, 0.15);
    border-color: #00f0ff;
    color: #00f0ff;
    font-weight: 600;
  }}

  .eq-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }}

  .eq-col {{
    display: flex;
    flex-direction: column;
    gap: 5px;
    font-size: 11px;
    color: #94a3b8;
  }}

  .eq-label {{
    display: flex;
    justify-content: space-between;
  }}

  .eq-val {{
    color: #39ff14;
    font-weight: 600;
  }}

  .playlist-header {{
    font-size: 12px;
    color: #8a9ab5;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
  }}

  .playlist {{
    list-style: none;
    max-height: 170px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}

  .playlist li {{
    padding: 9px 12px;
    border-radius: 10px;
    background: rgba(255,255,255,0.02);
    font-size: 13px;
    color: #cbd5e1;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  .playlist li.playing {{
    background: rgba(57, 255, 20, 0.12);
    border: 1px solid rgba(57, 255, 20, 0.35);
    color: #39ff14;
    font-weight: 600;
  }}

  .track-name-item {{
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    padding-right: 8px;
  }}
</style>
</head>
<body>

<div class="player-card">
  <div class="top-badge">
    <span>STUDIO AUDIO ENGINE</span>
    <span class="status-pill"><span class="dot"></span> DSP ACTIVE</span>
  </div>

  <div class="logo-stage">
    <div class="logo-ring" id="logoRing">
      {"<img src='" + logo_uri + "' alt='Logo'>" if logo_uri else "<div class='logo-fallback'>ไม่พบไฟล์<br>logo1.jpg</div>"}
    </div>
  </div>

  <div class="track-info">
    <div class="track-title" id="trackTitle">กำลังเตรียมรายการเพลง...</div>
    <div class="track-sub" id="trackSub">Auto-Play Continuous</div>
  </div>

  <div class="viz-box">
    <canvas id="visualizer"></canvas>
  </div>

  <div class="progress-wrap">
    <input type="range" id="seekBar" value="0" min="0" max="100" step="0.1">
    <div class="time-row">
      <span id="curTime">0:00</span>
      <span id="durTime">0:00</span>
    </div>
  </div>

  <div class="controls">
    <button class="btn" id="shuffleBtn" title="สุ่มเพลง">🔀</button>
    <button class="btn" id="prevBtn" title="เพลงก่อนหน้า">⏮</button>
    <button class="btn btn-play" id="playBtn" title="เล่น/หยุด">▶</button>
    <button class="btn" id="nextBtn" title="เพลงถัดไป">⏭</button>
    <button class="btn" id="loopBtn" title="วนซ้ำเพลงนี้">🔁</button>
  </div>

  <div class="dsp-panel">
    <div class="dsp-header">
      <span>🎚️ ปรับแต่งเสียง (Web Audio DSP)</span>
      <span id="compStatus" style="color:#39ff14; cursor:pointer;">คุมเสียงแน่น: เปิด</span>
    </div>
    <div class="preset-row">
      <button class="preset-btn active" data-preset="studio">Studio</button>
      <button class="preset-btn" data-preset="bass">เบสแน่น</button>
      <button class="preset-btn" data-preset="vocal">เสียงร้องใส</button>
      <button class="preset-btn" data-preset="flat">ปกติ</button>
    </div>
    <div class="eq-grid">
      <div class="eq-col">
        <div class="eq-label"><span>Bass</span><span class="eq-val" id="bassVal">+3dB</span></div>
        <input type="range" id="bassSlider" min="-10" max="12" step="1" value="3">
      </div>
      <div class="eq-col">
        <div class="eq-label"><span>Mid</span><span class="eq-val" id="midVal">+1dB</span></div>
        <input type="range" id="midSlider" min="-10" max="12" step="1" value="1">
      </div>
      <div class="eq-col">
        <div class="eq-label"><span>Treble</span><span class="eq-val" id="trebleVal">+3dB</span></div>
        <input type="range" id="trebleSlider" min="-10" max="12" step="1" value="3">
      </div>
    </div>
  </div>

  <div class="playlist-header">
    <span>รายการเพลงทั้งหมด</span>
    <span id="trackCount">0 เพลง</span>
  </div>
  <ul class="playlist" id="playlist"></ul>

  <audio id="audioEl" crossorigin="anonymous" preload="metadata"></audio>
</div>

<script>
  const tracks = {tracks_json};
  const audio = document.getElementById('audioEl');
  const logoRing = document.getElementById('logoRing');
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
  const playlistEl = document.getElementById('playlist');
  const trackCountEl = document.getElementById('trackCount');

  const bassSlider = document.getElementById('bassSlider');
  const midSlider = document.getElementById('midSlider');
  const trebleSlider = document.getElementById('trebleSlider');
  const bassVal = document.getElementById('bassVal');
  const midVal = document.getElementById('midVal');
  const trebleVal = document.getElementById('trebleVal');
  const compStatus = document.getElementById('compStatus');
  const presetBtns = document.querySelectorAll('.preset-btn');

  const canvas = document.getElementById('visualizer');
  const ctx = canvas.getContext('2d');

  let currentIndex = 0;
  let isShuffle = false;
  let isSeeking = false;
  let compEnabled = true;

  let audioCtx = null;
  let sourceNode = null;
  let bassFilter = null;
  let midFilter = null;
  let trebleFilter = null;
  let compressor = null;
  let analyser = null;
  let dataArray = null;
  let peaks = [];

  function resizeCanvas() {{
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}
  window.addEventListener('resize', resizeCanvas);
  resizeCanvas();

  function initAudioEngine() {{
    if (audioCtx) {{
      if (audioCtx.state === 'suspended') audioCtx.resume();
      return;
    }}
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    audioCtx = new AudioContext();
    sourceNode = audioCtx.createMediaElementSource(audio);

    bassFilter = audioCtx.createBiquadFilter();
    bassFilter.type = 'lowshelf';
    bassFilter.frequency.value = 100;
    bassFilter.gain.value = parseFloat(bassSlider.value);

    midFilter = audioCtx.createBiquadFilter();
    midFilter.type = 'peaking';
    midFilter.frequency.value = 1200;
    midFilter.Q.value = 1.0;
    midFilter.gain.value = parseFloat(midSlider.value);

    trebleFilter = audioCtx.createBiquadFilter();
    trebleFilter.type = 'highshelf';
    trebleFilter.frequency.value = 4500;
    trebleFilter.gain.value = parseFloat(trebleSlider.value);

    compressor = audioCtx.createDynamicsCompressor();
    compressor.threshold.value = -16;
    compressor.knee.value = 18;
    compressor.ratio.value = 4;
    compressor.attack.value = 0.005;
    compressor.release.value = 0.15;

    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 256;
    analyser.smoothingTimeConstant = 0.78;
    dataArray = new Uint8Array(analyser.frequencyBinCount);

    connectGraph();
    drawVisualizer();
  }}

  function connectGraph() {{
    if (!audioCtx) return;
    sourceNode.disconnect();
    bassFilter.disconnect();
    midFilter.disconnect();
    trebleFilter.disconnect();
    compressor.disconnect();
    analyser.disconnect();

    sourceNode.connect(bassFilter);
    bassFilter.connect(midFilter);
    midFilter.connect(trebleFilter);

    if (compEnabled) {{
      trebleFilter.connect(compressor);
      compressor.connect(analyser);
    }} else {{
      trebleFilter.connect(analyser);
    }}
    analyser.connect(audioCtx.destination);
  }}

  function formatTime(sec) {{
    if (isNaN(sec) || !isFinite(sec)) return '0:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${{m}}:${{s < 10 ? '0' : ''}}${{s}}`;
  }}

  function renderPlaylist() {{
    trackCountEl.textContent = `${{tracks.length}} เพลง`;
    playlistEl.innerHTML = '';
    tracks.forEach((t, idx) => {{
      const li = document.createElement('li');
      if (idx === currentIndex) li.classList.add('playing');
      li.innerHTML = `<span class="track-name-item">${{idx + 1}}. ${{t.name}}</span><span>${{idx === currentIndex ? '🔊' : ''}}</span>`;
      li.addEventListener('click', () => loadTrack(idx, true));
      playlistEl.appendChild(li);
    }});
  }}

  function loadTrack(index, autoPlay = true) {{
    currentIndex = (index + tracks.length) % tracks.length;
    const t = tracks[currentIndex];
    audio.crossOrigin = "anonymous";
    audio.src = t.src;
    trackTitle.textContent = t.name;
    trackSub.textContent = `เพลงที่ ${{currentIndex + 1}} / ${{tracks.length}} • เล่นต่อเนื่องอัตโนมัติ`;
    seekBar.value = 0;
    curTimeEl.textContent = '0:00';
    durTimeEl.textContent = '0:00';
    renderPlaylist();

    if (autoPlay) {{
      initAudioEngine();
      audio.play().catch(() => {{
        playBtn.textContent = '▶';
      }});
    }}
  }}

  function nextTrack() {{
    if (isShuffle && tracks.length > 1) {{
      let nextIdx;
      do {{
        nextIdx = Math.floor(Math.random() * tracks.length);
      }} while (nextIdx === currentIndex);
      loadTrack(nextIdx, true);
    }} else {{
      loadTrack(currentIndex + 1, true);
    }}
  }}

  playBtn.addEventListener('click', () => {{
    initAudioEngine();
    if (audio.paused) {{
      audio.play();
    }} else {{
      audio.pause();
    }}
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

  audio.addEventListener('ended', () => {{
    if (!audio.loop) nextTrack();
  }});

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

  function updateEQUI() {{
    const b = parseFloat(bassSlider.value);
    const m = parseFloat(midSlider.value);
    const t = parseFloat(trebleSlider.value);

    bassVal.textContent = (b >= 0 ? '+' : '') + b + 'dB';
    midVal.textContent = (m >= 0 ? '+' : '') + m + 'dB';
    trebleVal.textContent = (t >= 0 ? '+' : '') + t + 'dB';

    if (bassFilter) bassFilter.gain.value = b;
    if (midFilter) midFilter.gain.value = m;
    if (trebleFilter) trebleFilter.gain.value = t;
  }}

  [bassSlider, midSlider, trebleSlider].forEach(s => {{
    s.addEventListener('input', () => {{
      presetBtns.forEach(b => b.classList.remove('active'));
      updateEQUI();
    }});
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
      bassSlider.value = b;
      midSlider.value = m;
      trebleSlider.value = t;
      updateEQUI();
    }});
  }});

  compStatus.addEventListener('click', () => {{
    compEnabled = !compEnabled;
    compStatus.textContent = compEnabled ? 'คุมเสียงแน่น: เปิด' : 'คุมเสียงแน่น: ปิด';
    compStatus.style.color = compEnabled ? '#39ff14' : '#64748b';
    connectGraph();
  }});

  function drawVisualizer() {{
    requestAnimationFrame(drawVisualizer);

    const w = canvas.getBoundingClientRect().width;
    const h = canvas.getBoundingClientRect().height;
    ctx.clearRect(0, 0, w, h);

    if (!analyser) return;
    analyser.getByteFrequencyData(dataArray);

    let bassSum = 0;
    for (let i = 0; i < 6; i++) bassSum += dataArray[i];
    const bassAvg = bassSum / 6;
    const scale = 1 + (bassAvg / 255) * 0.08;
    const glow = 16 + (bassAvg / 255) * 32;
    logoRing.style.transform = `scale(${{scale.toFixed(3)}})`;
    logoRing.style.boxShadow = `0 0 ${{glow.toFixed(0)}}px rgba(0, 240, 255, 0.55)`;

    const barCount = 44;
    const gap = 3;
    const barWidth = (w - gap * (barCount - 1)) / barCount;

    if (peaks.length !== barCount) peaks = new Array(barCount).fill(0);

    for (let i = 0; i < barCount; i++) {{
      const val = dataArray[i] / 255;
      const barH = Math.max(3, val * (h - 14));
      const x = i * (barWidth + gap);
      const y = h - barH;

      const grad = ctx.createLinearGradient(0, h, 0, 0);
      grad.addColorStop(0, '#0066ff');
      grad.addColorStop(0.55, '#00f0ff');
      grad.addColorStop(1, '#39ff14');

      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.roundRect(x, y, barWidth, barH, [3, 3, 0, 0]);
      ctx.fill();

      if (barH > peaks[i]) {{
        peaks[i] = barH;
      }} else {{
        peaks[i] = Math.max(0, peaks[i] - 1.2);
      }}

      ctx.fillStyle = '#ffffff';
      ctx.fillRect(x, h - peaks[i] - 4, barWidth, 2.5);
    }}
  }}

  loadTrack(0, false);
</script>
</body>
</html>
"""

components.html(html_code, height=820, scrolling=True)
