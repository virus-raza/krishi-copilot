from datetime import UTC, datetime
from sqlite3 import Row
from uuid import uuid4

from ..database.sqlite import sqlite_connection
from ..schemas.feedback import FeedbackCreate, FeedbackResponse


class FeedbackRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def create(self, session_id: str, payload: FeedbackCreate) -> FeedbackResponse:
        feedback_id = str(uuid4())
        created_at = datetime.now(UTC)

        with sqlite_connection(self.database_url) as connection:
            connection.execute(
                """
                INSERT INTO feedback (id, session_id, rating, comment, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (feedback_id, session_id, payload.rating, payload.comment, created_at.isoformat()),
            )

        feedback = self.get(feedback_id)
        if feedback is None:
            raise RuntimeError("Feedback was not created.")
        return feedback

    def list_for_session(self, session_id: str) -> list[FeedbackResponse]:
        with sqlite_connection(self.database_url) as connection:
            rows = connection.execute(
                """
                SELECT * FROM feedback
                WHERE session_id = ?
                ORDER BY created_at DESC
                """,
                (session_id,),
            ).fetchall()

        return [self._from_row(row) for row in rows]

    def get(self, feedback_id: str) -> FeedbackResponse | None:
        with sqlite_connection(self.database_url) as connection:
            row = connection.execute(
                "SELECT * FROM feedback WHERE id = ?",
                (feedback_id,),
            ).fetchone()

        return self._from_row(row) if row else None

    @staticmethod
    def _from_row(row: Row) -> FeedbackResponse:
        return FeedbackResponse(
            id=row["id"],
            session_id=row["session_id"],
            rating=row["rating"],
            comment=row["comment"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
