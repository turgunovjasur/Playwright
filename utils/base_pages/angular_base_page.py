import re
from contextlib import nullcontext
from time import monotonic
from urllib.parse import unquote, urlsplit, urlunsplit

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from utils.base_pages.grid_headers import grid_headers
from utils.base_pages import A2_LOADER_APPEARANCE_MS, UI_TIMEOUT_MS
from utils.date_utils import format_date, resolve_date
from utils.helper_utils import first_non_admin_filial, label_pattern
from utils.base_pages.page_diagnostics import expectation_gate, report_page_expectation
from utils.base_pages.page_errors import expect_no_application_error, load_a2_document
from utils.base_pages.angular_requests import AngularPageRequests, a2_request_paths
from utils.base_pages.angular_page_errors import ERROR_MARKER, angular_action, check_observed_error, watch_errors
from utils.base_pages.page_values import expect_text_or_readonly_value
from utils.report_context import record_filial


_UNSET = object()
_MODEL_LOAD_ERROR = "main app-page-model-load-error [role='alert']"


def _whitespace_agnostic_pattern(value, *, exact=False):
    if isinstance(value, re.Pattern):
        return value
    normalized = re.sub(r"\s+", "", str(value))
    body = r"\s*".join(re.escape(char) for char in normalized)
    return re.compile(rf"^\s*{body}\s*$" if exact else body)


def _lookup_query_finished(request, query, key_field):
    """Match a lookup query while retaining field-specific business filters."""
    if request.method != "POST" or not request.post_data:
        return False
    try:
        payload = request.post_data_json
    except (ValueError, TypeError):
        return False
    if not isinstance(payload, dict) or not isinstance(payload.get("p"), dict):
        return False
    params = payload["p"]
    if key_field not in params.get("column", []):
        return False
    data = payload.get("d")
    # Custom lookups (for example, cashin clients) send the query separately.
    if isinstance(data, dict) and "search_value" in data:
        return data["search_value"] == query
    filters = [params.get("filter", [])]
    search_values = []
    while filters:
        condition = filters.pop()
        if not isinstance(condition, list):
            continue
        if len(condition) == 3 and condition[1] == "esearch":
            search_values.append(condition[2])
        else:
            filters.extend(condition)
    escaped_query = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped_query}%" in search_values if query else not search_values


def _expect_lookup_query(page, query, key_field, *, timeout):
    return page.expect_event(
        "requestfinished",
        predicate=lambda request: _lookup_query_finished(request, query, key_field),
        timeout=timeout,
    )


def _wait_for_select_loading(select, dropdown, timeout):
    # The Order client lookup shows its loading message in the overlay,
    # while other selects can show a loader icon on the field itself.
    icon = select.locator('smt-icon[key="loader"]')
    message = dropdown.locator("p:not(li p)").filter(has_text=re.compile(r"^\s*Ищем результаты\s*$"))
    expect(icon.or_(message).filter(visible=True)).to_have_count(0, timeout=timeout)


class AngularBasePage:
    """Smartup A2 yangi Angular formalarining umumiy UI primitivlari.

    Bu class ``smt-*`` komponentlari, CDK overlay va A2 shell uchun yozilgan.
    Eski AngularJS/Biruni formalarida ``utils.base_pages.base_page.BasePage`` ishlatiladi.
    Public parametrlar, assertion va return kontraktlari BasePage bilan teng;
    locator va komponent bilan ishlash implementatsiyasi A2 uchun alohida.
    """

    def __init__(self, page):
        self.page = page
        if not hasattr(page, "_smartup_page_requests"):
            page._smartup_page_requests = AngularPageRequests(page)

    def _validate_options(self, method, **options):
        """Public helper flag/index/timeout kontrakti; ikkala page'da bir xil."""
        for name, value in options.items():
            if value is _UNSET:
                continue
            if name in {"index", "row_index"}:
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError(f"{method}(): {name} manfiy bo'lmagan int bo'lishi kerak")
            elif name in {"timeout", "delay"}:
                if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                    raise ValueError(f"{method}(): {name} manfiy bo'lmagan son bo'lishi kerak")
            elif not isinstance(value, bool):
                raise TypeError(f"{method}(): {name} bool bo'lishi kerak")

    # ------------------------------------------------------------------------------------------------------------------

    @staticmethod
    def date(value="today", *, days=0, date_format="%d.%m.%Y"):
        return format_date(value, days=days, date_format=date_format)

    # ------------------------------------------------------------------------------------------------------------------

    def _resolve_root(self, root):
        if root is None:
            return self.page
        return self.page.locator(root) if isinstance(root, str) else root

    # ------------------------------------------------------------------------------------------------------------------

    def _content_root(self, root):
        return self._resolve_root("main" if root is None else root)

    # ------------------------------------------------------------------------------------------------------------------

    def _label_pattern(self, label):
        return label_pattern(label)

    # ------------------------------------------------------------------------------------------------------------------

    def _control(
        self,
        label,
        *,
        index=0,
        row_index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """Label yoki editable jadval sarlavhasi ostidagi field containerini topadi."""
        root = self._resolve_root(root)
        label_pattern = self._label_pattern(label)
        controls = root.locator("smt-control").filter(
            has=self.page.locator("label").filter(has_text=label_pattern, visible=True),
            visible=True,
        )
        # Compact action rule/bonus selectors use a sibling span as their label.
        inline_controls = root.locator("div:has(> smt-select)").filter(
            has=self.page.locator("span").filter(has_text=label_pattern, visible=True),
            visible=True,
        )
        # Some data selects have a menu button as the caption just before the control.
        menu_labeled_controls = root.locator('button[aria-haspopup="menu"]').filter(
            has_text=label_pattern, visible=True,
        ).locator(":scope + smt-control:has(smt-data-select)").filter(visible=True)
        controls = controls.or_(inline_controls).or_(menu_labeled_controls)
        # Route/title can change while the old read-only list is still visible.
        # Its header is not a field: only editable table rows qualify here.
        editable_tables = root.locator("smt-table").filter(
            has=self.page.locator(
                ".smt-data-row input:not([type='checkbox']):not([type='radio']):not([type='hidden']), "
                ".smt-data-row textarea"
            ).filter(visible=True)
        )
        headers = grid_headers(editable_tables).filter(
            has_text=label_pattern,
            visible=True,
        )
        candidate = controls.or_(headers).first
        expect(candidate).to_be_visible(timeout=timeout)
        # Read from the resolved candidate; count()/is_visible() snapshots can
        # disappear between renders and permanently choose the wrong branch.
        is_header = candidate.evaluate("element => element.hasAttribute('data-smt-col-key')", timeout=timeout)
        if is_header:
            header = headers.nth(index)
            expect(header).to_be_visible(timeout=timeout)
            key = header.get_attribute("data-smt-col-key")
            table = header.locator("xpath=ancestor::smt-table[1]")
            cell = table.locator(".smt-data-row").nth(row_index).locator(
                f'[data-smt-col-key="{key}"]'
            )
            expect(cell).to_be_visible(timeout=timeout)
            return cell
        if row_index:
            raise ValueError("row_index faqat tahrirlanadigan jadval maydoni uchun")
        control = controls.nth(index)
        expect(control).to_be_visible(timeout=timeout)
        return control

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def click(
        self,
        name=None,
        *,
        locator=None,
        role="button",
        exact=False,
        index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """A2 elementni semantic role/name yoki locator orqali topib bosadi.

        ``name`` yoki ``locator``dan aynan bittasi beriladi. ``locator`` CSS
        selector yoki tayyor Locator bo'lishi mumkin. ``root`` name/selector
        qidiruvini cheklaydi; tayyor Locator o'z scope'idan foydalanadi.
        ``index`` mos elementlardan N-chisini tanlaydi.

        Styled radio inputlar ko'rinadigan label/span ostida qolishi mumkin;
        radio tanlash uchun ``radio(label, click=True)`` ishlatiladi.
        """
        self._validate_options(
            'click',
            exact=exact,
            index=index,
            timeout=timeout,
        )
        if (name is not None) + (locator is not None) != 1:
            raise ValueError("click(): name yoki locator dan aynan bittasini bering")
        if locator is not None:
            target = self._resolve_root(root).locator(locator) if isinstance(locator, str) else locator
        else:
            root = self._resolve_root(root)
            target = root.get_by_role(role, name=name, exact=exact)
            if role == "tab":
                matcher = name if isinstance(name, re.Pattern) else (
                    self._label_pattern(name) if exact else re.compile(re.escape(name))
                )
                smt_tabs = root.locator("smt-tab-button:not([role='tab'])").filter(
                    has_not=self.page.get_by_role("tab")
                )
                # A count badge can follow the label inside the same button.
                label = self.page.locator("button > span.truncate").filter(has_text=matcher)
                target = target.or_(smt_tabs.filter(has=label)).or_(smt_tabs.filter(has_text=matcher))
        target = target.nth(index)
        expect(target).to_be_visible(timeout=timeout)
        target.click(timeout=timeout)
        return target

    # ------------------------------------------------------------------------------------------------------------------

    def hide_ui(self, locator, *, remove=False):
        """Test flowiga tegishli bo'lmagan yordamchi UI elementlarini yashiradi."""
        self._validate_options(
            'hide_ui',
            remove=remove,
        )
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        return target.evaluate_all(
            """(elements, remove) => {
                for (const element of elements) {
                    if (remove) {
                        element.remove();
                        continue;
                    }
                    element.style.setProperty('display', 'none', 'important');
                    element.style.setProperty('visibility', 'hidden', 'important');
                    element.style.setProperty('pointer-events', 'none', 'important');
                    element.setAttribute('aria-hidden', 'true');
                }
                return elements.length;
            }""",
            remove,
        )

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def tab(self, name, *, section=False, root=None, timeout=UI_TIMEOUT_MS):
        """A2 bo'lim/status tabini tanlaydi va aktiv holatini tekshiradi."""
        self._validate_options('tab', section=section, timeout=timeout)
        target = self.click(name=name, role='tab', exact=True, root=root, timeout=timeout)
        # Native tabs expose selection through ARIA. UI Kit's tab bar changes
        # only the inner button's classes across its light and dark themes.
        if (target.get_attribute("role", timeout=timeout) == "tab"
                or target.get_attribute("aria-selected", timeout=timeout) is not None):
            expect(target).to_have_attribute("aria-selected", "true", timeout=timeout)
        else:
            button = target.locator("button")
            active = button.locator(
                "css=:scope:is(.text-brand-700, .text-brand-400, .bg-gray-50.text-gray-700, "
                ".bg-white.shadow-tab-white, .bg-white.ring-gray-300.shadow-xs, "
                ".bg-brand-600.text-white, .bg-gray-modern-800.text-white, "
                ".bg-brand-950.text-brand-300, .border-b-brand-600)"
            )
            expect(active, f"Tab {name!r} faol holatga o'tishini kutish").to_be_visible(timeout=timeout)
        self.wait_for_loader(timeout=timeout)
        return target

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def action(self, name, *, menu=None, root=None, timeout=UI_TIMEOUT_MS):
        """Bevosita action tugmasini yoki smt-dropdown-button actionini bosadi."""
        self._validate_options('action', timeout=timeout)
        if menu is None:
            return self.click(name=name, exact=True, root=root, timeout=timeout)
        group = self._resolve_root(root).locator('smt-dropdown-button:visible').filter(
            has=self.page.get_by_role('button', name=menu, exact=True))
        expect(group).to_have_count(1, timeout=timeout)
        toggle = group.locator('button[aria-haspopup="menu"]')
        expect(toggle).to_be_visible(timeout=timeout)
        toggle.click(timeout=timeout)
        overlay = self.page.get_by_role('menu').filter(visible=True)
        expect(overlay).to_have_count(1, timeout=timeout)
        target = overlay.get_by_role('menuitem', name=name, exact=True).filter(visible=True)
        expect(target).to_have_count(1, timeout=timeout)
        target.click(timeout=timeout)
        return target

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def page_link(self, name, *, root=None, timeout=UI_TIMEOUT_MS):
        """A2 parent formaning yagona ko'rinadigan linkini exact nom bilan ochadi."""
        self._validate_options('page_link', timeout=timeout)
        link = self._resolve_root(root).get_by_role('link', name=name, exact=True).filter(visible=True)
        expect(link).to_have_count(1, timeout=timeout)
        expect(link).to_be_visible(timeout=timeout)
        link.click(timeout=timeout)
        self.wait_for_loader(timeout=timeout)
        return link

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def autocomplete(self, label, value, *, ng_model=None, query_response=None,
                     empty_text=None, root=None, timeout=UI_TIMEOUT_MS):
        """Enter a custom value and wait for its lookup before closing suggestions."""
        query = str(value)
        wait = self.page.expect_response(query_response, timeout=timeout) if query_response is not None else nullcontext()
        with wait as pending:
            field = self.b_input(label=label, ng_model=None if label is not None else ng_model,
                                 action="search", search_text=query, root=root, timeout=timeout)
        if pending is not None and not pending.value.ok:
            raise AssertionError(f"autocomplete(): lookup failed (HTTP {pending.value.status})")
        dropdown = self.page.locator(".cdk-overlay-container smt-select-dropdown:visible").last
        if empty_text is not None:
            expect(dropdown.get_by_text(empty_text, exact=True)).to_be_visible(timeout=timeout)
        field.press("Escape", timeout=timeout)
        expect(dropdown).to_be_hidden(timeout=timeout)
        expect(field).to_have_value(query, timeout=timeout)
        return field

    @angular_action
    def open_route(self, route, *, heading=None, timeout=UI_TIMEOUT_MS):
        """Joriy A2 app prefixidagi relative route'ni ochadi."""
        self._validate_options('open_route', timeout=timeout)
        target = urlsplit(route)
        route_path = target.path.strip('/')
        if target.scheme or target.netloc or target.fragment or not route_path or '..' in route_path.split('/'):
            raise ValueError('open_route(): relative app route berilishi kerak')
        current = urlsplit(self.page.url)
        app_path = current.path.split('/a2/', 1)[0]
        destination = urlunsplit((current.scheme, current.netloc,
                                  f'{app_path}/a2/{route_path}', target.query, ''))
        load_a2_document(self.page, destination, timeout)
        from utils.base_pages.auto_base_page import AutoBasePage
        expected_route = f'/{route_path}' + (f'?{target.query}' if target.query else '')
        AutoBasePage(self.page).expect_page(heading=heading,
            url=re.compile(re.escape(expected_route) + r'$'), timeout=timeout)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def input(
        self,
        locator=None,
        value=_UNSET,
        *,
        label=None,
        ng_model=None,
        placeholder=None,
        expect_value=_UNSET,
        return_value=False,
        index=0,
        row_index=0,
        root=None,
        clear=True,
        press_tab=False,
    ):
        """A2 ``smt-input`` ichidagi native input/textarea bilan ishlaydi.

        String expect_value tekshiruvida barcha whitespace e'tiborsiz qoladi;
        regex expect_value o'z holicha ishlatiladi. Biruni-number inputida
        avtomatik value asserti ham formatlashdagi whitespace'ni hisobga olmaydi.
        """
        self._validate_options(
            'input',
            return_value=return_value,
            index=index,
            row_index=row_index,
            clear=clear,
            press_tab=press_tab,
        )
        root = self._resolve_root(root)
        sources = sum(
            source is not None for source in (locator, label, ng_model, placeholder)
        )
        if sources != 1:
            raise ValueError(
                "input(): locator, label, ng_model yoki placeholder dan aynan bittasini bering"
            )

        if row_index and label is None:
            raise ValueError("row_index uchun jadval ustuni label bilan berilishi kerak")
        if label is not None:
            control = self._control(label, index=index, row_index=row_index, root=root)
            input_el = control.locator(
                "input:not([type='checkbox']):not([type='radio']):not([type='hidden']), "
                "textarea"
            ).first
        elif ng_model is not None:
            model_name = str(ng_model)
            short_name = model_name.removeprefix("d.")
            input_el = root.locator(
                f'[formcontrolname="{model_name}"], [formcontrolname="{short_name}"], '
                f'[ng-reflect-name="{model_name}"], [ng-reflect-name="{short_name}"]'
            ).filter(visible=True).nth(index).locator(
                "xpath=descendant-or-self::*[(self::input or self::textarea) "
                "and not(@type='checkbox') and not(@type='radio') and not(@type='hidden')]"
            ).first
        elif placeholder is not None:
            input_el = root.get_by_placeholder(placeholder).nth(index)
        else:
            input_el = root.locator(locator).nth(index) if isinstance(locator, str) else locator

        expect(input_el).to_be_visible(timeout=UI_TIMEOUT_MS)

        expected = expect_value
        if value is not _UNSET:
            input_el.click(timeout=UI_TIMEOUT_MS)
            is_biruni_number = input_el.evaluate(
                """el => Boolean(el.closest('smt-input[smtbehavior="biruni-number"]'))""",
                timeout=UI_TIMEOUT_MS,
            )
            # Clearing a numeric field separately sends an intermediate zero quantity.
            if clear and not is_biruni_number:
                input_el.press("ControlOrMeta+A", timeout=UI_TIMEOUT_MS)
                input_el.press("Backspace", timeout=UI_TIMEOUT_MS)
            input_el.fill(str(value), timeout=UI_TIMEOUT_MS)
            if press_tab:
                input_el.press("Tab", timeout=UI_TIMEOUT_MS)

            if expected is _UNSET:
                expected = str(value)
                if is_biruni_number:
                    expected = _whitespace_agnostic_pattern(expected, exact=True)
        if isinstance(expect_value, str):
            expected = _whitespace_agnostic_pattern(expected, exact=True)
        if expected is not _UNSET:
            expect(input_el).to_have_value(expected, timeout=UI_TIMEOUT_MS)

        if return_value:
            return input_el.input_value()
        return input_el

    # ------------------------------------------------------------------------------------------------------------------

    def _lookup_action(self, action, select, search, dropdown, query, timeout, *, lookup_route=None):
        """Operate the active single-select without choosing a row."""
        if action == "preview":
            previous = search.input_value(timeout=timeout)
            self._lookup_action("search", select, search, dropdown, query, timeout, lookup_route=lookup_route)
            if previous != query:
                self._lookup_action("search", select, search, dropdown, previous, timeout, lookup_route=lookup_route)
            search.press("Escape", timeout=timeout)
            expect(dropdown).to_be_hidden(timeout=timeout)
            expect(search).to_have_value(previous, timeout=timeout)
            return search

        if action == "close":
            if dropdown.is_visible():
                if not select.locator(":focus-within").count():
                    if self.page.locator("smt-data-select:focus-within, smt-select:focus-within").count():
                        return search
                    raise AssertionError("b_input(close): cannot identify the active dropdown")
                search.press("Escape", timeout=timeout)
                expect(dropdown).to_be_hidden(timeout=timeout)
            return search

        key = select.get_attribute("smtkeyfield", timeout=timeout) or select.get_attribute(
            "smtdisplayfield", timeout=timeout
        )

        def refresh_text(text):
            # Order can start with a selected client. Clicking it or pressing
            # ArrowDown leaves the list closed. Edit and restore the query
            # without clearing the selection or choosing a row.
            partial = text[:-1] if len(text) > 1 else text + text
            try:
                # Waiting for the edit prevents the component debounce from
                # coalescing both inputs back into the previous, cached query.
                with _expect_lookup_query(self.page, partial, key, timeout=timeout):
                    search.fill(partial, timeout=timeout)
            finally:
                search.fill(text, timeout=timeout)

        if action == "open":
            if not (dropdown.is_visible() and select.locator(":focus-within").count()):
                search.click(timeout=timeout)
                text = search.input_value(timeout=timeout)
                if text and not dropdown.is_visible():
                    with _expect_lookup_query(self.page, text, key, timeout=timeout):
                        refresh_text(text)
            expect(search).to_be_focused(timeout=timeout)
            expect(dropdown).to_be_visible(timeout=timeout)
            return search

        route = lookup_route or select.get_attribute("smtqueryname", timeout=timeout)
        if route:
            self.page._smartup_page_requests.wait_for_pending_lookup(route, timeout)
        reopen = search.input_value(timeout=timeout) == query
        if reopen and not query and dropdown.is_visible() and select.locator(":focus-within").count():
            search.press("Escape", timeout=timeout)
            expect(dropdown).to_be_hidden(timeout=timeout)

        # Match only a first-page read started by this action.
        started = set()
        cancelled = set()

        def remember(request):
            if not _lookup_query_finished(request, query, key):
                return
            if route and not unquote(urlsplit(request.url).path).endswith(route):
                return
            if request.post_data_json["p"].get("offset", 0) == 0:
                started.add(request)

        def failed(request):
            if request in started and request.failure == "net::ERR_ABORTED":
                cancelled.add(request)

        self.page.on("request", remember)
        self.page.on("requestfailed", failed)
        try:
            with self.page.expect_event(
                "requestfinished", predicate=lambda request: request in started, timeout=timeout,
            ) as finished:
                if reopen and query:
                    refresh_text(query)
                elif reopen:
                    search.press("ArrowDown", timeout=timeout)
                else:
                    search.click(timeout=timeout)
                    search.fill(query, timeout=timeout)
                    if query and route:
                        # A dependent control can still clear a just-entered
                        # value before dispatch, or abort the in-flight lookup.
                        # Restore that lost edit once, without retrying the test.
                        deadline = monotonic() + timeout / 1000 if timeout else None
                        while not finished.is_done():
                            if started == cancelled and search.input_value(timeout=timeout) != query:
                                search.click(timeout=timeout)
                                search.fill(query, timeout=timeout)
                                break
                            remaining = (deadline - monotonic()) * 1000 if deadline else 250
                            if remaining <= 0:
                                break
                            try:
                                self.page.wait_for_event(
                                    "requestfinished", predicate=lambda req: req in started,
                                    timeout=min(250, remaining),
                                )
                            except PlaywrightTimeoutError:
                                continue
        finally:
            self.page.remove_listener("request", remember)
            self.page.remove_listener("requestfailed", failed)

        response = finished.value.response()
        if response is None or not response.ok:
            status = response.status if response is not None else "no response"
            raise AssertionError(f"b_input({action}): lookup failed ({status})")

        expect(search).to_have_value(query, timeout=timeout)
        expect(dropdown).to_be_visible(timeout=timeout)
        _wait_for_select_loading(select, dropdown, timeout)
        rows = dropdown.locator("li:visible")
        empty = dropdown.get_by_text("Ничего не найдено", exact=True)
        result = response.json()
        if not isinstance(result, dict) or not isinstance(result.get("data"), list):
            raise AssertionError(f"b_input({action}): lookup response has no result rows")
        if result["data"]:
            if action == "expect_empty":
                raise AssertionError("b_input(expect_empty): lookup returned records")
            expect(rows.first).to_be_visible(timeout=timeout)
        else:
            if type(result.get("count")) is not int or result["count"] != 0:
                raise AssertionError(f"b_input({action}): first page is empty without a zero total")
            expect(empty).to_be_visible(timeout=timeout)
            expect(rows).to_have_count(0, timeout=timeout)
        return search

    @angular_action
    def b_input(
        self,
        label=None,
        value=_UNSET,
        *,
        action=None,
        lookup_route=None,
        ng_model=None,
        placeholder=None,
        expect_value=_UNSET,
        return_value=False,
        search_text=None,
        option_contains=(),
        clear=False,
        exact=True,
        server_search=False,
        smart_search=_UNSET,
        select_first=False,
        stop_after_select=False,
        delay=50,
        index=0,
        row_index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """A2 ``smt-data-select``dan option tanlaydi yoki joriy qiymatni tekshiradi.

        A2 server select uchun action="open" va "close" menyuni boshqaradi.
        "search" va "expect_empty" search_text bo‘yicha yangi so‘rovni kutadi,
        menyuni ochiq qoldiradi va option tanlamaydi. Har bir amal input
        Locatorini qaytaradi. "enter_new" bo‘sh natijani kutib yangi matnni
        maydonda qoldiradi. lookup_route server so‘rovining yo‘lini aniqlashtiradi.
        "preview" qidiruvdan keyin avvalgi qiymatni tiklab, menyuni yopadi.
        action berilmasa odatdagi tanlash ishlaydi.

        ``select_first=True`` qidiruvsiz birinchi optionni tanlaydi. Non-empty
        ``search_text`` inputga yoziladi va shu matnga mos option ko'ringuncha
        kutilib tanlanadi. Faqat ``value`` ham shu qiymatga mos optionni tanlaydi.
        Server lookupda aynan shu qidiruv so'rovi tugagach option bosiladi.

        ``option_contains`` asosiy qidiruvga mos variantlarni qo'shimcha
        ko'rinadigan matnlar (masalan, kod, manzil, ombor yoki narx turi) bilan
        toraytiradi. Matn yoki matnlar ro'yxati beriladi; barcha matnlar bitta
        optionda bo'lishi va natija aynan bitta option bo'lishi kerak.
        Remote ro‘yxatda mos variant topilmasa keyingi sahifalar UI scroll orqali
        timeout ichida yuklanadi. Berilmasa mavjud tanlash qoidasi saqlanadi.

        smart_search=True/False mavjud «Умный поиск» tugmasining rejimini tanlaydi.
        Berilmasa maydon joriy rejimini saqlaydi.
        exact option matni va string assertioniga taalluqli; regex o'zicha ishlaydi.
        clear=True tanlovsiz ham maydonni tozalaydi. Default native input
        Locator, return_value=True esa uning string qiymatini qaytaradi.
        stop_after_select=True option bosilgach input Locatorini qaytaradi;
        keyingi kutish/tekshiruvlarni bajarmaydi, return_value bilan berilmaydi.
        """
        self._validate_options(
            'b_input',
            return_value=return_value,
            clear=clear,
            exact=exact,
            server_search=server_search,
            smart_search=smart_search,
            select_first=select_first,
            stop_after_select=stop_after_select,
            delay=delay,
            index=index,
            row_index=row_index,
            timeout=timeout,
        )
        if action is not None:
            if action not in ("open", "close", "search", "expect_empty", "enter_new", "preview"):
                raise ValueError(f"b_input(): unknown action {action!r}")
            if (value is not _UNSET or expect_value is not _UNSET or clear or select_first
                    or stop_after_select or option_contains or return_value or server_search
                    or not exact or delay != 50):
                raise ValueError("b_input(): action cannot be combined with selection or value options")
            if action in ("search", "expect_empty", "enter_new", "preview"):
                if not isinstance(search_text, str):
                    raise ValueError(f"b_input({action}): search_text must be a string")
            elif search_text is not None:
                raise ValueError(f"b_input({action}): search_text is not used for this action")
        if isinstance(option_contains, str):
            option_contains = (option_contains,)
        if not isinstance(option_contains, (tuple, list)) or any(
            not isinstance(text, str) or not text.strip() for text in option_contains
        ):
            raise TypeError("b_input(): option_contains non-empty matn yoki matnlar ro'yxati bo'lishi kerak")
        if option_contains and (select_first or (value is _UNSET and not search_text)):
            raise ValueError("b_input(): option_contains aniq value/search_text bilan ishlatiladi")
        if stop_after_select and return_value:
            raise ValueError("b_input(): stop_after_select va return_value birga berilmaydi")
        root = self._resolve_root(root)
        if row_index and label is None:
            raise ValueError("row_index uchun jadval ustuni label bilan berilishi kerak")
        if action == "enter_new" and label is not None:
            ng_model = None  # Shared flows can supply a model hint for the legacy input.
        if sum(source is not None for source in (label, ng_model, placeholder)) != 1:
            raise ValueError("b_input(): label, ng_model yoki placeholder dan aynan bittasini bering")
        if label is not None:
            control = self._control(label, index=index, row_index=row_index, root=root, timeout=timeout)
            select = control.locator("smt-data-select").first
        elif ng_model is not None:
            model_name = str(ng_model)
            short_name = model_name.removeprefix("d.")
            select = root.locator(
                f'smt-data-select[formcontrolname="{model_name}"], '
                f'smt-data-select[formcontrolname="{short_name}"]'
            ).nth(index)
        else:
            # The host and its input can both expose the same placeholder.
            select = root.get_by_placeholder(placeholder, exact=True).locator(
                "xpath=ancestor-or-self::*[self::smt-data-select][1]"
            ).nth(index)

        trigger = select.locator("smt-select-trigger").first
        search = trigger.locator(
            "input:not([type='checkbox']):not([type='radio'])"
        ).first

        expect(select).to_be_visible(timeout=timeout)
        expect(trigger).to_be_visible(timeout=timeout)
        expect(search).to_be_visible(timeout=timeout)
        dropdown = self.page.locator(
            ".cdk-overlay-container smt-select-dropdown:visible"
        ).last

        if smart_search is not _UNSET:
            toggle = select.get_by_role("button").filter(has=self.page.locator('smt-icon[key="search-smart"]'))
            expect(toggle).to_have_attribute("aria-pressed", re.compile(r"^(true|false)$"), timeout=timeout)
            requested = "true" if smart_search else "false"
            if toggle.get_attribute("aria-pressed", timeout=timeout) != requested:
                toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-pressed", requested, timeout=timeout)

        if action is not None:
            lookup_action = "expect_empty" if action == "enter_new" else action
            self._lookup_action(lookup_action, select, search, dropdown, search_text, timeout,
                                lookup_route=lookup_route)
            if action == "enter_new":
                search.press("Escape", timeout=timeout)
                expect(dropdown).to_be_hidden(timeout=timeout)
                expect(search).to_have_value(search_text, timeout=timeout)
            return search

        if clear:
            search.click(timeout=timeout)
            search.press("ControlOrMeta+A", timeout=timeout)
            search.press("Backspace", timeout=timeout)
            expect(dropdown).to_be_visible(timeout=timeout)
            expect(search).to_have_value("", timeout=timeout)

        has_search_query = search_text not in (None, "")
        if value is not _UNSET or has_search_query or select_first:
            option_text = (
                str(search_text) if has_search_query
                else str(value) if value is not _UNSET else None
            )
            key_field = select.get_attribute("smtkeyfield")
            if (lookup_route or not key_field) and not select_first and option_text:
                self._lookup_action("search", select, search, dropdown, option_text, timeout,
                                    lookup_route=lookup_route)
            else:
                query_field = key_field or select.get_attribute("smtdisplayfield", timeout=timeout)
                current_query = search.input_value(timeout=timeout)
                if not dropdown.is_visible():
                    with _expect_lookup_query(
                        self.page, current_query, query_field, timeout=timeout,
                    ):
                        trigger.click(timeout=timeout)
                expect(dropdown).to_be_visible(timeout=timeout)
                _wait_for_select_loading(select, dropdown, timeout)
                query = None if select_first else option_text if search_text is None else str(search_text)
                if query and current_query != query:
                    with _expect_lookup_query(
                        self.page, query, query_field, timeout=timeout,
                    ):
                        search.press("ControlOrMeta+A", timeout=timeout)
                        search.press("Backspace", timeout=timeout)
                        if server_search:
                            search.press_sequentially(query, delay=delay, timeout=timeout)
                        else:
                            search.fill(query, timeout=timeout)

            expect(dropdown).to_be_visible(timeout=timeout)
            _wait_for_select_loading(select, dropdown, timeout)
            options = dropdown.locator("li:visible")
            if select_first:
                option = options.first
            else:
                option_matcher = (
                    re.compile(rf"^\s*{re.escape(option_text)}\s*$")
                    if exact else re.compile(re.escape(option_text))
                )
                option = options.filter(has_text=option_matcher).or_(
                    options.filter(has=self.page.get_by_text(option_matcher))
                )
                if exact:
                    # Product nomi metadata bilan bitta elementda turishi mumkin.
                    # Butun row emas, alohida text node ham exact mos keladi.
                    parts = option_text.split("'")
                    text_literal = (
                        "concat(" + ", \"'\", ".join(f"'{part}'" for part in parts) + ")"
                        if len(parts) > 1 else f"'{option_text}'"
                    )
                    option = option.or_(options.filter(has=self.page.locator(
                        f"xpath=.//*[text()[normalize-space(.)={text_literal}]]"
                    )))
                for text in option_contains:
                    option = option.filter(has_text=text)
                if option_contains:
                    # Remote data-select appends ten options per scroll. A matching
                    # product name may have its required metadata on a later page.
                    # Stay in the UI and bound pagination by the supplied timeout.
                    deadline = monotonic() + timeout / 1000
                    expect(options.first).to_be_visible(timeout=timeout)
                    while option.count() == 0:
                        remaining = max(1, int((deadline - monotonic()) * 1000))
                        if monotonic() >= deadline:
                            break
                        loaded = options.count()
                        options.last.scroll_into_view_if_needed(timeout=remaining)
                        remaining = max(1, int((deadline - monotonic()) * 1000))
                        expect(options).not_to_have_count(loaded, timeout=remaining)
                    expect(option).to_have_count(
                        1, timeout=max(1, int((deadline - monotonic()) * 1000)))
                else:
                    option = option.first
            expect(option).to_be_visible(timeout=timeout)
            option.click(timeout=timeout)
            if stop_after_select:
                return search
            expect(dropdown).to_be_hidden(timeout=timeout)

        if clear and value is _UNSET and not has_search_query and not select_first:
            search.press("Escape", timeout=timeout)
            expect(dropdown).to_be_hidden(timeout=timeout)
            expect(search).to_have_value("", timeout=timeout)

        expected = expect_value
        if expected is _UNSET and value is not _UNSET and not select_first and not has_search_query:
            expected = str(value)
        if expected is not _UNSET:
            if isinstance(expected, str):
                expected = (
                    re.compile(rf"^\s*{re.escape(expected)}\s*$")
                    if exact else re.compile(re.escape(expected))
                )
            expect(search).to_have_value(expected, timeout=timeout)

        if return_value:
            return search.input_value()
        return search

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def date_picker(
        self,
        label,
        date="today",
        *,
        auto_fill=False,
        calendar=False,
        clear=False,
        index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """Read an autofilled date, choose a calendar day, clear, or enter the date."""
        self._validate_options(
            'date_picker',
            auto_fill=auto_fill,
            calendar=calendar,
            clear=clear,
            index=index,
            timeout=timeout,
        )
        if sum((auto_fill, calendar, clear)) > 1 or (clear and date != "today"):
            raise ValueError("date_picker(): use one operation and omit date when clearing")
        root = self._resolve_root(root)
        control = self._control(label, index=index, root=root, timeout=timeout)
        picker = control.locator("smt-date-picker").first
        trigger = picker.locator("smt-select-trigger").first
        input_el = trigger.locator("input").first
        expect(picker).to_be_visible(timeout=timeout)
        expect(trigger).to_be_visible(timeout=timeout)
        expect(input_el).to_be_visible(timeout=timeout)

        target = resolve_date(date)
        expected = "" if clear else target.strftime("%d.%m.%Y")
        if auto_fill:
            expect(input_el).to_have_value(expected, timeout=timeout)
            return input_el

        overlay = self.page.get_by_test_id("smt-date-picker-overlay").filter(visible=True)
        if clear or calendar or date == "today":
            trigger.click(timeout=timeout)
            expect(overlay).to_be_visible(timeout=timeout)
            if calendar:
                self._pick_calendar_day(overlay, target, timeout)
            else:
                command = "Очистить" if clear else "Сегодня"
                overlay.get_by_role("button", name=command, exact=True).click(timeout=timeout)
        else:
            input_el.click(timeout=timeout)
            input_el.press("ControlOrMeta+A", timeout=timeout)
            input_el.fill(expected, timeout=timeout)
            input_el.press("Enter", timeout=timeout)

        expect(overlay).to_be_hidden(timeout=timeout)
        expect(input_el).to_have_value(expected, timeout=timeout)
        return input_el

    def _pick_calendar_day(self, overlay, target, timeout):
        previous = overlay.get_by_role("button").filter(has=self.page.locator('smt-icon[key="chevron-left"]'))
        following = overlay.get_by_role("button").filter(has=self.page.locator('smt-icon[key="chevron-right"]'))
        year_label = previous.locator("xpath=..").locator(":scope > span")
        year = int(year_label.inner_text(timeout=timeout))
        deadline = monotonic() + timeout / 1000
        while year != target.year:
            remaining = int((deadline - monotonic()) * 1000) if timeout else 0
            if timeout and remaining <= 0:
                raise AssertionError(f"date_picker(): calendar did not reach year {target.year}")
            forward = target.year > year
            (following if forward else previous).click(timeout=remaining)
            year += 1 if forward else -1
            expect(year_label).to_have_text(str(year), timeout=remaining)
        month = overlay.get_by_test_id("smt-month-picker-cell").nth(target.month - 1)
        month.click(timeout=timeout)
        days = overlay.get_by_test_id("smt-calendar-day")
        # The Monday-first grid can still show the preceding month during redraw.
        # Keep both the expected position and the day number in the click locator.
        expect(month).to_have_class(re.compile(r"\bbg-blue-light-600\b"), timeout=timeout)
        offset = target.replace(day=1).weekday()
        day = days.nth(offset + target.day - 1).and_(
            overlay.get_by_role("button", name=str(target.day), exact=True)
        )
        day.click(timeout=timeout)

    # ------------------------------------------------------------------------------------------------------------------

    def _toggle_by_label(
        self,
        label,
        *,
        role,
        index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        root = self._resolve_root(root)
        roles = (role,) if isinstance(role, str) else tuple(role)
        pattern = self._label_pattern(label)
        visible_label = root.get_by_text(pattern).filter(visible=True).first
        expect(visible_label).to_be_visible(timeout=timeout)

        # A radio group can contain several labels in one smt-control. Match
        # the option's accessible name before falling back to its container.
        for role_name in roles:
            named = root.get_by_role(role_name, name=pattern)
            if named.count() > index:
                toggle = named.nth(index)
                expect(toggle).to_be_visible(timeout=timeout)
                return toggle

        if "checkbox" in roles:
            # UIKit renders the caption around the checkbox or directly before it.
            # Resolve this field before walking up to a row containing multiple toggles.
            native = '[smt-checkbox] input[type="checkbox"][aria-hidden="true"]'
            wrapped = root.locator("label").filter(has_text=pattern).locator(native)
            adjacent = root.get_by_text(pattern).filter(visible=True).locator(f":scope + {native}")
            checkboxes = wrapped.or_(adjacent)
            if checkboxes.count() > index:
                return checkboxes.nth(index)

        controls = root.locator("smt-control").filter(
            has=self.page.locator("label").filter(has_text=pattern)
        )
        toggle = None
        for role_name in roles:
            candidates = controls.get_by_role(role_name)
            if candidates.count() > index:
                toggle = candidates.nth(index)
                break

        if toggle is None:
            labels = root.get_by_text(pattern).filter(visible=True)
            matched = []
            role_predicate = " or ".join(f"@role='{role_name}'" for role_name in roles)
            for label_index in range(labels.count()):
                label_item = labels.nth(label_index)
                # Choose the nearest control container across all supported roles.
                # Searching checkbox first can reach a different card's grid.
                container = label_item.locator(f"xpath=ancestor::*[.//*[{role_predicate}]][1]")
                if container.count() == 0:
                    continue
                role_control = container.get_by_role(roles[0])
                for role_name in roles[1:]:
                    role_control = role_control.or_(container.get_by_role(role_name))
                role_control = role_control.filter(visible=True)
                if role_control.count() > 0:
                    matched.append(role_control.first)
            if index >= len(matched):
                shown = getattr(label, "pattern", label)
                raise AssertionError(
                    f"Angular {'/'.join(roles)} topilmadi: label={shown}, index={index}"
                )
            toggle = matched[index]

        expect(toggle).to_be_visible(timeout=timeout)
        return toggle

    # ------------------------------------------------------------------------------------------------------------------

    def _toggle_value(self, toggle, *, timeout=UI_TIMEOUT_MS):
        # A visible ARIA control can still be waiting for its first state.
        ready = toggle.and_(self.page.locator(
            'input[type="checkbox"], input[type="radio"], '
            '[aria-checked="true"], [aria-checked="false"], [aria-checked="mixed"]'
        ))
        return ready.evaluate("""element => {
            if (element.matches('input[type="checkbox"], input[type="radio"]'))
                return element.indeterminate ? "mixed" : element.checked;
            const state = element.getAttribute("aria-checked");
            return state === "mixed" ? state : state === "true";
        }""", timeout=timeout)

    def _definite_toggle(self, toggle):
        # Playwright checked=False alone also accepts an ARIA mixed checkbox.
        return toggle.and_(self.page.locator(
            'input[type="checkbox"]:not(:indeterminate), input[type="radio"], '
            ':not(input[type="checkbox"], input[type="radio"]):is([aria-checked="true"], [aria-checked="false"])'
        ))

    def _expect_toggle(self, toggle, expected, *, timeout=UI_TIMEOUT_MS):
        if expected == "mixed":
            expect(toggle).to_be_checked(indeterminate=True, timeout=timeout)
        else:
            expect(self._definite_toggle(toggle)).to_be_checked(checked=expected, timeout=timeout)

    def _set_toggle(self, toggle, checked, *, timeout=UI_TIMEOUT_MS):
        click_target = toggle
        if toggle.and_(self.page.locator('[smt-checkbox] input[type="checkbox"][aria-hidden="true"]')).count():
            click_target = toggle.locator("..").locator(":scope > span[tabindex]")
        current = self._toggle_value(toggle, timeout=timeout)
        if current == "mixed":
            click_target.click(timeout=timeout)
            expect(self._definite_toggle(toggle)).to_be_visible(timeout=timeout)
            current = self._toggle_value(toggle, timeout=timeout)
        if current != checked:
            click_target.click(timeout=timeout)
        self._expect_toggle(toggle, checked, timeout=timeout)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def checkbox(
        self,
        locator=None,
        checked=_UNSET,
        *,
        ng_model=None,
        label=None,
        expect_checked=_UNSET,
        return_value=False,
        index=0,
        root=None,
    ):
        """Set True/False, or assert/read True, False or "mixed" on an A2 checkbox."""
        if expect_checked is not _UNSET and not isinstance(expect_checked, bool) and expect_checked != "mixed":
            raise TypeError('checkbox(): expect_checked must be True, False or "mixed"')
        self._validate_options(
            'checkbox',
            checked=checked,
            return_value=return_value,
            index=index,
        )
        root = self._resolve_root(root)

        if sum(source is not None for source in (locator, label, ng_model)) != 1:
            raise ValueError("checkbox(): label, ng_model yoki locator dan aynan bittasini bering")

        if label is not None:
            toggle = self._toggle_by_label(
                label,
                role=("checkbox", "switch"),
                index=index,
                root=root,
            )
        elif ng_model is not None:
            model_name = str(ng_model)
            short_name = model_name.removeprefix("d.")
            toggle = root.locator(
                f'[formcontrolname="{model_name}"], [formcontrolname="{short_name}"], '
                f'[ng-reflect-name="{model_name}"], [ng-reflect-name="{short_name}"]'
            ).filter(visible=True).nth(index).locator(
                "xpath=descendant-or-self::*[@role='checkbox' or @role='switch' "
                "or (self::input and @type='checkbox')]"
            ).first
        elif locator is not None:
            toggle = root.locator(locator).nth(index) if isinstance(locator, str) else locator
        else:
            raise ValueError("checkbox(): label, ng_model yoki locator dan bittasini bering")

        expect(toggle).to_be_visible(timeout=UI_TIMEOUT_MS)

        if checked is not _UNSET:
            self._set_toggle(toggle, checked)
        elif expect_checked is not _UNSET:
            self._expect_toggle(toggle, expect_checked)
        if return_value:
            return self._toggle_value(toggle)
        return toggle

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def radio(
        self,
        label,
        *,
        click=False,
        press=None,
        expect_checked=_UNSET,
        return_value=False,
        index=0,
        root=None,
    ):
        """A2 radio variantini bosadi, klaviaturada boshqaradi yoki holatini tekshiradi.

        Space va Enter nomlangan variantni tanlaydi. Tab va Shift+Tab fokusni
        undan ko‘chiradi va tanlov saqlanganini kutadi. Boshqa chaqiruvlarda
        expect_checked sukut bo‘yicha True. return_value nomlangan variantga tegishli.
        """
        if press is not None and press not in ("Space", "Enter", "Tab", "Shift+Tab"):
            raise ValueError("radio(): press must be Space, Enter, Tab or Shift+Tab")
        if click and press is not None:
            raise ValueError("radio(): choose either click or press")
        self._validate_options(
            'radio',
            click=click,
            expect_checked=expect_checked,
            return_value=return_value,
            index=index,
        )

        radio = self._toggle_by_label(
            label,
            role="radio",
            index=index,
            root=root,
        )
        moves_focus = press in ("Tab", "Shift+Tab")
        if expect_checked is _UNSET:
            expect_checked = self._toggle_value(radio) if moves_focus else True

        if click:
            label_el = radio.locator("xpath=ancestor::label[1]")
            if label_el.count() > 0 and label_el.first.is_visible():
                label_el.first.click(timeout=UI_TIMEOUT_MS)
            else:
                radio.click(timeout=UI_TIMEOUT_MS)

        elif press is not None:
            target = radio
            # The named native input is outside the tab order in smt-radio-group.
            # Its label contains the role=radio element reached by the keyboard.
            if radio.evaluate("""el => el.matches('input[type="radio"][tabindex="-1"]')""", timeout=UI_TIMEOUT_MS):
                target = radio.locator("xpath=ancestor::label[1]").locator('[role="radio"][tabindex="0"]')
            expect(target).to_be_enabled(timeout=UI_TIMEOUT_MS)
            target.focus(timeout=UI_TIMEOUT_MS)
            expect(target).to_be_focused(timeout=UI_TIMEOUT_MS)
            target.press(press, timeout=UI_TIMEOUT_MS)
            if moves_focus:
                expect(target).not_to_be_focused(timeout=UI_TIMEOUT_MS)

        self._expect_toggle(radio, expect_checked)
        if return_value:
            return self._toggle_value(radio)
        return radio

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def choice(
        self,
        label,
        option=None,
        *,
        index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """Pick a group option, or read the pressed option when option is omitted."""
        self._validate_options(
            'choice',
            index=index,
            timeout=timeout,
        )
        root = self._resolve_root(root)
        pattern = self._label_pattern(label)
        named_group = self.page.get_by_role("group", name=pattern)
        controls = root.locator("smt-control").filter(
            has=self.page.locator("label").filter(has_text=pattern, visible=True),
            has_not=named_group,
        )
        group = controls.or_(root.get_by_role("group", name=pattern)).filter(visible=True).nth(index)
        buttons = group.get_by_role("button")
        # Smartup's plain segmented controls use colors; UI Kit exposes ARIA.
        active = buttons.and_(self.page.locator(
            '[aria-pressed="true"], button:not([aria-pressed]).bg-brand-600.text-white'
        )).filter(visible=True)
        if option is None:
            expect(active).to_have_count(1, timeout=timeout)
            return active.inner_text(timeout=timeout).strip()
        button = group.get_by_role("button", name=option, exact=True).first
        expect(button).to_be_visible(timeout=timeout)
        chosen = active.and_(button)
        if not chosen.is_visible():
            button.click(timeout=timeout)
        expect(chosen).to_be_visible(timeout=timeout)
        return button

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def text(self, *values, root="b-page", timeout=UI_TIMEOUT_MS, include_input_values=False):
        """Matnni, opt-in bo'lsa stringlarni readonly input qiymatlarida ham tekshiradi."""
        self._validate_options(
            'text',
            timeout=timeout,
            include_input_values=include_input_values,
        )
        content = self._content_root(None if root == "b-page" else root)
        if content is self.page:
            content = self.page.locator("body")
        expect(content).to_be_visible(timeout=timeout)
        for value in values:
            if value:
                if include_input_values:
                    expect_text_or_readonly_value(self.page, content, value, timeout=timeout)
                else:
                    expect(content).to_contain_text(value, timeout=timeout)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def form_view(
        self,
        label,
        *,
        expect_value=_UNSET,
        return_value=False,
        remove_spaces=False,
        index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """A2 view'dagi readonly ``smt-input`` qiymatini tekshiradi yoki qaytaradi."""
        self._validate_options(
            'form_view',
            return_value=return_value,
            remove_spaces=remove_spaces,
            index=index,
            timeout=timeout,
        )
        labels = self._resolve_root(root).locator(
            "smt-control label, smt-input label"
        ).filter(has_text=self._label_pattern(label), visible=True)
        label_element = labels.nth(index)
        expect(label_element).to_be_visible(timeout=timeout)
        control = label_element.locator(
            "xpath=ancestor::*[self::smt-control or self::smt-input][1]"
        )
        field = control.locator(
            "input:not([type='checkbox']):not([type='radio']):not([type='hidden']), textarea"
        ).first
        expect(field).to_be_visible(timeout=timeout)
        expect(field).to_have_attribute("readonly", re.compile(r".*"), timeout=timeout)

        if expect_value is not _UNSET:
            if remove_spaces:
                if not isinstance(expect_value, str):
                    raise TypeError(
                        "form_view(remove_spaces=True): expect_value string bo'lishi kerak"
                    )
                expected = _whitespace_agnostic_pattern(expect_value, exact=True)
                expect(field).to_have_value(expected, timeout=timeout)
            else:
                expected = expect_value
                if isinstance(expected, str):
                    normalized = " ".join(expected.split())
                    body = r"\s+".join(re.escape(part) for part in normalized.split(" "))
                    expected = re.compile(rf"^\s*{body}\s*$")
                expect(field).to_have_value(expected, timeout=timeout)

        if return_value:
            actual = field.input_value().strip()
            return re.sub(r"\s+", "", actual) if remove_spaces else actual
        return field

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def multiselect(
        self,
        label=None,
        value=_UNSET,
        *,
        name=None,
        expect_value=_UNSET,
        return_value=False,
        clear=False,
        remove=None,
        select_first=False,
        index=0,
        close=True,
        exact=True,
        timeout=UI_TIMEOUT_MS,
        root=None,
    ):
        """A2 multi-select componentini canonical API bilan boshqaradi.

        select_first=True qidiruvni tozalab birinchi ko'rinadigan variantni
        tanlaydi va chipini tekshiradi; value bilan birga berilmaydi.
        remove bitta chipni aniq nomi bo‘yicha olib tashlaydi.
        return_value=True tanlangan chip matnlarini ro'yxat qilib qaytaradi.
        """
        self._validate_options(
            'multiselect',
            return_value=return_value,
            clear=clear,
            select_first=select_first,
            index=index,
            close=close,
            exact=exact,
            timeout=timeout,
        )
        if remove is not None and (not isinstance(remove, str) or not remove.strip()
                                   or clear or select_first or value is not _UNSET):
            raise ValueError("multiselect(): remove needs one chip name and no other selection action")
        if select_first and value is not _UNSET:
            raise ValueError("multiselect(): select_first va value birga berilmaydi")
        root = self._resolve_root(root)
        if label is not None and name is not None:
            raise ValueError("multiselect(): label yoki name dan faqat bittasini bering")
        if label is not None:
            control = self._control(label, index=index, root=root, timeout=timeout)
            select = control.locator("smt-multi-data-select").first
        elif name is not None:
            select = root.locator(f'smt-multi-data-select[formcontrolname="{name}"]').nth(index)
        else:
            raise ValueError("multiselect(): label yoki name berilishi kerak")

        expect(select).to_be_visible(timeout=timeout)
        trigger = select.locator("smt-select-trigger").first
        search = trigger.locator("input").first
        chips = select.locator("smt-tag:visible")

        def values_list(values):
            if values is _UNSET:
                return []
            if isinstance(values, str):
                return [values]
            try:
                return [str(item) for item in values]
            except TypeError:
                return [str(values)]

        if clear:
            clear_buttons = chips.get_by_role("button", name="Remove this tag", exact=True)
            for _ in range(clear_buttons.count()):
                clear_buttons.first.click(timeout=timeout)
            expect(chips).to_have_count(0, timeout=timeout)

        if remove is not None:
            chip = chips.filter(has_text=re.compile(rf"^\s*{re.escape(remove)}\s*$"))
            expect(chip).to_have_count(1, timeout=timeout)
            chip.get_by_role("button", name="Remove this tag", exact=True).click(timeout=timeout)
            expect(chip).to_have_count(0, timeout=timeout)

        selected_values = values_list(value)
        menu_trigger = select.locator('[role="button"][aria-haspopup="menu"]').first
        # CDK can replace the overlay after a selection. Resolve the trigger's
        # current aria-controls on each Playwright action, including retries.
        menu = menu_trigger.locator("xpath=id(@aria-controls)")
        key_field = select.get_attribute("smtkeyfield", timeout=timeout)

        def search_dropdown(query):
            expect(search).to_be_editable(timeout=timeout)
            current_query = search.input_value(timeout=timeout)
            if menu_trigger.get_attribute("aria-expanded", timeout=timeout) != "true":
                with _expect_lookup_query(self.page, current_query, key_field, timeout=timeout):
                    trigger.click(timeout=timeout)
            expect(menu).to_be_visible(timeout=timeout)
            if current_query != query:
                # The old options remain visible while the debounced search loads.
                with _expect_lookup_query(self.page, query, key_field, timeout=timeout):
                    search.fill(query, timeout=timeout)
            expect(menu.get_by_text(re.compile(r"^\s*(?:Загрузка\.\.\.|Ищем результаты)\s*$")).filter(visible=True).first).to_be_hidden(timeout=timeout)
            expect(search).to_have_value(query, timeout=timeout)

        def matching_text(items, option_text):
            pattern = re.escape(option_text)
            matcher = re.compile(rf"^\s*{pattern}\s*$" if exact else pattern)
            return items.filter(has_text=matcher).or_(
                items.filter(has=self.page.get_by_text(matcher))
            ).first

        def close_dropdown():
            # Wait through a CDK remount until the trigger is closed or its
            # currently controlled menu is ready to receive Escape.
            collapsed = menu_trigger.locator('xpath=self::*[not(@aria-expanded="true")]')
            expect(menu.or_(collapsed).first).to_be_visible(timeout=timeout)
            if menu.is_visible():
                menu.press("Escape", timeout=timeout)
            expect(menu_trigger).not_to_have_attribute("aria-expanded", "true", timeout=timeout)
            expect(menu).to_be_hidden(timeout=timeout)

        options = menu.get_by_role("menuitemcheckbox")
        for index_in_list, option_text in enumerate(selected_values):
            search_dropdown(option_text)
            option = matching_text(options, option_text)
            expect(option).to_be_visible(timeout=timeout)
            option.click(timeout=timeout)
            if index_in_list + 1 < len(selected_values):
                if expect_value is _UNSET:
                    expect(matching_text(chips, option_text)).to_be_visible(timeout=timeout)
                close_dropdown()

        if select_first:
            search_dropdown("")
            option = options.first
            expect(option).to_be_visible(timeout=timeout)
            selected_values = [" ".join(option.inner_text(timeout=timeout).split())]
            option.click(timeout=timeout)

        expected_values = selected_values if expect_value is _UNSET else values_list(expect_value)
        for option_text in expected_values:
            expect(matching_text(chips, option_text)).to_be_visible(timeout=timeout)

        if close and (selected_values or remove is not None):
            close_dropdown()
        if return_value:
            return [" ".join(text.split()) for text in chips.all_inner_texts() if text.strip()]
        return select

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def ui_select(
        self,
        label=None,
        value=_UNSET,
        *,
        ng_model=None,
        expect_value=_UNSET,
        return_value=False,
        clear=False,
        search_text=None,
        exact=True,
        index=0,
        root=None,
        timeout=UI_TIMEOUT_MS,
    ):
        """A2 ``smt-select``da qidiruvdan keyin valuega mos optionni tanlaydi; component Locator qaytaradi.

        search_text faqat qidiruv uchun. exact tanlash va assertionga taalluqli.
        Faqat search_text berilsa mos variant yoki bo'sh natija kutiladi.
        Keyin oldingi matn tiklanadi va menyu tanlovsiz yopiladi.
        """
        self._validate_options(
            'ui_select',
            return_value=return_value,
            clear=clear,
            exact=exact,
            index=index,
            timeout=timeout,
        )
        if clear and (value is not _UNSET or search_text is not None):
            raise ValueError("ui_select(): clear cannot be combined with a selection or search")
        root = self._resolve_root(root)
        if label is not None and ng_model is not None:
            raise ValueError("ui_select(): label yoki ng_model dan faqat bittasini bering")
        if label is not None:
            control = self._control(label, index=index, root=root, timeout=timeout)
            select = control.locator("smt-select").first
        elif ng_model is not None:
            model_name = str(ng_model)
            short_name = model_name.removeprefix("d.")
            select = root.locator(
                f'smt-select[formcontrolname="{model_name}"], '
                f'smt-select[formcontrolname="{short_name}"]'
            ).nth(index)
        else:
            raise ValueError("ui_select(): label yoki ng_model berilishi kerak")

        trigger = select.locator("smt-select-trigger").first
        selected = trigger.locator("input:not([type='checkbox']):not([type='radio'])").first
        expect(select).to_be_visible(timeout=timeout)
        expect(trigger).to_be_visible(timeout=timeout)
        caption = trigger.locator("span.truncate").first
        # An empty non-searchable select keeps a zero-height caption. Its
        # visible trigger still accepts clicks to reopen the dropdown.
        field = selected.filter(visible=True)
        expect(field.or_(caption).first).to_be_attached(timeout=timeout)
        searchable = field.is_visible()
        if not searchable:
            selected = caption
        if search_text is not None and not searchable:
            raise ValueError("ui_select(): search_text qidiruv inputi mavjud select uchun beriladi")

        if clear:
            icon = trigger.get_by_test_id("smt-select-trigger-icon").filter(
                has=self.page.locator('svg-icon[aria-label="x-01-icon"]')
            )
            trigger.hover(timeout=timeout)
            placeholder = caption.and_(self.page.locator(".text-gray-500"))
            already_empty = (
                selected.input_value(timeout=timeout) == "" if searchable else placeholder.count() > 0
            )
            if not already_empty or icon.is_visible():
                icon.click(timeout=timeout)
                expect(icon).to_be_hidden(timeout=timeout)
                if searchable:
                    expect(selected).to_have_value("", timeout=timeout)
                    selected.press("Escape", timeout=timeout)
                else:
                    trigger.press("Escape", timeout=timeout)
                    expect(placeholder).to_be_attached(timeout=timeout)
                dropdown = self.page.locator(".cdk-overlay-container smt-select-dropdown:visible")
                expect(dropdown).to_have_count(0, timeout=timeout)

        if value is _UNSET and search_text is not None:
            query = str(search_text)
            previous = selected.input_value(timeout=timeout)
            dropdown = self.page.locator(".cdk-overlay-container smt-select-dropdown:visible")
            selected.click(timeout=timeout)
            expect(selected).to_be_focused(timeout=timeout)
            selected.fill(query, timeout=timeout)
            expect(dropdown).to_have_count(1, timeout=timeout)
            options = dropdown.locator("li:visible").filter(has_text=re.compile(re.escape(query), re.I))
            empty = dropdown.get_by_text("Ничего не найдено", exact=True)
            expect(options.first.or_(empty).first).to_be_visible(timeout=timeout)
            # Escape closes this component but leaves the query in its input.
            # Restore the displayed label without choosing an option.
            if previous != query:
                selected.fill(previous, timeout=timeout)
            selected.press("Escape", timeout=timeout)
            expect(dropdown).to_be_hidden(timeout=timeout)
            expect(selected).to_have_value(previous, timeout=timeout)

        if value is not _UNSET:
            option_text = str(value)
            trigger.click(timeout=timeout)
            if search_text is not None:
                selected.fill(str(search_text), timeout=timeout)
            dropdown = self.page.locator(
                ".cdk-overlay-container smt-select-dropdown:visible"
            ).last
            expect(dropdown).to_be_visible(timeout=timeout)
            matcher = (
                re.compile(rf"^\s*{re.escape(option_text)}\s*$")
                if exact else re.compile(re.escape(option_text))
            )
            options = dropdown.locator("li:visible")
            option = options.filter(has_text=matcher).or_(
                options.filter(has=self.page.get_by_text(matcher))
            ).first
            expect(option).to_be_visible(timeout=timeout)
            option.click(timeout=timeout)
            if dropdown.is_visible():
                self.page.keyboard.press("Escape")
            expect(dropdown).to_be_hidden(timeout=timeout)

        expected = expect_value
        if expected is _UNSET and value is not _UNSET:
            expected = str(value)
        if expected is not _UNSET:
            if isinstance(expected, str):
                normalized = " ".join(expected.split())
                body = r"\s+".join(re.escape(part) for part in normalized.split(" "))
                expected = re.compile(rf"^\s*{body}\s*$" if exact else body)
            if searchable:
                expect(selected).to_have_value(expected, timeout=timeout)
            else:
                expect(selected).to_have_text(expected, timeout=timeout)
        if return_value:
            actual = selected.input_value() if searchable else selected.inner_text()
            return " ".join(actual.split())
        return select

    # ------------------------------------------------------------------------------------------------------------------

    def _visible_modal_candidates(self, root="body"):
        """Ko'rinadigan A2/CDK dialog rootlarini qaytaradi."""
        root = self._resolve_root(root)
        return root.locator("[role='dialog']:visible")

    # ------------------------------------------------------------------------------------------------------------------

    def _visible_error_locator(self, root="body"):
        error_text = re.compile(r"ошибка|error|URL\s*:|Uri\s*:", re.IGNORECASE)
        return self._visible_modal_candidates(root=root).filter(
            has_text=error_text
        ).last

    # ------------------------------------------------------------------------------------------------------------------

    def _visible_error_text(self, root="body"):
        error = self._visible_error_locator(root=root)
        if error.count() == 0 or not error.is_visible():
            return ""
        return re.sub(r"\s+", " ", error.inner_text()).strip()

    # ------------------------------------------------------------------------------------------------------------------

    def _visible_loaders(self, root):
        # The shell renders its full-page overlay outside main and grid roots.
        return root.locator(".smt-skeleton:visible, [aria-busy='true']:visible").or_(
            self.page.locator('app-global-page-loader [aria-busy="true"]:visible')
        )

    def _wait_for_loader(
        self,
        timeout=UI_TIMEOUT_MS,
        *,
        appear_timeout=A2_LOADER_APPEARANCE_MS,
        root=None,
        stop_on_model_error=False,
    ):
        """A2 skeleton/busy holati paydo bo'lsa, to'liq tugashini kutadi."""
        deadline = monotonic() + timeout / 1000 if timeout else None

        def remaining_ms():
            # Playwright treats zero as unlimited, including at an expired deadline.
            return max(1, int((deadline - monotonic()) * 1000)) if deadline is not None else 0

        root = self._content_root(root)
        shell_selector = 'app-global-page-loader [aria-busy="true"]'
        loaders = self._visible_loaders(root)
        # A short auto-waiting assertion can start a locator handler and
        # expire while it authenticates. Observe DOM appearance without action
        # prechecks; the full completion assertions below may run the handler.
        if timeout:
            appear_timeout = min(appear_timeout, remaining_ms())
        if appear_timeout > 0:
            page_selector = f"{shell_selector}, {_MODEL_LOAD_ERROR}, {ERROR_MARKER}" if stop_on_model_error else shell_selector
            root.locator(":scope").evaluate_all(
                """(roots, [windowMs, pageSelector]) => new Promise(resolve => {
                    const visibleNode = node => {
                        const box = node.getBoundingClientRect();
                        return getComputedStyle(node).visibility === 'visible'
                            && box.width > 0 && box.height > 0;
                    };
                    const visible = () =>
                        [...document.querySelectorAll(pageSelector)].some(visibleNode)
                        || roots.some(root =>
                            [...root.querySelectorAll('.smt-skeleton, [aria-busy="true"]')].some(visibleNode));
                    if (visible()) { resolve(); return; }
                    let timer;
                    const finish = () => {
                        clearTimeout(timer);
                        observer.disconnect();
                        resolve();
                    };
                    const observer = new MutationObserver(() => { if (visible()) finish(); });
                    observer.observe(document.documentElement, {
                        subtree: true, childList: true, attributes: true
                    });
                    timer = setTimeout(finish, windowMs);
                })""", [appear_timeout, page_selector],
            )

        if stop_on_model_error:
            # A failed model can replace the form while its loader is still present.
            ready = self.page.locator("html").filter(has_not=loaders)
            error = self.page.locator(ERROR_MARKER).or_(self.page.locator(f"{_MODEL_LOAD_ERROR}:visible")).first
            expect(ready.or_(error).first, "A2 sahifa loaderi band").to_be_attached(timeout=remaining_ms())
            check_observed_error(self.page)
            if error.is_visible():
                expectation_gate(self.page, "application_error")
                expect_no_application_error(self.page, f"{_MODEL_LOAD_ERROR}:visible", timeout=0)
                expectation_gate(self.page, "loader")
        expect(loaders, "A2 sahifa loaderi yoki tekshirilayotgan qism band").to_have_count(0, timeout=remaining_ms())
        return True

    # ------------------------------------------------------------------------------------------------------------------

    def wait_for_loader(self, timeout=UI_TIMEOUT_MS):
        self._validate_options(
            'wait_for_loader',
            timeout=timeout,
        )
        return self._wait_for_loader(timeout=timeout)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    @report_page_expectation
    def expect_page(
        self,
        heading=None,
        url=None,
        timeout=UI_TIMEOUT_MS,
        check_unblocked=True,
        root=None,
        *,
        check_no_error=True,
    ):
        """A2 sahifaning manzili, ko‘rinadigan sarlavhasi va loaderini tekshiradi.

        Loader va error tekshiruvi global; ``root`` heading uchun ishlatiladi.
        Forma yuklanish xatosi loader va sarlavhani kutishda ham hisobga olinadi.
        """
        self._validate_options(
            'expect_page',
            timeout=timeout,
            check_unblocked=check_unblocked,
            check_no_error=check_no_error,
        )
        if heading is None and url is None:
            raise ValueError("expect_page: kamida 'heading' yoki 'url' berilishi kerak")

        if url is not None:
            pattern = url if isinstance(url, re.Pattern) else re.compile(re.escape(url))
            expectation_gate(self.page, "url")
            expect(self.page).to_have_url(pattern, timeout=timeout)

        if check_no_error:
            watch_errors(self.page)

        if check_unblocked:
            self.page._smartup_page_requests.wait_for_confirmation(timeout)

        if heading is not None:
            expectation_gate(self.page, "heading")
            scope = self._content_root(root)
            role_heading = scope.get_by_role("heading").filter(has_text=heading, visible=True)
            text_heading = scope.get_by_text(
                heading, exact=not isinstance(heading, re.Pattern)
            ).filter(visible=True)
            ready = self.page.locator("html").filter(has=role_heading.or_(text_heading))
            if check_unblocked:
                ready = ready.filter(has_not=self._visible_loaders(self.page))
            marker = self.page.locator(ERROR_MARKER)
            outcome = ready.or_(marker) if check_no_error else ready
            expect(outcome.first, "A2 sahifa sarlavhasi va loader holati").to_be_attached(timeout=timeout)
            if check_no_error and marker.count():
                check_observed_error(self.page)
                # A recovered model alert cannot satisfy the heading assertion.
                expect(ready.first).to_be_attached(timeout=timeout)
        elif check_unblocked:
            # A URL can change before Angular mounts its form or starts loading.
            expectation_gate(self.page, "loader")
            self._wait_for_loader(timeout=timeout, root=self.page, stop_on_model_error=check_no_error)
        if check_no_error:
            check_observed_error(self.page)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def grid(
        self,
        text=None,
        *contains,
        root="b-grid",
        click=False,
        checkbox=None,
        state=None,
        return_bool=False,
        remove_spaces=True,
    ):
        """A2 ``smt-data-table`` qatorlarini BasePage contracti bilan boshqaradi."""
        self._validate_options(
            'grid',
            click=click,
            return_bool=return_bool,
            remove_spaces=remove_spaces,
        )
        if checkbox not in (None, "row", "all"):
            raise ValueError('grid(checkbox=...): "row" yoki "all" bo\'lishi kerak')
        if state not in (None, "empty"):
            raise ValueError('grid(state=...): faqat "empty" qo\'llanadi')
        if state is not None and (text is not None or contains or click or checkbox is not None):
            raise ValueError("grid(state=...) qator/click/checkbox amallari bilan birga ishlatilmaydi")
        if return_bool and (contains or click or checkbox is not None):
            raise ValueError("grid(return_bool=True) contains/click/checkbox bilan birga ishlatilmaydi")
        if checkbox == "all" and (text is not None or contains or click):
            raise ValueError('grid(checkbox="all") text/contains/click bilan birga ishlatilmaydi')
        if text is None and contains:
            raise ValueError("grid(*contains) uchun text berilishi kerak")
        if click and text is None:
            raise ValueError("grid(click=True) uchun text berilishi kerak")
        if checkbox == "row" and text is None:
            raise ValueError('grid(checkbox="row") uchun text berilishi kerak')
        if text is None and state is None and checkbox is None:
            raise ValueError("grid(): text, state yoki checkbox dan bittasini bering")

        if root is None or root == "b-grid" or root is self.page:
            grid = self._content_root(None).locator(
                "smt-data-table, smt-table"
            ).filter(visible=True).first
        else:
            grid = self._resolve_root(root)

        rows = grid.locator(".smt-data-row")
        no_data = grid.get_by_text(re.compile(r"^\s*(нет данных|нет результатов)\s*$", re.IGNORECASE))
        if return_bool:
            if state == "empty":
                return no_data.is_visible()
            row_text = _whitespace_agnostic_pattern(text) if remove_spaces else text
            return rows.filter(has_text=row_text).first.is_visible()

        expect(grid).to_be_visible(timeout=UI_TIMEOUT_MS)
        # When the requested row is still missing, its appearance is the
        # readiness signal. A row already on screen can predate a refresh.
        row_text = _whitespace_agnostic_pattern(text) if remove_spaces and text is not None else text
        row = rows.filter(has_text=row_text).first if text is not None else None
        rendered = self.page._smartup_page_requests.grid_result_rendered(grid)
        if not rendered and row is not None and not row.is_visible():
            expect(row).to_be_visible(timeout=UI_TIMEOUT_MS)
            rendered = True
        if rendered:
            self._wait_for_loader(timeout=UI_TIMEOUT_MS, root=grid, appear_timeout=0)
        else:
            self._wait_for_loader(timeout=UI_TIMEOUT_MS, root=grid)

        if state == "empty":
            expect(no_data).to_be_visible(timeout=UI_TIMEOUT_MS)
            return grid

        if checkbox == "all":
            toggle = grid.get_by_role("checkbox").first
            expect(toggle).to_be_visible(timeout=UI_TIMEOUT_MS)
            self._set_toggle(toggle, True)
            return toggle

        expect(row).to_be_visible(timeout=UI_TIMEOUT_MS)
        for value in contains:
            expected = _whitespace_agnostic_pattern(value) if remove_spaces else value
            expect(row).to_contain_text(expected, timeout=UI_TIMEOUT_MS)
        if checkbox == "row":
            toggle = row.get_by_role("checkbox").first
            expect(toggle).to_be_visible(timeout=UI_TIMEOUT_MS)
            self._set_toggle(toggle, True)
        if click:
            row.click(timeout=UI_TIMEOUT_MS)
        return row

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def grid_controller(
        self,
        *,
        search=None,
        expand=None,
        reload=False,
        open_filter=False,
        open_setting=False,
        root="b-grid-controller",
    ):
        """A2 list search va page-size controlini boshqaradi."""
        self._validate_options(
            'grid_controller',
            reload=reload,
            open_filter=open_filter,
            open_setting=open_setting,
        )
        root = self._content_root(None if root == "b-grid-controller" else root)
        reload_button = root.locator('smt-data-table-menu smt-button-group-item[smtvalue="reload"] button').first
        if search is not None:
            self.page._smartup_page_requests.wait_for_initial_table(UI_TIMEOUT_MS)
            query = str(search)
            field = root.locator("input[type='search']").filter(visible=True).first
            expect(field).to_be_visible(timeout=UI_TIMEOUT_MS)
            # A2 restores the applied search when returning from an edit form.
            # Submitting the same text again can be deduplicated by the grid.
            if query and field.input_value(timeout=UI_TIMEOUT_MS) == query and reload_button.is_visible():
                reload_button.click(timeout=UI_TIMEOUT_MS)
                self._wait_for_loader(timeout=UI_TIMEOUT_MS, root=root)
                return
            field.click(timeout=UI_TIMEOUT_MS)
            field.press("ControlOrMeta+A", timeout=UI_TIMEOUT_MS)
            field.press("Backspace", timeout=UI_TIMEOUT_MS)
            if query:
                field.fill(query, timeout=UI_TIMEOUT_MS)
            expect(field).to_have_value(query, timeout=UI_TIMEOUT_MS)
            field.press("Enter", timeout=UI_TIMEOUT_MS)
            self._wait_for_loader(timeout=UI_TIMEOUT_MS, root=root)
            return

        if expand is not None:
            expand_value = str(expand)
            if expand_value not in {"50", "100", "500", "1000"}:
                raise ValueError(
                    'grid_controller(expand=...): "50", "100", "500" yoki "1000" bo\'lishi kerak'
                )
            page_size = root.get_by_role(
                "button",
                name=re.compile(r"Строк на странице|Rows per page", re.IGNORECASE),
            ).first
            expect(page_size).to_be_visible(timeout=UI_TIMEOUT_MS)
            page_size.click(timeout=UI_TIMEOUT_MS)
            option = self.page.locator(".cdk-overlay-container:visible").get_by_text(
                expand_value,
                exact=True,
            ).filter(visible=True).first
            expect(option).to_be_visible(timeout=UI_TIMEOUT_MS)
            option.click(timeout=UI_TIMEOUT_MS)
            self._wait_for_loader(timeout=UI_TIMEOUT_MS, root=root)
            return

        action = None
        if reload:
            action = reload_button
        elif open_filter:
            action = root.locator("smt-data-table-filter button").first
        elif open_setting:
            action = root.locator('smt-data-table-menu smt-button-group-item[smtvalue="menu"] button').first
        if action is None:
            raise ValueError(
                'grid_controller(): search, expand="50"/"100"/"500"/"1000", reload, open_filter yoki open_setting dan bittasini bering'
            )
        expect(action).to_be_visible(timeout=UI_TIMEOUT_MS)
        if open_setting:
            self.page._smartup_page_requests.wait_for_grid_settings(UI_TIMEOUT_MS)
        action.click(timeout=UI_TIMEOUT_MS)
        if reload:
            self._wait_for_loader(timeout=UI_TIMEOUT_MS, root=root)
        elif open_filter:
            panel = self.page.locator("smt-data-table-filter-modal").filter(visible=True)
            expect(panel.get_by_role("button", name="Закрыть фильтры", exact=True)).to_be_visible(
                timeout=UI_TIMEOUT_MS
            )
            # Smartup opens the panel before loading its field definitions.
            self._wait_for_loader(root=panel, timeout=UI_TIMEOUT_MS)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def grid_setting(self, *, menu_name, field_name, search_name=None, timeout=UI_TIMEOUT_MS):
        """Grid settingda ustunni va ixtiyoriy search maydonini yoqadi.

        A2 table-setting va search-setting dialoglarini boshqaradi va
        saqlangan ustun indeksini qaytaradi.
        """
        self._validate_options(
            'grid_setting',
            timeout=timeout,
        )
        for argument_name, value in (("menu_name", menu_name), ("field_name", field_name)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"grid_setting(): {argument_name} bo'sh bo'lmagan string bo'lishi kerak")
        if search_name is not None and (not isinstance(search_name, str) or not search_name.strip()):
            raise ValueError("grid_setting(): search_name None yoki bo'sh bo'lmagan string bo'lishi kerak")

        grid = self._content_root(None).locator("smt-data-table").filter(visible=True).first
        expect(grid).to_be_visible(timeout=timeout)

        self.grid_controller(open_setting=True)
        menu = self.page.get_by_role("menu").filter(visible=True).last
        expect(menu).to_be_visible(timeout=timeout)
        menu.get_by_role("menuitem", name=menu_name, exact=True).click(timeout=timeout)

        setting_dialog = self.page.get_by_role("dialog").filter(
            has=self.page.get_by_role("heading", name="Настройки таблицы", exact=True)
        ).first
        expect(setting_dialog).to_be_visible(timeout=timeout)
        active_fields = setting_dialog.locator(".smt-main-list")
        active_field = active_fields.get_by_title(field_name, exact=True)
        inactive_field = setting_dialog.get_by_role("button", name=field_name, exact=True).filter(visible=True).first
        expect(active_field.filter(visible=True).or_(inactive_field).first).to_be_visible(timeout=timeout)
        if not active_field.is_visible():
            inactive_field.click(timeout=timeout)
        expect(active_field).to_be_visible(timeout=timeout)

        # A settings Save refreshes the list. Its response can arrive after
        # another settings Save or a search and reset both rows and selection.
        # Serialize each Save with its own completed table request, rather
        # than relying on a loader shared by overlapping refreshes.
        route = urlsplit(self.page.url)
        table_paths = a2_request_paths(route.path)

        def table_refresh(request):
            target = urlsplit(request.url)
            page_path, separator, action = target.path.rpartition(":")
            if (request.method != "POST" or not separator or not action
                    or (target.scheme, target.netloc) != (route.scheme, route.netloc)
                    or page_path not in table_paths):
                return False
            # Some grids use a named query such as offset_history_list:offset.
            # Match the grid-query contract, excluding model/action requests.
            try:
                payload = request.post_data_json
            except (PlaywrightError, ValueError, TypeError):
                return False
            params = payload.get("p") if isinstance(payload, dict) else None
            return (isinstance(params, dict)
                    and isinstance(params.get("column"), list)
                    and {"filter", "sort", "offset", "limit"}.issubset(params))

        def save_settings(dialog):
            started = set()

            def remember(request):
                if table_refresh(request):
                    started.add(request)

            self.page.on("request", remember)
            try:
                with self.page.expect_event(
                    "requestfinished", predicate=lambda request: request in started,
                    timeout=timeout,
                ) as refreshed:
                    dialog.get_by_role("button", name="Сохранить", exact=True).filter(visible=True).first.click(timeout=timeout)
            finally:
                self.page.remove_listener("request", remember)
            response = refreshed.value.response()
            if response is None or response.status != 200:
                raise AssertionError("grid_setting(): table refresh failed after Save")
            expect(dialog).not_to_be_visible(timeout=timeout)
            self._wait_for_loader(timeout=timeout, appear_timeout=0)

        save_settings(setting_dialog)

        if search_name is not None:
            self.grid_controller(open_setting=True)
            search_menu = self.page.get_by_role("menu").filter(visible=True).last
            expect(search_menu).to_be_visible(timeout=timeout)
            search_menu.get_by_role("menuitem", name="Настройки поиска", exact=True).click(timeout=timeout)

            search_dialog = self.page.get_by_role("dialog").filter(
                has=self.page.get_by_role("heading", name="Настройки поиска", exact=True)
            ).first
            expect(search_dialog).to_be_visible(timeout=timeout)
            search_option = search_dialog.locator("label[smt-checkbox]").filter(
                has_text=_whitespace_agnostic_pattern(search_name, exact=True)
            ).first
            expect(search_option).to_be_visible(timeout=timeout)
            self._set_toggle(search_option.get_by_role("checkbox"), True, timeout=timeout)
            save_settings(search_dialog)

        # Calculate the grid_cell() index from one rendered header row. The
        # grid can replace that row after Save, including between locator reads.
        headers = grid.locator(".smt-grid-header:visible").first.locator(":scope > div[data-smt-col-key]")
        header = headers.filter(has_text=_whitespace_agnostic_pattern(field_name, exact=True), visible=True).first
        return header.evaluate(
            """element => Array.from(element.parentElement.querySelectorAll(':scope > div[data-smt-col-key]'))
                .indexOf(element)""",
            timeout=timeout,
        )

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def grid_cell(
        self,
        row,
        index,
        *,
        expect_value=_UNSET,
        return_value=False,
        remove_spaces=False,
    ):
        """A2 cell matni yoki undagi input qiymatini index bo'yicha tekshiradi/o'qiydi."""
        self._validate_options(
            'grid_cell',
            index=index,
            return_value=return_value,
            remove_spaces=remove_spaces,
        )

        # Resolve both row layouts again if the table re-renders while waiting.
        primary = self.page.locator(".smt-data-cell")
        fallback = row.filter(has_not=primary).locator("[role='cell'], [data-smt-col-key]")
        cell = row.locator(".smt-data-cell").or_(fallback).nth(index)
        expect(cell).to_be_visible(timeout=UI_TIMEOUT_MS)
        # Virtualized rows render on scroll. Reading a cell also works when
        # the table's scroll container covers its pointer hit target.
        cell.evaluate(
            "element => element.scrollIntoView({block: 'nearest', inline: 'nearest'})",
            timeout=UI_TIMEOUT_MS,
        )
        if expect_value is _UNSET and not return_value:
            return cell

        field = cell.locator("input:not([type='checkbox']):not([type='radio']):not([type='hidden']), textarea").filter(visible=True)
        # The editor host can appear before its native input becomes visible.
        if cell.locator("smt-input").filter(visible=True).count() == 1:
            expect(field.first).to_be_visible(timeout=UI_TIMEOUT_MS)
        has_field = field.count() == 1
        if expect_value is not _UNSET:
            expected = _whitespace_agnostic_pattern(expect_value) if remove_spaces else str(expect_value)
            if has_field:
                expect(field).to_have_value(expected, timeout=UI_TIMEOUT_MS)
            else:
                expect(cell).to_contain_text(expected, timeout=UI_TIMEOUT_MS)
        if return_value:
            value = (field.input_value(timeout=UI_TIMEOUT_MS) if has_field else cell.inner_text(timeout=UI_TIMEOUT_MS)).strip()
            return re.sub(r"\s+", "", value) if remove_spaces else " ".join(value.split())
        return cell

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def navigate_to(
        self,
        tab="Главное",
        name="Организации",
        timeout=UI_TIMEOUT_MS,
    ):
        """A2 shell menu tabidan menuitem orqali boshqa A2 formani ochadi."""
        self._validate_options(
            'navigate_to',
            timeout=timeout,
        )
        root = self._resolve_root("header")
        tab_button = root.get_by_role("button", name=tab, exact=True).filter(visible=True)
        expect(tab_button).to_have_count(1, timeout=timeout)
        expect(tab_button).to_be_visible(timeout=timeout)
        tab_button.click(timeout=timeout)

        menu = self.page.locator(
            ".cdk-overlay-container [role='menu']:visible"
        ).last
        expect(menu).to_be_visible(timeout=timeout)
        item = menu.get_by_role("menuitem", name=name, exact=True).filter(visible=True)
        expect(item).to_have_count(1, timeout=timeout)
        expect(item).to_be_visible(timeout=timeout)
        item.click(timeout=timeout)
        self.wait_for_loader(timeout=timeout)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def navigate_to_form(
        self,
        *,
        navbar_tab,
        menu_column,
        menu_item,
        page_links=None,
        add_icon=False,
        timeout=UI_TIMEOUT_MS,
    ):
        """BasePage navigate_to_form kontraktini A2 shell orqali bajaradi.

        menu_column berilsa shu nomli ko'rinadigan guruh/submenu talab qilinadi.
        page_links string yoki ketma-ket linklar ro'yxati bo'lishi mumkin.
        """
        self._validate_options(
            'navigate_to_form',
            add_icon=add_icon,
            timeout=timeout,
        )
        links = [] if page_links is None else [page_links] if isinstance(page_links, str) else list(page_links)
        header = self._resolve_root("header")
        tab_button = header.get_by_role("button", name=navbar_tab, exact=True).filter(visible=True)
        expect(tab_button).to_have_count(1, timeout=timeout)
        expect(tab_button).to_be_visible(timeout=timeout)
        if tab_button.get_attribute("aria-expanded") != "true":
            tab_button.click(timeout=timeout)
        menu = self.page.locator(
            ".cdk-overlay-container [role='menu']:visible"
        ).last
        expect(menu).to_be_visible(timeout=timeout)
        column = menu
        if menu_column is not None:
            column_heading = menu.get_by_role(
                "heading", name=_whitespace_agnostic_pattern(menu_column, exact=True)
            ).filter(visible=True)
            expect(column_heading).to_have_count(1, timeout=timeout)
            # CDK menu guruhini heading orqali scope qilamiz; ustun argumenti
            # butun menyudan tasodifiy birinchi itemni tanlash uchun tashlanmaydi.
            column = column_heading.locator(
                "xpath=ancestor-or-self::*[@role='group' or @role='menuitem' "
                "or self::section or self::li][1]"
            )
            expect(column).to_be_visible(timeout=timeout)
            if column.get_attribute("aria-haspopup") == "menu":
                column.click(timeout=timeout)
                column = self.page.get_by_role("menu").filter(visible=True).last
                expect(column).to_be_visible(timeout=timeout)
        item = column.get_by_role("menuitem", name=menu_item, exact=True).filter(visible=True)
        expect(item).to_have_count(1, timeout=timeout)
        expect(item).to_be_visible(timeout=timeout)

        target = item
        if add_icon:
            item_row = item.locator("xpath=ancestor::*[self::li or @role='menuitem'][1]")
            add_target = item_row.get_by_role("menuitem").filter(
                has=self.page.locator('smt-icon[key="plus"]')
            )
            expect(add_target).to_be_visible(timeout=timeout)
            target = add_target
        target.click(timeout=timeout)
        self.wait_for_loader(timeout=timeout)

        for page_link in links:
            link = self.page.get_by_role("link").filter(has_text=page_link).filter(visible=True)
            expect(link).to_have_count(1, timeout=timeout)
            expect(link).to_be_visible(timeout=timeout)
            link.click(timeout=timeout)
            self.wait_for_loader(timeout=timeout)
        return target

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def switch_filial(
        self,
        name=None,
        timeout=UI_TIMEOUT_MS,
        *,
        first_filial=False,
    ):
        """A2 shell filial selectori orqali filialni almashtiradi."""
        self._validate_options(
            'switch_filial',
            timeout=timeout,
            first_filial=first_filial,
        )
        if first_filial and name is not None:
            raise ValueError("switch_filial(): name va first_filial=True birga berilmaydi")
        if not first_filial and name is None:
            raise ValueError("switch_filial(): name yoki first_filial=True berilishi kerak")

        root = self._resolve_root("header")
        trigger = root.locator(
            'button[data-project-filial-trigger], '
            'button[data-testid*="project-filial"]'
        ).or_(
            root.get_by_role(
                "button",
                name=re.compile(r"^\s*(?:TRADE|SFA)\b", re.IGNORECASE),
            )
        ).filter(visible=True).first

        expect(trigger).to_be_visible(timeout=timeout)
        trigger.click(timeout=timeout)
        filial_list = self.page.get_by_test_id(
            "shell-project-filial--filial-list"
        )
        expect(filial_list).to_be_visible(timeout=timeout)
        target_name = name
        if first_filial:
            target_name = first_non_admin_filial(
                filial_list.get_by_role("option").all_inner_texts()
            )
        option = filial_list.get_by_role("option", name=target_name, exact=True).first
        expect(option).to_be_visible(timeout=timeout)
        option.click(timeout=timeout)
        expect(trigger).to_contain_text(target_name, timeout=timeout)
        self.wait_for_loader(timeout=timeout)
        record_filial(self.page, target_name)
        return option

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def confirm_biruni(
        self,
        expected_text=None,
        button_name="да",
    ):
        """A2/CDK confirm dialogini tasdiqlaydi."""
        matcher = (
            button_name
            if isinstance(button_name, re.Pattern)
            else re.compile(rf"^\s*{re.escape(str(button_name))}\s*$", re.IGNORECASE)
        )
        confirm = self._visible_modal_candidates(root="body").filter(
            has=self.page.get_by_role("button", name=matcher)
        ).last
        expect(confirm).to_be_visible(timeout=UI_TIMEOUT_MS)
        if expected_text:
            expect(confirm).to_contain_text(expected_text, timeout=UI_TIMEOUT_MS)
        button = confirm.get_by_role("button", name=matcher).first
        expect(button).to_be_visible(timeout=UI_TIMEOUT_MS)
        with self.page._smartup_page_requests.confirming():
            button.click(timeout=UI_TIMEOUT_MS)
            expect(confirm).to_be_hidden(timeout=UI_TIMEOUT_MS)

    # ------------------------------------------------------------------------------------------------------------------

    @angular_action
    def close_biruni_alert(self, *expected_text):
        """Ko'rinadigan A2/CDK error dialogini tekshiradi va yopadi."""
        alert = self._visible_error_locator(root="body")
        expect(alert).to_be_visible(timeout=UI_TIMEOUT_MS)
        for value in expected_text:
            if value:
                expect(alert).to_contain_text(value, timeout=UI_TIMEOUT_MS)

        close = alert.get_by_role(
            "button",
            name=re.compile(r"закрыть|close|×", re.IGNORECASE),
        ).filter(visible=True).first
        expect(close).to_be_visible(timeout=UI_TIMEOUT_MS)
        close.click(timeout=UI_TIMEOUT_MS)
        expect(alert).to_be_hidden(timeout=UI_TIMEOUT_MS)
