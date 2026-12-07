// 1) Konfirmasi sebelum aksi penting (form dengan atribut data-konfirmasi).
document.querySelectorAll("form[data-konfirmasi]").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    if (!window.confirm(form.dataset.konfirmasi)) e.preventDefault();
  });
});

// 2) Tombol grid: buka/tutup sidebar (posisi diingat di browser).
(function () {
  var tombol = document.getElementById("tombol-sidebar");
  if (!tombol) return;
  var kecil = function () { return window.matchMedia("(max-width: 760px)").matches; };
  try {
    if (!kecil() && localStorage.getItem("sidebar") === "tutup") document.body.classList.add("sidebar-tertutup");
  } catch (e) {}
  tombol.addEventListener("click", function () {
    if (kecil()) { document.body.classList.toggle("sidebar-terbuka"); return; }
    var tutup = document.body.classList.toggle("sidebar-tertutup");
    try { localStorage.setItem("sidebar", tutup ? "tutup" : "buka"); } catch (e) { /* abaikan */ }
  });
})();

// 3) Menu pengguna (nama di kanan atas).
(function () {
  var tombol = document.getElementById("tombol-pengguna");
  var menu = document.getElementById("menu-pengguna");
  if (!tombol || !menu) return;
  tombol.addEventListener("click", function (e) { e.stopPropagation(); menu.classList.toggle("buka"); });
  document.addEventListener("click", function () { menu.classList.remove("buka"); });
})();

// 4) Tampilkan/sembunyikan kata sandi.
document.querySelectorAll("[data-lihat-sandi]").forEach(function (tombol) {
  tombol.addEventListener("click", function () {
    var input = document.getElementById(tombol.dataset.lihatSandi);
    var tampil = input.type === "password";
    input.type = tampil ? "text" : "password";
    tombol.setAttribute("aria-label", tampil ? "Sembunyikan kata sandi" : "Tampilkan kata sandi");
  });
});

// 5) Penghitung karakter isi laporan.
document.querySelectorAll("textarea[data-hitung]").forEach(function (area) {
  var target = document.getElementById(area.dataset.hitung);
  var perbarui = function () { target.textContent = area.value.length + " karakter"; };
  area.addEventListener("input", perbarui);
  perbarui();
});

// 6) Banner carousel bergaya Bstation: bisa digeser, dan warna latar di
//    sekitarnya mengikuti warna dominan foto yang sedang tampil.
document.querySelectorAll("[data-carousel]").forEach(function (panggung) {
  var banner = panggung.querySelector(".banner");
  var slide = Array.prototype.slice.call(panggung.querySelectorAll(".slide"));
  var titik = Array.prototype.slice.call(panggung.querySelectorAll("[data-ke]"));
  var label = panggung.querySelector(".label-slide");
  if (!slide.length) return;
    // Pasang foto dari data-src (tidak ditulis di atribut style agar editor tidak menandai error).
  slide.forEach(function (s) { s.style.backgroundImage = 'url("' + s.dataset.src + '")'; });

  var warna = [];          // cache "r, g, b" per slide
  var aktif = 0;
  var hemat = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Ambil warna dominan: kecilkan foto ke 48x48, kelompokkan piksel per
  // rona (hue) dengan bobot saturasi, lalu pakai rona terkuat sebagai warna
  // yang cerah tapi cukup gelap agar teks putih tetap terbaca.
  function warnaDominan(src, selesai) {
    var img = new Image();
    img.onload = function () {
      try {
        var k = 48, c = document.createElement("canvas");
        c.width = k; c.height = k;
        var ctx = c.getContext("2d");
        ctx.drawImage(img, 0, 0, k, k);
        var d = ctx.getImageData(0, 0, k, k).data;
        var kotak = new Array(36).fill(0), sat = new Array(36).fill(0);
        for (var i = 0; i < d.length; i += 4) {
          var r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255;
          var maks = Math.max(r, g, b), min = Math.min(r, g, b), selisih = maks - min;
          if (maks < 0.12 || selisih < 0.08) continue;           // abaikan hitam & abu-abu
          var h = maks === r ? ((g - b) / selisih + 6) % 6 : maks === g ? (b - r) / selisih + 2 : (r - g) / selisih + 4;
          var s = selisih / maks, n = Math.floor(h * 6) % 36;   // 36 kelompok rona @10 derajat
          kotak[n] += s * s; sat[n] += s;
        }
        var terbaik = 0;
        for (var j = 1; j < 36; j++) if (kotak[j] > kotak[terbaik]) terbaik = j;
        if (!kotak[terbaik]) return selesai(null);
        selesai(hslKeRgb(terbaik * 10 + 5, 0.55, 0.36));
      } catch (e) { selesai(null); }
    };
    img.onerror = function () { selesai(null); };
    img.src = src;
  }

  function hslKeRgb(h, s, l) {
    var c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs((h / 60) % 2 - 1)), m = l - c / 2;
    var rgb = h < 60 ? [c, x, 0] : h < 120 ? [x, c, 0] : h < 180 ? [0, c, x] : h < 240 ? [0, x, c] : h < 300 ? [x, 0, c] : [c, 0, x];
    return rgb.map(function (v) { return Math.round((v + m) * 255); }).join(", ");
  }

  function terapkanWarna(i) {
    if (warna[i]) { panggung.style.setProperty("--warna", warna[i]); return; }
    warnaDominan(slide[i].dataset.src, function (w) {
      if (!w) return;
      warna[i] = w;
      if (i === aktif) panggung.style.setProperty("--warna", w);
    });
  }

  function tampilkan(i) {
    aktif = (i + slide.length) % slide.length;
    slide.forEach(function (s, n) { s.classList.toggle("aktif", n === aktif); });
    titik.forEach(function (t, n) {
      t.classList.toggle("aktif", n === aktif);
      t.setAttribute("aria-current", n === aktif ? "true" : "false");
    });
    if (label) label.textContent = slide[aktif].dataset.label || "";
    terapkanWarna(aktif);
  }

  // Autoplay 5 detik, berhenti saat kursor/fokus di banner.
  var timer = null;
  function mulai() { if (!hemat && slide.length > 1) { berhenti(); timer = setInterval(function () { tampilkan(aktif + 1); }, 5000); } }
  function berhenti() { if (timer) clearInterval(timer); timer = null; }

  panggung.querySelectorAll("[data-geser]").forEach(function (t) {
    t.addEventListener("click", function () { tampilkan(aktif + Number(t.dataset.geser)); mulai(); });
  });
  titik.forEach(function (t) {
    t.addEventListener("click", function () { tampilkan(Number(t.dataset.ke)); mulai(); });
  });
  banner.addEventListener("keydown", function (e) {
    if (e.target.closest("a, input, textarea")) return;
    if (e.key === "ArrowLeft") { tampilkan(aktif - 1); mulai(); }
    if (e.key === "ArrowRight") { tampilkan(aktif + 1); mulai(); }
  });
  banner.addEventListener("mouseenter", berhenti);
  banner.addEventListener("mouseleave", mulai);
  banner.addEventListener("focusin", berhenti);
  banner.addEventListener("focusout", mulai);

  // Geser dengan jari / tarik mouse.
  var awalX = null;
  banner.addEventListener("pointerdown", function (e) {
    if (e.target.closest("a, button")) return;
    awalX = e.clientX;
  });
  banner.addEventListener("pointerup", function (e) {
    if (awalX === null) return;
    var jarak = e.clientX - awalX;
    awalX = null;
    if (Math.abs(jarak) > 50) { tampilkan(aktif + (jarak < 0 ? 1 : -1)); mulai(); }
  });
  banner.addEventListener("pointercancel", function () { awalX = null; });

  tampilkan(0);
  // Hitung warna semua foto di awal supaya pergantian langsung mulus.
  slide.forEach(function (s, n) { if (n !== 0) warnaDominan(s.dataset.src, function (w) { if (w) warna[n] = w; }); });
  mulai();
});
