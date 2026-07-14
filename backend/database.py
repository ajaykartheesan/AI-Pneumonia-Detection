import sqlite3
import os

# Create database folder if it doesn't exist
os.makedirs("database", exist_ok=True)

connection = sqlite3.connect("database/hospital.db")

cursor = connection.cursor()

# ---------------- Patients Table ----------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS patients(

id INTEGER PRIMARY KEY AUTOINCREMENT,

name TEXT,

age INTEGER,

gender TEXT,

prediction TEXT,

confidence REAL,

risk TEXT,

recommendation TEXT,

gradcam TEXT,

prescription TEXT

)

""")

# ---------------- Appointments Table ----------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS appointments(

id INTEGER PRIMARY KEY AUTOINCREMENT,

patient_name TEXT,

doctor_name TEXT,

appointment_date TEXT,

appointment_time TEXT,

status TEXT

)

""")

# ---------------- Doctors Table ----------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS doctors(

id INTEGER PRIMARY KEY AUTOINCREMENT,

username TEXT UNIQUE,

password TEXT

)

""")

# ---------------- Default Doctor Login ----------------

cursor.execute("""

INSERT OR IGNORE INTO doctors(username,password)

VALUES

('doctor','doctor123')

""")

connection.commit()

connection.close()

print("Database Created Successfully")

