"""题库加载与题目视图（学习平台模式：测试用例与参考题解对学员可见）。"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROBLEMS_FILE = DATA_DIR / "problems.json"
SOLUTIONS_DIR = Path(__file__).resolve().parent.parent / "solutions" / "python"

_SOLUTION_CACHE: dict[str, str] = {}


def load_problems(path: Path = PROBLEMS_FILE) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def reference_solution(problem_id: str) -> str:
    """读取题目的 Python 标准解法源码（带缓存，缺解法返回空串）。"""
    if problem_id not in _SOLUTION_CACHE:
        path = SOLUTIONS_DIR / f"{problem_id}.py"
        _SOLUTION_CACHE[problem_id] = path.read_text(encoding="utf-8") if path.exists() else ""
    return _SOLUTION_CACHE[problem_id]


def public_problem(problem: dict, include_solution: bool = True) -> dict:
    """返回前端可见的题目信息；include_solution 控制是否附带参考题解源码。"""
    out = dict(problem)
    if include_solution:
        out["reference_solution"] = reference_solution(problem["id"])
    return out


def get_problem(problem_id: str, problems: list[dict] | None = None) -> dict | None:
    items = problems if problems is not None else load_problems()
    for item in items:
        if item["id"] == problem_id:
            return item
    return None


def levels(problems: list[dict]) -> list[str]:
    order = ["语法基础", "栈与队列", "链表与堆", "哈希与矩阵", "树与图搜索",
             "双指针与窗口", "二分与排序", "动态规划", "面试高频", "遥感实战"]
    found = {p["level"] for p in problems}
    return [x for x in order if x in found] + sorted(found - set(order))
