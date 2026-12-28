"""Track A2 table loads and requests started by a confirmation button."""
from contextlib import contextmanager
from pathlib import Path
from time import monotonic
from urllib.parse import unquote, urlsplit

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from utils.base_pages import A2_LOADER_APPEARANCE_MS, UI_TIMEOUT_MS
from utils.base_pages.angular_page_errors import check_observed_error


_GRID_OBSERVER = Path(__file__).with_name("angular_grid_render.js").read_text(encoding="utf-8")


def resolve_table_response(page, response):
    """Use a verified replacement only on pages with active session recovery."""
    resolve = getattr(page, "_smartup_resolve_table_response", None)
    if resolve is not None and response is not None and response.status == 401:
        return resolve(response)
    return response


def a2_request_paths(page_path: str) -> tuple[str, ...]:
    """Keep the deployment prefix and form intact for both A2 request routes."""
    prefix, marker, form = page_path.partition("/a2/")
    if not marker:
        return (page_path,)
    return (f"{prefix}/b/{form}", f"{prefix}/ka/b/{form}")


def _page_routes(url):
    return tuple((url.netloc, path) for path in a2_request_paths(unquote(url.path)))


class AngularPageRequests:
    def __init__(self, page):
        self.page = page
        self.route = None
        self.latest_table = None
        self.pending = set()
        self.grid_preferences = {}
        self.finished = None
        self.confirmation_routes = ()
        self.confirmed_requests = set()
        page.add_init_script(script=_GRID_OBSERVER)
        page.evaluate(_GRID_OBSERVER)
        page.on("request", self._started)
        page.on("requestfinished", self._finished)
        page.on("requestfailed", self._failed)

    def _started(self, request):
        if request.method != "POST":
            return
        url = urlsplit(request.url)
        path = unquote(url.path)
        if path.endswith("/b/biruni/m:load_user_large_setting"):
            data = request.post_data_json
            code = data.get("setting_code") if isinstance(data, dict) else None
            if isinstance(code, str):
                self.grid_preferences[request] = (url.netloc, code.partition(":")[0])
        if any(url.netloc == host and path.startswith((form + "$", form + ":"))
               for host, form in self.confirmation_routes):
            self.confirmed_requests.add(request)
        path, _, action = path.rpartition(":")
        route = (url.netloc, path)
        if action == "model":
            self.route = route
            self.pending.clear()
            self.finished = None
            self.latest_table = None
        elif route == self.route and action:
            # Tab grids also use names such as form_table or currency_rates.
            # Only a paginated data query can establish fresh grid evidence.
            try:
                data = request.post_data_json
            except (PlaywrightError, ValueError, TypeError):
                data = None
            params = data.get("p") if isinstance(data, dict) else None
            if isinstance(params, dict) and {"column", "filter", "offset", "limit"}.issubset(params):
                self.latest_table = request
                self.pending.add(request)
            elif action.startswith("table"):
                self.latest_table = None
                self.pending.add(request)

    def _finished(self, request):
        self.grid_preferences.pop(request, None)
        self.confirmed_requests.discard(request)
        if request in self.pending:
            self.pending.discard(request)
            self.finished = request

    def grid_result_rendered(self, grid):
        request = self.latest_table
        url = urlsplit(self.page.url)
        if request is None or self.route not in _page_routes(url):
            return False
        if request in self.pending and grid.evaluate(
            "grid => grid.closest('main')?.querySelectorAll('smt-data-table, smt-table:not(smt-data-table smt-table)').length === 1"
        ):
            # A previous row can remain clickable while the new body downloads.
            self._wait_for_requests(self.pending, UI_TIMEOUT_MS, "A2 jadval so‘rovi")
        if request is not self.finished or self.pending:
            return False
        response = request.response()
        if not response or not response.ok:
            return False
        rendered = grid.evaluate("(grid, timing) => window.__smartupGridRendered?.(grid, timing) === true",
                                 {"url": request.url, "startTime": request.timing["startTime"]})
        # Protocol events are dispatched during the DOM read as well.
        return rendered and request is self.latest_table and not self.pending

    def wait_for_pending_lookup(self, route, timeout):
        # Completing an earlier default-value lookup can reset an edited field.
        def loading():
            return any(unquote(urlsplit(req.url).path).endswith(route) for req in self.pending)

        self._wait_while(loading, timeout, "A2 lookup")

    def wait_for_initial_table(self, timeout):
        url = urlsplit(self.page.url)
        if not unquote(url.path).endswith("_list") or self.route not in _page_routes(url):
            return
        if self.finished is not None and not self.pending:
            return

        def table_finished(request):
            return request is self.finished and not self.pending

        start = monotonic()
        try:
            self.page.wait_for_event("requestfinished", predicate=table_finished,
                                     timeout=min(timeout, A2_LOADER_APPEARANCE_MS))
        except PlaywrightTimeoutError:
            # Client-side tables do not send a table query at all. Once a
            # real request has begun, give it the remaining UI timeout.
            if self.pending:
                remaining = max(1, timeout - (monotonic() - start) * 1000)
                self.page.wait_for_event("requestfinished", predicate=table_finished, timeout=remaining)

    def wait_for_grid_settings(self, timeout):
        # Late hydration can replace columns just selected in the settings dialog.
        url = urlsplit(self.page.url)
        # Preferences use the form alone, without the deployment or A2 prefix.
        path = unquote(url.path)
        _, marker, form = path.partition("/a2/")
        route = (url.netloc, "/" + form if marker else path)
        self.wait_for_initial_table(timeout)
        self._wait_while(lambda: route in self.grid_preferences.values(), timeout, "A2 jadval sozlamalari")

    def _failed(self, request):
        self.grid_preferences.pop(request, None)
        self.pending.discard(request)
        self.confirmed_requests.discard(request)

    @contextmanager
    def confirming(self):
        url = urlsplit(self.page.url)
        self.confirmation_routes = _page_routes(url)
        try:
            yield
        finally:
            self.confirmation_routes = ()

    def wait_for_confirmation(self, timeout):
        # The dialog can disappear while its POST is still processing on the
        # same URL. Return immediately for purely client-side confirmations.
        self._wait_for_requests(self.confirmed_requests, timeout, "A2 tasdiqlash so‘rovi")

    def _wait_for_requests(self, pending, timeout, description):
        self._wait_while(lambda: bool(pending), timeout, description)

    def _wait_while(self, loading, timeout, description):
        deadline = monotonic() + timeout / 1000 if timeout else None
        while loading():
            remaining = (deadline - monotonic()) * 1000 if deadline is not None else None
            if remaining is not None and remaining <= 0:
                raise AssertionError(f"{description} belgilangan vaqtda tugamadi")
            try:
                # A cancelled request emits requestfailed instead of
                # requestfinished. Recheck the set in that case as well.
                self.page.wait_for_event("requestfinished", predicate=lambda _: not loading(),
                                         timeout=250 if remaining is None else min(remaining, 250))
            except PlaywrightTimeoutError:
                check_observed_error(self.page)
