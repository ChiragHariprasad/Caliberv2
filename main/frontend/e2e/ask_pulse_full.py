"""Phase 11 Playwright scenario (run via ask_pulse_smoke.py --phase 11 / --phase 11off). Deterministic path only: the
backend runs with PULSE_LLM_ENABLED=false, so no model is ever called."""
from __future__ import annotations

from pathlib import Path


def _shot(page, shots: Path, name: str) -> None:
    shots.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(shots / f"phase11_{name}.png"), full_page=True)


def _tab(page, name: str) -> None:
    page.locator("header").get_by_role("button", name=name).first.click()


def _last_turn(page):
    return page.locator(".ask-pulse__thread .ask-turn").last


def _wait_done(page, timeout: int = 30000) -> None:
    page.wait_for_function(
        "() => { const t = [...document.querySelectorAll('.ask-pulse__thread .ask-turn')].pop();"
        " return t && t.dataset.status && t.dataset.status !== 'RUNNING'; }", timeout=timeout)


def phase11(page, checks: list[str], shots: Path, req) -> None:
    _tab(page, "Ask PULSE")
    page.get_by_role("heading", name="Ask PULSE about this race").wait_for(timeout=10000)
    _shot(page, shots, "01_empty_state")
    checks.append("empty state with example questions")

    # turn 1: canned question → badges, per-sentence evidence classes, values table, trace, follow-ups
    page.get_by_role("button", name="Compare Verstappen and Norris pace").click()
    _wait_done(page)
    t1 = _last_turn(page)
    assert t1.get_attribute("data-status") == "COMPLETED", t1.get_attribute("data-status")
    assert t1.locator(".ask-badge--mode-deterministic").count() == 1
    assert t1.locator("[class*='ask-badge--conf-']").count() == 1
    assert t1.locator(".ask-class").count() >= 1, "no per-sentence evidence-class badge"
    assert t1.locator(".ask-table tbody tr").count() >= 1, "no values table"
    trace = t1.locator(".ask-trace").text_content() or ""  # collapsed once finished
    assert "compare_driver_pace" in trace and "VALIDATING" in trace, trace
    assert t1.locator(".ask-followups .ask-pulse__chip").count() >= 1, "no suggested follow-ups"
    checks.append("turn 1: mode + confidence badges, evidence-class badges, values table, plan/tool trace, follow-ups")

    # turn 2: follow-up with carried intent and reference driver
    page.locator("#ask-pulse-input").fill("What about Leclerc?")
    page.locator("#ask-pulse-input").press("Enter")  # keyboard submit
    page.wait_for_function("() => document.querySelectorAll('.ask-pulse__thread .ask-turn').length === 2")
    _wait_done(page)
    t2 = _last_turn(page)
    assert t2.get_attribute("data-status") == "COMPLETED", t2.inner_text()
    text2 = t2.locator(".ask-turn__narrative").inner_text()
    assert "Leclerc" in text2 and "Verstappen" in text2, text2
    checks.append("multi-turn follow-up 'What about Leclerc?' keeps Verstappen and compares with Leclerc")
    _shot(page, shots, "02_conversation")

    # citation → evidence drawer → link back to an authoritative view; Escape closes the drawer
    t2.locator(".ask-cite").first.click()
    drawer = page.locator(".ask-evidence")
    drawer.wait_for(timeout=5000)
    page.locator(".ask-evidence__ref dl").first.wait_for(timeout=10000)
    assert "content_hash" in drawer.inner_text()
    _shot(page, shots, "03_evidence_drawer")
    link = drawer.locator(".ask-evidence__links button").first
    assert link.count() == 1, "no link from the ref to an existing view"
    label = link.inner_text()
    page.keyboard.press("Escape")
    assert page.locator(".ask-evidence").count() == 0
    checks.append("citation opens the evidence drawer (ref fields, content hash); Escape closes it")
    t2.locator(".ask-cite").first.click()
    page.locator(".ask-evidence__links button").first.click()
    page.wait_for_timeout(500)
    assert page.locator(".ask-pulse").is_hidden(), "navigation from the evidence link did not leave Ask PULSE"
    checks.append(f"evidence link '{label}' navigates to the authoritative view")
    _shot(page, shots, "04_evidence_navigation")

    # conversation survives switching views
    _tab(page, "Ask PULSE")
    assert page.locator(".ask-pulse__thread .ask-turn").count() == 2
    checks.append("conversation is kept when switching views")

    # Explain this: an assessment card pins its subject
    _tab(page, "Trackside")
    explain = page.locator(".impact-card .ask-explain").first
    explain.wait_for(timeout=15000)
    explain.click()
    page.wait_for_function("() => document.querySelectorAll('.ask-pulse__thread .ask-turn').length === 3")
    _wait_done(page)
    t3 = _last_turn(page)
    assert t3.locator(".ask-badge--pin").count() == 1 and t3.get_attribute("data-status") in {"COMPLETED", "ABSTAINED"}, t3.inner_text()
    checks.append(f"Explain on an assessment card opens Ask PULSE with a pinned subject ({t3.get_attribute('data-status')})")
    _shot(page, shots, "05_explain_pinned")

    # cancel: the button replaces Ask while a run is in flight and posts /cancel. The SSE stream is held so the UI stays
    # in the running state; the deterministic run itself may finish first (backend cancel is tested in test_analyst_engine).
    page.route("**/api/analyst/executions/*/events", lambda route: page.wait_for_timeout(2500) or route.continue_())
    page.locator("#ask-pulse-input").fill("Give me a race overview")
    page.locator("#ask-pulse-input").press("Enter")
    cancel = page.get_by_role("button", name="Cancel")
    cancel.wait_for(timeout=5000)
    with page.expect_response(lambda r: r.url.endswith("/cancel") and r.request.method == "POST") as resp:
        cancel.click()
    assert resp.value.status == 200, resp.value.status
    _wait_done(page, 60000)
    final = _last_turn(page).get_attribute("data-status")
    assert final in {"CANCELLED", "COMPLETED"}, final
    page.unroute("**/api/analyst/executions/*/events")
    checks.append(f"Cancel shown while running, POST /cancel 200, turn ended {final}")

    # thread list: a second conversation
    page.get_by_role("button", name="+ New conversation").click()
    assert page.locator(".ask-threads__item").count() == 2
    page.get_by_role("heading", name="Ask PULSE about this race").wait_for(timeout=5000)
    checks.append("thread list: new conversation, previous one still listed")

    # Phase 3 calibration rendering in the existing evidence drawer ("Why this?")
    _tab(page, "Trackside")
    page.locator(".impact-card .evidence-trigger-btn").first.click()
    page.get_by_text("n/a — insufficient calibrated evidence").first.wait_for(timeout=5000)
    checks.append("Phase 3 'n/a — insufficient calibrated evidence' rendered for uncalibrated confidence")
    _shot(page, shots, "06_calibration_na")
    page.get_by_role("button", name="Close drawer").click()

    # Phase 1 disposition breakdown
    _tab(page, "Agents & Pipeline")
    bd = page.locator("[data-testid='disposition-breakdown']")
    bd.first.wait_for(timeout=20000)  # the default selected agent (A1) after /agents/metrics loads
    assert "received" in bd.first.inner_text().lower()  # rendered uppercase by CSS
    checks.append("Phase 1 disposition breakdown rendered")
    _shot(page, shots, "07_disposition_breakdown")

    # STALE: the replay run changes, the thread is bound to the old run
    _tab(page, "Ask PULSE")
    page.locator(".ask-threads__item").first.click()
    req("POST", "/replay/reset")
    page.locator("#ask-pulse-input").fill("Show race control flags")
    page.locator("#ask-pulse-input").press("Enter")
    page.locator(".ask-pulse__main > .ask-stale .ask-badge--stale").wait_for(timeout=10000)
    checks.append("thread marked STALE after the replay run changed")
    _shot(page, shots, "08_stale_thread")


def phase11_flag_off(page, checks: list[str], shots: Path) -> None:
    _tab(page, "Ask PULSE")
    msg = page.locator(".ask-pulse__disabled")
    msg.wait_for(timeout=10000)
    assert "PULSE_ANALYST_ENABLED" in msg.inner_text(), msg.inner_text()
    checks.append("flag off: Ask PULSE shows the disabled state with the reason")
    _shot(page, shots, "09_flag_off")
