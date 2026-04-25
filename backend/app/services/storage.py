import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import settings
from app.core.exceptions import UploadValidationError


class LocalStorage:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or settings.STORAGE_ROOT
        self.root.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, user_id: str, file: UploadFile) -> tuple[str, str, int]:
        extension = Path(file.filename or "").suffix.lower()
        if extension not in {".csv", ".xlsx"}:
            raise UploadValidationError(
                "Only CSV and XLSX files are supported.",
                code="unsupported_file_type",
            )

        user_dir = self.root / "uploads" / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        destination = user_dir / f"{uuid4()}{extension}"

        digest = hashlib.sha256()
        size = 0
        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024

        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > max_bytes:
                    destination.unlink(missing_ok=True)
                    raise UploadValidationError(
                        f"Upload exceeds {settings.MAX_UPLOAD_MB} MB limit.",
                        code="file_too_large",
                    )
                digest.update(chunk)
                output.write(chunk)

        await file.seek(0)
        return str(destination), digest.hexdigest(), size

    def report_path(self, user_id: str, report_id: str) -> Path:
        directory = settings.REPORTS_ROOT / user_id
        directory.mkdir(parents=True, exist_ok=True)
        return directory / f"{report_id}.pdf"
