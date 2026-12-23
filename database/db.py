
import sqlite3
from pathlib import Path
from contextlib import closing

DB_PATH = Path(__file__).resolve().parent / "bot.db"


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with closing(connect()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS user_stats (
                    user_id INTEGER PRIMARY KEY,
                    correct INTEGER DEFAULT 0,
                    wrong INTEGER DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS word_stats (
                    word_id INTEGER PRIMARY KEY,
                    word TEXT NOT NULL,
                    attempts INTEGER DEFAULT 0,
                    correct INTEGER DEFAULT 0,
                    wrong INTEGER DEFAULT 0
                )
            """)


def register_user(user_id: int):
    with closing(connect()) as conn:
        with conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
                (user_id,)
            )

            conn.execute(
                "INSERT OR IGNORE INTO user_stats (user_id) VALUES (?)",
                (user_id,)
            )


def add_answer(user_id: int, word_id: int, word: str, is_correct: bool):
    result = "correct" if is_correct else "wrong"

    with closing(connect()) as conn:
        with conn:
            conn.execute(
                f"""
                UPDATE user_stats
                SET {result} = {result} + 1
                WHERE user_id = ?
                """,
                (user_id,)
            )

            conn.execute("""
                INSERT INTO word_stats (word_id, word, attempts, correct, wrong)
                VALUES (?, ?, 1, ?, ?)
                ON CONFLICT(word_id) DO UPDATE SET
                    word = excluded.word,
                    attempts = attempts + 1,
                    correct = correct + excluded.correct,
                    wrong = wrong + excluded.wrong
            """, (
                word_id,
                word,
                int(is_correct),
                int(not is_correct)
            ))


def get_user_stats(user_id: int):
    with closing(connect()) as conn:
        row = conn.execute(
            "SELECT correct, wrong FROM user_stats WHERE user_id = ?",
            (user_id,)
        ).fetchone()

    if row is None:
        return {"correct": 0, "wrong": 0}

    return dict(row)


def get_user_count():
    with closing(connect()) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


def get_global_stats():
    with closing(connect()) as conn:
        row = conn.execute("""
            SELECT
                COALESCE(SUM(attempts), 0) AS attempts,
                COALESCE(SUM(correct), 0) AS correct,
                COALESCE(SUM(wrong), 0) AS wrong
            FROM word_stats
        """).fetchone()

    return dict(row)


def get_hardest_words(limit: int = 10):
    with closing(connect()) as conn:
        rows = conn.execute("""
            SELECT word_id, word, attempts, correct, wrong
            FROM word_stats
            WHERE wrong > 0
            ORDER BY wrong DESC, attempts DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]
