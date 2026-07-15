from datetime import UTC, datetime
from sqlite3 import Row
from uuid import uuid4

from ..database.sqlite import sqlite_connection
from ..schemas.conversation import ConversationMessageCreate, ConversationMessageResponse


class ConversationRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def add_message(
        self,
        session_id: str,
        payload: ConversationMessageCreate,
    ) -> ConversationMessageResponse:
        message_id = str(uuid4())
        created_at = datetime.now(UTC)
        metadata = payload.model_dump(mode="json")["metadata"]

        with sqlite_connection(self.database_url) as connection:
            connection.execute(
                """
                INSERT INTO conversation_messages (
                    id, session_id, role, content, language, metadata_json, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    message_id,
                    session_id,
                    payload.role,
                    payload.content,
                    payload.language,
                    self._metadata_to_json(metadata),
                    created_at.isoformat(),
                ),
            )

        message = self.get_message(message_id)
        if message is None:
            raise RuntimeError("Conversation message was not created.")
        return message

    def list_messages(self, session_id: str) -> list[ConversationMessageResponse]:
        with sqlite_connection(self.database_url) as connection:
            rows = connection.execute(
                """
                SELECT * FROM conversation_messages
                WHERE session_id = ?
                ORDER BY created_at ASC
                """,
                (session_id,),
            ).fetchall()

        return [self._from_row(row) for row in rows]

    def get_message(self, message_id: str) -> ConversationMessageResponse | None:
        with sqlite_connection(self.database_url) as connection:
            row = connection.execute(
                "SELECT * FROM conversation_messages WHERE id = ?",
                (message_id,),
            ).fetchone()

        return self._from_row(row) if row else None

    @staticmethod
    def _metadata_to_json(metadata: dict[str, str]) -> str:
        import json

        return json.dumps(metadata, ensure_ascii=False)

    @staticmethod
    def _metadata_from_json(value: str) -> dict[str, str]:
        import json

        return json.loads(value) if value else {}

    @classmethod
    def _from_row(cls, row: Row) -> ConversationMessageResponse:
        return ConversationMessageResponse(
            id=row["id"],
            session_id=row["session_id"],
            role=row["role"],
            content=row["content"],
            language=row["language"],
            metadata=cls._metadata_from_json(row["metadata_json"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )
