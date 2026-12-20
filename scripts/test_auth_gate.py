from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PORT = 4181
BASE = f"http://127.0.0.1:{PORT}"
TOKEN = "test-access-token"


def request(path: str, method: str = "GET", payload: dict | None = None, cookie: str = "") -> tuple[int, dict, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body or "{}"), dict(response.headers)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8")
        return error.code, json.loads(body or "{}"), dict(error.headers)


def main() -> None:
    temp = ROOT / ".test-auth-tmp"
    if temp.exists():
        shutil.rmtree(temp)
    temp.mkdir()
    env = os.environ.copy()
    env.update(
        {
            "TINGDIAN_AUTH_MODE": "token",
            "TINGDIAN_ACCESS_TOKEN": TOKEN,
            "TINGDIAN_DATA_DIR": str(temp / "data"),
        }
    )
    process = subprocess.Popen(
        [sys.executable, "server.py", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.time() + 8
        while time.time() < deadline:
            try:
                status, _, _ = request("/api/health")
                if status == 200:
                    break
            except Exception:
                pass
            time.sleep(0.15)
        else:
            raise AssertionError("auth test server did not start")

        status, payload, _ = request("/api/profile")
        assert status == 401 and payload.get("authRequired") is True
        status, payload, _ = request("/api/auth/status")
        assert status == 200 and payload == {"required": True, "authenticated": False}
        status, payload, _ = request("/api/auth/login", "POST", {"token": "wrong"})
        assert status == 401
        status, payload, headers = request("/api/auth/login", "POST", {"token": TOKEN})
        assert status == 200 and payload.get("authenticated") is True
        set_cookie = headers.get("Set-Cookie", "")
        assert "HttpOnly" in set_cookie and "SameSite=Lax" in set_cookie
        session_cookie = set_cookie.split(";", 1)[0]
        status, payload, _ = request("/api/profile", cookie=session_cookie)
        assert status == 200 and "dimensions" in payload
        status, _, _ = request("/api/auth/logout", "POST", {}, cookie=session_cookie)
        assert status == 200
        status, _, _ = request("/api/profile", cookie=session_cookie)
        assert status == 401

        # Verify the browser access gate and cookie-backed login flow.
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                headless=True,
            )
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(BASE, wait_until="networkidle")
            page.wait_for_selector("#authToken")
            page.locator("#authToken").fill("wrong-token")
            page.locator("#authLoginBtn").click()
            page.wait_for_function("document.getElementById('authError').textContent.length > 0")
            page.locator("#authToken").fill(TOKEN)
            page.locator("#authLoginBtn").click()
            page.wait_for_selector(".question-card")
            assert page.locator("#profileBtn").is_visible()
            browser.close()
    finally:
        process.terminate()
        try:
            process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            process.kill()
        shutil.rmtree(temp, ignore_errors=True)

    print("Auth gate test passed: protected APIs, password login, HttpOnly session, and logout.")


if __name__ == "__main__":
    main()
