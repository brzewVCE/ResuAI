"""Serwowanie builda SPA: katalog zbudowanej konsoli i fallback na index.html."""

from pathlib import Path

INDEX_NAME = "index.html"

REPO_DIR = Path(__file__).parent
SPA_DIR_CANDIDATE_LIST = (
    REPO_DIR / "static" / "app",
    REPO_DIR / "frontend" / "dist",
)


def find_spa_dir() -> Path | None:
    """Pierwszy katalog z index.html. W obrazie to static/app, lokalnie frontend/dist."""
    for candidate in SPA_DIR_CANDIDATE_LIST:
        if (candidate / INDEX_NAME).is_file():
            return candidate
    return None


def spa_file_path(request_path: str, spa_dir: Path) -> Path | None:
    """Plik do wysłania albo None. Ścieżka bez rozszerzenia wpada na index.html."""
    root = spa_dir.resolve()
    candidate = (root / request_path).resolve()
    if candidate != root and root not in candidate.parents:
        return None
    if candidate.is_file():
        return candidate
    if Path(request_path).suffix:
        return None
    index_path = root / INDEX_NAME
    return index_path if index_path.is_file() else None
