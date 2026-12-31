/* Konfeti Tahun Baru MADOCS — hanya pada 1 Januari (waktu Malaysia).
 *
 * Tiada pustaka luar dan tiada fail pihak ketiga: semuanya di sini, jadi ia mematuhi
 * CSP laman (script-src 'self'). Prinsip:
 *   - tarikh disemak dahulu; hari lain, skrip berhenti sebelum melukis apa-apa;
 *   - pengguna yang tetapkan "kurangkan gerakan" tidak diganggu;
 *   - kanvas 5.5 detik sahaja, kemudian dipadam dari DOM;
 *   - `?konfeti=1` untuk Doc uji bila-bila masa.
 */
(function () {
  "use strict";

  var TARIKH = "2027-01-01";
  var TEMPOH = 5500;                 // milisaat
  var WARNA = ["#9f0d2a", "#c9a227", "#f3e3c3", "#510716", "#2f6f4f", "#e8b4c0"];

  function tarikhMalaysia() {
    try {
      return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kuala_Lumpur" }).format(new Date());
    } catch (e) {
      var d = new Date();
      return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
    }
  }

  var paksa = /[?&]konfeti=1/.test(location.search);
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
  var bilangan = kecil ? 45 : 85;

  function saiz() {
    lebar = window.innerWidth;
    tinggi = window.innerHeight;
    kanvas.width = Math.round(lebar * dpr);
    kanvas.height = Math.round(tinggi * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  saiz();
  window.addEventListener("resize", saiz, { passive: true });

  var kepingan = [];
  for (var i = 0; i < bilangan; i++) {
    kepingan.push({
      x: Math.random() * lebar,
      y: -20 - Math.random() * tinggi * 0.5,
      w: 6 + Math.random() * 7,
      h: 8 + Math.random() * 10,
      vx: -0.6 + Math.random() * 1.2,
      vy: 1.4 + Math.random() * 2.4,
      putar: Math.random() * Math.PI * 2,
      putarLaju: (-0.12 + Math.random() * 0.24),
      warna: WARNA[(Math.random() * WARNA.length) | 0],
      hayun: Math.random() * Math.PI * 2
    });
  }

  var mula = null;
  function lukis(now, jadual) {
    if (mula === null) { mula = now; }
    var lepas = now - mula;
    ctx.clearRect(0, 0, lebar, tinggi);

    var alpha = lepas > TEMPOH - 900 ? Math.max(0, (TEMPOH - lepas) / 900) : 1;
    ctx.globalAlpha = alpha;

    for (var i = 0; i < kepingan.length; i++) {
      var k = kepingan[i];
      k.hayun += 0.04;
      k.x += k.vx + Math.sin(k.hayun) * 0.7;
      k.y += k.vy;
      k.putar += k.putarLaju;
      if (k.y > tinggi + 30) { k.y = -30; k.x = Math.random() * lebar; }

      ctx.save();
      ctx.translate(k.x, k.y);
      ctx.rotate(k.putar);
      ctx.fillStyle = k.warna;
      ctx.fillRect(-k.w / 2, -k.h / 2, k.w, k.h);
      ctx.restore();
    }
    ctx.globalAlpha = 1;

    if (lepas < TEMPOH) {
      if (jadual !== false) { requestAnimationFrame(lukis); }
    } else {
      kanvas.remove();
    }
  }
  /* Lukis satu bingkai serta-merta, kemudian mula gelung. Dengan cara ini konfeti
     kelihatan walaupun pelayar melambatkan requestAnimationFrame (tab latar). */
  lukis(performance.now(), false);
  requestAnimationFrame(lukis);
})();
