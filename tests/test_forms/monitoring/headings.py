"""Safe heading readers for both checks and diagnostic snapshots."""

from playwright.sync_api import Error as PlaywrightError

from tests.test_forms.monitoring.checks.core import clean_text


def safe_document_title(page):
    try:
        return clean_text(page.title())
    except (PlaywrightError, AttributeError, TypeError):
        return ""


def safe_visible_headings(page):
    try:
        headings = (
            page.get_by_role("heading")
            .filter(visible=True)
            .all_inner_texts()
        )
    except (PlaywrightError, AttributeError, TypeError):
        return []
    return [clean_text(heading) for heading in headings if clean_text(heading)]
