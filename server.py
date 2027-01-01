"""CodeLoom 编程学习平台 —— 零依赖本地服务器。

启动：python server.py
访问：http://127.0.0.1:8000
"""

import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from app import judge, problems, storage

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def health_payload() -> dict:
    info = judge.compiler_info()
    return {
        "status": "ok",
        **info,
        "languages": {k: bool(info.get(k)) for k in ("python", "java", "cpp")},
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")

    def _send_json(self, payload: dict, status: int = HTTPStatus.OK):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path):
        if not path.is_file():
            self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
            return
        mime = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".svg": "image/svg+xml",
            ".ico": "image/x-icon",
        }.get(path.suffix, "application/octet-stream")
        body = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 200_000:
            raise ValueError("请求体为空或过大")
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            self._send_json(health_payload())
            return
        if path == "/api/problems":
            items = problems.load_problems()
            self._send_json({
                "levels": problems.levels(items),
                "problems": [problems.public_problem(p, include_solution=False) for p in items],
                "solved": sorted(storage.solved_ids()),
                "stats": storage.stats(),
            })
            return
        if path == "/api/stats":
            items = problems.load_problems()
            solved = storage.solved_ids()
            by_level = {}
            for lv in problems.levels(items):
                group = [p for p in items if p["level"] == lv]
                by_level[lv] = {
                    "total": len(group),
                    "solved": sum(1 for p in group if p["id"] in solved),
                }
            self._send_json({
                "total_problems": len(items),
                "solved_problems": len(solved & {p["id"] for p in items}),
                "by_level": by_level,
                **storage.stats(),
            })
            return
        if path.startswith("/api/problems/"):
            pid = path.split("/")[-1]
            item = problems.get_problem(pid)
            if item is None:
                self._send_json({"error": "题目不存在"}, HTTPStatus.NOT_FOUND)
            else:
                self._send_json(problems.public_problem(item))
            return
        if path == "/api/submissions":
            self._send_json({"submissions": storage.list_submissions()})
            return

        if path in ("/", "/index.html"):
            self._send_file(STATIC_DIR / "index.html")
            return
        if path.startswith("/static/"):
            target = (STATIC_DIR / path[len("/static/"):]).resolve()
            if target.is_relative_to(STATIC_DIR.resolve()):
                self._send_file(target)
            else:
                self._send_json({"error": "forbidden"}, HTTPStatus.FORBIDDEN)
            return
        self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/submit":
            self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
            return
        try:
            data = self._read_json()
            pid = data.get("problem_id", "")
            language = data.get("language", "python")
            code = data.get("code", "")
            item = problems.get_problem(pid)
            if item is None:
                self._send_json({"error": "题目不存在"}, HTTPStatus.BAD_REQUEST)
                return
            if len(code) > 50_000:
                self._send_json({"error": "代码过长"}, HTTPStatus.BAD_REQUEST)
                return
            result = judge.judge(item, language, code)
            storage.save_submission({**result, "code": code})
            self._send_json(result)
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:  # noqa: BLE001
            self._send_json({"error": f"服务异常：{exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)


def main():
    port = int(os.environ.get("PORT", "8000"))
    host = os.environ.get("HOST", "0.0.0.0")
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"CodeLoom 已启动：http://{host}:{port}")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
