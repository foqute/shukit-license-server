import sqlite3

conn = sqlite3.connect("shukit_license.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS licenses (
    serial TEXT PRIMARY KEY,
    note TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS activations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    serial TEXT NOT NULL,
    device_id TEXT NOT NULL,
    activated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(serial, device_id)
)
""")

conn.commit()
conn.close()

print("DB initialized.")