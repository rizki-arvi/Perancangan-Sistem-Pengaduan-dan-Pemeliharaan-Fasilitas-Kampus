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
