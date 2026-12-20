from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
import time

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".tmp"
OUT.mkdir(exist_ok=True)
RECAPS = ROOT / "data" / "recaps.json"
RECAPS.write_text("[]", encoding="utf-8")
EVENTS = ROOT / "data" / "events.jsonl"
EVENTS.write_text("", encoding="utf-8")
REVIEW_CARDS = ROOT / "data" / "review_cards.json"
REVIEW_CARDS.write_text("[]", encoding="utf-8")
PLANS = ROOT / "data" / "plans.json"
PLANS.write_text("{}\n", encoding="utf-8")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
URL = "http://127.0.0.1:4173/"


def main() -> None:
    errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE, headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        page.add_init_script("localStorage.setItem('baseline_prompt_dismissed', '1')")
        page.goto(URL, wait_until="networkidle")
        page.wait_for_selector(".question-card")
        page.wait_for_function("backendOnline && materialsCatalog.length >= 17 && papersCatalog.length >= 1")
        assert page.locator(".question-card").count() == 3
        assert page.locator(".step-btn").count() == 6
        assert page.locator(".step-btn.locked").count() == 0
        page.screenshot(path=str(OUT / "01-step1.png"), full_page=True)

        # All six modules can be entered directly without completing prior steps.
        page.locator('[data-action="go-step"][data-step="4"]').click()
        page.wait_for_function("state.step === 4")
        assert page.locator('.right-panel [data-action="next-from-step4"]').is_enabled()
        page.locator('[data-action="go-step"][data-step="5"]').click()
        page.wait_for_function("state.step === 5")
        page.locator('[data-action="play-recall"]').first.click()
        page.wait_for_function("!audio.paused")
        page.evaluate("audio.pause()")
        page.locator('[data-action="go-step"][data-step="1"]').click()
        page.wait_for_function("state.step === 1")

        # Paper library: one mock CET-4 paper and one real CET-6 paper.
        page.locator('#importBtn').click()
        page.wait_for_selector('.paper-card')
        assert page.locator('.paper-card').count() == 2
        assert page.evaluate("papersCatalog.some(p => p.source_type === 'real' && p.question_count === 25)")
        page.screenshot(path=str(OUT / "01b-library.png"), full_page=True)
        page.locator('[data-action="set-library-filter"][data-filter="CET6"]').click()
        page.wait_for_function("document.querySelectorAll('.paper-card').length === 1")
        assert "真题收录" in page.locator('.paper-card').inner_text()
        page.locator('[data-action="set-library-filter"][data-filter="all"]').click()
        page.wait_for_function("document.querySelectorAll('.paper-card').length === 2")
        page.locator('[data-action="choose-paper"][data-paper-id="cet4-2025-12-set1"]').click()
        page.wait_for_function("state.mode === 'exam' && state.paperId === 'cet4-2025-12-set1' && state.paperData.groups.length === 8")
        page.wait_for_function("audio.readyState >= 2")
        assert page.evaluate("state.paperData.groups.every(g => g.sentences.every(s => s.ipa && !s.ipa.includes('将在离线') && s.words?.length > 0))")
        assert page.locator(".exam-question").count() == 25
        assert page.locator(".answer-grid button").count() == 25
        assert page.evaluate("getExamFlatQuestions()[0].question.points") == 7.1
        assert page.evaluate("getExamFlatQuestions()[16].question.points") == 14.2
        page.screenshot(path=str(OUT / "01c-exam-ready.png"), full_page=True)

        page.locator('[data-group-index="0"][data-question-index="0"][data-option="0"]').click()
        page.locator('[data-group-index="0"][data-question-index="1"][data-option="2"]').click()
        assert page.evaluate("Object.keys(state.examAnswers).length") == 2
        page.locator('[data-action="exam-start"]').first.click()
        page.wait_for_function("state.examStarted && !audio.paused")
        for group_index in range(8):
            page.wait_for_function(f"state.examCurrentGroup === {group_index} && !audio.paused", timeout=5000)
            page.evaluate("audio.currentTime = Math.max(0, state.duration - 0.09)")
            page.wait_for_function(f"state.examGroupHeard.has({group_index})", timeout=5000)
        page.wait_for_function("state.examAudioFinished", timeout=5000)
        page.evaluate("getExamFlatQuestions().forEach(item => { state.examAnswers[item.key] = item.question.answer }); renderAll({preserveScroll: true})")
        page.locator('[data-action="exam-submit"]').first.click()
        page.wait_for_function("state.examSubmitted")
        result = page.evaluate("calculateExamResult()")
        assert result["correct"] == 25
        assert abs(result["score"] - 248.5) < 0.15
        page.screenshot(path=str(OUT / "01d-exam-result.png"), full_page=True)

        page.locator('#modeSwitch [data-mode="practice"]').click()
        page.wait_for_function("state.mode === 'practice'")
        assert page.locator(".step-btn").count() == 6

        # Return to the single material library and select the original demo.
        page.locator('#importBtn').click()
        page.wait_for_selector('[data-action="set-library-tab"]')
        page.locator('[data-action="set-library-tab"][data-tab="materials"]').click()
        page.wait_for_selector('.material-card')
        assert page.locator('.material-card').count() >= 9
        assert "仿真练习" in page.locator('[data-action="choose-material"][data-material-id="campus-service"]').locator("..").inner_text()
        page.locator('[data-action="set-library-filter"][data-filter="IELTS"]').click()
        page.wait_for_function("document.querySelectorAll('.material-card').length === 1")
        assert "Library Membership" in page.locator('.material-card').inner_text()
        page.locator('[data-action="set-library-filter"][data-filter="CET6"]').click()
        page.wait_for_function("document.querySelectorAll('.material-card').length === 2")
        page.locator('[data-action="set-library-filter"][data-filter="all"]').click()
        page.wait_for_selector('[data-action="choose-material"][data-material-id="museum-night-tour"]')
        page.locator('[data-action="choose-material"][data-material-id="museum-night-tour"]').click()
        page.wait_for_function("state.materialId === 'museum-night-tour' && state.sentences.length === 4")
        page.wait_for_function("audio.readyState >= 2")
        assert page.evaluate("state.sentences.every(s => s.words?.length > 0 && s.words.every(w => w.source !== 'estimated' && w.alignment_provider === 'faster-whisper-word'))")

        # Run all six abilities on one newly built material and miss Q2 intentionally.
        page.locator('[data-question="museum-night-tour-q1"][data-option="1"]').click()
        page.locator('[data-question="museum-night-tour-q2"][data-option="0"]').click()
        page.locator('[data-question="museum-night-tour-q3"][data-option="1"]').click()
        page.locator('[data-action="grade-next"]').click()
        page.wait_for_selector('.right-panel [data-action="next-from-step2"]')
        assert page.evaluate("state.stuck.size") == 1
        page.wait_for_function("state.diagnoses['museum-night-tour:museum-night-tour-q2']?.status === 'ready'")
        assert page.locator(".diagnosis-inline.ready").count() >= 1
        assert page.evaluate("state.diagnoses['museum-night-tour:museum-night-tour-q2'].primary.dimension") is not None
        diagnosis_badge = page.locator(".diagnosis-inline.ready .evidence-badge").first.inner_text()
        assert "%" not in diagnosis_badge and "证据强度" in diagnosis_badge
        diagnosis_text = page.locator(".diagnosis-inline.ready").first.inner_text()
        assert "本地规则引擎" in diagnosis_text and "%" not in diagnosis_text
        assert "声学证据" in diagnosis_text and ("弱读成" in diagnosis_text or "停顿" in diagnosis_text)
        assert page.evaluate("state.diagnoses['museum-night-tour:museum-night-tour-q2']?.acousticEvidence?.aligned === true")
        page.locator('.diagnosis-inline.ready .diagnosis-feedback [data-result="accurate"]').first.click()
        page.wait_for_function("state.diagnoses['museum-night-tour:museum-night-tour-q2']?.feedback === 'accurate'")
        # A manually marked stuck point receives its own sentence-level diagnosis.
        page.locator('.right-panel .stuck-row').nth(0).locator('[data-action="toggle-stuck"]').click()
        page.wait_for_function("state.sentenceDiagnoses[0]?.status === 'ready'")
        assert page.evaluate("state.sentenceDiagnoses[0].primary.dimension === 'phonetic'")
        page.locator('.right-panel .stuck-row').nth(0).locator('[data-action="toggle-stuck"]').click()
        assert page.evaluate("state.stuck.size") == 1
        page.screenshot(path=str(OUT / "02-step2.png"), full_page=True)

        page.locator('.right-panel [data-action="next-from-step2"]').click()
        page.wait_for_selector(".annotation-card")
        page.locator('.sentence-row[data-sentence="1"]').click()
        page.wait_for_function("state.currentSentence === 1")
        assert page.locator(".sentence-row .liaison-marker").count() >= 3
        page.locator('.sentence-row.active .liaison-marker').first.click()
        assert page.locator(".annotation-card.active").count() == 1
        page.screenshot(path=str(OUT / "03-step3.png"), full_page=True)

        # Mark a vocabulary word and verify it enters the contextual wordbook.
        page.locator('.right-panel [data-action="add-word"]').first.click()
        assert page.evaluate("state.wordbook.length") == 2

        page.locator('[data-action="next-from-step3"]').click()
        page.wait_for_selector('.right-panel [data-action="next-from-step4"]')
        assert page.evaluate("state.speed") == 0.75
        practice_index = page.evaluate("state.currentSentence")

        # Exercise real playback near the end of the sentence for three loop stages.
        page.wait_for_timeout(180)
        for expected_slow, expected_speed, expected_normal in [(1, 0.75, 0), (2, 1.0, 0), (2, 1.0, 1)]:
            page.evaluate("audio.pause()")
            page.wait_for_timeout(80)
            page.evaluate("audio.currentTime = getSentence().end - 0.12")
            page.wait_for_timeout(40)
            page.locator('#playButton').click()
            page.wait_for_function(f"state.practice[state.currentSentence].slow === {expected_slow} && state.practice[state.currentSentence].normal === {expected_normal} && Math.abs(state.speed - {expected_speed}) < 0.001", timeout=4000)
            page.evaluate("audio.pause()")
            time.sleep(0.1)

        assert page.evaluate("state.trained.has(state.currentSentence)")
        page.screenshot(path=str(OUT / "04-step4.png"), full_page=True)
        page.locator('.right-panel [data-action="next-from-step4"]').click()
        page.wait_for_selector('[data-action="finish-session"]')

        page.locator('[data-action="play-recall"]').first.click()
        time.sleep(0.2)
        page.evaluate("audio.currentTime = getSentence().end - 0.12")
        page.wait_for_function(f"state.listened.has({practice_index})", timeout=4000)
        page.screenshot(path=str(OUT / "05-step5.png"), full_page=True)

        page.locator('[data-action="finish-session"]').click()
        page.wait_for_selector(".recap-hero")
        assert page.locator(".recap-stat").count() == 4
        page.wait_for_function("fetch('/api/recaps').then(r => r.json()).then(d => d.recaps.length >= 1)")
        page.screenshot(path=str(OUT / "06-recap.png"), full_page=True)

        # Dynamic six-dimension profile, recommendations, and spaced-review cards.
        page.wait_for_function("fetch('/api/profile').then(r => r.json()).then(p => p.review.due >= 1)")
        page.wait_for_function("fetch('/api/evaluation').then(r => r.json()).then(e => e.judged >= 1)", timeout=8000)
        diagnosis_events = []
        event_deadline = time.time() + 3
        while time.time() < event_deadline:
            diagnosis_events = [
                item for item in (
                    json.loads(line) for line in EVENTS.read_text(encoding="utf-8").splitlines() if line.strip()
                )
                if item.get("type") == "diagnosis"
            ]
            if diagnosis_events:
                break
            time.sleep(0.1)
        assert diagnosis_events, "expected diagnosis events in events.jsonl"
        assert all("providerUsed" in item and "fallback" in item for item in diagnosis_events)
        assert any(item["providerUsed"] == "rules" and item["fallback"] is False for item in diagnosis_events)
        page.locator('#profileBtn').click()
        page.wait_for_selector('.profile-dimension')
        assert page.locator('.profile-dimension').count() == 6
        assert page.locator('.profile-recommendation').count() >= 1
        assert page.locator('.review-queue-card').count() >= 1
        assert page.locator('.today-plan-card').count() == 1
        assert page.locator('.today-task').count() == 3
        assert page.locator('.today-task-reason').count() == 3
        assert "基础期" in page.locator('.today-plan-stage').inner_text()
        assert "计划来源" in page.locator('.today-plan-stage').inner_text()
        assert page.locator('.next-day-focus').count() == 1
        assert "规则诊断" in page.locator('.next-day-focus').inner_text()
        assert page.locator('.next-day-task').count() == 1
        assert page.locator('.next-day-task').get_attribute('data-kind') == 'targeted_practice'
        first_profile = page.evaluate("fetch('/api/profile', {cache: 'no-store'}).then(r => r.json())")
        first_next_day = first_profile["planning"]["nextDay"]
        first_code = first_next_day["diagnosisCode"]
        assert first_code and first_code == first_next_day["task"]["targetErrorCode"]
        first_target_material = first_next_day["task"]["materialId"]
        assert first_target_material and first_target_material != "museum-night-tour"
        assert page.locator('.assessment-progress-card').count() == 1
        assert len(page.locator('.streak-badge').inner_text().strip()) > 0
        assert "本地规则引擎" in page.locator('.provider-pill').first.inner_text()
        assert "诊断准确率实测" in page.locator('.profile-evaluation').inner_text()
        assert "100%" in page.locator('.profile-evaluation').inner_text()
        page.wait_for_timeout(250)
        page.screenshot(path=str(OUT / "06b-profile.png"), full_page=True)
        page.locator('.review-queue-card [data-action="review-mark"][data-result="know"]').first.click()
        page.wait_for_function("fetch('/api/profile').then(r => r.json()).then(p => p.review.due === 0)", timeout=8000)
        page.locator('.modal-close').click()

        # W2: a different diagnosis changes tomorrow's focus while today's decided plan stays stable.
        updated_profile = page.evaluate("""async () => {
          await fetch('/api/events', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
              type: 'diagnosis',
              materialId: 'museum-night-tour',
              groupId: 'museum-night-tour',
              questionId: 'museum-night-tour-q3',
              questionNumber: 3,
              dimension: 'number',
              code: 'number_confusion',
              providerUsed: 'rules',
              fallback: true,
              label: '数字信息 · 时间/频率混淆',
              reason: '时间数字混淆'
            })
          });
          return fetch('/api/profile', {cache: 'no-store'}).then(r => r.json());
        }""")
        second_next_day = updated_profile["planning"]["nextDay"]
        assert second_next_day["diagnosisCode"] == "number_confusion"
        assert second_next_day["task"]["targetErrorCode"] == "number_confusion"
        assert second_next_day["task"]["materialId"] != first_target_material
        assert len(updated_profile["today_plan"]) == 3
        page.locator('#profileBtn').click()
        page.wait_for_selector('.next-day-focus')
        assert "数字信息" in page.locator('.next-day-focus').inner_text()
        assert "规则回退诊断" in page.locator('.next-day-focus').inner_text()
        page.locator('.modal-close').click()

        with page.expect_download(timeout=5000) as download_info:
            page.locator('.right-panel [data-action="export-recap"]').first.click()
        download = download_info.value
        assert download.suggested_filename.endswith(".png")

        page.locator('#wordbookBtn').click()
        page.wait_for_selector('.word-entry')
        assert page.locator('.word-entry').count() == 2
        page.wait_for_timeout(250)
        page.screenshot(path=str(OUT / "07-wordbook.png"), full_page=True)
        page.locator('.modal-close').click()

        # Clicking the adaptive daily-plan task jumps to the recommended material and training step.
        page.locator('#profileBtn').click()
        page.wait_for_selector('.today-task')
        adaptive_action = page.evaluate("""() => {
          const button = document.querySelector('.today-task[data-kind="targeted_practice"]');
          return button ? {step: Number(button.dataset.step), material: button.dataset.materialId} : null;
        }""")
        assert adaptive_action and adaptive_action["material"] == "cet4-news-1"
        page.locator('.today-task[data-kind="targeted_practice"]').click()
        page.wait_for_function("arg => state.step === arg.step && state.materialId === arg.material", arg=adaptive_action)
        assert page.locator('.modal-backdrop').count() == 0

        # Module A planning Agent: settings persist and pre-exam keeps review cards within 10 minutes.
        page.locator('#profileBtn').click()
        page.wait_for_selector('.today-task')
        page.locator('.today-plan-actions [data-action="edit-plan-settings"]').click()
        page.wait_for_selector('#examDateInput')
        pre_exam_date = (date.today() + timedelta(days=2)).isoformat()
        page.locator('#examDateInput').fill(pre_exam_date)
        page.locator('#dailyMinutesInput').fill("25")
        page.locator('[data-action="save-plan-settings"]').click()
        page.wait_for_function("document.querySelector('.today-plan-stage')?.innerText.includes('考前')")
        assert page.locator('.today-task').count() == 1
        assert page.locator('.today-task').first.get_attribute('data-kind') == 'review_card'
        assert "10 MIN" in page.locator('.today-plan-head .today-plan-kicker').inner_text()
        pre_exam_profile = page.evaluate("fetch('/api/profile', {cache: 'no-store'}).then(r => r.json())")
        assert pre_exam_profile["planning"]["stage"] == "pre_exam"
        assert pre_exam_profile["daily_goal"]["minutes"] == 10
        assert pre_exam_profile["daily_goal"]["questions"] == 0
        assert pre_exam_profile["today_plan"] and all(
            item["kind"] == "review_card" and item.get("reason")
            for item in pre_exam_profile["today_plan"]
        )
        assert sum(item["estimatedMinutes"] for item in pre_exam_profile["today_plan"]) <= 10
        plan_record = page.evaluate("fetch('/api/plan', {cache: 'no-store'}).then(r => r.json())").get("plan")
        assert plan_record["examDate"] == pre_exam_date and plan_record["dailyMinutes"] == 25
        assert plan_record["current"]["stage"] == "pre_exam"
        assert 1 <= len(plan_record["snapshots"]) <= 14

        page.locator('.today-plan-actions [data-action="edit-plan-settings"]').click()
        page.wait_for_selector('#examDateInput')
        page.locator('#examDateInput').fill((date.today() + timedelta(days=30)).isoformat())
        page.locator('#dailyMinutesInput').fill("15")
        page.locator('[data-action="save-plan-settings"]').click()
        page.wait_for_function("document.querySelector('.today-plan-stage')?.innerText.includes('基础期')")
        assert page.locator('.today-task').count() == 3
        restored_profile = page.evaluate("fetch('/api/profile', {cache: 'no-store'}).then(r => r.json())")
        assert any(
            item["kind"] == "targeted_practice" and item.get("targetErrorCode") == "number_confusion"
            for item in restored_profile["today_plan"]
        )
        page.locator('.modal-close').click()

        # Audio-only upload: no transcript and no questions; backend transcribes, generates and QA-checks.
        page.locator('#importBtn').click()
        page.wait_for_selector('[data-action="open-import-modal"]')
        page.locator('[data-action="open-import-modal"]').first.click()
        page.locator('#materialTitle').fill("Smoke Test Upload")
        page.locator('#audioFile').set_input_files(str(ROOT / "assets" / "demo-listening.wav"))
        assert page.locator('#transcriptText').input_value() == ""
        page.locator('[data-action="import-submit"]').click()
        page.wait_for_function("state.material === 'upload' && state.materialId?.startsWith('upload-')")
        page.wait_for_function("state.processing?.status === 'ready'", timeout=45000)
        page.wait_for_function("audio.readyState >= 2")
        assert page.evaluate("state.sentences.length >= 2 && state.sentences.every(item => !item.placeholder && item.text.trim().length > 0)")
        assert page.evaluate("state.processing.stages.transcription?.status === 'ready'")
        assert page.evaluate("state.processing.stages.transcription?.provider === 'faster-whisper-transcribe'")
        assert page.evaluate("state.processing.stages.alignment?.provider === 'faster-whisper-word'")
        assert page.evaluate("state.processing.stages.quality_check?.status === 'passed'")
        assert page.evaluate("state.processing.stages.quality_check?.valid_count >= 3")
        generated_count = page.evaluate("state.questions.length")
        assert 3 <= generated_count <= 5, f"expected 3-5 auto-generated questions, got {generated_count}"
        assert page.evaluate("state.processing.stages.question_generation.provider === 'rules'")
        assert page.evaluate("state.questions.every(q => q.options.length === 4 && q.answer >= 0 && q.answer <= 3 && q.evidence >= 0 && q.explanation)")
        assert page.evaluate("state.questions.every(q => ['llm', 'rules'].includes(q.generation_provider))")
        assert page.evaluate("state.words.length") >= 40
        assert page.evaluate("state.sentences.every(item => item.words?.length > 0)")
        assert page.evaluate("!state.sentences[0].ipa.includes('将在离线')")
        assert page.evaluate("state.questions[0].enrichment_provider === 'rules'")
        assert page.evaluate("state.questions[0].traps?.length > 0")
        upload_id = page.evaluate("state.materialId")
        assert upload_id.startswith("upload-")
        upload_status = page.evaluate("fetch('/api/materials/' + state.materialId + '/audio', {headers: {Range: 'bytes=0-199'}}).then(r => r.status)")
        assert upload_status == 206
        page.screenshot(path=str(OUT / "08-imported.png"), full_page=True)

        # Word timestamps and manual sentence-boundary correction.
        page.locator('[data-action="go-step"][data-step="3"]').click()
        page.wait_for_selector('[data-action="edit-sentence-boundary"]')
        original_end = page.evaluate("getSentence().end")
        page.locator('[data-action="edit-sentence-boundary"]').first.click()
        page.locator('#boundaryStart').fill("0.2")
        page.locator('#boundaryEnd').fill(str(max(0.5, original_end - 0.2)))
        page.locator('[data-action="save-boundary"]').click()
        page.wait_for_function("state.processing?.stages?.manual_boundary?.status === 'ready'")
        assert page.evaluate("Math.abs(state.sentences[0].start - 0.2) < 0.02")
        page.screenshot(path=str(OUT / "08b-boundary-edited.png"), full_page=True)

        delete_result = page.evaluate("fetch('/api/materials/' + state.materialId, {method: 'DELETE'}).then(r => r.json())")
        assert delete_result.get("deleted") is True

        mobile = browser.new_page(viewport={"width": 390, "height": 844})
        mobile.add_init_script("localStorage.setItem('baseline_prompt_dismissed', '1')")
        mobile.goto(URL, wait_until="networkidle")
        mobile.wait_for_selector(".question-card")
        overflow = mobile.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        assert overflow <= 1, f"Mobile horizontal overflow: {overflow}px"
        mobile.screenshot(path=str(OUT / "09-mobile.png"), full_page=True)
        mobile.close()
        browser.close()

    if errors:
        raise AssertionError("Browser errors:\n" + "\n".join(errors))
    RECAPS.write_text("[]", encoding="utf-8")
    EVENTS.write_text("", encoding="utf-8")
    REVIEW_CARDS.write_text("[]", encoding="utf-8")
    PLANS.write_text("{}\n", encoding="utf-8")
    print("Smoke test passed: event tracking, diagnosis, profile, planning Agent, spaced review, 25-question exam, audio-only content supply and free practice.")


if __name__ == "__main__":
    main()
