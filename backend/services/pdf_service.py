import os
import re
import uuid
import pymupdf
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

# Every valid PDF file starts with this 5-byte signature ("magic bytes")
PDF_SIGNATURE = b"%PDF-"
DOCUMENT_ID_PATTERN = re.compile(r"^[a-f0-9]{32}$")


class PDFValidationError(ValueError):
    """Raised when an uploaded file fails PDF validation."""


class PDFExtractionError(RuntimeError):
    """Raised when PyMuPDF cannot extract usable text from a PDF file."""


def has_allowed_extension(filename: str, allowed_extensions: set[str]) -> bool:
    """Return True if the filename ends with one of the allowed extensions."""
    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in allowed_extensions


def validate_pdf_upload(
    file: FileStorage,
    allowed_extensions: set[str],
    max_size_bytes: int,
) -> tuple[str, int]:
    """
    Validate an uploaded PDF file without saving it yet.

    Returns:
        (safe_filename, file_size_bytes)

    Raises:
        PDFValidationError if any check fails.
    """
    if not file.filename or file.filename.strip() == "":
        raise PDFValidationError("No file selected. Please choose a PDF file.")

    safe_filename = secure_filename(file.filename)
    if not safe_filename:
        raise PDFValidationError("Invalid filename.")

    if not has_allowed_extension(safe_filename, allowed_extensions):
        raise PDFValidationError("Only PDF files (.pdf) are allowed.")

    # Measure file size using stream positioning
    file.stream.seek(0, os.SEEK_END)
    file_size = file.stream.tell()
    file.stream.seek(0)

    if file_size == 0:
        raise PDFValidationError("The uploaded file is empty.")

    if file_size > max_size_bytes:
        max_mb = max_size_bytes // (1024 * 1024)
        raise PDFValidationError(f"File exceeds maximum allowed size of {max_mb} MB.")

    # Read the first 5 bytes to verify this is actually a PDF (not a renamed .txt or .exe)
    header = file.stream.read(len(PDF_SIGNATURE))
    file.stream.seek(0)

    if header != PDF_SIGNATURE:
        raise PDFValidationError(
            "Invalid or corrupted PDF file. The file does not contain a valid PDF header."
        )

    return safe_filename, file_size


def save_pdf_file(file: FileStorage, upload_folder: str) -> tuple[str, str]:
    """
    Save a validated PDF file to disk using a unique document_id.

    Returns:
        (document_id, saved_file_path)
    """
    os.makedirs(upload_folder, exist_ok=True)
    document_id = uuid.uuid4().hex
    saved_path = os.path.join(upload_folder, f"{document_id}.pdf")
    file.save(saved_path)
    return document_id, saved_path


def is_valid_document_id(document_id: str) -> bool:
    """Return True if document_id matches the 32-char lowercase hex UUID format."""
    return bool(DOCUMENT_ID_PATTERN.match(document_id))


def extract_text_from_pdf_bytes(pdf_bytes: bytes, document_id: str) -> dict:
    """
    Extract text page by page from raw PDF bytes using PyMuPDF.

    Opening from an in-memory stream ensures PyMuPDF never holds an OS file lock
    on Windows and lets callers validate PDFs before writing anything to disk.
    """
    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    except (pymupdf.FileDataError, RuntimeError) as exc:
        raise PDFExtractionError("Failed to open PDF. The file may be corrupted.") from exc

    pages: list[dict] = []
    empty_pages: list[int] = []
    has_any_text = False

    with doc:
        total_pages = len(doc)

        for index, page in enumerate(doc):
            # PDF page indices are 0-based; humans expect 1-based page numbers
            page_number = index + 1
            raw_text = page.get_text("text")
            cleaned_text = raw_text.strip()

            if cleaned_text:
                has_any_text = True
            else:
                empty_pages.append(page_number)

            pages.append(
                {
                    "page_number": page_number,
                    "text": cleaned_text,
                }
            )

    if total_pages == 0:
        raise PDFExtractionError("The PDF contains no pages.")

    if not has_any_text:
        raise PDFExtractionError(
            "No extractable text found in this PDF. It may be a scanned/image-only PDF "
            "(OCR is not supported in this version)."
        )

    return {
        "document_id": document_id,
        "total_pages": total_pages,
        "pages": pages,
        "empty_pages": empty_pages,
    }


def extract_text_from_pdf(pdf_path: str, document_id: str) -> dict:
    """
    Read a saved PDF file into memory and extract text page by page.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found for document_id: {document_id}")

    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()

    return extract_text_from_pdf_bytes(pdf_bytes=pdf_bytes, document_id=document_id)
