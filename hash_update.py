# hash_update.py
import bcrypt
import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Btsjkmforever#1",
    "database": "ClinicappointmentBookingSystem"
}

def hash_password(plain: str) -> bytes:
    # `bcrypt.gensalt()` default rounds is secure; you can increase if desired.
    return bcrypt.hashpw(plain.encode('utf-8'), bcrypt.gensalt())

def update_patient_passwords():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    # Example: set a default password for all patients who have NULL password
    cur.execute("SELECT pat_id FROM Patient WHERE password IS NULL OR password = ''")
    rows = cur.fetchall()
    for (pat_id,) in rows:
        default_pwd = f"patient{pat_id}"   # or prompt, or read from a secure list
        pwd_hash = hash_password(default_pwd)
        cur.execute("UPDATE Patient SET password=%s WHERE pat_id=%s", (pwd_hash.decode('utf-8'), pat_id))
        print(f"Set password for patient {pat_id} -> default {default_pwd}")
    conn.commit()
    cur.close(); conn.close()

def update_doctor_passwords():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT doc_id FROM Doctor WHERE password IS NULL OR password = ''")
    rows = cur.fetchall()
    for (doc_id,) in rows:
        default_pwd = f"doctor{doc_id}"
        pwd_hash = hash_password(default_pwd)
        cur.execute("UPDATE Doctor SET password=%s WHERE doc_id=%s", (pwd_hash.decode('utf-8'), doc_id))
        print(f"Set password for doctor {doc_id} -> default {default_pwd}")
    conn.commit()
    cur.close(); conn.close()

if __name__ == "__main__":
    update_patient_passwords()
    update_doctor_passwords()
    print("Done.")

