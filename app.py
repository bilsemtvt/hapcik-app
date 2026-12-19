import os
import secrets
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Render Environment Variables'tan alabilirsin; yoksa varsayılan olarak bunu kullanır
API_KEY = os.environ.get("HAPCIK_API_KEY", "hapcik-gizli-anahtar-2026")

# Basit bellek içi depolama (Demo/Prototip için)
# Gerçek kullanımda SQLite veya PostgreSQL'e geçilebilir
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
    body { margin: 0; background: #f3f6fb; color: #1e293b; padding: 16px; }
    .container { max-width: 480px; margin: 0 auto; }
    .header { background: #0f172a; color: #fff; padding: 20px; border-radius: 16px; margin-bottom: 16px; }
    .header h1 { margin: 0 0 4px 0; font-size: 22px; }
    .header p { margin: 0; opacity: 0.8; font-size: 13px; }
    .tabs { display: flex; gap: 8px; margin-bottom: 16px; }
    .tab { flex: 1; padding: 10px; border: none; border-radius: 10px; background: #e2e8f0; color: #334155; font-weight: 600; cursor: pointer; }
    .tab.active { background: #2563eb; color: #fff; }
    .card { background: #fff; border-radius: 14px; padding: 16px; margin-bottom: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
    .ok { background: #dcfce7; color: #166534; }
    .warn { background: #fee2e2; color: #991b1b; }
    .err { background: #fef3c7; color: #92400e; }
    input { width: 100%; padding: 10px 12px; border: 1px solid #cbd5e1; border-radius: 10px; margin: 8px 0 12px 0; font-size: 15px; }
    button.primary { width: 100%; padding: 12px; background: #2563eb; color: #fff; border: none; border-radius: 10px; font-weight: 600; font-size: 15px; cursor: pointer; }
    .event-item { border-left: 4px solid #2563eb; padding-left: 12px; margin-bottom: 10px; }
    .event-item.warn { border-left-color: #dc2626; }
    .event-item.err { border-left-color: #d97706; }
    .muted { font-size: 12px; color: #64748b; }
    .hidden { display: none; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>HAPÇIK Takip</h1>
      <p>NFC Doğrulamalı • Çift Doz Korumalı</p>
    </div>

    <div class="tabs">
      <button class="tab active" onclick="showTab('hasta')">Hasta</button>
      <button class="tab" onclick="showTab('yakin')">Hasta Yakını</button>
      <button class="tab" onclick="showTab('kurulum')">Cihaz Kur</button>
    </div>

    <!-- HASTA EKRANI -->
    <div id="tab-hasta" class="card">
      <h3 style="margin-top:0;">Bugünkü İlaç Kayıtları</h3>
      <div id="hasta-list"><p class="muted">Kayıtlar yükleniyor...</p></div>
    </div>

    <!-- HASTA YAKINI EKRANI -->
    <div id="tab-yakin" class="card hidden">
      <h3 style="margin-top:0;">Anlık Bildirimler & Uyarılar</h3>
      <div id="yakin-list"><p class="muted">Bildirimler yükleniyor...</p></div>
    </div>

    <!-- CİHAZ KURULUM EKRANI -->
    <div id="tab-kurulum" class="card hidden">
      <h3 style="margin-top:0;">Yeni HAPÇIK Eşleştir</h3>
      <p class="muted">Cihaz ekranında görünen kodu girin (örn: HAPCIK-4829-1042).</p>
      <input type="text" id="device-code" placeholder="HAPCIK-XXXX-XXXX">
      <button class="primary" onclick="pairDevice()">Cihazı Hesaba Bağla</button>
      <p id="pair-msg" class="muted" style="margin-top:10px;"></p>
    </div>
  </div>

  <script>
    function showTab(name) {
      ['hasta', 'yakin', 'kurulum'].forEach(t => {
        document.getElementById('tab-' + t).classList.add('hidden');
      });
      document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
      document.getElementById('tab-' + name).classList.remove('hidden');
      event.target.classList.add('active');
    }

    function statusBadge(st) {
      if (st === 'ALINDI') return '<span class="badge ok">ALINDI</span>';
      if (st === 'CIFT_DOZ_GIRISIMI') return '<span class="badge warn">ÇİFT DOZ UYARISI</span>';
      return '<span class="badge err">TANIMSIZ ETİKET</span>';
    }

    async function loadEvents() {
      try {
        const res = await fetch('/api/events');
        const data = await res.json();
        const hasta = document.getElementById('hasta-list');
        const yakin = document.getElementById('yakin-list');

        if (!data.length) {
          hasta.innerHTML = '<p class="muted">Henüz okutma kaydı yok.</p>';
          yakin.innerHTML = '<p class="muted">Henüz bildirim yok.</p>';
          return;
        }

        let html = '';
        data.slice().reverse().forEach(ev => {
          const cls = ev.status === 'CIFT_DOZ_GIRISIMI' ? 'warn' : (ev.status === 'TANIMSIZ' ? 'err' : '');
          html += `
            <div class="event-item ${cls}">
              <div><strong>${ev.medicine || 'Bilinmeyen İlaç'}</strong> ${statusBadge(ev.status)}</div>
              <div class="muted">Cihaz: ${ev.device_id || '-'} • UID: ${ev.uid || '-'}</div>
              <div class="muted">${ev.time}</div>
            </div>`;
        });
        hasta.innerHTML = html;
        yakin.innerHTML = html;
      } catch (e) {
        console.error(e);
      }
    }

    async function pairDevice() {
      const code = document.getElementById('device-code').value.trim();
      const msg = document.getElementById('pair-msg');
      if (!code) { msg.textContent = 'Lütfen cihaz kodunu girin.'; return; }
      const res = await fetch('/api/pair', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ device_id: code })
      });
      const data = await res.json();
      msg.textContent = data.message;
    }

    loadEvents();
    setInterval(loadEvents, 5000);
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
        return jsonify({"ok": False, "message": "device_id gerekli"}), 400
    devices[device_id] = {
        "paired_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return jsonify({"ok": True, "message": f"{device_id} başarıyla eşleştirildi!"})

@app.route("/api/events", methods=["GET", "POST"])
def handle_events():
    if request.method == "GET":
        return jsonify(events)

    # ESP32'den gelen POST isteği için basit anahtar kontrolü
    key = request.headers.get("X-API-Key")
    if key != API_KEY:
        return jsonify({"ok": False, "message": "Yetkisiz erişim (X-API-Key hatalı)"}), 401

    data = request.get_json(silent=True) or {}
    ev = {
        "device_id": data.get("device_id", "HAPCIK-DEMO"),
        "uid": data.get("uid", ""),
        "medicine": data.get("medicine", "İlaç"),
        "status": data.get("status", "ALINDI"),  # ALINDI | CIFT_DOZ_GIRISIMI | TANIMSIZ
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    events.append(ev)
    return jsonify({"ok": True, "event": ev}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
