from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "app.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS rekening_belanja (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_rekening   TEXT    NOT NULL
                            CHECK (
                                kode_rekening = trim(kode_rekening)
                                AND length(kode_rekening) BETWEEN 1 AND 50
                                AND kode_rekening NOT GLOB '*[^0-9.]*'
                                AND kode_rekening NOT LIKE '.%'
                                AND kode_rekening NOT LIKE '%.'
                                AND kode_rekening NOT LIKE '%..%'
                            ),
    uraian_rekening TEXT    NOT NULL
                            CHECK (
                                uraian_rekening = trim(uraian_rekening)
                                AND length(uraian_rekening) BETWEEN 1 AND 255
                            ),
    item_belanja    TEXT    NOT NULL
                            CHECK (
                                item_belanja = trim(item_belanja)
                                AND length(item_belanja) BETWEEN 1 AND 255
                            ),
    harga_satuan    INTEGER NOT NULL
                            CHECK (
                                typeof(harga_satuan) = 'integer'
                                AND harga_satuan >= 0
                            ),
    koefisien       REAL    NOT NULL
                            CHECK (
                                koefisien > 0
                            ),
    status          TEXT    NOT NULL
                            DEFAULT 'aktif'
                            CHECK (status IN ('aktif', 'nonaktif')),
    created_at      TEXT    NOT NULL
                            DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at      TEXT    NOT NULL
                            DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_rekening_belanja_kode_item
    ON rekening_belanja (kode_rekening COLLATE NOCASE, item_belanja COLLATE NOCASE);

CREATE INDEX IF NOT EXISTS idx_rekening_belanja_status
    ON rekening_belanja (status);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    finally:
        conn.close()
