"""本地判题核心。

说明：本地开发骨架使用 subprocess + 超时 + 临时目录做基础隔离，
不足以抵御恶意代码；生产环境应替换为 Docker / 容器沙箱执行。
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TIMEOUT_SECONDS = 4.0
MAX_OUTPUT_CHARS = 20000

SUPPORTED_LANGUAGES = ("python", "java", "cpp")

# 编译错误分类规则：按语言匹配常见编译器输出，给出中文类别与修复提示。
# 每条规则：(语言, 正则, 类别, 中文标签, 修复提示)
COMPILE_RULES: list[tuple[str, str, str, str, str]] = [
    # Python（编译阶段主要为语法 / 缩进问题）
    ("python", r"SyntaxError", "syntax", "语法错误", "检查是否缺少冒号、括号未闭合或引号不配对。"),
    ("python", r"IndentationError", "indent", "缩进错误", "统一使用 4 个空格缩进，避免 Tab 与空格混用。"),
    ("python", r"TabError", "indent", "缩进错误", "不要混用 Tab 与空格，建议全部改为空格。"),
    # C++
    ("cpp", r"was not declared in this scope", "undeclared", "标识符未声明", "检查变量/函数名拼写，或确认所需头文件已包含。"),
    ("cpp", r"No such file or directory", "include", "头文件缺失", "确认 #include 的头文件名拼写正确（标准库用尖括号）。"),
    ("cpp", r"cannot convert|invalid conversion", "type", "类型不匹配", "检查变量类型与赋值/传参是否一致，必要时做显式转换。"),
    ("cpp", r"expected .* before|expected unqualified-id|expected declaration", "syntax", "语法错误", "检查是否缺少分号、括号不配对或语句结构不完整。"),
    ("cpp", r"redefinition of|redeclared as different kind of entity", "redefine", "重复定义", "同名变量或函数被定义了两次，检查作用域与头文件重复包含。"),
    ("cpp", r"divide by zero|division by zero", "const-eval", "常量表达式除零", "编译期常量表达式出现除零，检查数组维度或模板参数。"),
    ("cpp", r"array must be initialized with a brace-enclosed initializer|too many initializers", "array-init", "数组初始化错误", "检查数组声明与初始化列表的维度、元素个数是否一致。"),
    ("cpp", r"undefined reference", "link", "链接错误", "声明了函数但未提供实现，或忘记链接目标文件/库。"),
    # Java（含中文 javac 输出的关键词变体）
    ("java", r"';' expected|'\(' expected|'\)' expected|'\{' expected|'\}' expected|illegal start of|reached end of file|需要'|非法的表达式开始", "syntax", "语法错误", "检查分号、括号与大括号是否配对完整。"),
    ("java", r"cannot find symbol|找不到符号", "undeclared", "标识符未声明", "检查变量/方法名拼写与大小写，或确认导入所需的类。"),
    ("java", r"incompatible types|不兼容的类型", "type", "类型不匹配", "赋值或传参的类型不一致，检查是否需要强制转换。"),
    ("java", r"is public, should be declared in a file named|是公共的, 应在名为", "classname", "类名与文件名不一致", "本平台要求主类必须命名为 Main，且是 public 类。"),
    ("java", r"missing return statement|缺少返回语句", "return", "缺少返回值", "所有分支都要有 return 语句，或方法签名改为 void。"),
    ("java", r"variable .* might not have been initialized|可能尚未初始化", "init", "变量未初始化", "局部变量使用前必须先赋值。"),
    ("java", r"already defined|已在.*定义了", "redefine", "重复定义", "同一作用域内同名变量或方法被定义了两次。"),
]

_LINE_PATTERNS = {
    "python": re.compile(r'line (\d+)'),
    "java": re.compile(r"Main\.java:(\d+)"),
    "cpp": re.compile(r"main\.cpp:(\d+)"),
}


def classify_compile_error(language: str, message: str) -> dict | None:
    """把编译器输出归类为 {category, label, hint, line}，无法归类时返回 None。

    line 为编译器报告中首个命中的行号（int），取不到时为 None。
    """
    if not message:
        return None
    lang = language.lower()
    line = None
    m = _LINE_PATTERNS.get(lang)
    if m:
        found = m.search(message)
        if found:
            line = int(found.group(1))
    for rule_lang, pattern, category, label, hint in COMPILE_RULES:
        if rule_lang != lang:
            continue
        if re.search(pattern, message):
            return {"category": category, "label": label, "hint": hint, "line": line}
    return {"category": "other", "label": "其他编译错误", "hint": "根据下方编译器输出定位问题行后修改。", "line": line}


def normalize_output(text: str) -> str:
    """统一换行、去除各行尾随空白与首尾空行，避免评测因格式差异误判。"""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip()


def find_cpp_compiler() -> str | None:
    """按 g++ → clang++ 顺序查找可用的 C++17 编译器。"""
    for name in ("g++", "clang++"):
        found = shutil.which(name)
        if found:
            return found
    return None


def compiler_info() -> dict:
    """返回各语言运行环境的可用状态与编译器名称。"""
    javac, java = shutil.which("javac"), shutil.which("java")
    cxx = find_cpp_compiler()
    return {
        "python": True,
        "java": bool(javac and java),
        "cpp": bool(cxx),
        "compilers": {
            "python": sys.version.split()[0],
            "java": javac or "",
            "cpp": cxx or "",
        },
    }


def _minimal_env(tmpdir: str) -> dict[str, str]:
    return {
        "PATH": os.environ.get("PATH", ""),
        "LANG": "C.UTF-8",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "0",
        "TMPDIR": tmpdir,
    }


def _prepare(tmpdir: Path, language: str, code: str) -> tuple[list[str] | None, str]:
    """写入源码并编译（如需），返回运行命令与编译错误。"""
    if language == "python":
        (tmpdir / "solution.py").write_text(code, encoding="utf-8")
        return [sys.executable, "-I", "solution.py"], ""

    if language == "java":
        (tmpdir / "Main.java").write_text(code, encoding="utf-8")
        javac, java = shutil.which("javac"), shutil.which("java")
        if not javac or not java:
            return None, "本机未找到 javac / java，无法运行 Java 提交。"
        proc = subprocess.run(
            [javac, "-J-Duser.language=en", "-J-Duser.country=US",
             "-encoding", "UTF-8", "Main.java"],
            cwd=tmpdir, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS,
            env=_minimal_env(str(tmpdir)),
        )
        if proc.returncode != 0:
            return None, (proc.stderr or proc.stdout).strip()[:MAX_OUTPUT_CHARS]
        return [java, "-cp", ".", "Main"], ""

    if language == "cpp":
        cxx = find_cpp_compiler()
        if not cxx:
            return None, "本机未找到 g++ / clang++，无法运行 C++ 提交（安装 MinGW-w64 后自动启用）。"
        (tmpdir / "main.cpp").write_text(code, encoding="utf-8")
        exe = "main.exe" if os.name == "nt" else "main"
        proc = subprocess.run(
            [cxx, "-std=c++17", "-O2", "-o", exe, "main.cpp"],
            cwd=tmpdir, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS,
            env=_minimal_env(str(tmpdir)),
        )
        if proc.returncode != 0:
            return None, (proc.stderr or proc.stdout).strip()[:MAX_OUTPUT_CHARS]
        return [f"./{exe}"], ""

    return None, f"不支持的语言：{language}"


def outputs_match(expected: str, actual: str, tolerance: float | None = None) -> bool:
    """按行比对输出；设置 float_tolerance 时允许逐行浮点误差。"""
    if tolerance is None:
        return expected == actual
    exp_lines, act_lines = expected.split("\n"), actual.split("\n")
    if len(exp_lines) != len(act_lines):
        return False
    for e, a in zip(exp_lines, act_lines):
        if e == a:
            continue
        try:
            if abs(float(e) - float(a)) <= tolerance:
                continue
        except ValueError:
            pass
        return False
    return True


def judge(problem: dict, language: str, code: str) -> dict:
    """对一份提交执行全部测试用例并返回结构化结果。"""
    language = (language or "python").lower()
    test_cases = problem.get("test_cases", [])
    result = {
        "problem_id": problem["id"],
        "language": language,
        "passed": False,
        "total": len(test_cases),
        "passed_count": 0,
        "cases": [],
        "compile_error": "",
        "compile_info": None,
        "runtime_error": "",
        "timed_out": False,
        "message": "",
    }

    if language not in SUPPORTED_LANGUAGES:
        result["message"] = f"不支持的语言：{language}"
        return result
    if not code or not code.strip():
        result["message"] = "代码不能为空。"
        return result
    if not test_cases:
        result["message"] = "该题目暂无测试用例。"
        return result

    with tempfile.TemporaryDirectory(prefix="codeloom_") as tmpdir:
        tmp = Path(tmpdir)
        try:
            command, compile_error = _prepare(tmp, language, code)
        except subprocess.TimeoutExpired:
            result["compile_error"] = "编译超时。"
            result["message"] = "编译超时"
            return result
        if compile_error:
            result["compile_error"] = compile_error
            result["compile_info"] = classify_compile_error(language, compile_error)
            label = (result["compile_info"] or {}).get("label")
            result["message"] = f"编译失败 · {label}" if label else "编译失败"
            return result

        for idx, case in enumerate(test_cases, start=1):
            started = time.perf_counter()
            case_result = {
                "case": idx,
                "passed": False,
                "expected": normalize_output(case["expected"]),
                "actual": "",
                "stderr": "",
                "elapsed_ms": 0,
                "timed_out": False,
            }
            try:
                proc = subprocess.run(
                    command,
                    input=case["input"],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=TIMEOUT_SECONDS,
                    env=_minimal_env(tmpdir),
                )
            except subprocess.TimeoutExpired:
                case_result["timed_out"] = True
                case_result["stderr"] = f"运行超过 {TIMEOUT_SECONDS:.0f} 秒"
                result["timed_out"] = True
            else:
                case_result["actual"] = normalize_output(proc.stdout)[:MAX_OUTPUT_CHARS]
                case_result["stderr"] = (proc.stderr or "").strip()[:MAX_OUTPUT_CHARS]
                if proc.returncode != 0 and not case_result["actual"]:
                    result["runtime_error"] = case_result["stderr"] or f"退出码 {proc.returncode}"
                case_result["passed"] = (
                    proc.returncode == 0
                    and outputs_match(
                        case_result["expected"],
                        case_result["actual"],
                        problem.get("float_tolerance"),
                    )
                )
            finally:
                case_result["elapsed_ms"] = int((time.perf_counter() - started) * 1000)

            if case_result["passed"]:
                result["passed_count"] += 1
            result["cases"].append(case_result)

    result["passed"] = result["passed_count"] == result["total"]
    result["message"] = "全部通过" if result["passed"] else f"通过 {result['passed_count']}/{result['total']}"
    return result
