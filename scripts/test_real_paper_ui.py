from __future__ import annotations

from playwright.sync_api import sync_playwright


URL = "http://127.0.0.1:4173/"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=EDGE, headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(URL, wait_until="networkidle")
        page.wait_for_function("backendOnline && papersCatalog.length >= 2")
        page.locator("#importBtn").click()
        page.wait_for_selector('[data-action="choose-paper"][data-paper-id="cet6-2022-12-set1"]')
        assert "真题收录" in page.locator('[data-action="choose-paper"][data-paper-id="cet6-2022-12-set1"]').locator("..").inner_text()
        page.locator('[data-action="choose-paper"][data-paper-id="cet6-2022-12-set1"]').click()
        page.wait_for_function("state.mode === 'exam' && state.paperId === 'cet6-2022-12-set1' && state.paperData.source_type === 'real'")
        page.wait_for_function("audio.readyState >= 2 && audio.duration > 100")
        assert page.evaluate("state.paperData.question_count") == 25
        assert page.evaluate("state.paperData.groups.length") == 7
        assert page.locator(".exam-question").count() == 25
        assert page.evaluate("state.paperData.groups.every(g => g.sentences.every(s => s.ipa && !s.ipa.includes('将在离线') && s.words?.length > 0))")
        browser.close()
    print("Real CET-6 paper UI test passed: real label, 25 questions, 7 playable groups, and full IPA/timeline.")


if __name__ == "__main__":
    main()
