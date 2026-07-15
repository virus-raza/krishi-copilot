from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

FeedbackRating = Literal["useful", "not_useful", "incorrect"]


class FeedbackCreate(BaseModel):
    rating: FeedbackRating
    comment: str | None = Field(default=None, max_length=1000)


class FeedbackResponse(BaseModel):
    id: str
    session_id: str
    rating: FeedbackRating
    comment: str | None
    created_at: datetime
