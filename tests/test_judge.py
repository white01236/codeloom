"""判题核心单元测试：python -m unittest discover -s tests -v"""

import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import judge, problems  # noqa: E402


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
        self.assertEqual(res["passed_count"], 1)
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

    def test_public_problem_hides_test_cases(self):
        pub = problems.public_problem(self.ndvi)
        self.assertNotIn("test_cases", pub)
        self.assertIn("hint", pub)


if __name__ == "__main__":
    unittest.main()
