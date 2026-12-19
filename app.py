import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

API_KEY = os.environ.get("HAPCIK_API_KEY", "hapcik-gizli-anahtar-2026")

events = []
devices = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HAPÇIK</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }

    html, body {
      margin: 0;
      padding: 0;
      height: 100%;
      overflow: hidden;
      background: #07111a;
      color: #f8fafc;
    }

    /* Arka plan foto + blur + yarı saydam katman */
    .bg-layer {
      position: fixed;
      inset: -24px;
      background: url("/static/ilac.jpg") center center / cover no-repeat;
      filter: blur(8px) saturate(1.08);
      transform: scale(1.06);
      z-index: 0;
    }
    .bg-scrim {
      position: fixed;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(7, 17, 26, 0.36) 0%,
        rgba(7, 17, 26, 0.58) 55%,
        rgba(5, 12, 20, 0.88) 100%
      );
      backdrop-filter: blur(2px);
      z-index: 1;
    }

    .app-shell {
      position: relative;
      z-index: 2;
      width: 100%;
      max-width: 440px;
      height: 100dvh;
      margin: 0 auto;
      padding: 20px 16px;
      display: flex;
      flex-direction: column;
    }

    .view {
      flex: 1;
      display: flex;
      flex-direction: column;
      opacity: 0;
      transform: translateY(22px) scale(0.985);
      transition: opacity 0.38s cubic-bezier(0.22, 1, 0.36, 1),
                  transform 0.42s cubic-bezier(0.22, 1, 0.36, 1);
      pointer-events: none;
      position: absolute;
      inset: 20px 16px;
    }
    .view.active {
      opacity: 1;
      transform: translateY(0) scale(1);
      pointer-events: auto;
    }
    .view.hidden-dom { display: none; }

    /* Karşılama: üstte şık başlık, altta Hasta Bağla */
    .welcome-view { justify-content: space-between; }
    .top-glass {
      margin-top: 14px;
      padding: 22px 20px;
      border-radius: 26px;
      background: rgba(10, 22, 34, 0.52);
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      box-shadow: 0 18px 45px rgba(0, 0, 0, 0.28);
      animation: floatIn 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
    }
    .brand-row { display: flex; align-items: center; gap: 12px; }
    .brand-mark {
      width: 46px;
      height: 46px;
      border-radius: 15px;
      background: rgba(255, 255, 255, 0.16);
      border: 1px solid rgba(255, 255, 255, 0.32);
      display: grid;
      place-items: center;
      font-size: 20px;
      font-weight: 900;
      color: #fff;
    }
    .brand-title { margin: 0; font-size: 26px; font-weight: 800; letter-spacing: 0.4px; }
    .brand-sub { margin: 2px 0 0; font-size: 13px; color: rgba(241, 245, 249, 0.82); }

    .bottom-cta {
      padding: 18px;
      border-radius: 26px;
      background: rgba(10, 22, 34, 0.62);
      border: 1px solid rgba(255, 255, 255, 0.2);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      box-shadow: 0 -10px 35px rgba(0, 0, 0, 0.32);
      animation: slideUpCta 0.72s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .btn-connect {
      width: 100%;
      padding: 16px 20px;
      border: none;
      border-radius: 18px;
      background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 55%, #0d9488 100%);
      color: #fff;
      font-size: 16px;
      font-weight: 800;
      letter-spacing: 0.2px;
      cursor: pointer;
      box-shadow: 0 12px 28px rgba(2, 132, 199, 0.45);
      transition: transform 0.16s ease, box-shadow 0.2s ease;
    }
    .btn-connect:active { transform: scale(0.97); }

    /* Giriş kartı */
    .login-view { justify-content: flex-end; }
    .glass-card {
      padding: 24px 20px;
      border-radius: 28px;
      background: rgba(12, 25, 38, 0.74);
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    }
    .back-btn {
      background: rgba(255, 255, 255, 0.12);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #f8fafc;
      padding: 8px 13px;
      border-radius: 12px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }
    .glass-card h2 { margin: 14px 0 6px; font-size: 22px; font-weight: 800; }
    .glass-card p { margin: 0 0 16px; font-size: 13px; color: rgba(226, 232, 240, 0.82); line-height: 1.5; }
    .code-input {
      width: 100%;
      padding: 15px;
      border-radius: 16px;
      border: 1.5px solid rgba(255, 255, 255, 0.28);
      background: rgba(255, 255, 255, 0.12);
      color: #fff;
      font-size: 17px;
      font-weight: 800;
      letter-spacing: 1.2px;
      text-align: center;
      text-transform: uppercase;
      outline: none;
      margin-bottom: 14px;
    }
    .code-input::placeholder { color: rgba(241, 245, 249, 0.48); }
    .code-input:focus { border-color: #38bdf8; background: rgba(255, 255, 255, 0.18); }
    .error-msg { min-height: 18px; margin-top: 10px; font-size: 12px; font-weight: 700; color: #fca5a5; text-align: center; }

    /* Panel */
    .dash-view { gap: 10px; overflow: hidden; }
    .dash-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 16px 18px;
      border-radius: 22px;
      background: rgba(10, 22, 34, 0.66);
      border: 1px solid rgba(255, 255, 255, 0.2);
      backdrop-filter: blur(16px);
    }
    .dash-bar h2 { margin: 0; font-size: 17px; font-weight: 800; }
    .dash-code { font-size: 12px; color: #7dd3fc; font-weight: 700; margin-top: 2px; }
    .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
    .stat {
      padding: 11px 8px;
      border-radius: 18px;
      text-align: center;
      background: rgba(10, 22, 34, 0.58);
      border: 1px solid rgba(255, 255, 255, 0.16);
      backdrop-filter: blur(12px);
    }
    .stat b { display: block; font-size: 19px; }
    .stat span { font-size: 11px; color: rgba(226, 232, 240, 0.8); }
    .tabs { display: flex; gap: 8px; }
    .tab {
      flex: 1;
      padding: 11px;
      border-radius: 14px;
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: rgba(10, 22, 34, 0.52);
      color: #e2e8f0;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }
    .tab.active { background: linear-gradient(135deg, #0ea5e9, #0d9488); border-color: transparent; color: #fff; }
    .feed {
      flex: 1;
      overflow-y: auto;
      padding: 14px;
      border-radius: 24px;
      background: rgba(10, 22, 34, 0.64);
      border: 1px solid rgba(255, 255, 255, 0.18);
      backdrop-filter: blur(16px);
    }
    .item {
      padding: 12px 14px;
      border-radius: 16px;
      margin-bottom: 9px;
      background: rgba(255, 255, 255, 0.1);
      border-left: 4px solid #38bdf8;
    }
    .item.warn { border-left-color: #f87171; background: rgba(239, 68, 68, 0.16); }
    .item.err { border-left-color: #fbbf24; background: rgba(245, 158, 11, 0.16); }
    .pill { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 10px; font-weight: 800; margin-left: 6px; }
    .p-ok { background: rgba(34, 197, 94, 0.25); color: #86efac; }
    .p-warn { background: rgba(239, 68, 68, 0.28); color: #fca5a5; }
    .p-err { background: rgba(245, 158, 11, 0.28); color: #fde68a; }
    .meta { font-size: 11px; color: rgba(226, 232, 240, 0.75); margin-top: 4px; }
    .empty { text-align: center; padding: 36px 12px; font-size: 13px; color: rgba(226, 232, 240, 0.75); }

    @keyframes floatIn {
      from { opacity: 0; transform: translateY(-18px) scale(0.97); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes slideUpCta {
      from { opacity: 0; transform: translateY(34px); }
      to { opacity: 1; transform: translateY(0); }
    }
  </style>
</head>
<body>
  <div class="bg-layer" aria-hidden="true"></div>
  <div class="bg-scrim" aria-hidden="true"></div>

  <div class="app-shell">
    <!-- 1. KARŞILAMA -->
    <section id="view-welcome" class="view welcome-view active">
      <div class="top-glass">
        <div class="brand-row">
          <div class="brand-mark">+</div>
          <div>
            <h1 class="brand-title">HAPÇIK</h1>
            <p class="brand-sub">Akıllı İlaç &amp; Çift Doz Takibi</p>
          </div>
        </div>
      </div>

      <div class="bottom-cta">
        <button class="btn-connect" onclick="switchView('login')">Hasta Bağla</button>
      </div>
    </section>

    <!-- 2. KOD GİRİŞİ -->
    <section id="view-login" class="view login-view hidden-dom">
      <div class="glass-card">
        <button class="back-btn" onclick="switchView('welcome')">← Geri</button>
        <h2>HAPÇIK Kodu</h2>
        <p>Cihaz ekranındaki kodu girerek hasta takibini başlatın.</p>
        <input id="device-code-input" class="code-input" type="text" placeholder="HAPCIK-XXXX-XXXX" autocomplete="off">
        <button class="btn-connect" onclick="connectDevice()">Bağlan</button>
        <div id="login-error" class="error-msg"></div>
      </div>
    </section>

    <!-- 3. PANEL -->
    <section id="view-dashboard" class="view dash-view hidden-dom">
      <div class="dash-bar">
        <div>
          <h2>HAPÇIK</h2>
          <div class="dash-code" id="active-device-label">-</div>
        </div>
        <button class="back-btn" onclick="logout()">Çıkış</button>
      </div>

      <div class="stats">
        <div class="stat"><b id="stat-total">0</b><span>Kayıt</span></div>
        <div class="stat"><b id="stat-ok" style="color:#86efac;">0</b><span>Onaylı</span></div>
        <div class="stat"><b id="stat-warn" style="color:#fca5a5;">0</b><span>Çift Doz</span></div>
      </div>

      <div class="tabs">
        <button class="tab active" id="btn-tab-hasta" onclick="showTab('hasta')">Hasta</button>
        <button class="tab" id="btn-tab-yakin" onclick="showTab('yakin')">Hasta Yakını</button>
      </div>

      <div class="feed" id="tab-hasta">
        <div class="empty">Kayıtlar yükleniyor...</div>
      </div>
      <div class="feed hidden-dom" id="tab-yakin">
        <div class="empty">Bildirimler yükleniyor...</div>
      </div>
    </section>
  </div>

  <script>
    let activeDeviceId = localStorage.getItem('hapcik_device_id') || '';
    let pollTimer = null;

    function switchView(name) {
      const ids = ['welcome', 'login', 'dashboard'];
      ids.forEach(id => {
        const el = document.getElementById('view-' + id);
        if (id === name) {
          el.classList.remove('hidden-dom');
          requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('active')));
        } else {
          el.classList.remove('active');
          setTimeout(() => {
            if (!el.classList.contains('active')) el.classList.add('hidden-dom');
          }, 360);
        }
      });
      if (name === 'login') {
        document.getElementById('login-error').textContent = '';
        setTimeout(() => document.getElementById('device-code-input').focus(), 220);
      }
    }

    function showTab(tab) {
      const isHasta = tab === 'hasta';
      document.getElementById('tab-hasta').classList.toggle('hidden-dom', !isHasta);
      document.getElementById('tab-yakin').classList.toggle('hidden-dom', isHasta);
      document.getElementById('btn-tab-hasta').classList.toggle('active', isHasta);
      document.getElementById('btn-tab-yakin').classList.toggle('active', !isHasta);
    }

    async function connectDevice() {
      const code = document.getElementById('device-code-input').value.trim().toUpperCase();
      const err = document.getElementById('login-error');
      if (code.length < 5) {
        err.textContent = 'Geçerli bir HAPÇIK kodu girin.';
        return;
      }
      err.textContent = '';
      try {
        const res = await fetch('/api/pair', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ device_id: code })
        });
        const data = await res.json();
        if (!data.ok) {
          err.textContent = data.message || 'Bağlantı başarısız.';
          return;
        }
        activeDeviceId = data.device_id;
        localStorage.setItem('hapcik_device_id', activeDeviceId);
        startDashboard();
      } catch (e) {
        err.textContent = 'Sunucuya ulaşılamadı.';
      }
    }

    function startDashboard() {
      document.getElementById('active-device-label').textContent = activeDeviceId;
      switchView('dashboard');
      loadEvents();
      if (pollTimer) clearInterval(pollTimer);
      pollTimer = setInterval(loadEvents, 5000);
    }

    function logout() {
      localStorage.removeItem('hapcik_device_id');
      activeDeviceId = '';
      if (pollTimer) clearInterval(pollTimer);
      document.getElementById('device-code-input').value = '';
      switchView('welcome');
    }

    function badge(st) {
      if (st === 'ALINDI') return '<span class="pill p-ok">ALINDI</span>';
      if (st === 'CIFT_DOZ_GIRISIMI') return '<span class="pill p-warn">ÇİFT DOZ</span>';
      return '<span class="pill p-err">TANIMSIZ</span>';
    }

    async function loadEvents() {
      if (!activeDeviceId) return;
      try {
        const res = await fetch('/api/events?device_id=' + encodeURIComponent(activeDeviceId));
        const data = await res.json();

        document.getElementById('stat-total').textContent = data.length;
        document.getElementById('stat-ok').textContent = data.filter(e => e.status === 'ALINDI').length;
        document.getElementById('stat-warn').textContent = data.filter(e => e.status === 'CIFT_DOZ_GIRISIMI').length;

        const hastaEl = document.getElementById('tab-hasta');
        const yakinEl = document.getElementById('tab-yakin');
        if (!data.length) {
          const emptyHtml = '<div class="empty">Henüz kayıt yok.</div>';
          hastaEl.innerHTML = emptyHtml;
          yakinEl.innerHTML = emptyHtml;
          return;
        }

        const html = data.slice().reverse().map(ev => {
          const cls = ev.status === 'CIFT_DOZ_GIRISIMI' ? 'warn' : (ev.status === 'TANIMSIZ' ? 'err' : '');
          return `
            <div class="item ${cls}">
              <div><strong>${ev.medicine || 'İlaç'}</strong>${badge(ev.status)}</div>
              <div class="meta">UID: ${ev.uid || '-'} • ${ev.time}</div>
            </div>`;
        }).join('');
        hastaEl.innerHTML = html;
        yakinEl.innerHTML = html;
      } catch (e) {
        console.error(e);
      }
    }

    if (activeDeviceId) {
      startDashboard();
    } else {
      switchView('welcome');
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/api/pair", methods=["POST"])
def pair():
    data = request.get_json(silent=True) or {}
    device_id = (data.get("device_id") or "").strip().upper()
    if not device_id:
        return jsonify({"ok": False, "message": "HAPÇIK kodu gerekli."}), 400
    devices[device_id] = {"paired_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    return jsonify({"ok": True, "device_id": device_id, "message": "Bağlantı başarılı."})

@app.route("/api/events", methods=["GET", "POST"])
def handle_events():
    if request.method == "GET":
        device_id = (request.args.get("device_id") or "").strip().upper()
        if device_id:
            return jsonify([e for e in events if e.get("device_id", "").upper() == device_id])
        return jsonify(events)

    key = request.headers.get("X-API-Key")
    if key != API_KEY:
        return jsonify({"ok": False, "message": "Yetkisiz erişim (X-API-Key hatalı)"}), 401

    data = request.get_json(silent=True) or {}
    ev = {
        "device_id": (data.get("device_id") or "HAPCIK-DEMO").strip().upper(),
        "uid": data.get("uid", ""),
        "medicine": data.get("medicine", "İlaç"),
        "status": data.get("status", "ALINDI"),
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    events.append(ev)
    return jsonify({"ok": True, "event": ev}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
