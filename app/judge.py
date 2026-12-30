"""本地判题核心。

说明：本地开发骨架使用 subprocess + 超时 + 临时目录做基础隔离，
不足以抵御恶意代码；生产环境应替换为 Docker / 容器沙箱执行。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TIMEOUT_SECONDS = 4.0
MAX_OUTPUT_CHARS = 20000

SUPPORTED_LANGUAGES = ("python", "java", "cpp")


def normalize_output(text: str) -> str:
    """统一换行并去除首尾空白，避免评测因格式差异误判。"""
    return text.replace("\r\n", "\n").strip()


def _minimal_env(tmpdir: str) -> dict[str, str]:
    return {
        "PATH": os.environ.get("PATH", ""),
        "LANG": "C.UTF-8",
        "PYTHONIOENCODING": "utf-8",
        "TMPDIR": tmpdir,
    }


def _prepare(tmpdir: Path, language: str, code: str) -> tuple[list[str] | None, str]:
    """写入源码并编译（如需），返回运行命令与编译错误。"""
    if language == "python":
        (tmpdir / "solution.py").write_text(code, encoding="utf-8")
        return [sys.executable, "-I", "solution.py"], ""

    if language == "java":
        (tmpdir / "Main.java").write_text(code, encoding="utf-8")
        javac = shutil.which("javac")
        if not javac:
            return None, "本机未找到 javac，无法运行 Java 提交。"
        proc = subprocess.run(
            [javac, "-encoding", "UTF-8", "Main.java"],
            cwd=tmpdir, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS,
            env=_minimal_env(str(tmpdir)),
        )
        if proc.returncode != 0:
            return None, (proc.stderr or proc.stdout).strip()[:MAX_OUTPUT_CHARS]
        return ["java", "-cp", ".", "Main"], ""

    if language == "cpp":
        gpp = shutil.which("g++")
        if not gpp:
            return None, "本机未找到 g++，无法运行 C++ 提交（安装 MinGW-w64 后自动启用）。"
        (tmpdir / "main.cpp").write_text(code, encoding="utf-8")
        exe = "main.exe" if os.name == "nt" else "main"
        proc = subprocess.run(
            [gpp, "-std=c++17", "-O2", "-o", exe, "main.cpp"],
            cwd=tmpdir, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS,
            env=_minimal_env(str(tmpdir)),
        )
        if proc.returncode != 0:
            return None, (proc.stderr or proc.stdout).strip()[:MAX_OUTPUT_CHARS]
        return [f"./{exe}"], ""

    return None, f"不支持的语言：{language}"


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
            result["message"] = "编译失败"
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
                    and case_result["actual"] == case_result["expected"]
                )
            finally:
                case_result["elapsed_ms"] = int((time.perf_counter() - started) * 1000)

            if case_result["passed"]:
                result["passed_count"] += 1
            result["cases"].append(case_result)

    result["passed"] = result["passed_count"] == result["total"]
    result["message"] = "全部通过" if result["passed"] else f"通过 {result['passed_count']}/{result['total']}"
    return result
