from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile

from ...config.settings import Settings, get_settings
from ...core.exceptions import AppError
from ...schemas.upload import UploadResponse

router = APIRouter(prefix="/uploads")


@router.post("", response_model=UploadResponse, status_code=201)
async def upload_media(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
) -> UploadResponse:
    allowed_types = {*settings.allowed_image_types, *settings.allowed_audio_types}
    if file.content_type not in allowed_types:
        raise AppError(
            code="UNSUPPORTED_MEDIA_TYPE",
            message="This media type is not supported.",
            status_code=415,
            details={"allowed_types": sorted(allowed_types)},
        )

    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise AppError(
            code="UPLOAD_TOO_LARGE",
            message="The uploaded file is too large.",
            status_code=413,
            details={"max_upload_mb": settings.max_upload_mb},
        )

    suffix = Path(file.filename or "").suffix.lower()
    safe_name = f"{uuid4()}{suffix}"
    upload_dir = Path(settings.resolved_upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    target = upload_dir / safe_name
    target.write_bytes(content)

    return UploadResponse(
        uri=f"upload://{safe_name}",
        path=str(target),
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
    )
