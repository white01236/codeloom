"""提交记录持久化（JSON 文件，零依赖）。"""

import json
import threading
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SUBMISSIONS_FILE = DATA_DIR / "submissions.json"
_lock = threading.Lock()


def _read() -> list[dict]:
    if not SUBMISSIONS_FILE.exists():
        return []
    try:
        with open(SUBMISSIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_submission(record: dict, path: Path = SUBMISSIONS_FILE) -> dict:
    entry = {
        "problem_id": record.get("problem_id"),
        "language": record.get("language"),
        "passed": bool(record.get("passed")),
        "passed_count": record.get("passed_count", 0),
        "total": record.get("total", 0),
        "code_length": len(record.get("code", "")),
        "submitted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    with _lock:
        items = _read()
        items.append(entry)
        items = items[-500:]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
    return entry


def list_submissions(limit: int = 50) -> list[dict]:
    return list(reversed(_read()[:limit]))


def solved_ids() -> set[str]:
    return {r["problem_id"] for r in _read() if r.get("passed")}
