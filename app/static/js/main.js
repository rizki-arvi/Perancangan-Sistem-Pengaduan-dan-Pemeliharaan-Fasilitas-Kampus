document.querySelectorAll("form[data-konfirmasi]").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    if (!window.confirm(form.dataset.konfirmasi)) e.preventDefault();
  });
});


// Konfirmasi sebelum aksi penting (mis. menolak pengaduan).
// Form yang memakai atribut data-konfirmasi akan meminta persetujuan dulu.