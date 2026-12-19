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
  <title>HAPÇIK Klinik Takip</title>
  <style>
    :root {
      --bg-dark: #07131f;
      --panel: rgba(255, 255, 255, 0.94);
      --glass: rgba(9, 24, 38, 0.72);
      --border: rgba(148, 210, 235, 0.24);
      --primary: #0284c7;
      --primary-dark: #0369a1;
      --teal: #0d9488;
      --text: #0f172a;
      --muted: #475569;
    }
    * { box-sizing: border-box; font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body {
      margin: 0;
      min-height: 100vh;
      color: #f8fafc;
      background-color: var(--bg-dark);
      background-image:
        linear-gradient(165deg, rgba(7, 19, 31, 0.86) 0%, rgba(11, 37, 58, 0.78) 55%, rgba(6, 26, 38, 0.92) 100%),
        url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 900'%3E%3Cdefs%3E%3CradialGradient id='g1' cx='22%25' cy='25%25' r='45%25'%3E%3Cstop offset='0%25' stop-color='%230ea5e9' stop-opacity='0.34'/%3E%3Cstop offset='100%25' stop-color='%2307131f' stop-opacity='0'/%3E%3C/radialGradient%3E%3CradialGradient id='g2' cx='82%25' cy='72%25' r='42%25'%3E%3Cstop offset='0%25' stop-color='%2314b8a6' stop-opacity='0.28'/%3E%3Cstop offset='100%25' stop-color='%2307131f' stop-opacity='0'/%3E%3C/radialGradient%3E%3C/defs%3E%3Crect width='1200' height='900' fill='%2307131f'/%3E%3Crect width='1200' height='900' fill='url(%23g1)'/%3E%3Crect width='1200' height='900' fill='url(%23g2)'/%3E%3Cg fill='none' stroke='%237dd3fc' stroke-opacity='0.14' stroke-width='2'%3E%3Cpath d='M140 690c0-135 88-220 205-220s205 85 205 220'/%3E%3Ccircle cx='345' cy='310' r='92'/%3E%3Cpath d='M255 305c24 38 156 38 180 0'/%3E%3Cpath d='M275 470c0 125 45 215 125 215 70 0 115-52 115-128v-62'/%3E%3Ccircle cx='515' cy='485' r='22'/%3E%3Cpath d='M575 210h88v-88h56v88h88v56h-88v88h-56v-88h-88z'/%3E%3Cg transform='translate(840,210) rotate(32)'%3E%3Crect x='0' y='0' width='220' height='84' rx='42'/%3E%3Cline x1='110' y1='0' x2='110' y2='84'/%3E%3C/g%3E%3Cg transform='translate(790,520) rotate(-18)'%3E%3Crect x='0' y='0' width='180' height='68' rx='34'/%3E%3C/g%3E%3Ccircle cx='980' cy='670' r='54'/%3E%3C/g%3E%3C/svg%3E");
      background-size: cover;
      background-position: center;
      background-attachment: fixed;
      display: flex;
      justify-content: center;
      padding: 18px 14px;
    }
    .app-shell { width: 100%; max-width: 450px; display: flex; flex-direction: column; justify-content: center; }
    .hidden { display: none !important; }

    /* Karşılama Ekranı */
    .hero-card {
      background: var(--glass);
      border: 1px solid var(--border);
      backdrop-filter: blur(18px);
      border-radius: 28px;
      padding: 36px 26px;
      text-align: center;
      box-shadow: 0 28px 70px rgba(0, 0, 0, 0.45);
    }
    .badge-top {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.6px;
      text-transform: uppercase;
      color: #7dd3fc;
      background: rgba(14, 165, 233, 0.14);
      border: 1px solid rgba(125, 211, 252, 0.28);
      padding: 6px 12px;
      border-radius: 999px;
      margin-bottom: 18px;
    }
    .logo-box {
      width: 82px;
      height: 82px;
      margin: 0 auto 18px auto;
      border-radius: 24px;
      background: linear-gradient(135deg, #0284c7, #0d9488);
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 14px 32px rgba(2, 132, 199, 0.42);
    }
    .hero-title { margin: 0 0 8px 0; font-size: 32px; font-weight: 800; letter-spacing: 0.4px; }
    .hero-sub { margin: 0 0 22px 0; font-size: 14px; color: #cbd5e1; line-height: 1.55; }
    .feature-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-bottom: 28px;
    }
    .feature-item {
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 14px;
      padding: 10px 6px;
      font-size: 11px;
      font-weight: 600;
      color: #e2e8f0;
    }
    .feature-item span { display: block; font-size: 16px; margin-bottom: 4px; }

    .btn-primary {
      width: 100%;
      padding: 15px 18px;
      border: none;
      border-radius: 16px;
      background: linear-gradient(135deg, var(--primary), var(--teal));
      color: #fff;
      font-size: 16px;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 12px 26px rgba(2, 132, 199, 0.38);
      transition: transform 0.15s ease, filter 0.15s ease;
    }
    .btn-primary:hover { filter: brightness(1.06); }
    .btn-primary:active { transform: scale(0.98); }
    .btn-ghost {
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.22);
      color: #e2e8f0;
      padding: 9px 13px;
      border-radius: 12px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }

    /* Kod Giriş Ekranı */
    .login-card {
      background: var(--panel);
      color: var(--text);
      border-radius: 26px;
      padding: 26px 24px;
      box-shadow: 0 28px 70px rgba(0, 0, 0, 0.45);
    }
    .login-card h2 { margin: 10px 0 6px 0; font-size: 22px; font-weight: 800; }
    .login-card p { margin: 0 0 18px 0; font-size: 13px; color: var(--muted); line-height: 1.55; }
    .code-input {
      width: 100%;
      padding: 15px 16px;
      border: 2px solid #cbd5e1;
      border-radius: 14px;
      font-size: 17px;
      font-weight: 800;
      letter-spacing: 1.2px;
      text-align: center;
      text-transform: uppercase;
      color: var(--text);
      background: #f8fafc;
      margin-bottom: 14px;
      outline: none;
    }
    .code-input:focus { border-color: var(--primary); background: #fff; }
    .error-msg { color: #dc2626; font-size: 13px; font-weight: 700; margin-top: 10px; min-height: 18px; text-align: center; }

    /* Panel */
    .dashboard { align-self: flex-start; width: 100%; color: var(--text); }
    .dash-header {
      background: var(--glass);
      border: 1px solid var(--border);
      backdrop-filter: blur(16px);
      color: #fff;
      border-radius: 22px;
      padding: 18px 20px;
      margin-bottom: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .dash-header h2 { margin: 0; font-size: 18px; font-weight: 800; }
    .status-line { display: flex; align-items: center; gap: 6px; font-size: 12px; color: #7dd3fc; margin-top: 4px; font-weight: 600; }
    .dot { width: 8px; height: 8px; border-radius: 50%; background: #22c55e; box-shadow: 0 0 8px #22c55e; }

    .stats-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-bottom: 12px;
    }
    .stat-box {
      background: rgba(255, 255, 255, 0.92);
      border-radius: 16px;
      padding: 12px 10px;
      text-align: center;
      box-shadow: 0 8px 20px rgba(0,0,0,0.18);
    }
    .stat-num { font-size: 20px; font-weight: 800; color: #0f172a; }
    .stat-label { font-size: 11px; color: var(--muted); font-weight: 600; margin-top: 2px; }

    .tabs { display: flex; gap: 8px; margin-bottom: 12px; }
    .tab {
      flex: 1;
      padding: 12px;
      border: 1px solid rgba(255,255,255,0.16);
      border-radius: 14px;
      background: rgba(9, 24, 38, 0.72);
      color: #e2e8f0;
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
    }
    .tab.active { background: linear-gradient(135deg, var(--primary), var(--teal)); color: #fff; border-color: transparent; }

    .panel-card {
      background: var(--panel);
      border-radius: 22px;
      padding: 18px;
      box-shadow: 0 16px 38px rgba(0,0,0,0.28);
    }
    .panel-card h3 { margin: 0 0 14px 0; font-size: 15px; font-weight: 800; color: #0f172a; }
    .event-item {
      border-left: 4px solid var(--primary);
      background: #f8fafc;
      padding: 12px 14px;
      border-radius: 0 14px 14px 0;
      margin-bottom: 10px;
    }
    .event-item.warn { border-left-color: #dc2626; background: #fef2f2; }
    .event-item.err { border-left-color: #d97706; background: #fffbeb; }
    .badge { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; margin-left: 6px; }
    .ok { background: #dcfce7; color: #166534; }
    .warn { background: #fee2e2; color: #991b1b; }
    .err { background: #fef3c7; color: #92400e; }
    .muted { font-size: 12px; color: var(--muted); margin-top: 4px; }
    .empty { text-align: center; padding: 28px 12px; color: var(--muted); font-size: 13px; }
  </style>
</head>
<body>
  <div class="app-shell">

    <!-- 1. KARŞILAMA EKRANI -->
    <div id="view-welcome" class="hero-card">
      <div class="badge-top">Klinik Güvenlik &amp; NFC Doğrulama</div>
      <div class="logo-box" aria-hidden="true">
        <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M10.5 20.5 19 12a4.95 4.95 0 1 0-7-7l-8.5 8.5a4.95 4.95 0 1 0 7 7Z"/>
          <path d="m8.5 8.5 7 7"/>
        </svg>
      </div>
      <h1 class="hero-title">HAPÇIK</h1>
      <p class="hero-sub">
        Orijinal kutu koruyucu NFC doğrulama, çift doz kilidi ve hasta yakını anlık takip platformu.
      </p>
      <div class="feature-grid">
        <div class="feature-item"><span>🛡️</span>Çift Doz Kilidi</div>
        <div class="feature-item"><span>📡</span>NFC UID</div>
        <div class="feature-item"><span>🩺</span>Yakın Takibi</div>
      </div>
      <button class="btn-primary" onclick="openLogin()">Hasta Bağla</button>
    </div>

    <!-- 2. HAPÇIK KODU İLE GİRİŞ -->
    <div id="view-login" class="login-card hidden">
      <button class="btn-ghost" style="color:#334155; border-color:#cbd5e1; background:#f1f5f9;" onclick="showView('welcome')">← Geri</button>
      <h2>Hasta Kodu ile Giriş</h2>
      <p>
        Cihaz ekranında veya etiket kartında yer alan <strong>HAPCIK-XXXX-XXXX</strong> kodunu girerek klinik takibi başlatın.
      </p>
      <input id="device-code-input" class="code-input" type="text" placeholder="HAPCIK-4829-1042" autocomplete="off">
      <button class="btn-primary" onclick="connectDevice()">Bağlan ve Paneli Aç</button>
      <div id="login-error" class="error-msg"></div>
    </div>

    <!-- 3. PANEL -->
    <div id="view-dashboard" class="dashboard hidden">
      <div class="dash-header">
        <div>
          <h2>HAPÇIK Klinik Panel</h2>
          <div class="status-line"><span class="dot"></span><span id="active-device-label">Cihaz: -</span></div>
        </div>
        <button class="btn-ghost" onclick="logout()">Çıkış</button>
      </div>

      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-num" id="stat-total">0</div>
          <div class="stat-label">Toplam Kayıt</div>
        </div>
        <div class="stat-box">
          <div class="stat-num" id="stat-ok" style="color:#15803d;">0</div>
          <div class="stat-label">Onaylı Doz</div>
        </div>
        <div class="stat-box">
          <div class="stat-num" id="stat-warn" style="color:#b91c1c;">0</div>
          <div class="stat-label">Çift Doz</div>
        </div>
      </div>

      <div class="tabs">
        <button class="tab active" id="btn-tab-hasta" onclick="showTab('hasta')">Hasta Kayıtları</button>
        <button class="tab" id="btn-tab-yakin" onclick="showTab('yakin')">Yakın Bildirimleri</button>
      </div>

      <div id="tab-hasta" class="panel-card">
        <h3>Bugünkü İlaç Alım Geçmişi</h3>
        <div id="hasta-list"><div class="empty">Kayıtlar yükleniyor...</div></div>
      </div>

      <div id="tab-yakin" class="panel-card hidden">
        <h3>Anlık Uyarı &amp; Bildirim Akışı</h3>
        <div id="yakin-list"><div class="empty">Bildirimler yükleniyor...</div></div>
      </div>
    </div>

  </div>

  <script>
    let activeDeviceId = localStorage.getItem('hapcik_device_id') || '';
    let pollTimer = null;

    function showView(viewName) {
      ['welcome', 'login', 'dashboard'].forEach(v => {
        document.getElementById('view-' + v).classList.add('hidden');
      });
      document.getElementById('view-' + viewName).classList.remove('hidden');
    }

    function openLogin() {
      document.getElementById('login-error').textContent = '';
      showView('login');
      setTimeout(() => document.getElementById('device-code-input').focus(), 100);
    }

    function showTab(name) {
      document.getElementById('tab-hasta').classList.add('hidden');
      document.getElementById('tab-yakin').classList.add('hidden');
      document.getElementById('btn-tab-hasta').classList.remove('active');
      document.getElementById('btn-tab-yakin').classList.remove('active');
      document.getElementById('tab-' + name).classList.remove('hidden');
      document.getElementById('btn-tab-' + name).classList.add('active');
    }

    async function connectDevice() {
      const raw = document.getElementById('device-code-input').value.trim().toUpperCase();
      const err = document.getElementById('login-error');
      if (!raw || raw.length < 5) {
        err.textContent = 'Lütfen geçerli bir HAPÇIK kodu girin.';
        return;
      }
      err.textContent = '';
      try {
        const res = await fetch('/api/pair', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ device_id: raw })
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
        err.textContent = 'Sunucuya ulaşılamadı. Tekrar deneyin.';
      }
    }

    function startDashboard() {
      document.getElementById('active-device-label').textContent = activeDeviceId;
      showView('dashboard');
      loadEvents();
      if (pollTimer) clearInterval(pollTimer);
      pollTimer = setInterval(loadEvents, 5000);
    }

    function logout() {
      localStorage.removeItem('hapcik_device_id');
      activeDeviceId = '';
      if (pollTimer) clearInterval(pollTimer);
      document.getElementById('device-code-input').value = '';
      showView('welcome');
    }

    function statusBadge(st) {
      if (st === 'ALINDI') return '<span class="badge ok">ALINDI</span>';
      if (st === 'CIFT_DOZ_GIRISIMI') return '<span class="badge warn">ÇİFT DOZ UYARISI</span>';
      return '<span class="badge err">TANIMSIZ ETİKET</span>';
    }

    async function loadEvents() {
      if (!activeDeviceId) return;
      try {
        const res = await fetch('/api/events?device_id=' + encodeURIComponent(activeDeviceId));
        const data = await res.json();

        const total = data.length;
        const okCount = data.filter(e => e.status === 'ALINDI').length;
        const warnCount = data.filter(e => e.status === 'CIFT_DOZ_GIRISIMI').length;
        document.getElementById('stat-total').textContent = total;
        document.getElementById('stat-ok').textContent = okCount;
        document.getElementById('stat-warn').textContent = warnCount;

        const hasta = document.getElementById('hasta-list');
        const yakin = document.getElementById('yakin-list');

        if (!data.length) {
          const emptyMsg = '<div class="empty">Bu cihaz için henüz okutma kaydı yok.</div>';
          hasta.innerHTML = emptyMsg;
          yakin.innerHTML = emptyMsg;
          return;
        }

        let html = '';
        data.slice().reverse().forEach(ev => {
          const cls = ev.status === 'CIFT_DOZ_GIRISIMI' ? 'warn' : (ev.status === 'TANIMSIZ' ? 'err' : '');
          html += `
            <div class="event-item ${cls}">
              <div><strong>${ev.medicine || 'İlaç'}</strong> ${statusBadge(ev.status)}</div>
              <div class="muted">UID: ${ev.uid || '-'} • ${ev.time}</div>
            </div>`;
        });
        hasta.innerHTML = html;
        yakin.innerHTML = html;
      } catch (e) {
        console.error(e);
      }
    }

    if (activeDeviceId) {
      startDashboard();
    } else {
      showView('welcome');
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
    devices[device_id] = {
        "paired_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return jsonify({"ok": True, "device_id": device_id, "message": "Bağlantı başarılı."})

@app.route("/api/events", methods=["GET", "POST"])
def handle_events():
    if request.method == "GET":
        device_id = (request.args.get("device_id") or "").strip().upper()
        if device_id:
            filtered = [e for e in events if e.get("device_id", "").upper() == device_id]
            return jsonify(filtered)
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
