
import sqlite3

DB_NAME = "users.db"


def init_history_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chats(id)
        )
    """)

    conn.commit()
    conn.close()


def create_chat(email, title):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chats (email, title) VALUES (?, ?)",
        (email, title)
    )

    chat_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return chat_id


def save_message(chat_id, role, content):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages (chat_id, role, content) VALUES (?, ?, ?)",
        (chat_id, role, content)
    )

    conn.commit()
    conn.close()


def get_user_chats(email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title FROM chats WHERE email = ? ORDER BY id DESC",
        (email,)
    )

    chats = cursor.fetchall()
    conn.close()

    return chats


def get_chat_messages(chat_id, email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM chats WHERE id = ? AND email = ?",
        (chat_id, email)
    )

    if cursor.fetchone() is None:
        conn.close()
        return []

    cursor.execute(
        "SELECT role, content FROM messages WHERE chat_id = ? ORDER BY id ASC",
        (chat_id,)
    )

    messages = cursor.fetchall()
    conn.close()

    return messages


def delete_chat(chat_id, email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM chats WHERE id = ? AND email = ?",
        (chat_id, email)
    )

    if cursor.fetchone() is None:
        conn.close()
        return False

    cursor.execute(
        "DELETE FROM messages WHERE chat_id = ?",
        (chat_id,)
    )

    cursor.execute(
        "DELETE FROM chats WHERE id = ? AND email = ?",
        (chat_id, email)
    )

    conn.commit()
    conn.close()


    return True
def update_chat_title(chat_id, email, title):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE chats SET title = ? WHERE id = ? AND email = ?",
        (title, chat_id, email)
    )

    conn.commit()
    conn.close()

    def update_chat_title(chat_id, email, title):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE chats SET title = ? WHERE id = ? AND email = ?",
            (title, chat_id, email)
        )

        conn.commit()
        conn.close()
def delete_all_chats(email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM chats WHERE email = ?",
        (email,)
    )

    chat_ids = [row[0] for row in cursor.fetchall()]

    for chat_id in chat_ids:
        cursor.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )

    cursor.execute(
        "DELETE FROM chats WHERE email = ?",
        (email,)
    )

    conn.commit()
    conn.close()