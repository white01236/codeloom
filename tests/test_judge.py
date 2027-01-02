"""判题核心单元测试：python -m unittest discover -s tests -v"""

import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import judge, problems  # noqa: E402
import server  # noqa: E402


class JudgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ndvi = problems.get_problem("ndvi_basic")
        cls.hello = problems.get_problem("hello_rs")

    def test_normalize_output(self):
        self.assertEqual(judge.normalize_output("  a\r\nb  \n"), "a\nb")

    def test_python_accepted(self):
        code = "nir, red = map(float, input().split())\nprint(f'{(nir-red)/(nir+red):.2f}')\n"
        res = judge.judge(self.ndvi, "python", code)
        self.assertTrue(res["passed"], res)
        self.assertEqual(res["passed_count"], res["total"])

    def test_python_wrong_answer(self):
        code = "print('0.00')\n"
        res = judge.judge(self.ndvi, "python", code)
        self.assertFalse(res["passed"])
        # 部分通过：0.00 恰好命中 NIR=Red 的边界用例，但无法通过全部用例
        self.assertGreater(res["passed_count"], 0)
        self.assertLess(res["passed_count"], res["total"])
        self.assertEqual(res["cases"][0]["expected"], "0.60")
        self.assertEqual(res["cases"][0]["actual"], "0.00")

    def test_python_runtime_error(self):
        res = judge.judge(self.hello, "python", "raise ValueError('boom')\n")
        self.assertFalse(res["passed"])
        self.assertIn("boom", res["runtime_error"])

    def test_python_timeout(self):
        res = judge.judge(self.hello, "python", "import time; time.sleep(10)\n")
        self.assertFalse(res["passed"])
        self.assertTrue(res["timed_out"])

    def test_empty_code(self):
        res = judge.judge(self.hello, "python", "   ")
        self.assertFalse(res["passed"])
        self.assertIn("不能为空", res["message"])

    def test_unsupported_language(self):
        res = judge.judge(self.hello, "rust", "fn main() {}")
        self.assertFalse(res["passed"])
        self.assertIn("不支持", res["message"])

    @unittest.skipUnless(shutil.which("javac"), "本机未安装 javac")
    def test_java_accepted(self):
        code = (
            "import java.util.Scanner;\n"
            "public class Main {\n"
            "  public static void main(String[] args) {\n"
            "    Scanner sc = new Scanner(System.in);\n"
            "    double nir = sc.nextDouble(), red = sc.nextDouble();\n"
            "    System.out.printf(\"%.2f%n\", (nir - red) / (nir + red));\n"
            "  }\n"
            "}\n"
        )
        res = judge.judge(self.ndvi, "java", code)
        self.assertTrue(res["passed"], res)

    @unittest.skipUnless(shutil.which("g++"), "本机未安装 g++")
    def test_cpp_accepted(self):
        code = (
            "#include <iostream>\n#include <iomanip>\n"
            "int main(){ double nir, red; std::cin >> nir >> red;\n"
            "  std::cout << std::fixed << std::setprecision(2) << (nir-red)/(nir+red); }\n"
        )
        res = judge.judge(self.ndvi, "cpp", code)
        self.assertTrue(res["passed"], res)

    def test_public_problem_exposes_test_cases(self):
        """学习平台模式：用例输入与期望输出对学员可见。"""
        pub = problems.public_problem(self.ndvi)
        self.assertTrue(pub["test_cases"])
        for tc in pub["test_cases"]:
            self.assertIn("input", tc)
            self.assertIn("expected", tc)
        self.assertIn("hint", pub)

    def test_normalize_output_trailing_spaces(self):
        self.assertEqual(judge.normalize_output("a  \r\nb\t\n"), "a\nb")

    def test_float_tolerance(self):
        self.assertTrue(judge.outputs_match("0.60", "0.6", 0.005))
        self.assertTrue(judge.outputs_match("0.60\n1.00", "0.602\n1.0", 0.005))
        self.assertFalse(judge.outputs_match("0.60", "0.62", 0.005))
        self.assertFalse(judge.outputs_match("0.60\n1.00", "0.60", 0.005))

    def test_ndwi_with_tolerance(self):
        ndwi = problems.get_problem("ndwi_water")
        code = "g,n=map(float,input().split())\nprint((g-n)/(g+n))\n"
        res = judge.judge(ndwi, "python", code)
        self.assertTrue(res["passed"], res)

    def test_compiler_info(self):
        info = judge.compiler_info()
        self.assertTrue(info["python"])
        self.assertIn("cpp", info["compilers"])

    def test_health_payload_contract(self):
        payload = server.health_payload()
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(set(payload["languages"]), {"python", "java", "cpp"})
        for lang, available in payload["languages"].items():
            self.assertIs(available, bool(payload[lang]))

    def test_all_problems_have_metadata(self):
        items = problems.load_problems()
        self.assertGreaterEqual(len(items), 10)
        for p in items:
            self.assertIn("difficulty", p)
            self.assertIn("starter", p)
            self.assertTrue(p["test_cases"])
            self.assertEqual(set(p["starter"]), set(judge.SUPPORTED_LANGUAGES))

    def test_sample_matches_first_test_case(self):
        """题库一致性：样例输入/输出必须与第一个用例一致。"""
        for p in problems.load_problems():
            first = p["test_cases"][0]
            self.assertEqual(p["sample_input"], first["input"].rstrip("\n"), p["id"])
            self.assertEqual(p["sample_output"], first["expected"], p["id"])

    def test_reference_solutions_pass_all_cases(self):
        """标准解法库：每道题的 Python 标准解法须通过全部测试用例。"""
        solutions = Path(__file__).resolve().parent.parent / "solutions" / "python"
        for p in problems.load_problems():
            sol = solutions / f"{p['id']}.py"
            self.assertTrue(sol.is_file(), f"缺少标准解法：{sol.name}")
            code = sol.read_text(encoding="utf-8")
            res = judge.judge(p, "python", code)
            self.assertTrue(res["passed"], f"{p['id']} 未全部通过：{res}")

    def test_all_problems_have_solution_notes(self):
        """题解完整性：每题须有分步解题步骤，且公开视图附带标准解法源码。"""
        for p in problems.load_problems():
            self.assertIn("solution_steps", p, p["id"])
            self.assertGreaterEqual(len(p["solution_steps"]), 30, p["id"])
            pub = problems.public_problem(p)
            self.assertTrue(pub["reference_solution"].strip(), p["id"])
            lite = problems.public_problem(p, include_solution=False)
            self.assertNotIn("reference_solution", lite)

    def test_classify_compile_error_python_syntax(self):
        info = judge.classify_compile_error(
            "python", '  File "solution.py", line 3\n    print(x\n          ^\nSyntaxError: unexpected EOF while parsing')
        self.assertEqual(info["category"], "syntax")
        self.assertEqual(info["line"], 3)
        self.assertTrue(info["hint"])

    def test_classify_compile_error_cpp_undeclared(self):
        info = judge.classify_compile_error(
            "cpp", 'main.cpp:5:10: error: \'n\' was not declared in this scope')
        self.assertEqual(info["category"], "undeclared")
        self.assertEqual(info["line"], 5)

    def test_classify_compile_error_java_classname(self):
        info = judge.classify_compile_error(
            "java", "Main.java:2: error: class Foo is public, should be declared in a file named Foo.java")
        self.assertEqual(info["category"], "classname")
        self.assertEqual(info["line"], 2)

    def test_classify_compile_error_unknown_falls_back(self):
        info = judge.classify_compile_error("cpp", "some totally unknown diagnostic text")
        self.assertEqual(info["category"], "other")
        self.assertIsNone(info["line"])
        self.assertTrue(info["hint"])

    @unittest.skipUnless(shutil.which("javac"), "需要 javac")
    def test_compile_error_returns_info_in_judge(self):
        problem = problems.get_problem("hello_rs")
        res = judge.judge(problem, "java", "public class Foo {\n  public static void main(String[] a) {}\n}\n")
        self.assertFalse(res["passed"])
        self.assertTrue(res["compile_error"])
        self.assertIsNotNone(res["compile_info"])
        self.assertEqual(res["compile_info"]["category"], "classname")
        self.assertIn("编译失败 ·", res["message"])

    def test_python_syntax_error_surfaces_in_runtime(self):
        problem = problems.get_problem("hello_rs")
        res = judge.judge(problem, "python", "print('x'\n")
        self.assertFalse(res["passed"])
        self.assertFalse(res["compile_error"])
        self.assertIn("SyntaxError", res["runtime_error"])


if __name__ == "__main__":
    unittest.main()
