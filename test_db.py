import sqlite3
import db

db.init_db()

uid = db.add_user("Test Renter", "09171234567", "secret123")
print("Login OK:", db.login("09171234567", "secret123") is not None)
print("Wrong password rejected:", db.login("09171234567", "wrong") is None)

for i in range(5):
    db.add_contact(uid, f"Contact {i+1}", f"0918000000{i}", "friend")

try:
    db.add_contact(uid, "Contact 6", "09180000009")
    print("FAIL: 6th contact was allowed")
except sqlite3.DatabaseError as e:
    print("6th contact rejected:", e)

ev = db.add_event(uid, "INTRUSION_VERIFIED", "Reed open + thermal human detected", "snaps/test.jpg")
al = db.add_alarm(ev, "BUZZER")

for c in db.get_contacts(uid):
    sms = db.add_sms(uid, c["contact_id"], "RentSecure ALERT: intrusion detected.")
    db.set_sms_status(sms, "SENT")

db.set_alarm_status(al, "ESCALATED")
db.log(uid, "test", "All tests finished")

print("Done. Open data/rentsecure.db in DB Browser to inspect.")