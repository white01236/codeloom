"""校验题库：用 Python 参考实现逐题核对 expected 输出。一次性脚本。"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import judge, problems  # noqa: E402

REF = {
    "hello_rs": lambda s: f"Hello, {s.strip()} Remote Sensing!",
    "ndvi_basic": lambda s: f"{(float(s.split()[0]) - float(s.split()[1])) / (float(s.split()[0]) + float(s.split()[1])):.2f}",
    "ndwi_water": lambda s: f"{(float(s.split()[0]) - float(s.split()[1])) / (float(s.split()[0]) + float(s.split()[1])):.2f}",
    "band_mean": lambda s: f"{sum(map(float, s.split())) / 3:.2f}",
}

def solve(pid, text):
    if pid in REF:
        return REF[pid](text)
    lines = text.strip("\n").split("\n")
    nums = lambda ln: list(map(int, ln.split()))
    if pid == "temp_avg":
        t = nums(lines[1]); return f"{sum(t) / len(t):.1f}"
    if pid == "two_sum":
        nums_v = nums(lines[1]); target = int(lines[2]); seen = {}
        for i, v in enumerate(nums_v):
            if target - v in seen:
                j = seen[target - v]; return f"{min(i, j)} {max(i, j)}"
            seen[v] = i
    if pid == "pixel_max":
        rows, cols = nums(lines[0]); best = None
        for r in range(rows):
            for c, v in enumerate(nums(lines[1 + r])):
                if best is None or v > best[0]: best = (v, r, c)
        return f"{best[0]} {best[1]} {best[2]}"
    if pid == "ndvi_classify":
        n, r = map(float, lines[0].split()); ndvi = (n - r) / (n + r)
        return "water" if ndvi < 0 else "bare" if ndvi < 0.2 else "urban" if ndvi < 0.5 else "vegetation"
    if pid == "image_stats":
        rows, cols = nums(lines[0]); vs = [v for r in range(rows) for v in nums(lines[1 + r])]
        return f"{sum(vs)} {sum(vs) / len(vs):.1f} {max(vs)}"
    if pid == "histogram_peak":
        vals = nums(lines[1]); cnt = {}
        for v in vals: cnt[v] = cnt.get(v, 0) + 1
        return str(max(sorted(cnt), key=lambda v: (cnt[v], -v)) if False else min(v for v in cnt if cnt[v] == max(cnt.values())))
    if pid == "bbox_from_mask":
        rows, cols = nums(lines[0])
        mr, mc, xr, xc = 10**9, 10**9, -1, -1
        for r in range(rows):
            for c, v in enumerate(nums(lines[1 + r])):
                if v == 1: mr, mc, xr, xc = min(mr, r), min(mc, c), max(xr, r), max(xc, c)
        return "-1" if xr < 0 else f"{mr} {mc} {xr} {xc}"
    if pid == "string_reverse":
        return lines[0].strip()[::-1]
    if pid == "pixel_threshold":
        t = int(lines[0]); vals = nums(lines[2])
        return " ".join("1" if v >= t else "0" for v in vals)
    if pid == "stack_bracket":
        pairs = {')': '(', ']': '[', '}': '{'}; st = []
        for ch in lines[0].strip():
            if ch in "([{": st.append(ch)
            elif not st or st.pop() != pairs[ch]: return "no"
        return "yes" if not st else "no"
    if pid == "sorted_merge":
        a = nums(lines[1]); b = nums(lines[2]); i = j = 0; out = []
        while i < len(a) and j < len(b): out.append(a[i] if a[i] <= b[j] else b[j]); (i, j) = (i + 1, j) if a[i] <= b[j] else (i, j + 1)
        out += a[i:] + b[j:]; return " ".join(map(str, out))
    if pid == "matrix_transpose":
        rows, cols = nums(lines[0]); g = [nums(lines[1 + r]) for r in range(rows)]
        return "\n".join(" ".join(str(g[r][c]) for r in range(rows)) for c in range(cols))
    if pid == "moving_mean_filter":
        rows, cols = nums(lines[0]); g = [nums(lines[1 + r]) for r in range(rows)]
        out = []
        for r in range(rows):
            row = []
            for c in range(cols):
                win = [g[rr][cc] for rr in range(max(0, r - 1), min(rows, r + 2)) for cc in range(max(0, c - 1), min(cols, c + 2))]
                row.append(str(sum(win) // len(win)))
            out.append(" ".join(row))
        return "\n".join(out)
    if pid == "landcover_count":
        cnt = [0] * 5
        for v in nums(lines[1]): cnt[v] += 1
        return " ".join(map(str, cnt[1:5]))
    if pid == "lis":
        vals = nums(lines[1]); dp = [1] * len(vals)
        for i in range(len(vals)):
            for j in range(i):
                if vals[j] < vals[i]: dp[i] = max(dp[i], dp[j] + 1)
        return str(max(dp))
    if pid == "connected_components":
        rows, cols = nums(lines[0]); g = [nums(lines[1 + r]) for r in range(rows)]
        vis = [[False] * cols for _ in range(rows)]; count = 0
        for r in range(rows):
            for c in range(cols):
                if g[r][c] == 1 and not vis[r][c]:
                    count += 1; stack = [(r, c)]; vis[r][c] = True
                    while stack:
                        rr, cc = stack.pop()
                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nr, nc = rr + dr, cc + dc
                            if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == 1 and not vis[nr][nc]:
                                vis[nr][nc] = True; stack.append((nr, nc))
        return str(count)
    raise KeyError(pid)

items = problems.load_problems()
fail = 0
for p in items:
    tol = p.get("float_tolerance")
    for i, tc in enumerate(p["test_cases"]):
        got = solve(p["id"], tc["input"])
        ok = judge.outputs_match(tc["expected"], got, tol)
        if not ok:
            fail += 1
            print(f"FAIL {p['id']} case#{i}: got={got!r} expected={tc['expected']!r}")
print(f"\n题目总数: {len(items)}  |  用例总数: {sum(len(p['test_cases']) for p in items)}  |  失败: {fail}")
sys.exit(1 if fail else 0)
