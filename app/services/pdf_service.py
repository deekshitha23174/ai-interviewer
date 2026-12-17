from pathlib import PurePath
from fastapi import UploadFile, HTTPException
from pypdf import PdfReader
from app.config import settings, UPLOAD_DIR
import uuid


def validate_pdf(upload: UploadFile) -> None:
    if not upload.filename or PurePath(upload.filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Only PDF files are accepted.")


async def save_and_extract(upload: UploadFile) -> tuple[str, str]:
    validate_pdf(upload)
    content = await upload.read()
    if not content:
        raise HTTPException(400, "The uploaded PDF is empty.")
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"PDF exceeds the {settings.max_upload_mb} MB limit.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "The file has an invalid PDF signature.")

    filename = f"{uuid.uuid4().hex}.pdf"
    path = UPLOAD_DIR / filename
    path.write_bytes(content)
    try:
        reader = PdfReader(str(path), strict=False)
        if getattr(reader, "is_encrypted", False):
            raise HTTPException(400, "Encrypted PDFs are not supported.")
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        text = " ".join(text.split())
        if not text:
            raise HTTPException(422, "No readable text was found. Scanned PDFs may need OCR.")
        return filename, text[:20_000]
    except HTTPException:
        path.unlink(missing_ok=True)
        raise
    except Exception:
        path.unlink(missing_ok=True)
        raise HTTPException(400, "The PDF appears corrupt or could not be parsed.")
