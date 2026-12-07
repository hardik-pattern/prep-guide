from enum import StrEnum
from pathlib import PurePath


class FileType(StrEnum):
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"
    TXT = "txt"
    CSV = "csv"
    XLS = "xls"
    XLSX = "xlsx"


_PDF_SIGNATURE = b"%PDF-"
_ZIP_SIGNATURE = b"PK\x03\x04"  # docx and xlsx are zip containers
_OLE_SIGNATURE = bytes.fromhex("D0CF11E0A1B11AE1")  # legacy doc and xls
_TEXT_SNIFF_BYTES = 8192

_BINARY_SIGNATURES: dict[FileType, bytes] = {
    FileType.PDF: _PDF_SIGNATURE,
    FileType.DOCX: _ZIP_SIGNATURE,
    FileType.XLSX: _ZIP_SIGNATURE,
    FileType.DOC: _OLE_SIGNATURE,
    FileType.XLS: _OLE_SIGNATURE,
}


def file_type_from_filename(filename: str) -> FileType | None:
    """Return the supported type for a filename's extension, or None."""
    extension = PurePath(filename).suffix.lstrip(".").lower()
    try:
        return FileType(extension)
    except ValueError:
        return None


def content_matches_file_type(content: bytes, file_type: FileType) -> bool:
    """Check the bytes look like the type the extension claims.

    The extension is client-controlled, so it alone proves nothing. Text formats have
    no signature; a NUL byte near the start is the usual sign of binary data.
    """
    expected_signature = _BINARY_SIGNATURES.get(file_type)
    if expected_signature is not None:
        return content.startswith(expected_signature)
    return b"\x00" not in content[:_TEXT_SNIFF_BYTES]
