from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from seed_demo_learning import seed


URL = "http://127.0.0.1:4173/"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def main() -> None:
    seed("learner-demo", force=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=EDGE, headless=True)

        demo = browser.new_page(viewport={"width": 1440, "height": 900})
        demo.goto(f"{URL}?learner=learner-demo", wait_until="networkidle")
        demo.wait_for_function("document.cookie.includes('tingdian_learner=learner-demo')")
        demo.locator("#profileBtn").click()
        demo.wait_for_selector(".assessment-progress-card.completed")
        progress_text = demo.locator(".assessment-progress-card").inner_text()
        assert "2/5 → 4/5" in progress_text and "提升" in progress_text
        demo.close()

        fresh = browser.new_page(viewport={"width": 1440, "height": 900})
        fresh.goto(URL, wait_until="networkidle")
        fresh.wait_for_selector('[data-action="start-assessment"][data-phase="pre"]', timeout=6000)
        fresh.locator('[data-action="start-assessment"][data-phase="pre"]').click()
        fresh.wait_for_function("state.assessment?.active && state.assessment.items.length === 5")
        assert fresh.locator(".assessment-question").count() == 5
        keys = fresh.evaluate("state.assessment.items.map(item => item.key)")
        for key in keys:
            fresh.locator(f'[data-action="assessment-answer"][data-key="{key}"][data-option="0"]').click()
        fresh.locator('[data-action="assessment-submit"]').click()
        fresh.wait_for_function("state.assessment.submitted")
        assert "/ 5" in fresh.locator(".assessment-result-card").inner_text()
        profile = fresh.evaluate("fetch('/api/profile').then(r => r.json())")
        assert profile["progress"]["pre"] is not None
        assert profile["progress"]["post"] is None
        assert profile["progress"]["postDue"] is False
        assert profile["progress"]["daysUntilPost"] >= 13
        fresh.close()
        browser.close()
    print("Assessment UI test passed: first-visit baseline, assessment event persistence, and 14-day comparison card.")


if __name__ == "__main__":
    main()
