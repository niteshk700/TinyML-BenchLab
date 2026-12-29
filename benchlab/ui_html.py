"""TinyML BenchLab — Ultra-Clean Linear / Vercel Style UI (v2.0)."""

UI_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><title>TinyML BenchLab</title>
<style>
  :root {
    --bg: #FFFFFF;
    --sidebar: #FAFAFA;
    --surface: #FFFFFF;
    --muted-bg: #F4F4F5;
    --ink: #09090B;
    --ink-2: #3F3F46;
    --muted: #71717A;
    --border: #E4E4E7;
    --border-soft: #F4F4F5;
    --accent: #2563EB;
    --accent-soft: #EFF6FF;
    --ok: #16A34A;
    --ok-soft: #F0FDF4;
    --warn: #CA8A04;
    --warn-soft: #FEFCE8;
    --err: #DC2626;
    --err-soft: #FEF2F2;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", Inter, "Segoe UI", sans-serif;
    font-size: 13px; line-height: 1.45; color: var(--ink); background: var(--bg);
    -webkit-font-smoothing: antialiased; letter-spacing: -0.006em;
  }
  .app { display: grid; grid-template-columns: 204px 1fr; height: 100vh; }

  /* Sidebar */
  aside {
    background: var(--sidebar); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; padding: 14px 10px;
  }
  .brand {
    display: flex; align-items: center; gap: 9px; padding: 4px 8px 16px;
  }
  .logo-mark {
    width: 24px; height: 24px; border-radius: 6px; background: var(--ink);
    color: #fff; font-size: 11px; font-weight: 700; display: grid; place-items: center;
  }
  .brand-title { font-size: 13.5px; font-weight: 600; color: var(--ink); letter-spacing: -0.02em; }
  .nav-sec { font-size: 10.5px; font-weight: 500; color: var(--muted); padding: 14px 8px 4px; }
  .nav-btn {
    display: flex; align-items: center; gap: 8px; width: 100%; border: none;
    background: transparent; color: var(--ink-2); padding: 6.5px 8px; border-radius: 6px;
    font-size: 13px; font-weight: 500; cursor: pointer; text-align: left; font-family: inherit;
    transition: background 0.1s, color 0.1s;
  }
  .nav-btn svg { width: 14px; height: 14px; stroke: currentColor; fill: none; stroke-width: 1.8; opacity: 0.7; }
  .nav-btn:hover { background: #EFEFF1; color: var(--ink); }
  .nav-btn.active { background: #ECECEF; color: var(--ink); font-weight: 600; }
  .nav-btn.active svg { opacity: 1; color: var(--accent); stroke: var(--accent); }
  .nav-lbl { flex: 1; }
  .nav-cnt { font-size: 11px; color: var(--muted); font-variant-numeric: tabular-nums; }
  .sidebar-foot {
    margin-top: auto; padding: 10px 8px 2px; border-top: 1px solid var(--border);
    font-size: 11.5px; color: var(--muted); display: flex; align-items: center; gap: 7px;
  }
  .status-dot { width: 7px; height: 7px; border-radius: 50%; background: #D4D4D8; flex-shrink: 0; }
  .status-dot.ok { background: var(--ok); }

  /* Main Area */
  main { display: flex; flex-direction: column; height: 100vh; overflow: hidden; background: var(--bg); }
  .topbar {
    height: 50px; min-height: 50px; padding: 0 24px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between;
  }
  .topbar-title { font-size: 14px; font-weight: 600; letter-spacing: -0.02em; }
  .topbar-right { display: flex; align-items: center; gap: 8px; }

  .view { display: none; flex: 1; overflow-y: auto; }
  .view.active { display: flex; flex-direction: column; }

  /* Buttons (Crisp Vercel style) */
  button, a.btn {
    height: 32px; padding: 0 12px; border-radius: 6px; font-size: 12.5px; font-weight: 500;
    border: 1px solid var(--border); background: var(--bg); color: var(--ink);
    cursor: pointer; font-family: inherit; display: inline-flex; align-items: center; gap: 6px;
    text-decoration: none; white-space: nowrap; transition: background 0.1s, border-color 0.1s;
  }
  button:hover:not(:disabled), a.btn:hover { background: var(--muted-bg); border-color: #D4D4D8; }
  button.primary, a.btn.primary { background: var(--ink); color: #fff; border-color: var(--ink); }
  button.primary:hover:not(:disabled), a.btn.primary:hover { background: #27272A; }
  button.accent { background: var(--accent); color: #fff; border-color: var(--accent); }
  button.accent:hover:not(:disabled) { background: #1D4ED8; }
  button.danger { color: var(--err); border-color: #FECACA; }
  button.danger:hover:not(:disabled) { background: var(--err-soft); }
  button:disabled { opacity: 0.42; cursor: not-allowed; }
  button.xs, a.btn.xs { height: 26px; padding: 0 9px; font-size: 11.5px; }

  /* Form controls */
  select, input[type=text], input[type=number] {
    height: 32px; padding: 0 10px; border: 1px solid var(--border); border-radius: 6px;
    background: var(--bg); color: var(--ink); font-size: 12.5px; font-family: inherit; outline: none;
  }
  select:focus, input:focus { border-color: var(--accent); box-shadow: 0 0 0 2px rgba(37,99,235,0.12); }
  label.fld { display: block; font-size: 11.5px; font-weight: 500; color: var(--muted); margin-bottom: 4px; }

  /* Inline Run Strip (ZERO nested cards!) */
  .run-strip {
    padding: 12px 24px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap; background: var(--bg);
  }
  .seg {
    display: inline-flex; background: var(--muted-bg); padding: 2px; border-radius: 6px;
  }
  .seg button {
    height: 26px; padding: 0 10px; font-size: 12px; border: none; background: transparent;
    color: var(--muted); border-radius: 4.5px; font-weight: 500;
  }
  .seg button.active { background: #fff; color: var(--ink); box-shadow: 0 1px 2px rgba(0,0,0,0.06); }
  .sep { width: 1px; height: 20px; background: var(--border); }

  /* Thin KPI Strip (flat hairline dividers, no boxes!) */
  .kpi-strip {
    display: grid; grid-template-columns: repeat(4, 1fr);
    border-bottom: 1px solid var(--border);
  }
  .kpi-cell { padding: 14px 24px; border-right: 1px solid var(--border); }
  .kpi-cell:last-child { border-right: none; }
  .kpi-lbl { font-size: 11.5px; color: var(--muted); font-weight: 500; }
  .kpi-val { font-size: 24px; font-weight: 650; letter-spacing: -0.03em; margin-top: 2px; font-variant-numeric: tabular-nums; }
  .kpi-unit { font-size: 12px; font-weight: 400; color: var(--muted); margin-left: 3px; }

  .progress-rail { height: 2px; background: var(--border-soft); width: 100%; }
  .progress-fill { height: 100%; width: 0%; background: var(--accent); transition: width 0.15s; }

  /* Full-height split workspace (NO scrolling on Run page!) */
  .run-body {
    flex: 1; display: grid; grid-template-columns: 1.55fr 1fr; min-height: 0;
  }
  .chart-pane {
    padding: 18px 24px; border-right: 1px solid var(--border);
    display: flex; flex-direction: column; min-height: 0;
  }
  .pane-head {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 10px;
  }
  .pane-title { font-size: 12.5px; font-weight: 600; color: var(--ink); }
  .pane-sub { font-size: 11.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
  .chart-fill { flex: 1; min-height: 0; display: flex; }
  .chart-fill svg { width: 100%; height: 100%; }

  .log-pane { display: flex; flex-direction: column; min-height: 0; background: #0C0C0E; }
  .log-head {
    padding: 10px 16px; border-bottom: 1px solid #27272A;
    display: flex; align-items: center; justify-content: space-between;
    color: #A1A1AA; font-size: 11.5px; font-weight: 500;
  }
  .log-head button {
    height: 22px; padding: 0 8px; font-size: 11px; background: transparent;
    border-color: #3F3F46; color: #D4D4D8;
  }
  .log-head button:hover { background: #18181B; }
  .terminal {
    flex: 1; overflow-y: auto; padding: 12px 16px; margin: 0;
    font-family: "SF Mono", ui-monospace, Menlo, monospace;
    font-size: 11.5px; line-height: 1.55; color: #E4E4E7; white-space: pre-wrap;
  }

  /* Generic clean pages */
  .page-pad { padding: 22px 26px; max-width: 1140px; }
  .section { padding-bottom: 22px; margin-bottom: 22px; border-bottom: 1px solid var(--border); }
  .section:last-child { border-bottom: none; }
  .sec-title { font-size: 14px; font-weight: 600; letter-spacing: -0.01em; margin: 0 0 4px; }
  .sec-desc { font-size: 12.5px; color: var(--muted); margin: 0 0 14px; }
  .row2 { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
  .row3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  .row4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }

  /* Clean tables */
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th {
    text-align: left; padding: 8px 10px; font-size: 11.5px; font-weight: 500;
    color: var(--muted); border-bottom: 1px solid var(--border);
  }
  td { padding: 10px 10px; border-bottom: 1px solid var(--border-soft); vertical-align: middle; }
  tr:hover td { background: var(--sidebar); }
  .empty { padding: 28px; text-align: center; color: var(--muted); font-size: 12.5px; }

  .tag {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 2px 8px; border-radius: 99px; font-size: 11px; font-weight: 500;
    background: var(--muted-bg); color: var(--ink-2);
  }
  .tag.ok { background: var(--ok-soft); color: var(--ok); }
  .tag.warn { background: var(--warn-soft); color: var(--warn); }
  .tag.err { background: var(--err-soft); color: var(--err); }

  .chart-panel { border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; background: #fff; }
  .chart-panel svg { width: 100%; height: 220px; display: block; }
  .out-box { background: #0C0C0E; color: #E4E4E7; border-radius: 8px; padding: 12px 14px; font-family: "SF Mono", ui-monospace, monospace; font-size: 11.5px; line-height: 1.5; max-height: 200px; overflow-y: auto; white-space: pre-wrap; }

  .modal-bg { position: fixed; inset: 0; background: rgba(9,9,11,0.4); display: none; align-items: center; justify-content: center; z-index: 99; }
  .modal-bg.show { display: flex; }
  .modal { background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 20px 22px; width: 640px; max-width: 92vw; max-height: 84vh; overflow-y: auto; box-shadow: 0 24px 60px rgba(0,0,0,0.18); }

  /* Responsive Breakpoints (Laptop, Split-Screen, Tablet, Mobile) */
  .table-scroll { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
  @media (max-width: 1120px) {
    .row4 { grid-template-columns: repeat(2, 1fr); }
    .run-body { grid-template-columns: 1.25fr 1fr; }
  }
  @media (max-width: 900px) {
    html, body { overflow: auto; }
    .app { grid-template-columns: 1fr; height: auto; min-height: 100vh; }
    main { height: auto; overflow: visible; }
    aside {
      flex-direction: row; align-items: center; overflow-x: auto;
      border-right: none; border-bottom: 1px solid var(--border);
      padding: 8px 10px; gap: 4px; position: sticky; top: 0; z-index: 30;
    }
    .brand { padding: 0 10px 0 4px; border-right: 1px solid var(--border); margin-right: 4px; flex-shrink: 0; }
    .nav-sec, .sidebar-foot, .nav-cnt { display: none; }
    .nav-btn { width: auto; flex-shrink: 0; padding: 6px 10px; }
    .topbar { height: auto; min-height: 48px; padding: 8px 14px; flex-wrap: wrap; gap: 8px; }
    .run-strip { padding: 10px 14px; }
    .kpi-strip { grid-template-columns: repeat(2, 1fr); }
    .kpi-cell { padding: 12px 14px; border-bottom: 1px solid var(--border); }
    .run-body { grid-template-columns: 1fr; }
    .chart-pane { border-right: none; border-bottom: 1px solid var(--border); min-height: 260px; }
    .log-pane { min-height: 220px; }
    .row2, .row3, .row4 { grid-template-columns: 1fr; }
    .page-pad { padding: 16px 14px; }
  }
  @media (max-width: 560px) {
    .brand-title { display: none; }
    .topbar-right { width: 100%; justify-content: flex-end; flex-wrap: wrap; }
    .run-strip select, .run-strip input { width: 100% !important; }
    .kpi-val { font-size: 20px; }
  }
</style>
</head>
<body>
<div class="app">
  <aside>
    <div class="brand">
      <div class="logo-mark">TB</div>
      <div class="brand-title">TinyML BenchLab</div>
    </div>

    <div class="nav-sec">Workspace</div>
    <button class="nav-btn active" onclick="go('run', this)">
      <svg viewBox="0 0 24 24"><polygon points="6 4 20 12 6 20 6 4"/></svg>
      <span class="nav-lbl">Run</span>
    </button>
    <button class="nav-btn" onclick="go('devices', this)">
      <svg viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4"/></svg>
      <span class="nav-lbl">Devices</span>
      <span class="nav-cnt" id="navDev">0</span>
    </button>
    <button class="nav-btn" onclick="go('firmware', this)">
      <svg viewBox="0 0 24 24"><path d="M12 2 2 7l10 5 10-5-10-5z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/></svg>
      <span class="nav-lbl">Firmware</span>
    </button>

    <div class="nav-sec">Analysis</div>
    <button class="nav-btn" onclick="go('results', this)">
      <svg viewBox="0 0 24 24"><path d="M18 20V10M12 20V4M6 20v-6"/></svg>
      <span class="nav-lbl">Results</span>
    </button>
    <button class="nav-btn" onclick="go('records', this)">
      <svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h10"/></svg>
      <span class="nav-lbl">Records</span>
      <span class="nav-cnt" id="navRec">0</span>
    </button>
    <button class="nav-btn" onclick="go('tools', this)">
      <svg viewBox="0 0 24 24"><path d="m14.7 6.3 3 3-9.4 9.4-3-3 9.4-9.4z"/><path d="m18 3 3 3"/></svg>
      <span class="nav-lbl">Lab Tools</span>
    </button>

    <div class="nav-sec">System</div>
    <button class="nav-btn" onclick="go('reports', this)">
      <svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/></svg>
      <span class="nav-lbl">Reports</span>
    </button>
    <button class="nav-btn" onclick="go('settings', this)">
      <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M2 12h3M19 12h3"/></svg>
      <span class="nav-lbl">Settings</span>
    </button>

    <div class="sidebar-foot">
      <span class="status-dot" id="footDot"></span>
      <span id="footTxt">No board</span>
    </div>
  </aside>

  <main>
    <div class="topbar">
      <div class="topbar-title" id="topTitle">Run</div>
      <div class="topbar-right">
        <span class="tag" id="topFw">Disconnected</span>
        <button class="xs" onclick="refreshDevices()">Rescan</button>
        <button class="xs danger" id="cancelBtn" onclick="cancelRun()" disabled>Cancel</button>
        <button class="xs primary" id="startBtn" onclick="startBenchmark()" disabled>Run Benchmark</button>
      </div>
    </div>

    <!-- 1. RUN VIEW (Zero scroll, single clean full-viewport workbench!) -->
    <div id="v-run" class="view active">
      <div class="run-strip">
        <div class="seg" id="modelSeg">
          <button onclick="setPreset('small')" id="mp-small">Small MLP</button>
          <button onclick="setPreset('std')" id="mp-std" class="active">Standard MLP</button>
          <button onclick="setPreset('wide')" id="mp-wide">Wide MLP</button>
        </div>
        <div class="sep"></div>
        <select id="datasetSel" style="width:210px"></select>
        <div style="display:flex;align-items:center;gap:6px">
          <span style="font-size:12px;color:var(--muted)">Trials</span>
          <input type="number" id="cfgTrials" value="30" min="1" max="1000000" style="width:92px">
        </div>
        <div style="margin-left:auto;font-size:12px;color:var(--muted)" id="runState">Idle</div>
      </div>

      <div class="progress-rail"><div class="progress-fill" id="pbar"></div></div>

      <div class="kpi-strip">
        <div class="kpi-cell"><div class="kpi-lbl">Mean Latency</div><div class="kpi-val" id="kLat">—</div></div>
        <div class="kpi-cell"><div class="kpi-lbl">Throughput</div><div class="kpi-val" id="kIps">—</div></div>
        <div class="kpi-cell"><div class="kpi-lbl">Tensor Arena</div><div class="kpi-val" id="kArena">—</div></div>
        <div class="kpi-cell"><div class="kpi-lbl">Free Heap</div><div class="kpi-val" id="kHeap">—</div></div>
      </div>

      <div class="run-body">
        <div class="chart-pane">
          <div class="pane-head">
            <span class="pane-title">Inference Latency per Trial</span>
            <span class="pane-sub" id="kModel">Waiting for board</span>
          </div>
          <div class="chart-fill">
            <svg id="liveChart" viewBox="0 0 640 300" preserveAspectRatio="xMidYMid meet">
              <text x="320" y="150" text-anchor="middle" fill="#A1A1AA" font-size="13">Click Run Benchmark to stream live hardware trials</text>
            </svg>
          </div>
        </div>
        <div class="log-pane">
          <div class="log-head">
            <span>Serial Output</span>
            <button onclick="document.getElementById('liveConsole').textContent=''">Clear</button>
          </div>
          <pre class="terminal" id="liveConsole">BenchLab v2.0 ready.</pre>
        </div>
      </div>
    </div>

    <!-- 2. DEVICES -->
    <div id="v-devices" class="view">
      <div class="page-pad">
        <div class="section">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
            <div><h3 class="sec-title">Connected Devices</h3><p class="sec-desc" style="margin:0">Automatic ESP32 and ESP8266 detection over USB serial.</p></div>
            <div class="seg">
              <button id="pfAll" class="active" onclick="setPlatform('all')">All</button>
              <button id="pf32" onclick="setPlatform('ESP32')">ESP32</button>
              <button id="pf8266" onclick="setPlatform('ESP8266')">ESP8266</button>
            </div>
          </div>
          <table>
            <thead><tr><th>Board</th><th>MCU</th><th>Port</th><th>VID:PID</th><th>Firmware</th><th></th></tr></thead>
            <tbody id="dmBody"></tbody>
          </table>
        </div>
        <div class="section">
          <h3 class="sec-title">Handshake Log</h3>
          <pre class="out-box" id="dmConsole">Click Verify on a connected device to inspect its firmware and clock speed.</pre>
        </div>
      </div>
    </div>

    <!-- 3. FIRMWARE -->
    <div id="v-firmware" class="view">
      <div class="page-pad">
        <div class="section">
          <h3 class="sec-title">Compile &amp; Flash</h3>
          <p class="sec-desc">Generate and upload benchmark firmware via PlatformIO Core.</p>
          <div class="row4">
            <div><label class="fld">Port</label><select id="fwPort" style="width:100%"></select></div>
            <div><label class="fld">Target</label><select id="fwBoard" style="width:100%" onchange="document.getElementById('fwCpu').value=this.value==='esp32dev'?240:160"><option value="esp32dev">ESP32 (esp32dev)</option><option value="nodemcuv2">ESP8266 (nodemcuv2)</option></select></div>
            <div><label class="fld">Preset</label><select id="fwPreset" style="width:100%"><option value="small">Small INT8 MLP</option><option value="std" selected>Standard INT8 MLP</option><option value="wide">Wide INT8 MLP</option></select></div>
            <div><label class="fld">Trials / MHz</label><div style="display:flex;gap:6px"><input type="number" id="fwTrials" value="30" style="width:50%"><input type="number" id="fwCpu" value="240" style="width:50%"></div></div>
          </div>
          <div style="display:flex;gap:8px;margin-top:14px">
            <button class="primary" id="btnFlash" onclick="runFlash('upload')">Compile &amp; Flash</button>
            <button onclick="runFlash('build')">Compile Only</button>
          </div>
          <pre class="out-box" id="fwConsole" style="margin-top:14px">Ready.</pre>
        </div>
        <div class="section">
          <h3 class="sec-title">Build History</h3>
          <table><thead><tr><th>Date</th><th>Port</th><th>Board</th><th>Preset</th><th>Trials</th><th>MHz</th><th>Status</th></tr></thead><tbody id="bldBody"></tbody></table>
        </div>
      </div>
    </div>

    <!-- 4. RESULTS -->
    <div id="v-results" class="view">
      <div class="page-pad">
        <div class="section">
          <h3 class="sec-title">ESP32 vs. ESP8266 Summary</h3>
          <table><thead><tr><th>Platform</th><th>Runs</th><th>Mean Latency</th><th>Best Latency</th><th>Mean IPS</th><th>Arena</th><th>Free Heap</th></tr></thead><tbody id="espSplit"></tbody></table>
        </div>
        <div class="row2" style="margin-bottom:18px">
          <div class="chart-panel"><div class="pane-title" style="margin-bottom:8px">Latency Distribution (ms)</div><svg id="chBox" viewBox="0 0 520 220"></svg></div>
          <div class="chart-panel"><div class="pane-title" style="margin-bottom:8px">Throughput (IPS)</div><svg id="chIps" viewBox="0 0 520 220"></svg></div>
        </div>
        <div class="row2">
          <div class="chart-panel"><div class="pane-title" style="margin-bottom:8px">Tensor Arena (Bytes)</div><svg id="chArena" viewBox="0 0 520 220"></svg></div>
          <div class="chart-panel"><div class="pane-title" style="margin-bottom:8px">Free Heap (Bytes)</div><svg id="chHeap" viewBox="0 0 520 220"></svg></div>
        </div>
      </div>
    </div>

    <!-- 5. RECORDS -->
    <div id="v-records" class="view">
      <div class="page-pad">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
          <h3 class="sec-title" style="margin:0">Experiment Records</h3>
          <input type="text" id="recSearch" placeholder="Filter by model, MCU, or ID…" oninput="renderRecords()" style="width:240px">
        </div>
        <table><thead><tr><th>ID</th><th>Date</th><th>MCU</th><th>Model</th><th>Dataset</th><th>n</th><th>Mean (ms)</th><th>Status</th><th></th></tr></thead><tbody id="recBody"></tbody></table>
      </div>
    </div>

    <!-- 6. LAB TOOLS -->
    <div id="v-tools" class="view">
      <div class="page-pad">
        <div class="section">
          <h3 class="sec-title">Linker-Overflow &amp; OpResolver Predictor</h3>
          <p class="sec-desc">Estimate ESP32/ESP8266 static DRAM fit and generate minimal <code>MicroMutableOpResolver&lt;N&gt;</code> code.</p>
          <div class="row3">
            <div><label class="fld">Est. Arena (B)</label><input type="number" id="fArena" value="22232" style="width:100%"></div>
            <div><label class="fld">Flash (B)</label><input type="number" id="fFlash" value="10408" style="width:100%"></div>
            <div><label class="fld">Operators</label><input type="text" id="fOps" value="CONV_2D, FULLY_CONNECTED, SOFTMAX" style="width:100%"></div>
          </div>
          <div style="display:flex;gap:8px;margin-top:12px">
            <button class="primary" onclick="runFeas()">Predict</button>
            <label class="btn" style="cursor:pointer">Audit .tflite<input type="file" accept=".tflite" style="display:none" onchange="auditTfl(this)"></label>
          </div>
          <div id="feasOut" style="margin-top:14px"></div>
        </div>
        <div class="row2">
          <div class="section" style="border:none">
            <h3 class="sec-title">Bare-Metal vs. TFLM Overhead</h3>
            <div class="row2" style="gap:8px">
              <div><label class="fld">Bare-Metal (ms)</label><input type="number" step="0.001" id="ovB" value="0.184" style="width:100%"></div>
              <div><label class="fld">TFLM (ms)</label><input type="number" step="0.01" id="ovT" value="1.69" style="width:100%"></div>
            </div>
            <button style="margin-top:10px" onclick="calcOv()">Compute Tax</button>
            <div id="ovOut" style="margin-top:8px;font-size:12.5px;color:var(--muted)"></div>
          </div>
          <div class="section" style="border:none">
            <h3 class="sec-title">Phase-Isolated Power &amp; EDP</h3>
            <div class="row3" style="gap:8px">
              <div><label class="fld">V</label><input type="number" step="0.1" id="pV" value="3.3" style="width:100%"></div>
              <div><label class="fld">Idle mA</label><input type="number" id="pPre" value="20" style="width:100%"></div>
              <div><label class="fld">Active mA</label><input type="number" id="pInf" value="85" style="width:100%"></div>
            </div>
            <button style="margin-top:10px" onclick="calcEdp()">Compute EDP</button>
            <div id="edpOut" style="margin-top:8px;font-size:12.5px;color:var(--muted)"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- 7. REPORTS -->
    <div id="v-reports" class="view">
      <div class="page-pad">
        <div class="section">
          <h3 class="sec-title">Export &amp; Reproducibility</h3>
          <p class="sec-desc">Download all experiments as a verified reproducibility archive or standalone format.</p>
          <div style="display:flex;flex-wrap:wrap;gap:8px">
            <a class="btn primary" href="/api/export/bundle">Reproducibility Bundle (.zip)</a>
            <a class="btn" href="/api/export/pdf">PDF Report</a>
            <a class="btn" href="/api/export/xlsx">Excel (.xlsx)</a>
            <a class="btn" href="/api/export/csv">CSV</a>
            <a class="btn" href="/api/export/json">JSON</a>
            <a class="btn" href="/api/export/md">Markdown</a>
          </div>
        </div>
      </div>
    </div>

    <!-- 8. SETTINGS -->
    <div id="v-settings" class="view">
      <div class="page-pad">
        <div class="section">
          <h3 class="sec-title">Defaults</h3>
          <div class="row2">
            <div><label class="fld">Researcher</label><input type="text" id="setRes" style="width:100%"></div>
            <div><label class="fld">Project</label><input type="text" id="setProj" style="width:100%"></div>
          </div>
          <div class="row4" style="margin-top:12px">
            <div><label class="fld">Baud Rate</label><select id="setBaud" style="width:100%"><option>115200</option><option>230400</option><option>921600</option></select></div>
            <div><label class="fld">Timeout (s)</label><input type="number" id="setTo" value="25" style="width:100%"></div>
            <div><label class="fld">Warm-up</label><input type="number" id="setWm" value="5" style="width:100%"></div>
            <div><label class="fld">Auto-Reset</label><select id="setRs" style="width:100%"><option value="1">Enabled</option><option value="0">Disabled</option></select></div>
          </div>
          <div style="display:flex;gap:8px;align-items:center;margin-top:16px">
            <button class="primary" onclick="saveSet()">Save</button>
            <button onclick="bakDb()">Backup Database</button>
            <span id="setMsg" style="font-size:12px;color:var(--ok)"></span>
          </div>
        </div>
      </div>
    </div>
  </main>
</div>

<div class="modal-bg" id="detModal">
  <div class="modal">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <strong id="detTitle" style="font-size:14px">Details</strong>
      <button class="xs" onclick="document.getElementById('detModal').classList.remove('show')">Close</button>
    </div>
    <div id="detBody"></div>
  </div>
</div>

<script>
const TITLES={run:'Run',devices:'Devices',firmware:'Firmware',results:'Results',records:'Records',tools:'Lab Tools',reports:'Reports',settings:'Settings'};
let DEVICES=[],DATASETS=[],PRESETS={},EXPS=[],TRIALS=[],ES=null,SEL='std',PF='all';

function go(id,btn){
  document.querySelectorAll('.view').forEach(v=>v.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b=>b.classList.remove('active'));
  document.getElementById('v-'+id).classList.add('active');
  if(btn) btn.classList.add('active');
  document.getElementById('topTitle').textContent=TITLES[id]||id;
  if(id==='results') renderResults();
  if(id==='records') renderRecords();
  if(id==='firmware') loadBuilds();
}
function setPreset(k){
  SEL=k;
  ['small','std','wide'].forEach(x=>document.getElementById('mp-'+x).classList.toggle('active',x===k));
}
function log(id,t){const el=document.getElementById(id);el.textContent+='\n'+t;el.scrollTop=el.scrollHeight;}
function nice(mn,mx,c=4){if(mx<=mn)mx=mn+1;const r=(mx-mn)/c,m=Math.pow(10,Math.floor(Math.log10(r))),n=r/m,s=(n<=1?1:n<=2?2:n<=5?5:10)*m,o=[];for(let v=Math.floor(mn/s)*s;v<=Math.ceil(mx/s)*s+s*0.001;v+=s)o.push(+v.toFixed(6));return o;}
function fmt(v){return Math.abs(v)>=10000?(v/1000).toFixed(1)+'k':Math.abs(v)>=100?v.toFixed(0):Math.abs(v)>=10?v.toFixed(1):v.toFixed(2);}

async function boot(){
  const s=await (await fetch('/api/bootstrap')).json();
  PRESETS=s.presets; DATASETS=s.datasets; EXPS=s.experiments;
  document.getElementById('datasetSel').innerHTML=DATASETS.map(d=>`<option value="${d.path}">${d.name}</option>`).join('');
  document.getElementById('setRes').value=s.settings.researcher||'Nitesh Kumar';
  document.getElementById('setProj').value=s.settings.project||'';
  document.getElementById('setBaud').value=s.settings.default_baud||'115200';
  document.getElementById('navRec').textContent=EXPS.length;
  await refreshDevices();
  renderRecords(); renderResults();
}

function setPlatform(pf){
  PF=pf;
  ['All','32','8266'].forEach(k=>{const el=document.getElementById('pf'+k);if(el)el.classList.toggle('active',(pf==='all'&&k==='All')||(pf==='ESP32'&&k==='32')||(pf==='ESP8266'&&k==='8266'));});
  renderDevices();
}

function renderDevices(){
  document.getElementById('navDev').textContent=DEVICES.length;
  const fd=document.getElementById('footDot'),ft=document.getElementById('footTxt'),tf=document.getElementById('topFw'),sb=document.getElementById('startBtn');
  if(DEVICES.length){
    const d=DEVICES[0]; fd.classList.add('ok'); ft.textContent=`${d.mcu} · ${d.port.split('/').pop()}`;
    tf.className='tag '+((d.firmware_status||'').includes('Verified')?'ok':'warn'); tf.textContent=d.firmware_status||'Connected';
    sb.disabled=false;
  } else {
    fd.classList.remove('ok'); ft.textContent='No board'; tf.className='tag'; tf.textContent='Disconnected'; sb.disabled=true;
  }
  const sh=DEVICES.filter(d=>PF==='all'||(d.mcu||'').toUpperCase().includes(PF));
  document.getElementById('dmBody').innerHTML=sh.length?sh.map((d,i)=>`<tr><td><strong>${d.board_name}</strong></td><td>${d.mcu}</td><td><code>${d.port}</code></td><td>${d.vid_pid}</td><td><span class="tag ${(d.firmware_status||'').includes('Verified')?'ok':'warn'}">${d.firmware_status}</span></td><td style="text-align:right"><button class="xs" onclick="autoId('${d.port}',${i})">Verify</button></td></tr>`).join(''):`<tr><td colspan="6" class="empty">No matching USB board connected.</td></tr>`;
  document.getElementById('fwPort').innerHTML=DEVICES.length?DEVICES.map(d=>`<option value="${d.port}">${d.board_name} (${d.port})</option>`).join(''):'<option value="">No board</option>';
}

async function refreshDevices(){
  DEVICES=(await (await fetch('/api/devices')).json()).devices;
  renderDevices();
  for(let i=0;i<DEVICES.length;i++){
    if((DEVICES[i].mcu||'').includes('/')||(DEVICES[i].mcu||'').includes('Unverified')) autoId(DEVICES[i].port,i);
  }
}

async function autoId(port,i){
  if(DEVICES[i]){DEVICES[i].firmware_status='Identifying…';renderDevices();}
  const r=await (await fetch(`/api/probe?port=${encodeURIComponent(port)}`)).json();
  if(DEVICES[i]&&r.ok){
    if(r.mcu) DEVICES[i].mcu=r.mcu;
    if(r.board_name) DEVICES[i].board_name=r.board_name;
    DEVICES[i].firmware_status=r.firmware_status||'Identified';
    if(r.pio_board==='esp32dev'||r.pio_board==='nodemcuv2'){
      document.getElementById('fwBoard').value=r.pio_board;
      document.getElementById('fwCpu').value=r.cpu_mhz||(r.pio_board==='esp32dev'?240:160);
    }
  }
  log('dmConsole',JSON.stringify(r,null,2));
  renderDevices();
}

function drawLive(){
  const svg=document.getElementById('liveChart'); if(!TRIALS.length) return;
  const W=640,H=300,pL=48,pR=20,pT=22,pB=28,n=TRIALS.length;
  const mn=Math.min(...TRIALS),mx=Math.max(...TRIALS),avg=TRIALS.reduce((a,b)=>a+b,0)/n;
  const pad=Math.max((mx-mn)*0.3,avg*0.06,0.01),tk=nice(Math.max(0,mn-pad),mx+pad,4);
  const y0=tk[0],y1=tk[tk.length-1];
  const xp=i=>pL+(i/Math.max(n-1,1))*(W-pL-pR),yp=v=>H-pB-((v-y0)/Math.max(y1-y0,1e-6))*(H-pT-pB);
  const pts=TRIALS.map((v,i)=>`${xp(i).toFixed(1)},${yp(v).toFixed(1)}`).join(' ');
  svg.innerHTML=`
    <defs><linearGradient id="gBlue" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#2563EB" stop-opacity="0.18"/><stop offset="100%" stop-color="#2563EB" stop-opacity="0"/></linearGradient></defs>
    ${tk.map(t=>`<line x1="${pL}" y1="${yp(t)}" x2="${W-pR}" y2="${yp(t)}" stroke="#F4F4F5"/><text x="${pL-8}" y="${yp(t)+4}" text-anchor="end" fill="#71717A" font-size="11">${fmt(t)}</text>`).join('')}
    <polygon points="${xp(0)},${H-pB} ${pts} ${xp(n-1)},${H-pB}" fill="url(#gBlue)"/>
    <line x1="${pL}" y1="${yp(avg)}" x2="${W-pR}" y2="${yp(avg)}" stroke="#2563EB" stroke-opacity="0.45" stroke-dasharray="4,4"/>
    <polyline fill="none" stroke="#2563EB" stroke-width="2" stroke-linejoin="round" points="${pts}"/>
    ${TRIALS.map((v,i)=>`<circle cx="${xp(i)}" cy="${yp(v)}" r="3" fill="#2563EB" stroke="#fff" stroke-width="1.4"><title>Trial ${i+1}: ${v.toFixed(3)} ms</title></circle>`).join('')}
    <text x="${pL}" y="14" fill="#09090B" font-size="11.5" font-weight="600">Mean ${avg.toFixed(3)} ms</text>
    <text x="${W-pR}" y="14" text-anchor="end" fill="#71717A" font-size="11">Min ${mn.toFixed(3)} · Max ${mx.toFixed(3)} ms · n=${n}</text>`;
}

function drawBar(id,items,unit){
  const svg=document.getElementById(id),W=520,H=220,pL=48,pR=16,pT=22,pB=42;
  const v=items.filter(d=>d.val!==null&&d.val!==undefined&&!isNaN(d.val));
  if(!v.length){svg.innerHTML=`<text x="${W/2}" y="${H/2}" text-anchor="middle" fill="#A1A1AA" font-size="12">No runs recorded yet</text>`;return;}
  const tk=nice(0,Math.max(...v.map(d=>d.val))*1.18,4),ym=tk[tk.length-1]||1,yp=x=>H-pB-(x/ym)*(H-pT-pB);
  const sl=(W-pL-pR)/v.length,bw=Math.min(46,sl*0.56);
  svg.innerHTML=`${tk.map(t=>`<line x1="${pL}" y1="${yp(t)}" x2="${W-pR}" y2="${yp(t)}" stroke="#F4F4F5"/><text x="${pL-7}" y="${yp(t)+4}" text-anchor="end" fill="#71717A" font-size="10.5">${fmt(t)}</text>`).join('')}
    ${v.map((d,i)=>{const cx=pL+i*sl+sl/2,y=yp(d.val),h=Math.max(2,H-pB-y);return `<rect x="${cx-bw/2}" y="${y}" width="${bw}" height="${h}" rx="4" fill="#2563EB"><title>${d.label}: ${d.val} ${unit}</title></rect><text x="${cx}" y="${Math.max(13,y-5)}" text-anchor="middle" fill="#09090B" font-size="10.5" font-weight="600">${fmt(d.val)}</text><text x="${cx}" y="${H-pB+16}" text-anchor="middle" fill="#52525B" font-size="10">${d.label.slice(0,13)}</text>`;}).join('')}`;
}

function drawBox(id,exps){
  const svg=document.getElementById(id),W=520,H=220,pL=48,pR=16,pT=22,pB=42;
  const v=exps.filter(e=>e.min_latency_ms!==null&&e.max_latency_ms!==null);
  if(!v.length){svg.innerHTML=`<text x="${W/2}" y="${H/2}" text-anchor="middle" fill="#A1A1AA" font-size="12">No runs recorded yet</text>`;return;}
  const tk=nice(Math.max(0,Math.min(...v.map(e=>e.min_latency_ms))*0.9),Math.max(...v.map(e=>e.max_latency_ms))*1.1,4);
  const yp=x=>H-pB-((x-tk[0])/Math.max(tk[tk.length-1]-tk[0],1e-6))*(H-pT-pB),sl=(W-pL-pR)/v.length,bw=Math.min(36,sl*0.48);
  svg.innerHTML=`${tk.map(t=>`<line x1="${pL}" y1="${yp(t)}" x2="${W-pR}" y2="${yp(t)}" stroke="#F4F4F5"/><text x="${pL-7}" y="${yp(t)+4}" text-anchor="end" fill="#71717A" font-size="10.5">${fmt(t)}</text>`).join('')}
    ${v.map((e,i)=>{const cx=pL+i*sl+sl/2,lo=yp(e.ci95_low_ms||e.min_latency_ms),hi=yp(e.ci95_high_ms||e.max_latency_ms);return `<line x1="${cx}" y1="${yp(e.max_latency_ms)}" x2="${cx}" y2="${yp(e.min_latency_ms)}" stroke="#09090B" stroke-width="1.5"/><rect x="${cx-bw/2}" y="${Math.min(lo,hi)}" width="${bw}" height="${Math.max(4,Math.abs(lo-hi))}" rx="2" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.6"/><line x1="${cx-bw/2}" y1="${yp(e.median_latency_ms)}" x2="${cx+bw/2}" y2="${yp(e.median_latency_ms)}" stroke="#2563EB" stroke-width="2.2"/><text x="${cx}" y="${H-pB+16}" text-anchor="middle" fill="#52525B" font-size="10">${(e.firmware_model||e.exp_id).slice(0,12)}</text>`;}).join('')}`;
}

function renderResults(){
  const ok=EXPS.filter(e=>e.status==='LIVE_HW_OK');
  document.getElementById('espSplit').innerHTML=['ESP32','ESP8266'].map(f=>{
    const g=ok.filter(e=>`${e.mcu||''} ${e.board_name||''}`.toUpperCase().includes(f));
    if(!g.length) return `<tr><td><strong>${f}</strong></td><td>0</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td></tr>`;
    const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null;
    const ml=avg(g.map(e=>e.mean_latency_ms).filter(v=>v!==null)),bl=Math.min(...g.map(e=>e.mean_latency_ms).filter(v=>v!==null));
    const mi=avg(g.map(e=>e.throughput_ips).filter(v=>v!==null)),ma=avg(g.map(e=>e.arena_used_bytes).filter(v=>v!==null)),mh=avg(g.map(e=>e.free_heap_after).filter(v=>v!==null));
    return `<tr><td><strong>${f}</strong></td><td>${g.length}</td><td>${ml!==null?ml.toFixed(3)+' ms':'—'}</td><td>${isFinite(bl)?bl.toFixed(3)+' ms':'—'}</td><td>${mi!==null?mi.toFixed(2):'—'}</td><td>${ma!==null?Math.round(ma).toLocaleString()+' B':'—'}</td><td>${mh!==null?Math.round(mh).toLocaleString()+' B':'—'}</td></tr>`;
  }).join('');
  const lb=e=>(e.firmware_model||e.exp_id).slice(0,14);
  drawBox('chBox',ok);
  drawBar('chIps',ok.map(e=>({label:lb(e),val:e.throughput_ips})),'IPS');
  drawBar('chArena',ok.map(e=>({label:lb(e),val:e.arena_used_bytes})),'B');
  drawBar('chHeap',ok.map(e=>({label:lb(e),val:e.free_heap_after})),'B');
}

function renderRecords(){
  document.getElementById('navRec').textContent=EXPS.length;
  const q=(document.getElementById('recSearch')?.value||'').toLowerCase();
  const list=EXPS.filter(e=>!q||`${e.exp_id} ${e.mcu} ${e.firmware_model} ${e.dataset_name}`.toLowerCase().includes(q));
  document.getElementById('recBody').innerHTML=list.length?list.map(e=>`<tr><td><code>${e.exp_id}</code></td><td>${e.created_at}</td><td>${e.mcu}</td><td>${e.firmware_model||'-'}</td><td>${e.dataset_name||'-'}</td><td>${e.completed_trials||0}</td><td>${e.mean_latency_ms??'-'}</td><td><span class="tag ${e.status==='LIVE_HW_OK'?'ok':'err'}">${e.status}</span></td><td style="text-align:right;white-space:nowrap"><button class="xs" onclick="viewExp('${e.exp_id}')">View</button> <a class="btn xs" href="/api/export/pdf?exp_id=${e.exp_id}">PDF</a> <button class="xs danger" onclick="delExp('${e.exp_id}')">Delete</button></td></tr>`).join(''):`<tr><td colspan="9" class="empty">No experiments recorded yet.</td></tr>`;
}

async function viewExp(id){
  const e=await (await fetch(`/api/experiment?id=${encodeURIComponent(id)}`)).json();
  document.getElementById('detTitle').textContent=`${e.exp_id} — ${e.firmware_model||''}`;
  document.getElementById('detBody').innerHTML=`<p style="font-size:12.5px;color:var(--muted)">Mean: <strong>${e.mean_latency_ms} ± ${e.std_latency_ms} ms</strong> · 95% CI: <strong>[${e.ci95_low_ms}, ${e.ci95_high_ms}]</strong> · Outliers: <strong>${e.outlier_count}</strong></p><pre class="out-box">${(e.trials||[]).map(t=>`#${t.trial_num}: ${t.inf_ms} ms (acq=${t.acq_us} us, pred=${t.pred_class}${t.is_outlier?' [OUTLIER]':''})`).join('\n')}</pre>`;
  document.getElementById('detModal').classList.add('show');
}
async function delExp(id){
  if(!confirm(`Delete ${id}?`))return;
  await fetch(`/api/experiment/delete?id=${encodeURIComponent(id)}`,{method:'POST'});
  EXPS=(await (await fetch('/api/experiments')).json()).experiments; renderRecords(); renderResults();
}
async function startBenchmark(){
  if(!DEVICES.length)return;
  const d=DEVICES[0]; TRIALS=[];
  document.getElementById('startBtn').disabled=true; document.getElementById('cancelBtn').disabled=false;
  document.getElementById('liveConsole').textContent=`[start] ${d.board_name} (${d.port})`;
  const qs=new URLSearchParams({port:d.port,board_name:d.board_name,mcu:d.mcu,vid_pid:d.vid_pid,dataset:document.getElementById('datasetSel').value,preset:SEL,researcher:document.getElementById('setRes').value,project:document.getElementById('setProj').value,baud:document.getElementById('setBaud').value,timeout:document.getElementById('setTo').value,trials:document.getElementById('cfgTrials').value,warmup:document.getElementById('setWm').value,reset:document.getElementById('setRs').value});
  ES=new EventSource('/api/run-stream?'+qs.toString());
  ES.onmessage=ev=>{
    const m=JSON.parse(ev.data);
    if(m.log) log('liveConsole',m.log);
    if(m.pct!==undefined) document.getElementById('pbar').style.width=m.pct+'%';
    if(m.text) document.getElementById('runState').textContent=m.text;
    if(m.trial_ms!==undefined){TRIALS.push(m.trial_ms);drawLive();}
    if(m.kpis) for(const [k,v] of Object.entries(m.kpis)){const el=document.getElementById('k'+k);if(el)el.textContent=v;}
    if(m.done){ES.close();ES=null;document.getElementById('cancelBtn').disabled=true;document.getElementById('startBtn').disabled=!DEVICES.length;if(m.experiments){EXPS=m.experiments;renderRecords();renderResults();}}
  };
  ES.onerror=()=>{if(ES)ES.close();ES=null;document.getElementById('cancelBtn').disabled=true;document.getElementById('startBtn').disabled=!DEVICES.length;};
}
async function cancelRun(){await fetch('/api/cancel',{method:'POST'});if(ES){ES.close();ES=null;}document.getElementById('runState').textContent='Cancelled';document.getElementById('cancelBtn').disabled=true;document.getElementById('startBtn').disabled=!DEVICES.length;}
async function runFlash(action){
  const port=document.getElementById('fwPort').value;if(!port)return;
  document.getElementById('fwConsole').textContent=`[${action}] PlatformIO on ${port}…`;
  document.getElementById('btnFlash').disabled=true;
  const qs=new URLSearchParams({port,action,board:document.getElementById('fwBoard').value,preset:document.getElementById('fwPreset').value,trials:document.getElementById('fwTrials').value,cpu:document.getElementById('fwCpu').value});
  const e=new EventSource('/api/flash-stream?'+qs.toString());
  e.onmessage=ev=>{const m=JSON.parse(ev.data);if(m.log)log('fwConsole',m.log);if(m.done){e.close();document.getElementById('btnFlash').disabled=false;loadBuilds();}};
  e.onerror=()=>{e.close();document.getElementById('btnFlash').disabled=false;};
}
async function loadBuilds(){const r=await (await fetch('/api/builds')).json();document.getElementById('bldBody').innerHTML=r.builds.length?r.builds.map(b=>`<tr><td>${b.created_at}</td><td>${b.port}</td><td>${b.board}</td><td>${b.preset}</td><td>${b.trials}</td><td>${b.cpu_mhz}</td><td><span class="tag ${b.status==='SUCCESS'?'ok':'err'}">${b.status}</span></td></tr>`).join(''):`<tr><td colspan="7" class="empty">No builds yet.</td></tr>`;}
function renderFeas(r){document.getElementById('feasOut').innerHTML=`<div class="row3" style="margin-bottom:10px"><div class="chart-panel"><div class="kpi-lbl">ESP32 Static DRAM</div><div style="font-size:15px;font-weight:650;margin-top:2px">${r.esp32.status}</div></div><div class="chart-panel"><div class="kpi-lbl">ESP8266 AllOps</div><div style="font-size:15px;font-weight:650;margin-top:2px">${r.esp8266_all_ops.status}</div></div><div class="chart-panel"><div class="kpi-lbl">ESP8266 Selective</div><div style="font-size:15px;font-weight:650;margin-top:2px">${r.esp8266_selective.status}</div></div></div><pre class="out-box">${r.resolver_code}</pre>`;}
async function runFeas(){renderFeas(await (await fetch('/api/feasibility',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({arena_bytes:+document.getElementById('fArena').value,flash_bytes:+document.getElementById('fFlash').value,ops:document.getElementById('fOps').value.split(',').map(s=>s.trim()).filter(Boolean)})})).json());}
async function auditTfl(inp){const f=inp.files[0];if(!f)return;const b=new Uint8Array(await f.arrayBuffer());let s='';for(let i=0;i<b.length;i++)s+=String.fromCharCode(b[i]);const r=await (await fetch('/api/tflite/audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({filename:f.name,data_b64:btoa(s)})})).json();document.getElementById('fArena').value=r.estimated_arena_bytes;document.getElementById('fFlash').value=r.size_bytes;renderFeas(r.feasibility);}
function calcOv(){const b=+document.getElementById('ovB').value,t=+document.getElementById('ovT').value;if(b>0&&t>0)document.getElementById('ovOut').innerHTML=`Tax: <strong>+${(t-b).toFixed(3)} ms</strong> (<strong>${(t/b).toFixed(2)}×</strong> slower)`;}
async function calcEdp(){const pre=+document.getElementById('pPre').value,r=await (await fetch('/api/power/compute',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({voltage_v:+document.getElementById('pV').value,pre_ma:pre,inf_ma:+document.getElementById('pInf').value,post_ma:pre,latency_ms:1.69})})).json();document.getElementById('edpOut').innerHTML=`Power: <strong>${r.p_inf_mw} mW</strong> · Energy: <strong>${r.energy_total_mj} mJ</strong> · EDP: <strong>${r.edp_mj_ms} mJ·ms</strong>`;}
async function saveSet(){await fetch('/api/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({researcher:document.getElementById('setRes').value,project:document.getElementById('setProj').value,default_baud:document.getElementById('setBaud').value})});document.getElementById('setMsg').textContent='Saved';}
async function bakDb(){const r=await (await fetch('/api/backup',{method:'POST'})).json();document.getElementById('setMsg').textContent=r.path?`Saved ${r.path.split('/').pop()}`:'No DB';}
boot();
</script>
</body></html>
"""
