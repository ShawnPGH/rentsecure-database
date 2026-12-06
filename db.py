import sqlite3
import hashlib
import secrets
from pathlib import Path

BASE = Path(__file__).parent
DB_PATH = BASE / "data" / "rentsecure.db"


# ---------- Connection ----------
def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")   # required on EVERY connection
    conn.execute("PRAGMA journal_mode = WAL;")  # lets the app and device read/write together
    return conn


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    with get_conn() as conn:
        conn.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))


# ---------- Passwords ----------
def hash_password(raw):
    salt = secrets.token_hex(8)
    h = hashlib.pbkdf2_hmac("sha256", raw.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${h}"


def check_password(raw, stored):
    salt, h = stored.split("$")
    return hashlib.pbkdf2_hmac("sha256", raw.encode(), salt.encode(), 100_000).hex() == h


# ---------- Users ----------
def add_user(name, phone, raw_password):
    with get_conn() as c:
        return c.execute(
            "INSERT INTO users(full_name,phone_no,password) VALUES(?,?,?)",
            (name, phone, hash_password(raw_password))).lastrowid


def login(phone, raw_password):
    with get_conn() as c:
        row = c.execute("SELECT * FROM users WHERE phone_no=?", (phone,)).fetchone()
    return row if row and check_password(raw_password, row["password"]) else None


# ---------- Emergency contacts ----------
def add_contact(user_id, name, phone, relationship=None):
    with get_conn() as c:
        return c.execute(
            "INSERT INTO emergency_contacts(user_id,contact_name,phone_number,relationship) VALUES(?,?,?,?)",
            (user_id, name, phone, relationship)).lastrowid


def get_contacts(user_id):
    with get_conn() as c:
        return c.execute(
            "SELECT * FROM emergency_contacts WHERE user_id=?", (user_id,)).fetchall()


# ---------- Events / alarms / SMS ----------
def add_event(user_id, event_type, details=None, image=None, node="LAPTOP-01"):
    with get_conn() as c:
        return c.execute(
            "INSERT INTO broadcasts_events(user_id,server_name,event_type,event_details,image_url) VALUES(?,?,?,?,?)",
            (user_id, node, event_type, details, image)).lastrowid


def add_alarm(event_id, alarm_type="BUZZER"):
    with get_conn() as c:
        return c.execute(
            "INSERT INTO alarm_logs(event_id,alarm_type) VALUES(?,?)",
            (event_id, alarm_type)).lastrowid


def set_alarm_status(alarm_id, status):
    with get_conn() as c:
        c.execute("UPDATE alarm_logs SET alert_status=? WHERE alarm_id=?", (status, alarm_id))


def add_sms(user_id, contact_id, message):
    with get_conn() as c:
        return c.execute(
            "INSERT INTO sms_logs(user_id,contact_id,message_content) VALUES(?,?,?)",
            (user_id, contact_id, message)).lastrowid


def set_sms_status(sms_id, status):
    with get_conn() as c:
        c.execute("UPDATE sms_logs SET delivery_status=? WHERE sms_id=?", (status, sms_id))


# ---------- System logs ----------
def log(user_id, process, message, level="INFO"):
    with get_conn() as c:
        c.execute(
            "INSERT INTO system_logs(user_id,process_name,log_message,log_level) VALUES(?,?,?,?)",
            (user_id, process, message, level))


if __name__ == "__main__":
    init_db()
    print("Database ready:", DB_PATH)