from pathlib import Path
from typing import Protocol


class FileStorage(Protocol):
    def save(self, key: str, content: bytes) -> None: ...

    def delete(self, key: str) -> None: ...


class LocalFileStorage:
    """Stores files under a root directory. Swap for an S3 implementation later."""

    def __init__(self, root: Path) -> None:
        self._root = root.resolve()

    def save(self, key: str, content: bytes) -> None:
        path = self._resolve(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def delete(self, key: str) -> None:
        self._resolve(key).unlink(missing_ok=True)

    def _resolve(self, key: str) -> Path:
        path = (self._root / key).resolve()
        if not path.is_relative_to(self._root):
            raise ValueError(f"Storage key escapes the storage root: {key!r}")
        return path
