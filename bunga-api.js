/* Bunga api Tahun Baru MADOCS — hanya pada 1 Januari (waktu Malaysia).
 *
 * Tiada pustaka luar, tiada fail pihak ketiga, jadi ia mematuhi CSP laman
 * (script-src 'self'). Prinsip sama seperti kad ucapan:
 *   - tarikh disemak dahulu; hari lain skrip berhenti sebelum melukis apa-apa;
 *   - "kurangkan gerakan" dihormati;
 *   - kanvas dibuang sendiri selepas ~7 detik;
 *   - `?bungaapi=1` untuk Doc uji bila-bila masa; `&uji=1` melukis bingkai
 *     pertengahan terus (untuk tangkapan skrin).
 */
(function () {
  "use strict";

  var TARIKH = "2027-01-01";
  var TEMPOH = 7000;
  var WARNA = ["#fff3d0", "#ffd98a", "#ffc247", "#ffffff", "#ff9db4", "#ff8a5c"];
  var carian = location.search;
  var paksa = /[?&](bungaapi|konfeti)=1/.test(carian);
  var uji = /[?&]uji=1/.test(carian);

  function tarikhMalaysia() {
    try {
      return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kuala_Lumpur" }).format(new Date());
    } catch (e) {
      var d = new Date();
      return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
    }
  }

  if (!paksa && tarikhMalaysia() !== TARIKH) { return; }
  if (!paksa && window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) { return; }

  var kanvas = document.createElement("canvas");
  kanvas.setAttribute("aria-hidden", "true");
  kanvas.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:60";
  document.body.appendChild(kanvas);

  var ctx = kanvas.getContext("2d");
  var dpr = Math.min(window.devicePixelRatio || 1, 2);
  var lebar = window.innerWidth;
  var tinggi = window.innerHeight;
  var kecil = lebar < 640;
  var bilanganRoket = kecil ? 4 : 6;

  function saiz() {
    lebar = window.innerWidth;
    tinggi = window.innerHeight;
    kanvas.width = Math.round(lebar * dpr);
    kanvas.height = Math.round(tinggi * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  saiz();
  window.addEventListener("resize", saiz, { passive: true });

  var roket = [];
  var bunga = [];

  function lancar(i) {
    var x = lebar * (0.18 + Math.random() * 0.64);
    roket.push({
      x: x,
      y: tinggi + 10,
      vx: (Math.random() - 0.5) * 0.6,
      vy: -(tinggi / 110) * (0.85 + Math.random() * 0.25),
      sasaran: tinggi * (0.18 + Math.random() * 0.26),
      warna: WARNA[(Math.random() * WARNA.length) | 0],
      letup: 900 + i * 620 + Math.random() * 240
    });
  }

  function letupkan(r) {
    var bil = kecil ? 64 : 120;
    for (var i = 0; i < bil; i++) {
      var sudut = (Math.PI * 2 * i) / bil + Math.random() * 0.18;
      var laju = 1.4 + Math.random() * 3.9;
      bunga.push({
        x: r.x,
        y: r.y,
        px: r.x,
        py: r.y,
        vx: Math.cos(sudut) * laju,
        vy: Math.sin(sudut) * laju,
        hayat: 1100 + Math.random() * 900,
        umur: 0,
        warna: Math.random() < 0.28 ? WARNA[(Math.random() * WARNA.length) | 0] : r.warna
      });
    }
  }

  var mula = null;
  var dilancar = 0;
  var dilukisUji = false;

  function lukis(now, jadual) {
    if (mula === null) { mula = now; }
    var lepas = now - mula;

    while (dilancar < bilanganRoket && lepas >= dilancar * 620) {
      lancar(dilancar);
      dilancar++;
    }

    ctx.clearRect(0, 0, lebar, tinggi);
    ctx.globalCompositeOperation = "lighter";

    var i, r, b;

    for (i = roket.length - 1; i >= 0; i--) {
      r = roket[i];
      r.px = r.x; r.py = r.y;
      r.x += r.vx;
      r.y += r.vy;
      r.vy += 0.045;
      ctx.strokeStyle = r.warna;
      ctx.globalAlpha = 0.9;
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(r.px, r.py);
      ctx.lineTo(r.x, r.y);
      ctx.stroke();
      if (r.y <= r.sasaran || r.vy >= 0) {
        letupkan(r);
        roket.splice(i, 1);
      }
    }

    for (i = bunga.length - 1; i >= 0; i--) {
      b = bunga[i];
      b.px = b.x; b.py = b.y;
      b.vy += 0.038;
      b.vx *= 0.985;
      b.vy *= 0.985;
      b.x += b.vx;
      b.y += b.vy;
      b.umur += 16;
      var baki = 1 - b.umur / b.hayat;
      if (baki <= 0) { bunga.splice(i, 1); continue; }
      ctx.globalAlpha = Math.max(0, baki) * 0.95;
      ctx.strokeStyle = b.warna;
      ctx.fillStyle = b.warna;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(b.x - b.vx * 2.6, b.y - b.vy * 2.6);
      ctx.lineTo(b.x, b.y);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(b.x, b.y, 2.0, 0, 6.2832);
      ctx.fill();
    }

    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = "source-over";
    if (uji) { window.__bunga = { roket: roket.length, bunga: bunga.length, lepas: Math.round(lepas) }; }

    if (uji && !dilukisUji) {
      /* Mod ujian: langkah 170 bingkai maya (kira-kira 2.8 detik) supaya letupan
         dapat ditangkap dalam tangkapan skrin, tanpa menunggu masa sebenar. */
      dilukisUji = true;
      for (var s = 1; s <= 170; s++) { lukis(mula + s * 16, false); }
      return;
    }

    if (lepas < TEMPOH) {
      if (jadual !== false) { requestAnimationFrame(lukis); }
    } else if (!bunga.length && !roket.length) {
      kanvas.remove();
    }
  }

  /* Bingkai pertama dilukis serta-merta: tab latar melambatkan requestAnimationFrame. */
  lukis(performance.now(), false);
  requestAnimationFrame(lukis);
})();
