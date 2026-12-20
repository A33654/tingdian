from __future__ import annotations

import argparse
import hmac
import json
import os
import re
import secrets
import threading
from email.parser import BytesParser
from email.policy import default as email_policy
from http.cookies import SimpleCookie
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from backend.materials import MaterialError, MaterialStore
from backend.ai_pipeline import PipelineService
from backend.learning_agent import LearningService


ROOT = Path(__file__).resolve().parent
STORE = MaterialStore(ROOT, data_dir=os.environ.get("TINGDIAN_DATA_DIR") or None)
PIPELINE = PipelineService(STORE)
LEARNING = LearningService(STORE)
RANGE_PATTERN = re.compile(r"bytes=(\d*)-(\d*)")
MATERIAL_DETAIL_PATTERN = re.compile(r"^/api/materials/([^/]+)$")
MATERIAL_AUDIO_PATTERN = re.compile(r"^/api/materials/([^/]+)/audio$")
PAPER_DETAIL_PATTERN = re.compile(r"^/api/papers/([^/]+)$")
SENTENCE_BOUNDARY_PATTERN = re.compile(r"^/api/materials/([^/]+)/sentences$")
REPROCESS_PATTERN = re.compile(r"^/api/materials/([^/]+)/reprocess$")
REVIEW_CARD_PATTERN = re.compile(r"^/api/review/cards/([^/]+)/review$")
MAX_UPLOAD_BODY = 170 * 1024 * 1024
MAX_JSON_BODY = 2 * 1024 * 1024
AUTH_MODE = os.environ.get("TINGDIAN_AUTH_MODE", "open").strip().lower()
AUTH_ENABLED = AUTH_MODE == "token"
ACCESS_TOKEN = os.environ.get("TINGDIAN_ACCESS_TOKEN", "")
AUTH_SESSIONS: set[str] = set()
AUTH_LOCK = threading.Lock()
PROTECTED_PREFIXES = ("/data/", "/backend/", "/scripts/", "/.tmp/")
PROTECTED_FILES = {"/data", "/backend", "/scripts", "/server.py", "/.server.pid"}


class TingdianRequestHandler(SimpleHTTPRequestHandler):
    """Serves the SPA and JSON API, including byte-range audio streaming."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path: str) -> str:
        clean_path = unquote(urlparse(path).path)
        if clean_path in PROTECTED_FILES or clean_path.startswith(PROTECTED_PREFIXES):
            return str(ROOT / "__not_found__")
        return super().translate_path(path)

    def send_json(self, status: int, payload: object, headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_api_error(self, status: int, message: str) -> None:
        self.send_json(status, {"error": message})

    def cookie_session(self) -> str:
        cookie_header = self.headers.get("Cookie", "")
        if not cookie_header:
            return ""
        cookie = SimpleCookie()
        try:
            cookie.load(cookie_header)
            morsel = cookie.get("tingdian_session")
            return morsel.value if morsel else ""
        except Exception:
            return ""

    def is_authenticated(self) -> bool:
        if not AUTH_ENABLED:
            return True
        session_id = self.cookie_session()
        with AUTH_LOCK:
            return bool(session_id and session_id in AUTH_SESSIONS)

    def authorize_request(self, path: str) -> bool:
        if not path.startswith("/api/"):
            return True
        if path in {"/api/health", "/api/auth/status", "/api/auth/login", "/api/auth/logout"}:
            return True
        if self.is_authenticated():
            return True
        self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "需要访问口令", "authRequired": True})
        return False

    def session_cookie_header(self, session_id: str, max_age: int = 604800) -> str:
        secure = "; Secure" if self.headers.get("X-Forwarded-Proto", "").lower() == "https" else ""
        return f"tingdian_session={session_id}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}{secure}"

    def learner_id(self, query: dict | None = None) -> str:
        raw = self.headers.get("X-Tingdian-User", "").strip()
        if not raw:
            cookie_header = self.headers.get("Cookie", "")
            if cookie_header:
                cookie = SimpleCookie()
                try:
                    cookie.load(cookie_header)
                    raw = cookie.get("tingdian_learner").value if cookie.get("tingdian_learner") else ""
                except Exception:
                    raw = ""
        if not raw and query:
            raw = (query.get("userId") or query.get("learnerId") or [""])[0]
        cleaned = re.sub(r"[^A-Za-z0-9_.-]", "", str(raw or ""))[:80]
        return cleaned or "local"

    def read_body(self, limit: int) -> bytes:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise MaterialError("无效的 Content-Length") from exc
        if length <= 0:
            raise MaterialError("请求内容为空")
        if length > limit:
            raise MaterialError("请求内容过大")
        return self.rfile.read(length)

    def read_json_body(self) -> dict:
        body = self.read_body(MAX_JSON_BODY)
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise MaterialError("JSON 内容格式不正确") from exc
        if not isinstance(payload, dict):
            raise MaterialError("JSON 顶层必须是对象")
        return payload

    @staticmethod
    def parse_multipart(content_type: str, body: bytes) -> tuple[dict[str, str], dict[str, tuple[str, bytes]]]:
        raw = (
            f"Content-Type: {content_type}\r\n".encode("latin-1")
            + b"MIME-Version: 1.0\r\n\r\n"
            + body
        )
        message = BytesParser(policy=email_policy).parsebytes(raw)
        if not message.is_multipart():
            raise MaterialError("上传请求必须使用 multipart/form-data")

        fields: dict[str, str] = {}
        files: dict[str, tuple[str, bytes]] = {}
        for part in message.iter_parts():
            name = part.get_param("name", header="content-disposition")
            if not name:
                continue
            payload = part.get_payload(decode=True) or b""
            filename = part.get_filename()
            if filename is not None:
                files[name] = (filename, payload)
            else:
                fields[name] = payload.decode("utf-8", errors="replace")
        return fields, files

    def _finish_file_response(self, file_handle) -> None:
        if file_handle is None:
            return
        try:
            self.copyfile(file_handle, self.wfile)
        finally:
            file_handle.close()

    def _send_file(self, path: str | Path):
        file_path = Path(path)
        if not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        file_size = file_path.stat().st_size
        range_header = self.headers.get("Range")
        start = 0
        end = file_size - 1
        partial = False

        if range_header:
            match = RANGE_PATTERN.fullmatch(range_header.strip())
            if not match or (not match.group(1) and not match.group(2)):
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{file_size}")
                self.end_headers()
                return None
            start_text, end_text = match.groups()
            if not start_text:
                suffix_length = int(end_text)
                start = max(0, file_size - suffix_length)
                end = file_size - 1
            else:
                start = int(start_text)
                end = int(end_text) if end_text else file_size - 1
            if start >= file_size or end < start:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{file_size}")
                self.end_headers()
                return None
            end = min(end, file_size - 1)
            partial = True

        length = max(0, end - start + 1)
        file_handle = open(file_path, "rb")
        file_handle.seek(start)

        if partial:
            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        else:
            self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", self.guess_type(str(file_path)))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        self.send_header("Last-Modified", self.date_time_string(file_path.stat().st_mtime))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        self._range_remaining = length
        return file_handle

    def send_head(self):
        translated = self.translate_path(self.path)
        if os.path.isdir(translated):
            return super().send_head()
        return self._send_file(translated)

    def copyfile(self, source, outputfile):
        remaining = getattr(self, "_range_remaining", None)
        if remaining is None:
            return super().copyfile(source, outputfile)
        try:
            while remaining > 0:
                chunk = source.read(min(64 * 1024, remaining))
                if not chunk:
                    break
                outputfile.write(chunk)
                remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            self._range_remaining = None

    def do_GET(self):
        parsed_url = urlparse(self.path)
        path = unquote(parsed_url.path)
        query = parse_qs(parsed_url.query)
        try:
            if not self.authorize_request(path):
                return
            if path == "/api/health":
                self.send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "service": "tingdian",
                        "materials": len(STORE.list_materials()),
                        "papers": len(STORE.list_papers()),
                    },
                )
                return
            if path == "/api/auth/status":
                self.send_json(HTTPStatus.OK, {"required": AUTH_ENABLED, "authenticated": self.is_authenticated()})
                return
            if path == "/api/materials":
                exam = query.get("exam", [None])[0]
                section = query.get("section", [None])[0]
                self.send_json(
                    HTTPStatus.OK,
                    {"materials": STORE.list_materials(exam=exam, section=section, user_id=self.learner_id(query))},
                )
                return
            if path == "/api/papers":
                exam = query.get("exam", [None])[0]
                self.send_json(HTTPStatus.OK, {"papers": STORE.list_papers(exam=exam)})
                return
            paper_match = PAPER_DETAIL_PATTERN.fullmatch(path)
            if paper_match:
                self.send_json(HTTPStatus.OK, STORE.get_paper(paper_match.group(1)))
                return
            audio_match = MATERIAL_AUDIO_PATTERN.fullmatch(path)
            if audio_match:
                file_path = STORE.get_upload_audio_path(audio_match.group(1), user_id=self.learner_id(query))
                if not file_path:
                    self.send_api_error(HTTPStatus.NOT_FOUND, "找不到上传音频")
                    return
                self._finish_file_response(self._send_file(file_path))
                return
            detail_match = MATERIAL_DETAIL_PATTERN.fullmatch(path)
            if detail_match:
                self.send_json(HTTPStatus.OK, STORE.get_material(detail_match.group(1), user_id=self.learner_id(query)))
                return
            if path == "/api/recaps":
                self.send_json(HTTPStatus.OK, {"recaps": STORE.list_recaps(user_id=self.learner_id(query))})
                return
            if path == "/api/events":
                material_id = query.get("materialId", [None])[0]
                event_type = query.get("type", [None])[0]
                try:
                    limit = int(query.get("limit", ["1000"])[0])
                except ValueError:
                    limit = 1000
                events = LEARNING.list_events(
                    material_id=material_id,
                    event_type=event_type,
                    user_id=self.learner_id(query),
                    limit=limit,
                    ascending=False,
                )
                self.send_json(HTTPStatus.OK, {"events": events})
                return
            if path == "/api/profile":
                window_raw = query.get("windowDays", [None])[0]
                window_days = int(window_raw) if window_raw and window_raw.isdigit() else None
                self.send_json(HTTPStatus.OK, LEARNING.profile(user_id=self.learner_id(query), window_days=window_days))
                return
            if path == "/api/evaluation":
                self.send_json(HTTPStatus.OK, LEARNING.evaluation(user_id=self.learner_id(query)))
                return
            if path == "/api/plan":
                record = LEARNING.planner.get_record(self.learner_id(query))
                self.send_json(HTTPStatus.OK, {"plan": record})
                return
            if path.startswith("/api/"):
                self.send_api_error(HTTPStatus.NOT_FOUND, "接口不存在")
                return
            super().do_GET()
        except MaterialError as exc:
            self.send_api_error(HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:  # pragma: no cover
            self.log_error("GET %s failed: %s", path, exc)
            self.send_api_error(HTTPStatus.INTERNAL_SERVER_ERROR, "服务暂时不可用")

    def do_POST(self):
        path = unquote(urlparse(self.path).path)
        try:
            if not self.authorize_request(path):
                return
            if path == "/api/auth/login":
                if not AUTH_ENABLED:
                    self.send_json(HTTPStatus.OK, {"authenticated": True, "required": False})
                    return
                payload = self.read_json_body()
                supplied = str(payload.get("token") or "")
                if not ACCESS_TOKEN or not hmac.compare_digest(supplied, ACCESS_TOKEN):
                    self.send_api_error(HTTPStatus.UNAUTHORIZED, "访问口令不正确")
                    return
                session_id = secrets.token_urlsafe(32)
                with AUTH_LOCK:
                    AUTH_SESSIONS.add(session_id)
                self.send_json(
                    HTTPStatus.OK,
                    {"authenticated": True, "required": True},
                    headers={"Set-Cookie": self.session_cookie_header(session_id)},
                )
                return
            if path == "/api/auth/logout":
                session_id = self.cookie_session()
                with AUTH_LOCK:
                    AUTH_SESSIONS.discard(session_id)
                self.send_json(
                    HTTPStatus.OK,
                    {"authenticated": False},
                    headers={"Set-Cookie": self.session_cookie_header("", max_age=0)},
                )
                return
            if path == "/api/materials":
                content_type = self.headers.get("Content-Type", "")
                if not content_type.lower().startswith("multipart/form-data"):
                    raise MaterialError("上传材料需要使用 multipart/form-data")
                body = self.read_body(MAX_UPLOAD_BODY)
                fields, files = self.parse_multipart(content_type, body)
                if "audio" not in files:
                    raise MaterialError("请选择音频文件")
                filename, audio_bytes = files["audio"]
                material = STORE.save_upload(
                    audio_bytes=audio_bytes,
                    filename=filename,
                    transcript=fields.get("transcript", ""),
                    questions_text=fields.get("questions", ""),
                    duration_value=fields.get("duration", 60),
                    title_value=fields.get("title", ""),
                    owner_id=self.learner_id(),
                )
                PIPELINE.enqueue(material["id"])
                self.send_json(HTTPStatus.CREATED, material)
                return
            reprocess_match = REPROCESS_PATTERN.fullmatch(path)
            if reprocess_match:
                material_id = reprocess_match.group(1)
                material = STORE.get_material(material_id, user_id=self.learner_id())
                if material.get("source") != "upload":
                    raise MaterialError("只能重新处理上传材料")
                submitted = PIPELINE.enqueue(material_id, force=True)
                self.send_json(
                    HTTPStatus.ACCEPTED,
                    {"queued": True, "id": material_id, "deferred": not submitted},
                )
                return
            if path == "/api/recaps":
                recap = STORE.add_recap(self.read_json_body(), user_id=self.learner_id())
                self.send_json(HTTPStatus.CREATED, recap)
                return
            if path == "/api/plan/settings":
                payload = self.read_json_body()
                try:
                    record = LEARNING.planner.update_settings(
                        self.learner_id(),
                        str(payload.get("examDate") or ""),
                        payload.get("dailyMinutes"),
                    )
                except ValueError as exc:
                    raise MaterialError(str(exc)) from exc
                self.send_json(HTTPStatus.OK, {"settings": record})
                return
            if path == "/api/events":
                event = LEARNING.append_event(self.read_json_body(), user_id=self.learner_id())
                self.send_json(HTTPStatus.CREATED, event)
                return
            if path == "/api/diagnose":
                diagnosis = LEARNING.diagnose(self.read_json_body(), user_id=self.learner_id())
                self.send_json(HTTPStatus.OK, diagnosis)
                return
            if path == "/api/diagnose/stuck":
                diagnosis = LEARNING.diagnose_sentence(self.read_json_body(), user_id=self.learner_id())
                self.send_json(HTTPStatus.OK, diagnosis)
                return
            review_match = REVIEW_CARD_PATTERN.fullmatch(path)
            if review_match:
                payload = self.read_json_body()
                card = LEARNING.review_card(
                    review_match.group(1),
                    str(payload.get("result") or "again"),
                    user_id=self.learner_id(),
                )
                self.send_json(HTTPStatus.OK, card)
                return
            self.send_api_error(HTTPStatus.NOT_FOUND, "接口不存在")
        except MaterialError as exc:
            self.send_api_error(HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:  # pragma: no cover
            self.log_error("POST %s failed: %s", path, exc)
            self.send_api_error(HTTPStatus.INTERNAL_SERVER_ERROR, "服务暂时不可用")

    def do_DELETE(self):
        path = unquote(urlparse(self.path).path)
        try:
            if not self.authorize_request(path):
                return
            match = MATERIAL_DETAIL_PATTERN.fullmatch(path)
            if not match:
                self.send_api_error(HTTPStatus.NOT_FOUND, "接口不存在")
                return
            deleted = STORE.delete_material(match.group(1), user_id=self.learner_id())
            if not deleted:
                self.send_api_error(HTTPStatus.NOT_FOUND, "只能删除自己上传的材料")
                return
            self.send_json(HTTPStatus.OK, {"deleted": True, "id": match.group(1)})
        except Exception as exc:  # pragma: no cover
            self.log_error("DELETE %s failed: %s", path, exc)
            self.send_api_error(HTTPStatus.INTERNAL_SERVER_ERROR, "服务暂时不可用")

    def do_PATCH(self):
        path = unquote(urlparse(self.path).path)
        try:
            if not self.authorize_request(path):
                return
            match = SENTENCE_BOUNDARY_PATTERN.fullmatch(path)
            if not match:
                self.send_api_error(HTTPStatus.NOT_FOUND, "接口不存在")
                return
            payload = self.read_json_body()
            updated = STORE.update_sentence_boundary(
                match.group(1),
                int(payload.get("sentence_index")),
                payload.get("start"),
                payload.get("end"),
                user_id=self.learner_id(),
            )
            self.send_json(HTTPStatus.OK, updated)
        except (MaterialError, TypeError, ValueError) as exc:
            self.send_api_error(HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:  # pragma: no cover
            self.log_error("PATCH %s failed: %s", path, exc)
            self.send_api_error(HTTPStatus.INTERNAL_SERVER_ERROR, "服务暂时不可用")

    def log_message(self, format, *args):
        try:
            path = urlparse(self.path).path
        except Exception:
            path = ""
        if path == "/api/health":
            return
        super().log_message(format, *args)


class TingdianHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows SO_REUSEADDR allows multiple listeners on one port; disable it there.
    allow_reuse_address = os.name != "nt"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Tingdian full-stack server.")
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "4173")))
    args = parser.parse_args()

    if AUTH_ENABLED and not ACCESS_TOKEN:
        raise SystemExit("TINGDIAN_AUTH_MODE=token 需要同时设置 TINGDIAN_ACCESS_TOKEN")

    server = TingdianHTTPServer((args.host, args.port), TingdianRequestHandler)
    print(f"听点全栈服务已启动：http://{args.host}:{args.port}")
    print(f"材料库：{len(STORE.list_materials())} 份材料")
    print(f"访问控制：{'访问口令已开启' if AUTH_ENABLED else '开放模式（未启用访问口令）'}")
    print("按 Ctrl+C 停止服务")
    PIPELINE.recover_pending()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
