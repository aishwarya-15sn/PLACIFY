"""SQLite persistence layer (standard library only)."""
import json, os, sqlite3, threading, time

DB_PATH = os.environ.get("PLACIFY_DB", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "placify.db"))
_local = threading.local()

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
  pw_hash TEXT NOT NULL, salt TEXT NOT NULL, college TEXT DEFAULT '', branch TEXT DEFAULT '',
  grad_year INTEGER, cgpa REAL, tenth REAL, twelfth REAL, target_role TEXT DEFAULT 'sde', target_domain TEXT DEFAULT 'software_it', placement_date TEXT DEFAULT '', hours_per_day REAL DEFAULT 2, created REAL);
CREATE TABLE IF NOT EXISTS profile_photos(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, filename TEXT NOT NULL,
  mime_type TEXT NOT NULL, data BLOB NOT NULL, created REAL NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS resumes(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, text TEXT, analysis TEXT, created REAL);
CREATE TABLE IF NOT EXISTS matches(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, title TEXT, jd_text TEXT, result TEXT, score REAL, created REAL);
CREATE TABLE IF NOT EXISTS skill_scores(user_id INTEGER, skill TEXT, score REAL, attempts INTEGER, updated REAL, PRIMARY KEY(user_id, skill));
CREATE TABLE IF NOT EXISTS assessments(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, topic TEXT, score REAL, correct INTEGER, total INTEGER, detail TEXT, created REAL);
CREATE TABLE IF NOT EXISTS plan_tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, week INTEGER, skill TEXT, kind TEXT, title TEXT, url TEXT, minutes INTEGER, done INTEGER DEFAULT 0, done_at REAL, created REAL);
CREATE TABLE IF NOT EXISTS interviews(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, kind TEXT, skill TEXT, question TEXT, answer TEXT, score REAL, feedback TEXT, created REAL);
CREATE TABLE IF NOT EXISTS readiness_log(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, score REAL, components TEXT, created REAL);
"""

def conn():
    c = getattr(_local, "c", None)
    if c is None or getattr(_local, "path", None) != DB_PATH:
        c = sqlite3.connect(DB_PATH, timeout=30)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA journal_mode=WAL")
        _local.c, _local.path = c, DB_PATH
    return c

def init():
    c = conn()
    c.executescript(SCHEMA)

    columns = {
        row["name"]
        for row in c.execute("PRAGMA table_info(users)").fetchall()
    }

    if "tenth" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN tenth REAL")

    if "twelfth" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN twelfth REAL")
    if "target_domain" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN target_domain TEXT DEFAULT 'software_it'")

    c.commit()

def q(sql, args=()):
    return [dict(r) for r in conn().execute(sql, args).fetchall()]

def one(sql, args=()):
    r = conn().execute(sql, args).fetchone()
    return dict(r) if r else None

def run(sql, args=()):
    c = conn(); cur = c.execute(sql, args); c.commit(); return cur.lastrowid

def now():
    return time.time()

def dumps(o): return json.dumps(o, ensure_ascii=False)
def loads(s, default=None):
    try: return json.loads(s)
    except Exception: return default
