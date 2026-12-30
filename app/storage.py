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
    """按时间倒序返回最近的提交记录。"""
    return list(reversed(_read()))[:limit]


def solved_ids() -> set[str]:
    return {r["problem_id"] for r in _read() if r.get("passed")}


def stats() -> dict:
    """提交统计：总次数、通过率、按语言分布。"""
    items = _read()
    passed = sum(1 for r in items if r.get("passed"))
    by_language: dict[str, dict[str, int]] = {}
    for r in items:
        lang = r.get("language") or "unknown"
        bucket = by_language.setdefault(lang, {"total": 0, "passed": 0})
        bucket["total"] += 1
        bucket["passed"] += 1 if r.get("passed") else 0
    return {
        "submissions": len(items),
        "passed_submissions": passed,
        "pass_rate": round(passed / len(items) * 100, 1) if items else 0.0,
        "by_language": by_language,
    }
