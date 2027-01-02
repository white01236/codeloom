"""按一般程序测试标准为题库补充用例：等价类划分、边界值分析、特殊值与压力用例。

用法：
    python tools/gen_edge_cases.py          # 追加用例并写回 data/problems.json
    python tools/gen_edge_cases.py --dry    # 只打印将要追加的用例，不写回

期望输出由 solutions/python/{id}.py 实测生成（判题器同源，保证与标准解法一致）。
新增用例带 label 字段（前端展示用例类型）。样例恒为第一个用例，不受影响。
"""

import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "problems.json"
SOL = ROOT / "solutions" / "python"

rng = random.Random(20270102)


def arr(vals):
    return " ".join(map(str, vals))


def n_arr(vals, lo=-100, hi=100, unique=False):
    n = len(vals)
    return f"{n}\n{arr(vals)}\n"


def rand_arr(n, lo=-100, hi=100):
    return [rng.randint(lo, hi) for _ in range(n)]


def matrix(rows, cols, gen):
    lines = [f"{rows} {cols}"]
    for _ in range(rows):
        lines.append(arr([gen() for _ in range(cols)]))
    return "\n".join(lines) + "\n"


def run_solution(pid: str, inp: str) -> str:
    r = subprocess.run(
        [sys.executable, str(SOL / f"{pid}.py")],
        input=inp, capture_output=True, text=True, encoding="utf-8",
        timeout=30,
    )
    if r.returncode != 0:
        raise RuntimeError(f"{pid} 运行失败: {r.stderr[:300]}")
    return r.stdout.rstrip("\n")


# {题目 id: [(标签, 输入), ...]}
EXTRA = {
    # ---- 语法基础 ----
    "hello_rs": [
        ("边界值：单字符地名", "a\n"),
        ("压力用例：超长地名", "NanjingPukou" * 20 + "\n"),
    ],
    "ndvi_basic": [
        ("边界值：NIR=Red，NDVI=0", "0.5 0.5\n"),
        ("边界值：纯 NIR，NDVI=1", "0.8 0.0\n"),
        ("极端值：极低反射率", "0.001 0.002\n"),
    ],
    "temp_avg": [
        ("最小边界：n=1 负温", "1\n-5\n"),
        ("特殊值：全相同温度", "4\n7 7 7 7\n"),
        ("压力用例：n=2000 正负交替", n_arr([(i % 2) * 60 - 30 for i in range(2000)])),
    ],
    "two_sum": [
        ("最小边界：n=2", "2\n1 2\n3\n"),
        ("等价类：重复元素配对", "5\n3 3 4 5 6\n6\n"),
        ("压力用例：n=2000 末尾配对", "2000\n" + arr(rand_arr(1999, -50, 50) + [1234, 100]) + "\n1334\n"),
    ],
    "pixel_max": [
        ("最小边界：1x1", "1 1\n-9\n"),
        ("特殊值：全相同", "3 3\n" + "\n".join(["5 5 5"] * 3) + "\n"),
        ("压力用例：100x100", matrix(100, 100, lambda: rng.randint(-50, 50))),
    ],
    "ndvi_classify": [
        ("边界值：NIR=Red", "0.4 0.4\n"),
        ("等价类：强植被", "0.9 0.1\n"),
        ("极端值：极低反射率", "0.01 0.02\n"),
    ],
    "image_stats": [
        ("最小边界：1x1", "1 1\n7\n"),
        ("特殊值：全相同", "3 3\n" + "\n".join(["9 9 9"] * 3) + "\n"),
        ("压力用例：100x100", matrix(100, 100, lambda: rng.randint(0, 255))),
    ],
    "ndwi_water": [
        ("边界值：Green=NIR，NDWI=0", "0.5 0.5\n"),
        ("等价类：典型水体", "0.8 0.1\n"),
        ("极端值：极低反射率", "0.001 0.002\n"),
    ],
    "histogram_peak": [
        ("最小边界：n=1", "1\n200\n"),
        ("特殊值：全相同灰度", "6\n10 10 10 10 10 10\n"),
        ("压力用例：n=2000 均匀灰度", n_arr([rng.randint(0, 255) for _ in range(2000)])),
    ],
    "bbox_from_mask": [
        ("特殊值：全零无目标", "3 3\n0 0 0\n0 0 0\n0 0 0\n"),
        ("等价类：全一满幅", "2 2\n1 1\n1 1\n"),
        ("边界值：单个像元在角点", "3 3\n0 0 0\n0 0 0\n0 1 0\n"),
        ("压力用例：100x100", matrix(100, 100, lambda: 1 if rng.random() < 0.05 else 0)),
    ],
    "string_reverse": [
        ("边界值：单字符", "a\n"),
        ("等价类：回文串", "level\n"),
        ("压力用例：5000 字符", "abcdefghij" * 500 + "\n"),
    ],
    "band_mean": [
        ("边界值：全零反射率", "0 0 0\n"),
        ("等价类：典型地表组合", "0.31 0.08 0.02\n"),
    ],
    "pixel_threshold": [
        ("最小边界：n=1", "5\n1\n4\n"),
        ("边界值：恰好等于阈值", "5\n3\n5 5 4\n"),
        ("等价类：全部低于阈值", "10\n3\n1 2 3\n"),
    ],
    # ---- 栈与队列 ----
    "stack_bracket": [
        ("边界值：空串", "\n"),
        ("压力用例：5000 层嵌套", "(" * 5000 + ")" * 5000 + "\n"),
        ("等价类：全左括号未闭合", "([{\n"),
        ("压力用例：10000 字符合法串", "()" * 5000 + "\n"),
    ],
    "sorted_merge": [
        ("最小边界：两数组合并", "1 1\n2\n3\n"),
        ("等价类：交叉重叠", "3 3\n1 3 5\n2 4 6\n"),
        ("特殊值：一方整体更小", "3 2\n1 2 3\n1 2\n"),
        ("压力用例：1500+1500", f"1500 1500\n{arr(range(0, 3000, 2))}\n{arr(range(1, 3000, 2))}\n"),
    ],
    "linkedlist_dedup": [
        ("最小边界：n=0 空链表", "0\n"),
        ("边界值：n=1", "1\n5\n"),
        ("特殊值：全部重复", "4\n3 3 3 3\n"),
        ("压力用例：n=1000 升序带重复", "1000\n" + arr(sorted(rng.randint(1, 100) for _ in range(1000))) + "\n"),
    ],
    "min_stack": [
        ("边界值：空栈 min", "1\nmin\n"),
        ("等价类：pop 空栈为无操作", "3\npop\npush 2\nmin\n"),
        ("特殊值：负数与重复最小值", "7\npush -2\npush -2\nmin\npush -5\nmin\npop\nmin\n"),
        ("压力用例：600 次操作", None),  # 占位，下方动态生成
    ],
    "queue_two_stacks": [
        ("边界值：空队列 pop", "1\npop\n"),
        ("等价类：连续 pop 至空", "4\npush 1\npush 2\npop\npop\npop\n"),
        ("压力用例：800 次交替", "800\n" + "\n".join(
            ("push %d" % rng.randint(-50, 50)) if i % 3 else "pop" for i in range(800)) + "\n"),
    ],
    "pop_seq": [
        ("等价类：恒等排列", "5\n1 2 3 4 5\n"),
        ("等价类：逆序排列", "5\n5 4 3 2 1\n"),
        ("压力用例：n=2000 恒等", "2000\n" + arr(range(1, 2001)) + "\n"),
    ],
    # ---- 链表与堆 ----
    "heap_topk": [
        ("边界值：k=1", "3 1\n4 1 9\n"),
        ("边界值：k=n 全部", "3 3\n4 1 9\n"),
        ("特殊值：全相同", "4 2\n7 7 7 7\n"),
        ("压力用例：n=2000", "2000 10\n" + arr(rand_arr(2000, -1000, 1000)) + "\n"),
    ],
    "kth_largest": [
        ("边界值：k=1 最大", "4 1\n2 8 5 3\n"),
        ("边界值：k=n 最小", "4 4\n2 8 5 3\n"),
        ("特殊值：大量重复", "6 3\n5 5 5 5 5 5\n"),
        ("压力用例：n=2000", "2000 500\n" + arr(rand_arr(2000, -1000, 1000)) + "\n"),
    ],
    # ---- 哈希与矩阵 ----
    "matrix_transpose": [
        ("最小边界：1x1", "1 1\n42\n"),
        ("边界值：1xN 与 NxN 转置差异", "1 4\n1 2 3 4\n"),
        ("边界值：Nx1", "4 1\n1\n2\n3\n4\n"),
        ("压力用例：20x15", matrix(20, 15, lambda: rng.randint(-99, 99))),
    ],
    # ---- 树与图搜索 ----
    "tree_depth": [
        ("最小边界：单节点", "1\n-1\n"),
        ("等价类：星形 n=300", "300\n" + arr([-1] + [1] * 299) + "\n"),
        ("压力用例：500 深链", "500\n" + arr([-1] + list(range(1, 500))) + "\n"),
    ],
    "connected_components": [
        ("最小边界：1x1 陆地", "1 1\n1\n"),
        ("特殊值：全海洋", "3 3\n0 0 0\n0 0 0\n0 0 0\n"),
        ("等价类：全陆地一整块", "3 3\n1 1 1\n1 1 1\n1 1 1\n"),
        ("压力用例：100x100 棋盘", matrix(100, 100, lambda: (rng.randint(0, 9) < 5) and 1 or 0)),
    ],
    "grid_shortest_path": [
        ("最小边界：1x1 起点即终点", "1 1\n1\n"),
        ("特殊值：起点被堵", "2 2\n0 1\n1 1\n"),
        ("等价类：无路可达", "3 3\n1 0 1\n1 0 1\n1 0 1\n"),
        ("压力用例：100x100 开阔地形", matrix(100, 100, lambda: 0 if rng.random() < 0.08 else 1)),
    ],
    "friend_circles": [
        ("等价类：全员互不相识", "50\n" + "\n".join(
            arr(1 if i == j else 0 for j in range(50)) for i in range(50)) + "\n"),
        ("等价类：全员同圈", "50\n" + "\n".join(arr(1 for _ in range(50)) for _ in range(50)) + "\n"),
        ("压力用例：n=200 随机关系", "200\n" + "\n".join(
            arr(1 if (i == j or rng.random() < 0.03) else 0 for j in range(200))
            for i in range(200)) + "\n"),
    ],
    # ---- 二分与排序 ----
    "binary_search_first": [
        ("边界值：目标小于全部", "3 0\n1 2 3\n"),
        ("边界值：目标大于全部", "3 9\n1 2 3\n"),
        ("特殊值：全部等于目标", "5 7\n7 7 7 7 7\n"),
        ("压力用例：n=5000 大量重复", "5000 42\n" + arr([42] * 2500 + [100] * 2500) + "\n"),
    ],
    "count_inversions": [
        ("最小边界：n=1", "1\n8\n"),
        ("等价类：已升序 0 逆序对", "2000\n" + arr(range(2000)) + "\n"),
        ("压力用例：完全逆序最大逆序对", "2000\n" + arr(range(1999, -1, -1)) + "\n"),
        ("特殊值：全相等", "5\n4 4 4 4 4\n"),
    ],
    "coin_change": [
        ("边界值：amount=0", "3 0\n1 5 11\n"),
        ("等价类：无法凑出", "2 7\n3 5\n"),
        ("特殊值：单面额大金额", "1 1000\n1\n"),
        ("压力用例：amount=5000", "3 5000\n1 7 13\n"),
    ],
    "interval_merge": [
        ("最小边界：n=1", "1\n2 5\n"),
        ("特殊值：区间退化为点", "3\n1 1\n3 3\n5 5\n"),
        ("等价类：完全重叠与包含", "4\n1 10\n2 3\n4 5\n1 10\n"),
        ("压力用例：n=1000 相邻接区间", "1000\n" + "\n".join(f"{2*i} {2*i+1}" for i in range(1000)) + "\n"),
    ],
    "search_rotated": [
        ("等价类：未旋转纯升序", "4 3\n1 2 3 4\n"),
        ("边界值：目标不存在", "4 5\n3 4 1 2\n"),
        ("特殊值：n=1", "1 7\n7\n"),
        ("压力用例：n=5000", "5000 4242\n" + arr(list(range(3000, 5000)) + list(range(0, 3000))) + "\n"),
    ],
    # ---- 双指针与窗口 ----
    "sliding_window_max": [
        ("边界值：k=1 原样输出", "4 1\n3 1 4 2\n"),
        ("边界值：k=n 单值", "4 4\n3 1 4 2\n"),
        ("特殊值：全相同", "5 2\n6 6 6 6 6\n"),
        ("压力用例：n=2000 k=100", "2000 100\n" + arr(rand_arr(2000, -1000, 1000)) + "\n"),
    ],
    "three_sum": [
        ("最小边界：n=3", "3 6\n1 2 3\n"),
        ("等价类：全零三元组", "4 0\n0 0 0 0\n"),
        ("特殊值：正负对消", "5 0\n-3 1 2 -1 0\n"),
        ("压力用例：n=500 无解", "500 99999\n" + arr([1] * 500) + "\n"),
    ],
    "move_zeroes": [
        ("特殊值：全零", "4\n0 0 0 0\n"),
        ("等价类：无零", "3\n1 2 3\n"),
        ("边界值：单个零", "1\n0\n"),
        ("压力用例：n=3000 零散分布", "3000\n" + arr([0 if rng.random() < 0.4 else rng.randint(-99, 99) for _ in range(3000)]) + "\n"),
    ],
    # ---- 动态规划 ----
    "lis": [
        ("特殊值：全相等", "4\n2 2 2 2\n"),
        ("等价类：已升序", "2000\n" + arr(range(2000)) + "\n"),
        ("压力用例：随机 n=2000", "2000\n" + arr(rand_arr(2000, -10**6, 10**6)) + "\n"),
    ],
    "max_subarray": [
        ("最小边界：n=1", "1\n-7\n"),
        ("等价类：全负取最大", "4\n-3 -1 -4 -2\n"),
        ("特殊值：全相同正数", "5\n5 5 5 5 5\n"),
        ("压力用例：n=2000", "2000\n" + arr(rand_arr(2000, -100, 100)) + "\n"),
    ],
    "house_robber": [
        ("最小边界：n=1", "1\n9\n"),
        ("边界值：n=2 取较大", "2\n3 10\n"),
        ("特殊值：全零", "4\n0 0 0 0\n"),
        ("压力用例：n=2000", "2000\n" + arr(rand_arr(2000, 0, 1000)) + "\n"),
    ],
    "subset_sum": [
        ("边界值：n=1 单元素无法对半", "1\n2\n"),
        ("等价类：总和为奇数", "3\n1 2 4\n"),
        ("特殊值：全相同偶数", "4\n2 2 2 2\n"),
        ("压力用例：n=100 随机", "100\n" + arr(rand_arr(100, 1, 300)) + "\n"),
    ],
    "lcs": [
        ("边界值：单字符相同", "a\na\n"),
        ("等价类：完全相同串", "remote" * 100 + "\n" + "remote" * 100 + "\n"),
        ("等价类：完全不同", "abc\nxyz\n"),
        ("压力用例：800x800", ("q" * 799 + "z") + "\n" + ("q" * 799 + "z") + "\n"),
    ],
    # ---- 面试高频 ----
    "climbing_stairs": [
        ("边界值：n=1", "1\n"),
        ("压力用例：n=40", "40\n"),
        ("极端值：n=90 大数", "90\n"),
    ],
    "stock_profit": [
        ("边界值：n=1 无法交易", "1\n5\n"),
        ("等价类：单调下跌利润 0", "5\n9 7 5 3 1\n"),
        ("特殊值：全相同", "4\n6 6 6 6\n"),
        ("压力用例：n=5000", "5000\n" + arr(rand_arr(5000, 1, 1000)) + "\n"),
    ],
    "single_number": [
        ("最小边界：n=1", "1\n42\n"),
        ("特殊值：含负数", "5\n-1 -1 -2 -2 9\n"),
        ("压力用例：n=5001", "5001\n" + arr(list(range(-2500, 2500)) * 2 + [-2501]) + "\n"),
    ],
    "majority_element": [
        ("最小边界：n=1", "1\n8\n"),
        ("边界值：恰好过半", "5\n2 2 3 3 2\n"),
        ("特殊值：全相同", "5\n4 4 4 4 4\n"),
        ("压力用例：n=2000 真多数元素", None),  # 占位，下方动态生成
    ],
    "big_number_add": [
        ("边界值：0+0", "0\n0\n"),
        ("特殊值：进位链 999+1", "999\n1\n"),
        ("边界值：长度悬殊", "5\n99999999999999999999999999999999999999999999999999\n"),
        ("压力用例：200 位对 200 位", "9" * 200 + "\n" + "8" * 200 + "\n"),
    ],
    "no_repeat_substr": [
        ("边界值：单字符", "a\n"),
        ("压力用例：全相同 10^5", "a" * 100000 + "\n"),
        ("压力用例：三字符循环 10^5", "abc" * 33334 + "\n"),
        ("等价类：全不同短串", "abcdefghijklmnopqrstuvwxyz\n"),
    ],
    "permutations": [
        ("边界值：n=1", "1\n7\n"),
        ("等价类：逆序输入", "3\n3 2 1\n"),
        ("压力用例：n=6 全排列 720 行", "6\n1 2 3 4 5 6\n"),
    ],
    "generate_parentheses": [
        ("边界值：n=1", "1\n"),
        ("压力用例：n=5 共 42 种", "5\n"),
    ],
    "lru_cache": [
        ("边界值：容量 1 淘汰", "1 4\nput 1 a\nput 2 b\nget 1\nget 2\n"),
        ("等价类：get 未命中", "2 2\nget 9\nput 1 x\nget 1\n"),
        ("特殊值：覆盖同 key 不改顺序", "2 5\nput 1 a\nput 2 b\nput 1 c\nput 3 d\nget 1\n"),
        ("压力用例：300 次操作", None),  # 占位，下方动态生成
    ],
    "rain_water": [
        ("边界值：n=1 无法蓄水", "1\n5\n"),
        ("边界值：n=2", "2\n5 5\n"),
        ("特殊值：全平", "6\n3 3 3 3 3 3\n"),
        ("等价类：单侧递增无法蓄水", "5\n1 2 3 4 5\n"),
        ("压力用例：n=20000", "20000\n" + arr(rand_arr(20000, 0, 100)) + "\n"),
    ],
    "edit_distance": [
        ("边界值：完全相同", "kitten\nkitten\n"),
        ("等价类：单字符替换", "kitten\nsitten\n"),
        ("特殊值：一空一非空", "\nabc\n"),
        ("压力用例：400x400", ("ab" * 200) + "\n" + ("ba" * 200) + "\n"),
    ],
    "longest_palindrome": [
        ("边界值：单字符", "a\n"),
        ("压力用例：全相同 2000", "z" * 2000 + "\n"),
        ("等价类：全不同", "abcdefghijklmnopqrstuvwxyz\n"),
        ("压力用例：2000 随机", "".join(rng.choice("ab") for _ in range(2000)) + "\n"),
    ],
    "anagram_check": [
        ("边界值：双空串", "\n\n"),
        ("边界值：单字符", "a\na\n"),
        ("等价类：差一个字符", "aab\naaa\n"),
        ("压力用例：10^5 异位词", ("qwertyuiopasdfghjklzxcvbnm" * 3847) + "\n" + ("mnbvcxzlkjhgfdsapoiuytrewq" * 3847) + "\n"),
    ],
    "find_peak": [
        ("等价类：纯下降", "2000\n" + arr(range(1999, -1, -1)) + "\n"),
        ("等价类：纯上升", "2000\n" + arr(range(2000)) + "\n"),
        ("压力用例：大山峰", "2000\n" + arr(list(range(1000)) + list(range(999, -1, -1))) + "\n"),
    ],
    "my_pow": [
        ("边界值：b=1", "1 999999999\n"),
        ("边界值：b 取上界", "1000000000 1\n"),
        ("特殊值：e=1", "7 1\n"),
        ("压力用例：大底大指数", "123456789 987654321\n"),
    ],
    "count_primes": [
        ("边界值：n=3", "3\n"),
        ("边界值：n=4", "4\n"),
        ("等价类：25 以内", "25\n"),
        ("压力用例：10^6 上界附近", "999983\n"),
    ],
    # ---- 遥感实战 ----
    "moving_mean_filter": [
        ("边界值：1xN 单行", "1 4\n1 2 3 4\n"),
        ("边界值：Nx1 单列", "4 1\n1\n2\n3\n4\n"),
        ("特殊值：全相同", "3 3\n" + "\n".join(["8 8 8"] * 3) + "\n"),
        ("压力用例：60x60", matrix(60, 60, lambda: rng.randint(0, 255))),
    ],
    "landcover_count": [
        ("最小边界：n=1", "1\n3\n"),
        ("特殊值：全为同一类", "5\n2 2 2 2 2\n"),
        ("压力用例：n=5000 四类循环", "5000\n" + arr([(i % 4) + 1 for i in range(5000)]) + "\n"),
    ],
}

# 动态生成的用例（操作数自动对齐）
_min_ops = ["push %d" % rng.randint(-100, 100) for _ in range(400)] + ["min", "pop"] * 99 + ["min"]
EXTRA["min_stack"][-1] = ("压力用例：600 次操作", f"{len(_min_ops)}\n" + "\n".join(_min_ops) + "\n")

_lru_ops = []
for i in range(290):
    _lru_ops.append(f"put {rng.randint(1, 50)} v{i}" if i % 2 else f"get {rng.randint(1, 50)}")
EXTRA["lru_cache"][-1] = ("压力用例：290 次操作", f"100 {len(_lru_ops)}\n" + "\n".join(_lru_ops) + "\n")

# majority_element：随机部分 + 42 出现 1200 次（占 60%，保证多数存在），打乱但保持确定性
_maj = [42] * 1200 + rand_arr(800, -50, 50)
rng.shuffle(_maj)
EXTRA["majority_element"][-1] = ("压力用例：n=2000 多数元素占 60%", "2000\n" + arr(_maj) + "\n")


def main():
    dry = "--dry" in sys.argv
    problems = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {p["id"]: p for p in problems}
    added = replaced = 0
    review = []
    for pid, items in EXTRA.items():
        if not items:
            continue
        p = by_id.get(pid)
        if p is None:
            print(f"!! 题库中不存在 {pid}，跳过")
            continue
        for label, inp in items:
            out = run_solution(pid, inp)
            case = {"input": inp, "expected": out, "label": label}
            review.append((pid, label, inp, out))
            if len(out) > 18000:
                print(f"!! {pid}「{label}」期望输出 {len(out)} 字符，超过判题器 20000 上限的 90%，请缩小用例规模")
                continue
            if not dry:
                # 按 label 幂等更新：同标签旧用例替换，避免重复追加
                old = [c for c in p["test_cases"] if c.get("label") == label]
                for c in old:
                    p["test_cases"].remove(c)
                if old:
                    replaced += 1
                p["test_cases"].append(case)
            added += 1

    for pid, label, inp, out in review:
        short_in = inp.replace("\n", "⏎")
        if len(short_in) > 60:
            short_in = short_in[:57] + "..."
        short_out = out.replace("\n", "⏎")
        if len(short_out) > 60:
            short_out = short_out[:57] + "..."
        print(f"[{pid:22}] {label}\n    in : {short_in}\n    out: {short_out}")

    print(f"\n共 {added} 条新用例" + ("（dry run，未写回）" if dry else ""))
    if not dry:
        total = sum(len(p["test_cases"]) for p in problems)
        DATA.write_text(json.dumps(problems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"写回完成，当前总用例数 {total}")


if __name__ == "__main__":
    main()
