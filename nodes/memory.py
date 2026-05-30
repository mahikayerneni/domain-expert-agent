import sqlite3
import json
import os

DB_PATH = "memory_store/chat_memory.db"
LONG_TERM_PATH = "memory_store/long_term.json"


def init_chat_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS chat_memory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        user_input TEXT,
        agent_response TEXT
    )
    """)

    conn.commit()
    conn.close()


def save_chat(user_id: str, user_input: str, agent_response: str, max_messages: int = 10):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

   
    cur.execute(
        "INSERT INTO chat_memory (user_id, user_input, agent_response) VALUES (?, ?, ?)",
        (user_id, user_input, agent_response)
    )

   
    cur.execute("""
        DELETE FROM chat_memory
        WHERE user_id = ?
        AND id NOT IN (
            SELECT id FROM chat_memory
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        )
    """, (user_id, user_id, max_messages))

    conn.commit()
    conn.close()



def load_recent_chats(user_id: str, limit: int = 10) -> str:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        "SELECT user_input, agent_response FROM chat_memory WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    )

    rows = cur.fetchall()
    conn.close()

    history = ""
    for user, agent in reversed(rows):
        history += f"User: {user}\nAgent: {agent}\n"

    return history


def update_long_term_from_input(user_id: str, user_input: str):
    if not os.path.exists(LONG_TERM_PATH):
        data = {}
    else:
        with open(LONG_TERM_PATH, "r") as f:
            data = json.load(f)

    if user_id not in data:
        data[user_id] = {}

    text = user_input.lower()

    if "beginner" in text:
        data[user_id]["learning_level"] = "beginner"

    if "machine learning" in text:
        data[user_id]["primary_interest"] = "machine learning"

    data[user_id]["last_updated"] = "2026-01-29"

    with open(LONG_TERM_PATH, "w") as f:
        json.dump(data, f, indent=2)


