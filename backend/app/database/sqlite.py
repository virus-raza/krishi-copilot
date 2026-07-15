import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


def sqlite_path_from_url(database_url: str) -> Path:
    if database_url == "sqlite:///:memory:":
        return Path(":memory:")

    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        raise ValueError("Only sqlite database URLs are supported in the current foundation.")

    raw_path = database_url.removeprefix(prefix)
    return Path(raw_path)


@contextmanager
def sqlite_connection(database_url: str) -> Iterator[sqlite3.Connection]:
    database_path = sqlite_path_from_url(database_url)
    if str(database_path) != ":memory:" and database_path.parent != Path("."):
        database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def initialize_database(database_url: str) -> None:
    with sqlite_connection(database_url) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS diagnosis_sessions (
                id TEXT PRIMARY KEY,
                language TEXT NOT NULL,
                crop TEXT,
                status TEXT NOT NULL,
                input_type TEXT NOT NULL,
                query_text TEXT,
                image_uri TEXT,
                audio_uri TEXT,
                location_name TEXT,
                confidence REAL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                rating TEXT NOT NULL,
                comment TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(session_id) REFERENCES diagnosis_sessions(id)
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_messages (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                language TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(session_id) REFERENCES diagnosis_sessions(id)
            )
            """
        )
