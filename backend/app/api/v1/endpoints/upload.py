"""POST /api/v1/upload - upload and index a PDF."""
from fastapi import APIRouter, File, UploadFile, status
from fastapi.concurrency import run_in_threadpool

from app.core.config import settings
from app.schemas.document import UploadResponse
from app.services.pdf_service import ingest_pdf
from app.utils.response_formatter import format_document

router = APIRouter(tags=["Upload"])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_pdf(file: UploadFile = File(..., description="A PDF file")) -> UploadResponse:
    # Read at most limit+1 bytes, so a huge file can't fill up memory;
    # the validator then sees it's too big.
    data = await file.read(settings.max_upload_bytes + 1)

    # Loading, splitting and embedding are slow blocking calls, so run them
    # in a worker thread and keep the server responsive.
    record = await run_in_threadpool(ingest_pdf, data, file.filename)

    return UploadResponse(
        document=format_document(record),
        message=f"{record.filename} processed: {record.pages} page(s), {record.chunks} chunk(s). "
        "You can now ask questions.",
    )
