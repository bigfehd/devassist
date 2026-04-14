"""SQLite database for conversation history."""

import sqlite3
from pathlib import Path


def get_db_path() -> Path:
    """Get the database file path."""
    db_dir = Path.home() / ".devassist"
    db_dir.mkdir(exist_ok=True)
    return db_dir / "history.db"


def init_db() -> None:
    """Initialize the database."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            session_id TEXT NOT NULL,
            user_message TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            tokens_used INTEGER,
            model TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_conversation(
    session_id: str,
    user_message: str,
    ai_response: str,
    tokens_used: int,
    model: str,
) -> None:
    """Save a conversation exchange to the database.

    Args:
        session_id: Session identifier.
        user_message: The user's message.
        ai_response: The AI's response.
        tokens_used: Number of tokens used.
        model: The model used.
    """
    init_db()
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO conversations
        (session_id, user_message, ai_response, tokens_used, model)
        VALUES (?, ?, ?, ?, ?)
        """,
        (session_id, user_message, ai_response, tokens_used, model),
    )

    conn.commit()
    conn.close()


def get_session_history(session_id: str) -> list[dict]:
    """Get the conversation history for a session.

    Args:
        session_id: Session identifier.

    Returns:
        List of conversation dictionaries.
    """
    init_db()
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT user_message, ai_response, tokens_used, created_at
        FROM conversations
        WHERE session_id = ?
        ORDER BY created_at ASC
        """,
        (session_id,),
    )

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def clear_session_history(session_id: str) -> None:
    """Clear the conversation history for a session.

    Args:
        session_id: Session identifier.
    """
    init_db()
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM conversations WHERE session_id = ?",
        (session_id,),
    )

    conn.commit()
    conn.close()
