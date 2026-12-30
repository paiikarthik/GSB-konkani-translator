import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "feedback.db"


def init_db():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            english TEXT NOT NULL,

            predicted_konkani TEXT NOT NULL,

            is_correct INTEGER NOT NULL
                CHECK (is_correct IN (0, 1)),

            corrected_roman TEXT,

            corrected_devanagari TEXT,

            error_type TEXT,

            model_version TEXT DEFAULT 'V2',

            verified INTEGER DEFAULT 0,

            created_at DATETIME DEFAULT CURRENT_TIMESTAMP

        )
    """)

    conn.commit()

    conn.close()

    print("Feedback database initialized successfully!")

def save_feedback(english, predicted_konkani, is_correct,
                  corrected_roman="", corrected_devanagari="",
                  error_type=""):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feedback (
            english,
            predicted_konkani,
            is_correct,
            corrected_roman,
            corrected_devanagari,
            error_type
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        english,
        predicted_konkani,
        is_correct,
        corrected_roman,
        corrected_devanagari,
        error_type
    ))

    conn.commit()

    feedback_id = cursor.lastrowid

    conn.close()

    return feedback_id

def get_all_feedback():

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM feedback
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    records = [dict(row) for row in rows]

    conn.close()

    return records

if __name__ == "__main__":
    init_db()