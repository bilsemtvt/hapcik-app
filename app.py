import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Render Environment Variables'tan alabilirsin; yoksa varsayılanı kullanır
API_KEY = os.environ.get("HAPCIK_API_KEY", "hapcik-gizli-anahtar-2026")

# Demo/Prototip bellek içi depolama
events = []
devices = {}  # {"HAPCIK-4829-1042": {"paired_at": "...", "last_seen": "..."}}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HAPÇIK - Akıllı İlaç Takip</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body {
      margin: 0;
      min-height: 100vh;
      background: linear-gradient(160deg, #0f172a 0%, #1e293b 55%, #0f172a 100%);
      color: #f8fafc;
      display: flex;
      justify-content: center;
      padding: 16px;
    }
    .app-shell { width: 100%; max-width: 440px; display: flex; flex-direction: column; justify-content: center; }
    .hidden { display: none !important; }

    /* Karşılama Ekranı */
    .hero-card {
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.12);
      backdrop-filter: blur(12px);
      border-radius: 28px;
      padding: 40px 28px;
      text-align: center;
      box-shadow: 0 24px 60px rgba(0,0,0,0.35);
    }
    .logo-circle {
      width: 78px;
      height: 78px;
      margin: 0 auto 20px auto;
      border-radius: 24px;
      background: linear-gradient(135deg, #3b82f6, #06b6d4);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 36px;
      box-shadow: 0 12px 28px rgba(59,130,246,0.4);
    }
    .hero-title { margin: 0 0 8px 0; font-size: 30px; font-weight: 800; letter-spacing: 0.5px; }
    .hero-sub { margin: 0 0 28px 0; font-size: 14px; color: #cbd5e1; line-height: 1.5; }
    .pill-tags { display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; margin-bottom: 32px; }
    .pill-tag {
      font-size: 11px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 999px;
      background: rgba(59, 130, 246, 0.18);
      color: #93c5fd;
      border: 1px solid rgba(147, 197, 253, 0.25);
    }
    .btn-primary {
      width: 100%;
      padding: 15px 18px;
      border: none;
      border-radius: 16px;
      background: linear-gradient(135deg, #2563eb, #0ea5e9);
      color: #fff;
      font-size: 16px;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 10px 24px rgba(37, 99, 235, 0.4);
      transition: transform 0.15s ease;
    }
    .btn-primary:active { transform: scale(0.98); }
    .btn-ghost {
      background: transparent;
      border: 1px solid rgba(255,255,255,0.18);
      color: #cbd5e1;
      padding: 10px 14px;
      border-radius: 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }

    /* Kod Giriş Ekranı */
    .login-card {
      background: #ffffff;
      color: #0f172a;
      border-radius: 26px;
      padding: 28px 24px;
      box-shadow: 0 24px 60px rgba(0,0,0,0.35);
    }
    .login-card h2 { margin: 8px 0 6px 0; font-size: 22px; }
    .login-card p { margin: 0 0 20px 0; font-size: 13px; color: #64748b; line-height: 1.5; }
    .code-input {
      width: 100%;
      padding: 14px 16px;
      border: 2px solid #cbd5e1;
      border-radius: 14px;
      font-size: 17px;
      font-weight: 700;
      letter-spacing: 1px;
      text-align: center;
      text-transform: uppercase;
      margin-bottom: 14px;
      outline: none;
    }
    .code-input:focus { border-color: #2563eb; }
    .error-msg { color: #dc2626; font-size: 13px; font-weight: 600; margin-top: 10px; min-height: 18px; text-align: center; }

    /* Panel (Dashboard) */
    .dashboard { align-self: flex-start; width: 100%; color: #0f172a; }
    .dash-header {
      background: rgba(255,255,255,0.08);
      border: 1px solid rgba(255,255,255,0.14);
      color: #fff;
      border-radius: 20px;
      padding: 18px 20px;
      margin-bottom: 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .dash-header h2 { margin: 0; font-size: 18px; }
    .dash-header .sub { font-size: 12px; color: #93c5fd; margin-top: 2px; font-weight: 600; }
    .tabs { display: flex; gap: 8px; margin-bottom: 14px; }
    .tab {
      flex: 1;
      padding: 11px;
      border: none;
      border-radius: 12px;
      background: rgba(255,255,255,0.12);
      color: #e2e8f0;
      font-weight: 600;
      font-size: 14px;
      cursor: pointer;
    }
    .tab.active { background: #2563eb; color: #fff; }
    .panel-card {
      background: #fff;
      border-radius: 20px;
      padding: 18px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.2);
    }
    .panel-card h3 { margin: 0 0 14px 0; font-size: 16px; color: #0f172a; }
    .event-item {
      border-left: 4px solid #2563eb;
      background: #f8fafc;
      padding: 12px;
      border-radius: 0 12px 12px 0;
      margin-bottom: 10px;
    }
    .event-item.warn { border-left-color: #dc2626; background: #fef2f2; }
    .event-item.err { border-left-color: #d97706; background: #fffbeb; }
    .badge { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; margin-left: 6px; }
    .ok { background: #dcfce7; color: #166534; }
    .warn { background: #fee2e2; color: #991b1b; }
    .err { background: #fef3c7; color: #92400e; }
    .muted { font-size: 12px; color: #64748b; margin-top: 4px; }
    .empty { text-align: center; padding: 26px 10px; color: #64748b; font-size: 14px; }
  </style>
</head>
<body>
  <div class="app-shell">

    <!-- 1. ŞIK KARŞILAMA EKRANI -->
    <div id="view-welcome" class="hero-card">
      <div class="logo-circle">💊</div>
      <h1 class="hero-title">HAPÇIK</h1>
      <p class="hero-sub">
        NFC doğrulamalı, çift doz korumalı ve anlık yakın bildirimli akıllı ilaç takip sistemi.
      </p>
      <div class="pill-tags">
        <span class="pill-tag">NFC Doğrulama</span>
        <span class="pill-tag">Çift Doz Kilidi</span>
        <span class="pill-tag">Anlık Takip</span>
      </div>
      <button class="btn-primary" onclick="openLogin()">Hasta Bağla</button>
    </div>

    <!-- 2. HAPÇIK KODU İLE GİRİŞ EKRANI -->
    <div id="view-login" class="login-card hidden">
      <button class="btn-ghost" style="color:#475569; border-color:#cbd5e1; margin-bottom:12px;" onclick="showView('welcome')">← Geri</button>
      <h2>HAPÇIK Kodu ile Giriş</h2>
      <p>
        Cihaz ekranında görünen <strong>HAPCIK-XXXX-XXXX</strong> kodunu girerek hastayı hesabınıza bağlayın.
      </p>
      <input id="device-code-input" class="code-input" type="text" placeholder="HAPCIK-4829-1042" autocomplete="off">
      <button class="btn-primary" onclick="connectDevice()">Bağlan ve Takibi Aç</button>
      <div id="login-error" class="error-msg"></div>
    </div>

    <!-- 3. HASTA & HASTA YAKINI PANELİ -->
    <div id="view-dashboard" class="dashboard hidden">
      <div class="dash-header">
        <div>
          <h2>HAPÇIK Takip Paneli</h2>
          <div class="sub" id="active-device-label">Cihaz: -</div>
        </div>
        <button class="btn-ghost" onclick="logout()">Çıkış</button>
      </div>

      <div class="tabs">
        <button class="tab active" id="btn-tab-hasta" onclick="showTab('hasta')">Hasta</button>
        <button class="tab" id="btn-tab-yakin" onclick="showTab('yakin')">Hasta Yakını</button>
      </div>

      <div id="tab-hasta" class="panel-card">
        <h3>Bugünkü İlaç Kayıtları</h3>
        <div id="hasta-list"><div class="empty">Kayıtlar yükleniyor...</div></div>
      </div>

      <div id="tab-yakin" class="panel-card hidden">
        <h3>Anlık Bildirimler & Uyarılar</h3>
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
      document.getElementById('active-device-label').textContent = 'Bağlı Cihaz: ' + activeDeviceId;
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

    // Sayfa yenilenirse kayıtlı kod varsa doğrudan paneli aç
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
        "status": data.get("status", "ALINDI"),  # ALINDI | CIFT_DOZ_GIRISIMI | TANIMSIZ
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    events.append(ev)
    return jsonify({"ok": True, "event": ev}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
