import sqlite3
import hashlib
import json
import datetime
import os

from config import DB_PATH

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


_COMPANY_CAREERS_URLS = {
    "infosys": "https://www.infosys.com/careers.html",
    "tcs": "https://www.tcs.com/careers",
    "wipro": "https://careers.wipro.com/",
    "zoho": "https://www.zoho.com/careers/",
    "deloitte": "https://www2.deloitte.com/in/en/careers.html",
    "accenture": "https://www.accenture.com/in-en/careers",
    "capgemini": "https://www.capgemini.com/careers/",
    "hcl": "https://www.hcltech.com/careers",
    "hcltech": "https://www.hcltech.com/careers",
    "cognizant": "https://careers.cognizant.com/",
    "freshworks": "https://www.freshworks.com/company/careers/",
}


def company_careers_url(company: str, title: str = "") -> str:
    """Return a real, working URL to apply/search for this company + role.
    Uses a known careers-page mapping first, then falls back to a live
    LinkedIn job search (never a fabricated specific posting link)."""
    key = (company or "").strip().lower()
    if key in _COMPANY_CAREERS_URLS:
        return _COMPANY_CAREERS_URLS[key]
    import urllib.parse
    query = urllib.parse.quote(f"{title} {company}".strip())
    return f"https://www.linkedin.com/jobs/search/?keywords={query}"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        data_json TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS progress_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        logged_at TEXT NOT NULL,
        category TEXT NOT NULL,
        score REAL NOT NULL,
        note TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        created_at TEXT NOT NULL,
        is_read INTEGER DEFAULT 0
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        role_category TEXT NOT NULL,
        url TEXT,
        posted_at TEXT NOT NULL
    )""")
    conn.commit()

    # migration: add `url` column if this DB was created before it existed
    existing_cols = [r["name"] for r in conn.execute("PRAGMA table_info(jobs)").fetchall()]
    if "url" not in existing_cols:
        conn.execute("ALTER TABLE jobs ADD COLUMN url TEXT")
        conn.commit()

    # backfill any jobs left over from before the url column existed
    for row in conn.execute("SELECT id, company FROM jobs WHERE url IS NULL OR url = ''").fetchall():
        conn.execute("UPDATE jobs SET url=? WHERE id=?", (company_careers_url(row["company"]), row["id"]))
    conn.commit()

    # seed a few demo jobs if empty. URLs point to each company's real
    # public careers page (a legitimate place to search/apply), not a
    # specific fabricated job posting.
    if conn.execute("SELECT COUNT(*) c FROM jobs").fetchone()["c"] == 0:
        demo_jobs = [
            ("Software Developer", "Infosys", "Software Developer", "https://www.infosys.com/careers.html"),
            ("Backend Developer", "Zoho", "Backend Developer", "https://www.zoho.com/careers/"),
            ("Data Analyst", "Deloitte", "Data Analyst", "https://www2.deloitte.com/in/en/careers.html"),
            ("QA Engineer", "Wipro", "QA Engineer", "https://careers.wipro.com/"),
            ("Senior Backend Engineer", "Freshworks", "Backend Developer", "https://www.freshworks.com/company/careers/"),
        ]
        now = datetime.datetime.now().isoformat()
        conn.executemany(
            "INSERT INTO jobs (title, company, role_category, url, posted_at) VALUES (?,?,?,?,?)",
            [(t, c, r, u, now) for t, c, r, u in demo_jobs],
        )
        conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ users --
def create_user(name, email, password, role):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (name,email,password_hash,role,created_at) VALUES (?,?,?,?,?)",
            (name, email, hash_password(password), role, datetime.datetime.now().isoformat()),
        )
        conn.commit()
        return True, "Account created successfully. Please log in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    finally:
        conn.close()


def authenticate_user(email, password):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE email=? AND password_hash=?",
        (email, hash_password(password)),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_users():
    conn = get_conn()
    rows = conn.execute("SELECT id,name,email,role,created_at FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --------------------------------------------------------------- profiles --
def save_profile(user_id, role, data: dict):
    conn = get_conn()
    existing = conn.execute("SELECT id FROM profiles WHERE user_id=? AND role=?", (user_id, role)).fetchone()
    now = datetime.datetime.now().isoformat()
    payload = json.dumps(data)
    if existing:
        conn.execute("UPDATE profiles SET data_json=?, updated_at=? WHERE id=?", (payload, now, existing["id"]))
    else:
        conn.execute(
            "INSERT INTO profiles (user_id,role,data_json,updated_at) VALUES (?,?,?,?)",
            (user_id, role, payload, now),
        )
    conn.commit()
    conn.close()


def load_profile(user_id, role):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM profiles WHERE user_id=? AND role=? ORDER BY updated_at DESC LIMIT 1",
        (user_id, role),
    ).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["data"] = json.loads(d["data_json"])
    return d


# ---------------------------------------------------------------- progress --
def log_progress(user_id, scores: dict, note=""):
    conn = get_conn()
    now = datetime.datetime.now().isoformat()
    conn.executemany(
        "INSERT INTO progress_logs (user_id,logged_at,category,score,note) VALUES (?,?,?,?,?)",
        [(user_id, now, cat, float(val), note) for cat, val in scores.items()],
    )
    conn.commit()
    conn.close()


def get_progress_history(user_id, category=None):
    conn = get_conn()
    if category:
        rows = conn.execute(
            "SELECT * FROM progress_logs WHERE user_id=? AND category=? ORDER BY logged_at",
            (user_id, category),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM progress_logs WHERE user_id=? ORDER BY logged_at", (user_id,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ----------------------------------------------------------- notifications --
def add_notification(user_id, message):
    conn = get_conn()
    conn.execute(
        "INSERT INTO notifications (user_id,message,created_at) VALUES (?,?,?)",
        (user_id, message, datetime.datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_notifications(user_id, unread_only=False):
    conn = get_conn()
    q = "SELECT * FROM notifications WHERE user_id=?"
    if unread_only:
        q += " AND is_read=0"
    q += " ORDER BY created_at DESC"
    rows = conn.execute(q, (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mark_notifications_read(user_id):
    conn = get_conn()
    conn.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()


# ------------------------------------------------------------------- jobs --
def get_jobs(role_category=None):
    conn = get_conn()
    if role_category:
        rows = conn.execute(
            "SELECT * FROM jobs WHERE role_category=? ORDER BY posted_at DESC", (role_category,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM jobs ORDER BY posted_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
