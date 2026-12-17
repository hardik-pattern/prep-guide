import pytest

from app.services.storage import LocalFileStorage


def test_save_writes_file_and_creates_parent_directories(tmp_path):
    storage = LocalFileStorage(tmp_path)

    storage.save("org/profile/doc.pdf", b"content")

    assert (tmp_path / "org" / "profile" / "doc.pdf").read_bytes() == b"content"


def test_delete_removes_file_and_ignores_missing_file(tmp_path):
    storage = LocalFileStorage(tmp_path)
    storage.save("doc.txt", b"content")

    storage.delete("doc.txt")
    storage.delete("doc.txt")

    assert not (tmp_path / "doc.txt").exists()


def test_key_escaping_the_root_is_rejected(tmp_path):
    storage = LocalFileStorage(tmp_path / "root")

    with pytest.raises(ValueError):
        storage.save("../outside.txt", b"content")
