PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT NOT NULL,
    phone_no    TEXT NOT NULL UNIQUE,
    password    TEXT NOT NULL,
    created_at  TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS emergency_contacts (
    contact_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    contact_name  TEXT NOT NULL,
    phone_number  TEXT NOT NULL,
    relationship  TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS broadcasts_events (
    event_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    server_name   TEXT,
    event_type    TEXT NOT NULL,
    event_details TEXT,
    image_url     TEXT,
    timestamp     TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS alarm_logs (
    alarm_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id      INTEGER NOT NULL,
    alarm_type    TEXT NOT NULL,
    alert_status  TEXT DEFAULT 'TRIGGERED',
    triggered_at  TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (event_id) REFERENCES broadcasts_events(event_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS sms_logs (
    sms_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL,
    contact_id       INTEGER NOT NULL,
    message_content  TEXT NOT NULL,
    delivery_status  TEXT DEFAULT 'PENDING',
    sent_at          TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (user_id)    REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (contact_id) REFERENCES emergency_contacts(contact_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS system_logs (
    log_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER,
    process_name  TEXT,
    log_message   TEXT,
    log_level     TEXT DEFAULT 'INFO',
    timestamp     TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

-- Max 5 emergency contacts per user
CREATE TRIGGER IF NOT EXISTS limit_contacts
BEFORE INSERT ON emergency_contacts
WHEN (SELECT COUNT(*) FROM emergency_contacts WHERE user_id = NEW.user_id) >= 5
BEGIN
    SELECT RAISE(ABORT, 'Maximum of 5 emergency contacts reached');
END;

-- Only valid statuses
CREATE TRIGGER IF NOT EXISTS check_alert_status
BEFORE INSERT ON alarm_logs
WHEN NEW.alert_status NOT IN ('TRIGGERED','ACKNOWLEDGED','ESCALATED')
BEGIN
    SELECT RAISE(ABORT, 'Invalid alert_status');
END;

CREATE TRIGGER IF NOT EXISTS check_delivery_status
BEFORE INSERT ON sms_logs
WHEN NEW.delivery_status NOT IN ('PENDING','SENT','FAILED')
BEGIN
    SELECT RAISE(ABORT, 'Invalid delivery_status');
END;

-- Speed up common lookups
CREATE INDEX IF NOT EXISTS idx_events_user_time ON broadcasts_events(user_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_contacts_user    ON emergency_contacts(user_id);
CREATE INDEX IF NOT EXISTS idx_sms_status       ON sms_logs(delivery_status);