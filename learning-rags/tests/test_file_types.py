import pytest

from app.services.file_types import (
    FileType,
    content_matches_file_type,
    file_type_from_filename,
)


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("report.pdf", FileType.PDF),
        ("REPORT.PDF", FileType.PDF),
        ("notes.docx", FileType.DOCX),
        ("legacy.doc", FileType.DOC),
        ("readme.txt", FileType.TXT),
        ("data.csv", FileType.CSV),
        ("sheet.xls", FileType.XLS),
        ("sheet.xlsx", FileType.XLSX),
        ("archive.tar.gz", None),
        ("malware.exe", None),
        ("no_extension", None),
        ("", None),
    ],
)
def test_file_type_from_filename(filename, expected):
    assert file_type_from_filename(filename) == expected


@pytest.mark.parametrize(
    ("content", "file_type", "expected"),
    [
        (b"%PDF-1.7 ...", FileType.PDF, True),
        (b"not a pdf", FileType.PDF, False),
        (b"PK\x03\x04rest", FileType.DOCX, True),
        (b"PK\x03\x04rest", FileType.XLSX, True),
        (bytes.fromhex("D0CF11E0A1B11AE1") + b"rest", FileType.XLS, True),
        (bytes.fromhex("D0CF11E0A1B11AE1") + b"rest", FileType.DOC, True),
        (b"PK\x03\x04rest", FileType.XLS, False),
        (b"hello,world\n1,2\n", FileType.CSV, True),
        (b"plain text", FileType.TXT, True),
        (b"MZ\x90\x00binary", FileType.TXT, False),
    ],
)
def test_content_matches_file_type(content, file_type, expected):
    assert content_matches_file_type(content, file_type) is expected
