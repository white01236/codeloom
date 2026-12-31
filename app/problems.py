"""题库加载与题目视图（不向前端暴露测试用例）。"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROBLEMS_FILE = DATA_DIR / "problems.json"


def load_problems(path: Path = PROBLEMS_FILE) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def public_problem(problem: dict) -> dict:
    """返回前端可见的题目信息（学习平台模式：测试用例输入与期望输出对学员可见）。"""
    return problem


def get_problem(problem_id: str, problems: list[dict] | None = None) -> dict | None:
    items = problems if problems is not None else load_problems()
    for item in items:
        if item["id"] == problem_id:
            return item
    return None


def levels(problems: list[dict]) -> list[str]:
    order = ["语法基础", "数据结构", "遥感实战"]
    found = {p["level"] for p in problems}
    return [x for x in order if x in found] + sorted(found - set(order))
