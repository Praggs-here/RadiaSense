import sqlite3, os, json, datetime as dt
BASE = os.path.join(os.path.dirname(__file__), "..", "data")
DB_PATH = os.path.join(BASE, "radiasense.db"); UPLOADS = os.path.join(BASE, "uploads")
SCHEMA = """
CREATE TABLE IF NOT EXISTS patients(id INTEGER PRIMARY KEY AUTOINCREMENT, pid TEXT UNIQUE, name TEXT, age INTEGER, gender TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS studies(id INTEGER PRIMARY KEY AUTOINCREMENT, study_uid TEXT UNIQUE, patient_id INTEGER, modality TEXT, region TEXT, study_date TEXT, department TEXT,
 review_status TEXT DEFAULT 'pending', priority TEXT DEFAULT 'routine', report_status TEXT DEFAULT 'none', case_id INTEGER, reviewer TEXT, review_notes TEXT DEFAULT '', created_at TEXT);
CREATE TABLE IF NOT EXISTS images(id INTEGER PRIMARY KEY AUTOINCREMENT, study_id INTEGER, filename TEXT, preview TEXT, original_name TEXT, kind TEXT, width INTEGER, height INTEGER, slice_number REAL, meta TEXT, processing_ms REAL, created_at TEXT);
CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT UNIQUE, modality TEXT, title TEXT, findings TEXT, impression TEXT, source TEXT, priority TEXT);
CREATE TABLE IF NOT EXISTS annotations(id INTEGER PRIMARY KEY AUTOINCREMENT, study_id INTEGER, image_id INTEGER, kind TEXT, label TEXT, data TEXT, source TEXT DEFAULT 'manual', created_at TEXT);
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY AUTOINCREMENT, study_id INTEGER, indication TEXT DEFAULT '', technique TEXT DEFAULT '', findings TEXT DEFAULT '', impression TEXT DEFAULT '', comparison TEXT DEFAULT '',
 reviewer_notes TEXT DEFAULT '', status TEXT DEFAULT 'draft', source TEXT, reviewer TEXT, created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS review_history(id INTEGER PRIMARY KEY AUTOINCREMENT, study_id INTEGER, action TEXT, by TEXT, note TEXT, ts TEXT);
CREATE TABLE IF NOT EXISTS audit_logs(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, event TEXT, ref TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
"""
def now(): return dt.datetime.now().isoformat(timespec="seconds")
def conn():
    c = sqlite3.connect(DB_PATH, check_same_thread=False); c.row_factory = sqlite3.Row; return c
def rows(q, a=()):
    c = conn(); r = [dict(x) for x in c.execute(q, a).fetchall()]; c.close(); return r
def run(q, a=()):
    c = conn(); cur = c.execute(q, a); c.commit(); i = cur.lastrowid; c.close(); return i
def audit(event, ref=""): run("INSERT INTO audit_logs(ts,event,ref) VALUES(?,?,?)", (now(), event, str(ref)))
def init():
    os.makedirs(UPLOADS, exist_ok=True)
    c = conn(); c.executescript(SCHEMA); c.commit(); n = c.execute("SELECT COUNT(*) FROM patients").fetchone()[0]; c.close()
    if n == 0:
        import seed_data; seed_data.seed()
