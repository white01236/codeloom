"""校验题库：用 solutions/python 标准解法逐题跑真实判题器，核对全部测试用例。"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from app import judge, problems  # noqa: E402

SOLUTIONS = BASE / "solutions" / "python"
items = problems.load_problems()
fail = 0
for p in items:
    sol = SOLUTIONS / f"{p['id']}.py"
    if not sol.is_file():
        fail += 1
        print(f"MISSING solution: {sol.name}")
        continue
    res = judge.judge(p, "python", sol.read_text(encoding="utf-8"))
    if not res["passed"]:
        fail += 1
        bad = [c for c in res.get("cases", []) if not c.get("passed")]
        detail = "; ".join(f"case#{c['case']} expected={c['expected']!r} got={c['actual']!r}" for c in bad[:3])
        print(f"FAIL {p['id']}: {res.get('message')} | {detail}")
print(f"\n题目总数: {len(items)}  |  用例总数: {sum(len(p['test_cases']) for p in items)}  |  失败: {fail}")
sys.exit(1 if fail else 0)
