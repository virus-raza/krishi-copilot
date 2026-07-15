from datetime import UTC, datetime
from sqlite3 import Row
from uuid import uuid4

from ..database.sqlite import sqlite_connection
from ..schemas.sessions import (
    DiagnosisSessionCreate,
    DiagnosisSessionResponse,
    DiagnosisSessionUpdate,
)


class SessionRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def create(self, payload: DiagnosisSessionCreate) -> DiagnosisSessionResponse:
        now = datetime.now(UTC)
        session_id = str(uuid4())
        status = self._initial_status(payload)

        with sqlite_connection(self.database_url) as connection:
            connection.execute(
                """
                INSERT INTO diagnosis_sessions (
                    id, language, crop, status, input_type, query_text, image_uri,
                    audio_uri, location_name, confidence, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    payload.language,
                    payload.crop,
                    status,
                    payload.input_type,
                    payload.query_text,
                    payload.image_uri,
                    payload.audio_uri,
                    payload.location_name,
                    None,
                    now.isoformat(),
                    now.isoformat(),
                ),
            )

        session = self.get(session_id)
        if session is None:
            raise RuntimeError("Session was not created.")
        return session

    def list(self, limit: int = 20, offset: int = 0) -> tuple[list[DiagnosisSessionResponse], int]:
        with sqlite_connection(self.database_url) as connection:
            total = connection.execute("SELECT COUNT(*) FROM diagnosis_sessions").fetchone()[0]
            rows = connection.execute(
                """
                SELECT * FROM diagnosis_sessions
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()

        return [self._from_row(row) for row in rows], int(total)

    def get(self, session_id: str) -> DiagnosisSessionResponse | None:
        with sqlite_connection(self.database_url) as connection:
            row = connection.execute(
                "SELECT * FROM diagnosis_sessions WHERE id = ?",
                (session_id,),
            ).fetchone()

        return self._from_row(row) if row else None

    def update(
        self,
        session_id: str,
        payload: DiagnosisSessionUpdate,
    ) -> DiagnosisSessionResponse | None:
        current = self.get(session_id)
        if current is None:
            return None

        updated_at = datetime.now(UTC)
        with sqlite_connection(self.database_url) as connection:
            connection.execute(
                """
                UPDATE diagnosis_sessions
                SET crop = ?, status = ?, query_text = ?, location_name = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    payload.crop if payload.crop is not None else current.crop,
                    payload.status if payload.status is not None else current.status,
                    payload.query_text if payload.query_text is not None else current.query_text,
                    payload.location_name
                    if payload.location_name is not None
                    else current.location_name,
                    updated_at.isoformat(),
                    session_id,
                ),
            )

        return self.get(session_id)

    @staticmethod
    def _initial_status(payload: DiagnosisSessionCreate) -> str:
        has_input = any([payload.query_text, payload.image_uri, payload.audio_uri])
        return "ready_for_analysis" if has_input else "draft"

    @staticmethod
    def _from_row(row: Row) -> DiagnosisSessionResponse:
        return DiagnosisSessionResponse(
            id=row["id"],
            language=row["language"],
            crop=row["crop"],
            status=row["status"],
            input_type=row["input_type"],
            query_text=row["query_text"],
            image_uri=row["image_uri"],
            audio_uri=row["audio_uri"],
            location_name=row["location_name"],
            confidence=row["confidence"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
