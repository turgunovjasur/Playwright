"""Named pages owned by one test attempt and its browser context."""
from contextlib import ExitStack, contextmanager, nullcontext
from functools import wraps

from playwright.sync_api import expect


class NamedTabs:
    def __init__(self, stack: ExitStack, open_page):
        self.stack = stack
        self.open_page = open_page
        self.pages = {}
        self.failed_page = None

    @contextmanager
    def use(self, name):
        page = self.pages.get(name)
        if page is None:
            page = self.stack.enter_context(self.open_page())
            self.pages[name] = page
        try:
            yield page
        except Exception:
            self.failed_page = page
            raise


def named_tab(page, name):
    tabs = getattr(page, "_named_tabs", None)
    return tabs.use(name) if tabs is not None else nullcontext(page)


def reload_read_only_page(page, expected_url):
    """Reload only a caller-verified read-only route in this tab."""
    expect(page).to_have_url(expected_url)
    expect(page.locator('[role="dialog"]:visible, [role="menu"]:visible, form.ng-dirty:visible')).to_have_count(0)
    page.reload(wait_until="domcontentloaded")
    expect(page).to_have_url(expected_url)


def in_named_tab(name):
    """Route a page-first flow to a named tab when the attempt provides them."""
    def decorate(flow):
        @wraps(flow)
        def run(page, *args, **kwargs):
            with named_tab(page, name) as target:
                return flow(target, *args, **kwargs)
        return run
    return decorate
