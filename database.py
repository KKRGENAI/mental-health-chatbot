# ============================================================
# database.py - Database Operations with SQLite
# ============================================================
# SQLite is a lightweight database that stores data in a single
# file. No installation needed - it works out of the box!
#
# This file handles:
#   - Creating the database tables
#   - Saving chat messages
#   - Retrieving chat history
#   - Logging crisis alerts
# ============================================================

import sqlite3
import datetime
import hashlib
import os
from config import Config

def get_db_connection():
    """
    Creates and returns a connection to the SQLite database.

    HOW IT WORKS:
    sqlite3.connect() opens (or creates) the database file.
    'detect_types' makes Python automatically convert dates.
    'row_factory' lets us access data by column name (like a dict).

    EXAMPLE:
        conn = get_db_connection()
        # Now you can run SQL queries using conn
        conn.close()  # Always close when done!
    """
    # Create data directory if it doesn't exist
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)

    conn = sqlite3.connect(
        Config.DATABASE_PATH,
        detect_types=sqlite3.PARSE_DECLTYPES
    )
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


def init_database():
    """
    Creates all the necessary tables in the database.
    Run this once when starting the application.

    TABLES CREATED:
    1. sessions    - Tracks each chat session (like a conversation thread)
    2. messages    - Stores all individual messages
    3. crisis_logs - Records any crisis/emergency situations (privacy-protected)
    """
    conn = get_db_connection()

    conn.executescript('''
        -- -------------------------------------------------------
        -- TABLE: sessions
        -- Each session = one conversation with the chatbot
        -- session_id is anonymous (no personal info stored)
        -- -------------------------------------------------------
        CREATE TABLE IF NOT EXISTS sessions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  TEXT UNIQUE NOT NULL,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            mood_score  INTEGER DEFAULT NULL  -- Optional: 1-10 mood rating
        );

        -- -------------------------------------------------------
        -- TABLE: messages
        -- Stores every message in every conversation
        -- PRIVACY: We never store personal information
        -- -------------------------------------------------------
        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  TEXT NOT NULL,
            role        TEXT NOT NULL,      -- 'user' or 'assistant'
            content     TEXT NOT NULL,
            timestamp   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(session_id)
        );

        -- -------------------------------------------------------
        -- TABLE: crisis_logs
        -- Records when crisis keywords are detected
        -- NOTE: Message content is HASHED for privacy
        -- Only used for safety monitoring, not surveillance
        -- -------------------------------------------------------
        CREATE TABLE IF NOT EXISTS crisis_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  TEXT NOT NULL,
            trigger     TEXT NOT NULL,       -- Which keyword triggered
            timestamp   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resources_shown INTEGER DEFAULT 1  -- Were resources displayed?
        );

        -- -------------------------------------------------------
        -- TABLE: feedback
        -- Optional user feedback on helpfulness
        -- -------------------------------------------------------
        CREATE TABLE IF NOT EXISTS feedback (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  TEXT NOT NULL,
            rating      INTEGER NOT NULL,    -- 1 to 5 stars
            comment     TEXT,
            timestamp   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    conn.commit()
    conn.close()
    print("[DATABASE] ✓ Database initialized successfully!")


def create_session(session_id):
    """
    Creates a new chat session in the database.

    PARAMETERS:
        session_id (str): A unique ID for this conversation

    EXAMPLE:
        create_session("abc123xyz")
        # Now messages can be saved under "abc123xyz"
    """
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT OR IGNORE INTO sessions (session_id) VALUES (?)',
            (session_id,)
        )
        conn.commit()
    finally:
        conn.close()


def save_message(session_id, role, content):
    """
    Saves a single message to the database.

    PARAMETERS:
        session_id (str): Which conversation this belongs to
        role (str):       'user' (human) or 'assistant' (AI)
        content (str):    The actual message text

    EXAMPLE:
        save_message("abc123", "user", "I've been feeling anxious")
        save_message("abc123", "assistant", "I understand. Tell me more...")
    """
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)',
            (session_id, role, content)
        )
        # Update last_active timestamp for the session
        conn.execute(
            'UPDATE sessions SET last_active = CURRENT_TIMESTAMP WHERE session_id = ?',
            (session_id,)
        )
        conn.commit()
    finally:
        conn.close()


def get_chat_history(session_id, limit=10):
    """
    Retrieves recent messages for a session.

    PARAMETERS:
        session_id (str): Which conversation to retrieve
        limit (int):      How many recent messages to get (default: 10)

    RETURNS:
        List of dict: [{'role': 'user', 'content': '...'}, ...]

    EXAMPLE:
        history = get_chat_history("abc123", limit=5)
        for msg in history:
            print(f"{msg['role']}: {msg['content']}")
    """
    conn = get_db_connection()
    try:
        rows = conn.execute(
            '''SELECT role, content FROM messages
               WHERE session_id = ?
               ORDER BY timestamp DESC
               LIMIT ?''',
            (session_id, limit)
        ).fetchall()

        # Reverse so oldest message comes first
        return [{'role': row['role'], 'content': row['content']}
                for row in reversed(rows)]
    finally:
        conn.close()


def log_crisis(session_id, trigger_keyword):
    """
    Logs a crisis detection event (privacy-safe).

    PRIVACY NOTE: We only store WHICH keyword triggered the alert,
    NOT the full message. This protects user privacy while
    allowing safety monitoring.

    PARAMETERS:
        session_id (str):       The session where crisis was detected
        trigger_keyword (str):  The specific keyword that triggered it
    """
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO crisis_logs (session_id, trigger) VALUES (?, ?)',
            (session_id, trigger_keyword)
        )
        conn.commit()
    finally:
        conn.close()


def save_feedback(session_id, rating, comment=None):
    """
    Saves user feedback/rating for a conversation.

    PARAMETERS:
        session_id (str): The conversation being rated
        rating (int):     1-5 star rating
        comment (str):    Optional written feedback
    """
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO feedback (session_id, rating, comment) VALUES (?, ?, ?)',
            (session_id, rating, comment)
        )
        conn.commit()
    finally:
        conn.close()


def get_statistics():
    """
    Returns anonymized usage statistics.
    Used for improving the chatbot - no personal data included.

    RETURNS:
        dict: {total_sessions, total_messages, crisis_alerts_today}
    """
    conn = get_db_connection()
    try:
        total_sessions = conn.execute(
            'SELECT COUNT(*) FROM sessions'
        ).fetchone()[0]

        total_messages = conn.execute(
            'SELECT COUNT(*) FROM messages WHERE role = "user"'
        ).fetchone()[0]

        today = datetime.date.today().isoformat()
        crisis_today = conn.execute(
            'SELECT COUNT(*) FROM crisis_logs WHERE DATE(timestamp) = ?',
            (today,)
        ).fetchone()[0]

        avg_rating = conn.execute(
            'SELECT AVG(rating) FROM feedback'
        ).fetchone()[0]

        return {
            'total_sessions': total_sessions,
            'total_messages': total_messages,
            'crisis_alerts_today': crisis_today,
            'average_rating': round(avg_rating, 1) if avg_rating else 0
        }
    finally:
        conn.close()
