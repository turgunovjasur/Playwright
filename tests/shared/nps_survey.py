from typing import Literal

import allure
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError, expect

from utils.base_pages import UI_TIMEOUT_MS


def handle_nps_survey(page: Page, *, action: Literal["submit_10", "close"]) -> None:
    """Setup waits for the optional survey; the business runner closes it whenever it appears."""
    survey = page.get_by_role("dialog").filter(
        has=page.get_by_role("heading", name="NPS Survey", exact=True)
    )
    if action == "close":
        @allure.step("NPS Survey oynasini Закрыть tugmasi bilan yopish")
        def close_dialog(dialog):
            dialog.get_by_role("button", name="Закрыть", exact=True).click(timeout=UI_TIMEOUT_MS)
            expect(dialog).to_be_hidden(timeout=UI_TIMEOUT_MS)

        page.remove_locator_handler(survey)
        page.add_locator_handler(survey, close_dialog)
        return

    if action != "submit_10":
        raise ValueError(f"Noma’lum NPS Survey amali: {action!r}")

    try:
        survey.wait_for(state="visible", timeout=UI_TIMEOUT_MS)
    except PlaywrightTimeoutError:
        return

    with allure.step("NPS Survey uchun 10 ball berib yuborish"):
        survey.get_by_role("button", name="10", exact=True).click(timeout=UI_TIMEOUT_MS)
        survey.get_by_role("button", name="Отправить", exact=True).click(timeout=UI_TIMEOUT_MS)
        expect(survey).to_be_hidden(timeout=UI_TIMEOUT_MS)
