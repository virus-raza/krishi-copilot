from pydantic import BaseModel


class UploadResponse(BaseModel):
    uri: str
    path: str
    content_type: str
    size_bytes: int
