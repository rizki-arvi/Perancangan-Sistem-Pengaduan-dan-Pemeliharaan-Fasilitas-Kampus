CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nama          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    peran         TEXT    NOT NULL CHECK (peran IN ('Pelapor', 'Admin', 'Teknisi')),
    aktif         INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1))
);

CREATE TABLE IF NOT EXISTS facilities (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nama    TEXT    NOT NULL,
    lokasi  TEXT    NOT NULL,
    kondisi TEXT    NOT NULL,
    aktif   INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1))
);

CREATE TABLE IF NOT EXISTS complaints (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    pelapor_id       INTEGER NOT NULL REFERENCES users (id),
    fasilitas_id     INTEGER NOT NULL REFERENCES facilities (id),
    kategori         TEXT    NOT NULL,
    deskripsi        TEXT    NOT NULL,
    status           TEXT    NOT NULL DEFAULT 'Diajukan'
                     CHECK (status IN ('Diajukan', 'Diverifikasi', 'Ditolak',
                                       'Ditugaskan', 'Dalam Perbaikan', 'Selesai')),
    alasan_penolakan TEXT    NOT NULL DEFAULT '',
    tanggal_lapor    TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS status_history (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id INTEGER NOT NULL REFERENCES complaints (id),
    status_lama  TEXT,
    status_baru  TEXT    NOT NULL,
    diubah_oleh  INTEGER NOT NULL REFERENCES users (id),
    waktu        TEXT    NOT NULL,
    keterangan   TEXT    NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS maintenance_tasks (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id         INTEGER NOT NULL UNIQUE REFERENCES complaints (id),
    teknisi_id           INTEGER NOT NULL REFERENCES users (id),
    tanggal_penugasan    TEXT    NOT NULL,
    tanggal_mulai        TEXT,
    tanggal_selesai      TEXT,
    catatan_penyelesaian TEXT    NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS progress_notes (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL REFERENCES maintenance_tasks (id),
    isi     TEXT    NOT NULL,
    waktu   TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS notifications (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    penerima_id  INTEGER NOT NULL REFERENCES users (id),
    pesan        TEXT    NOT NULL,
    waktu        TEXT    NOT NULL,
    sudah_dibaca INTEGER NOT NULL DEFAULT 0 CHECK (sudah_dibaca IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_complaints_pelapor ON complaints (pelapor_id);
CREATE INDEX IF NOT EXISTS idx_status_history_complaint ON status_history (complaint_id);
CREATE INDEX IF NOT EXISTS idx_progress_notes_task ON progress_notes (task_id);
CREATE INDEX IF NOT EXISTS idx_notifications_penerima ON notifications (penerima_id);