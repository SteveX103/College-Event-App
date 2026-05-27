# =============================================================================
# database/db_manager.py — SQLite database manager with migrations & seeding
# =============================================================================

import sqlite3
import hashlib
import os
from datetime import datetime, timedelta
from typing import Optional

from config import DB_PATH, ADMIN_EMAIL, ADMIN_PASSWORD, ASSETS_DIR


def _hash_password(password: str) -> str:
    """SHA-256 hash with a fixed salt prefix for portability."""
    salted = f"CEA_SALT_2026_{password}"
    return hashlib.sha256(salted.encode()).hexdigest()


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """Create tables and seed data if DB doesn't exist yet."""
    first_run = not os.path.exists(DB_PATH)
    conn = get_connection()
    _create_tables(conn)
    if first_run:
        _seed_admin(conn)
        _seed_events(conn)
    conn.commit()
    conn.close()


def _create_tables(conn: sqlite3.Connection):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT    NOT NULL,
            email         TEXT    NOT NULL UNIQUE,
            phone         TEXT    NOT NULL,
            password_hash TEXT    NOT NULL,
            is_admin      INTEGER NOT NULL DEFAULT 0,
            created_at    TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS events (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            title         TEXT    NOT NULL,
            description   TEXT    NOT NULL DEFAULT '',
            venue         TEXT    NOT NULL DEFAULT '',
            date_time     TEXT    NOT NULL,
            deadline      TEXT    NOT NULL,
            organizer     TEXT    NOT NULL DEFAULT '',
            banner_path   TEXT    NOT NULL DEFAULT '',
            created_at    TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS registrations (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
            event_id      INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
            department    TEXT    NOT NULL DEFAULT '',
            registered_at TEXT    NOT NULL,
            UNIQUE(user_id, event_id)
        );

        CREATE TABLE IF NOT EXISTS qr_codes (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_id INTEGER NOT NULL REFERENCES registrations(id) ON DELETE CASCADE,
            user_id         INTEGER NOT NULL,
            event_id        INTEGER NOT NULL,
            token           TEXT    NOT NULL UNIQUE,
            qr_image_path   TEXT    NOT NULL DEFAULT '',
            created_at      TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS check_ins (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            qr_code_id      INTEGER NOT NULL REFERENCES qr_codes(id) ON DELETE CASCADE,
            registration_id INTEGER NOT NULL,
            user_id         INTEGER NOT NULL,
            event_id        INTEGER NOT NULL,
            checked_in_at   TEXT    NOT NULL,
            checked_in_by   INTEGER NOT NULL,
            UNIQUE(registration_id)
        );
    """)


def _seed_admin(conn: sqlite3.Connection):
    conn.execute(
        "INSERT OR IGNORE INTO users (full_name, email, phone, password_hash, is_admin, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        ("Admin User", ADMIN_EMAIL, "9000000000",
         _hash_password(ADMIN_PASSWORD), 1, datetime.now().isoformat()),
    )


def _seed_events(conn: sqlite3.Connection):
    now = datetime.now()
    events = [
        (
            "CodeStorm Hackathon 2026",
            "Join us for a 24-hour coding marathon where teams of up to 4 students compete "
            "to build innovative solutions to real-world problems. Exciting prizes worth ₹50,000 await! "
            "Open to all engineering students. Food and accommodation will be provided.",
            "CS Lab Block, Building C",
            (now + timedelta(days=26)).replace(hour=9, minute=0).isoformat(),
            (now + timedelta(days=20)).replace(hour=23, minute=59).isoformat(),
            "Computer Science Department",
            "event_banner_1.png",
        ),
        (
            "Techno Cultural Fest",
            "Celebrate the vibrant culture of our college with music, dance, drama, art exhibitions, "
            "and food stalls from across India. The biggest cultural extravaganza of the year, featuring "
            "celebrity performances and inter-college competitions.",
            "Main Auditorium & Open Grounds",
            (now + timedelta(days=33)).replace(hour=10, minute=0).isoformat(),
            (now + timedelta(days=28)).replace(hour=23, minute=59).isoformat(),
            "Cultural Committee, TIG",
            "event_banner_2.png",
        ),
        (
            "AI/ML Workshop 2026",
            "A hands-on two-day workshop covering the fundamentals of Artificial Intelligence and "
            "Machine Learning. Topics include neural networks, computer vision, NLP, and deploying "
            "models to production. Laptop required. Certificates provided to all participants.",
            "Seminar Hall A, Block B",
            (now + timedelta(days=40)).replace(hour=9, minute=30).isoformat(),
            (now + timedelta(days=35)).replace(hour=23, minute=59).isoformat(),
            "AI Research Cell, TIG",
            "event_banner_3.png",
        ),
        (
            "Inter-College Sports Day",
            "Compete against the best athletes from colleges across the city in events like "
            "cricket, football, basketball, athletics, chess, and table tennis. Represent your college "
            "and win trophies. Refreshments provided for all participants.",
            "Sports Complex, Main Campus",
            (now + timedelta(days=47)).replace(hour=8, minute=0).isoformat(),
            (now + timedelta(days=42)).replace(hour=23, minute=59).isoformat(),
            "Sports Committee, TIG",
            "event_banner_4.png",
        ),
        (
            "Annual Tech Talk Series",
            "Industry leaders and senior engineers from top MNCs and startups share their journeys, "
            "insights into cutting-edge technologies, career advice, and live Q&A sessions. "
            "Past speakers include professionals from Google, Microsoft, and Infosys.",
            "Conference Room 2, Admin Block",
            (now + timedelta(days=54)).replace(hour=11, minute=0).isoformat(),
            (now + timedelta(days=50)).replace(hour=23, minute=59).isoformat(),
            "Training & Placement Cell",
            "event_banner_5.png",
        ),
    ]
    for ev in events:
        conn.execute(
            "INSERT INTO events (title, description, venue, date_time, deadline, organizer, banner_path, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (*ev, datetime.now().isoformat()),
        )


# ─── User CRUD ────────────────────────────────────────────────────────────────

def create_user(full_name: str, email: str, phone: str, password: str) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO users (full_name, email, phone, password_hash, is_admin, created_at) "
            "VALUES (?, ?, ?, ?, 0, ?)",
            (full_name, email, phone, _hash_password(password), datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    except Exception as e:
        return False, str(e)


def authenticate_user(email: str, password: str):
    """Returns user row dict or None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE email = ? AND password_hash = ?",
        (email, _hash_password(password)),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user(user_id: int, full_name: str, phone: str) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute(
            "UPDATE users SET full_name = ?, phone = ? WHERE id = ?",
            (full_name, phone, user_id),
        )
        conn.commit()
        conn.close()
        return True, "Profile updated."
    except Exception as e:
        return False, str(e)


# ─── Event CRUD ───────────────────────────────────────────────────────────────

def get_all_events() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM events ORDER BY date_time ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_events(query: str) -> list[dict]:
    q = f"%{query}%"
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM events WHERE title LIKE ? OR organizer LIKE ? OR venue LIKE ? ORDER BY date_time ASC",
        (q, q, q),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_event_by_id(event_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_event(title: str, description: str, venue: str, date_time: str,
              deadline: str, organizer: str, banner_path: str) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO events (title, description, venue, date_time, deadline, organizer, banner_path, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (title, description, venue, date_time, deadline, organizer,
             banner_path, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return True, "Event added successfully."
    except Exception as e:
        return False, str(e)


def update_event(event_id: int, title: str, description: str, venue: str,
                 date_time: str, deadline: str, organizer: str,
                 banner_path: str = None) -> tuple[bool, str]:
    try:
        conn = get_connection()
        if banner_path:
            conn.execute(
                "UPDATE events SET title=?, description=?, venue=?, date_time=?, "
                "deadline=?, organizer=?, banner_path=? WHERE id=?",
                (title, description, venue, date_time, deadline, organizer, banner_path, event_id),
            )
        else:
            conn.execute(
                "UPDATE events SET title=?, description=?, venue=?, date_time=?, "
                "deadline=?, organizer=? WHERE id=?",
                (title, description, venue, date_time, deadline, organizer, event_id),
            )
        conn.commit()
        conn.close()
        return True, "Event updated."
    except Exception as e:
        return False, str(e)


def delete_event(event_id: int) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        conn.commit()
        conn.close()
        return True, "Event deleted."
    except Exception as e:
        return False, str(e)


# ─── Registration CRUD ────────────────────────────────────────────────────────

def register_for_event(user_id: int, event_id: int, department: str) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO registrations (user_id, event_id, department, registered_at) VALUES (?, ?, ?, ?)",
            (user_id, event_id, department, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return True, "Registered successfully!"
    except sqlite3.IntegrityError:
        return False, "You are already registered for this event."
    except Exception as e:
        return False, str(e)


def get_user_registrations(user_id: int) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT r.id, r.user_id, r.event_id, r.department, r.registered_at,
               e.title AS event_title, e.date_time AS event_date,
               e.venue AS event_venue, e.banner_path
        FROM registrations r
        JOIN events e ON r.event_id = e.id
        WHERE r.user_id = ?
        ORDER BY e.date_time ASC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def is_user_registered(user_id: int, event_id: int) -> bool:
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM registrations WHERE user_id = ? AND event_id = ?",
        (user_id, event_id),
    ).fetchone()
    conn.close()
    return row is not None


def get_all_registrations() -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT r.id, r.department, r.registered_at,
               u.full_name, u.email, u.phone,
               e.title AS event_title
        FROM registrations r
        JOIN users u ON r.user_id = u.id
        JOIN events e ON r.event_id = e.id
        ORDER BY r.registered_at DESC
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_registration_by_user_event(user_id: int, event_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM registrations WHERE user_id = ? AND event_id = ?",
        (user_id, event_id),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ─── QR Code CRUD ─────────────────────────────────────────────────────────────

def create_qr_code(registration_id: int, user_id: int, event_id: int,
                   token: str, qr_image_path: str) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute(
            "INSERT OR IGNORE INTO qr_codes "
            "(registration_id, user_id, event_id, token, qr_image_path, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (registration_id, user_id, event_id, token,
             qr_image_path, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return True, "QR code created."
    except Exception as e:
        return False, str(e)


def get_qr_code_by_token(token: str) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM qr_codes WHERE token = ?", (token,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_qr_code_by_registration(registration_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM qr_codes WHERE registration_id = ?", (registration_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_qr_codes(user_id: int) -> list[dict]:
    """Returns all QR codes for a user, joined with registration and event data."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT q.id AS qr_id, q.registration_id, q.token, q.qr_image_path,
               q.created_at AS qr_created_at,
               r.department, r.registered_at,
               e.id AS event_id, e.title AS event_title, e.date_time AS event_date,
               e.venue AS event_venue, e.organizer, e.banner_path,
               u.full_name, u.email,
               CASE WHEN c.id IS NOT NULL THEN 1 ELSE 0 END AS is_checked_in,
               c.checked_in_at
        FROM qr_codes q
        JOIN registrations r ON q.registration_id = r.id
        JOIN events e ON q.event_id = e.id
        JOIN users u ON q.user_id = u.id
        LEFT JOIN check_ins c ON c.registration_id = q.registration_id
        WHERE q.user_id = ?
        ORDER BY e.date_time ASC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Check-In CRUD ────────────────────────────────────────────────────────────

def create_check_in(qr_code_id: int, registration_id: int, user_id: int,
                    event_id: int, admin_id: int) -> tuple[bool, str]:
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO check_ins "
            "(qr_code_id, registration_id, user_id, event_id, checked_in_at, checked_in_by) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (qr_code_id, registration_id, user_id, event_id,
             datetime.now().isoformat(), admin_id),
        )
        conn.commit()
        conn.close()
        return True, "Check-in recorded."
    except sqlite3.IntegrityError:
        return False, "Already checked in."
    except Exception as e:
        return False, str(e)


def is_checked_in(registration_id: int) -> bool:
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM check_ins WHERE registration_id = ?",
        (registration_id,),
    ).fetchone()
    conn.close()
    return row is not None


def get_checkin_info(registration_id: int) -> Optional[dict]:
    """Returns check-in record joined with user + event data."""
    conn = get_connection()
    row = conn.execute(
        """
        SELECT c.checked_in_at, u.full_name, e.title AS event_title, r.department
        FROM check_ins c
        JOIN registrations r ON c.registration_id = r.id
        JOIN users u ON c.user_id = u.id
        JOIN events e ON c.event_id = e.id
        WHERE c.registration_id = ?
        """,
        (registration_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_event_check_ins(event_id: int) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT c.id, c.checked_in_at, c.checked_in_by,
               u.full_name, u.email, r.department
        FROM check_ins c
        JOIN users u ON c.user_id = u.id
        JOIN registrations r ON c.registration_id = r.id
        WHERE c.event_id = ?
        ORDER BY c.checked_in_at DESC
        """,
        (event_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_total_check_ins() -> int:
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) as cnt FROM check_ins").fetchone()
    conn.close()
    return row["cnt"] if row else 0
