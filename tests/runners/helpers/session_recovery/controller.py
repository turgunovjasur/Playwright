"""One A2 reauthentication owner per business test page, independent of testcase."""
from contextlib import contextmanager
from itertools import zip_longest
import re
import sys
from urllib.parse import unquote, urlsplit
from weakref import WeakKeyDictionary

import allure
from playwright.sync_api import expect

from .reads import (ReadRequest, SessionRecoveryError, dismiss_denied_read, observed_form_read,
                    pending_list_destination, prepare_resume)
from utils.license_errors import LICENSE_DENIAL
from tests.runners.helpers.environment import ModuleEnvironmentError
from utils.base_pages.angular_page_errors import MODEL_ALERT, check_observed_error, finish_model_recovery


ACTIVE_SESSIONS = WeakKeyDictionary()
AUTH_TIMEOUT = 30_000
LOCK_PASSWORD = 'app-session-lock input:is([type="password"], [placeholder="Пароль"])'


def _draft_values(page):
    # Values are compared only in memory, never written to Allure/logs. Exclude
    # the password modal and file inputs. This does not read Angular internals.
    # An unchecked row selection box is not an edit: its row may appear or leave
    # the list (an archived order) while the session is restored. Selected rows
    # stay in the comparison.
    return page.locator('main input:not([type="password"]):not([type="file"]), main textarea, main select').evaluate_all(
        """elements => elements.filter(e => !e.closest('app-session-lock')
            && !(e.type === 'checkbox' && !e.checked && e.closest('.smt-data-row')))
            .map(e => ({name:e.name, type:e.type, value:e.value, checked:e.checked,
                disabled:e.disabled, readOnly:e.readOnly}))""",
    )


def _verify_draft(page, before, *, initial_grid=False, initial_order_view=False):
    after = _draft_values(page)
    if initial_order_view and not before:
        # A first render of the saved order adds read-only values and an
        # empty search. Editable inputs and non-empty searches still fail.
        after = [item for item in after if not (
            (item['type'] == 'text' and item.get('readOnly'))
            or (item['type'] == 'search' and not item['value'])
        )]
    if initial_grid and not before:
        # A late empty search and unchecked select-all are not edits.
        after = [item for item in after if not (
            (item['type'] == 'search' and not item['value'])
            or (item['type'] == 'checkbox' and not item['checked'])
        )]
    for index, (old, new) in enumerate(zip_longest(before, after), 1):
        if old != new:
            field = old or new
            raise SessionRecoveryError(
                f"Formadagi {index}-maydon o‘zgardi: {field['name'] or field['type']}"
            )


class SessionRecovery:
    def __init__(self, page, *, server, user_id, display_name, password, verify_license, record,
                 filial_id=None, max_attempts=1, on_authenticated=None):
        self.page = page
        self.origin = urlsplit(server)
        self.server = server.rstrip('/')
        self.user_id = str(user_id)
        self.filial_id = str(filial_id) if filial_id is not None else None
        self.display_name = display_name
        self.password_value = password  # Callable; credentials never enter events.
        self.verify_license = verify_license
        self.record = record
        self.on_authenticated = on_authenticated
        self.max_attempts = max_attempts
        self.attempts = 0
        self.lookup = None
        self.grid_settings = None
        self.rejected = []
        self.successful = {}
        self.resumed_tables = {}
        self.completed_forms = {}
        self.failure = None
        self.recovering = False
        self.lock = page.locator('app-session-lock')
        self.password_input = page.locator(LOCK_PASSWORD).filter(visible=True)

    def capture(self, response):
        address = urlsplit(response.url)
        if (address.scheme, address.netloc) != (self.origin.scheme, self.origin.netloc):
            return
        # No UI actions, API calls, or credential payload inspection in listener.
        if response.status == 401:
            self.rejected.append(response)
        elif response.status == 200:
            if response.request.method == 'POST' and observed_form_read(unquote(address.path)):
                # The form can complete its own read before the lock handler starts.
                started = response.request.timing['startTime']
                previous = self.completed_forms.get(address.path)
                if previous is None or started > previous[1]:
                    self.completed_forms[address.path] = ReadRequest.from_response(response), started
            if self.recovering and '/biruni/s$log_in' not in address.path:
                self.successful[ReadRequest.from_response(response)] = response

    def event(self, status, **details):
        self.record({'kind': 'ui_session_lock', 'status': status,
                     'attempt': self.attempts, 'business_requests_replayed': 0, **details})

    def handle_pending_lock(self, *, wait_for_prompt=False):
        # evaluate()/is_visible() do not trigger Playwright's locator handler.
        # A web-first assertion does, using the same single owner as UI actions.
        if not self.rejected or self.recovering:
            return
        if not self.password_input.is_visible():
            # A model load error may render a frame before the session lock.
            if not wait_for_prompt and not (
                any(urlsplit(r.url).path.endswith(':model') for r in self.rejected)
                and self.page.locator(MODEL_ALERT).first.is_visible()
            ):
                return
            # A locator wait can trigger the handler, which closes the prompt
            # before the wait can see it. Observe the DOM until the assertion can run.
            self.page.wait_for_function(
                'selector => [...document.querySelectorAll(selector)].some(el => el.checkVisibility({visibilityProperty: true}))',
                arg=LOCK_PASSWORD, timeout=AUTH_TIMEOUT,
            )
        expect(self.password_input).to_be_hidden(timeout=AUTH_TIMEOUT)

    def unlock(self, _locator):
        if self.failure is not None:
            raise self.failure
        try:
            self.recover()
        except Exception as error:
            self.failure = SessionRecoveryError(
                'Sessiyani tiklash yakunlanmadi: ' +
                (str(error) if isinstance(error, SessionRecoveryError) else type(error).__name__)
            )
            self.event('failed', error_type=type(error).__name__, stage=getattr(self, 'stage', 'authentication'))
            raise self.failure from error

    def recover(self):
        self.attempts += 1
        if self.recovering or self.attempts > self.max_attempts:
            raise SessionRecoveryError('Shu testdagi qayta kirish urinishlari limiti tugadi')
        self.recovering = True
        self.successful.clear()
        batch = tuple(self.rejected)
        before_url = self.page.url
        expected_url = pending_list_destination(before_url, batch)
        self.stage = 'identify_modal'
        self.event('observed', paths=sorted({urlsplit(r.url).path for r in batch}), idle_lock=not batch)
        expect(self.lock).to_have_count(1)
        # The Angular dialog appends account details after a middle dot.
        identity = re.compile(r'^' + re.escape(self.display_name) + r'(?:\s*·.*)?$')
        expect(self.lock.get_by_text(identity)).to_be_visible()
        plan_error = None
        try:
            plan = prepare_resume(self.page, batch, self.lookup, self.grid_settings, expected_url=expected_url)
        except SessionRecoveryError as error:
            plan_error = error
            plan = None
        # A list populating its rows adds unchecked selection boxes. Preserve
        # search, filters, selected rows, and all editable form inputs.
        list_read = plan is not None and plan.kind in {'list_reload', 'table', 'list_preferences'}
        before_values = _draft_values(self.page)
        initial_grid = (plan is not None and plan.kind == 'none' and bool(batch)
                        and urlsplit(before_url).path.endswith('/a2/anor/mdeal/order/offset/offset_detail_list')
                        and all(urlsplit(r.url).path.endswith('/b/biruni/m:notifications') for r in batch))
        self.stage = 'license'
        self.verify_license()
        self.stage = 'authentication'
        with allure.step('Sessiya va joriy foydalanuvchini tasdiqlash'):
            # A parallel shell session response may have dismissed the lock
            # while the license was checked. Never fill a stale password field.
            if self.password_input.is_visible():
                expect(self.lock.get_by_text(identity)).to_be_visible()
                self._submit_password()
            else:
                expect(self.lock).to_be_hidden(timeout=AUTH_TIMEOUT)
                self.event('lock_dismissed')
            self.stage = 'verify_session'
            if expected_url != before_url:
                expect(self.page).to_have_url(expected_url, timeout=AUTH_TIMEOUT)
            elif self.page.url != expected_url:
                raise SessionRecoveryError('Qayta kirishda sahifa o‘zgardi; test davom ettirilmadi')
            self._verify_user()
            if plan is None or plan.kind != 'model':
                _verify_draft(self.page, before_values, initial_grid=initial_grid,
                              initial_order_view=plan is not None and plan.kind == 'order_view')
        # Initial model retry legitimately populates previously empty controls.
        # It still requires exact route/request200 and the test's form assertions.
        if self.on_authenticated is not None:
            self.on_authenticated()
        self.event('authenticated')
        if plan_error is not None:
            raise plan_error
        self.stage = 'resume_read'
        with allure.step('Uzilgan o‘qishni tiklash va ayni qadamdan davom etish'):
            if list_read:
                reads = plan.list_requests or (plan.request,)
                for response in batch:
                    if ReadRequest.from_response(response) in reads:
                        dismiss_denied_read(self.page, response, AUTH_TIMEOUT)
            plan.run(self.page, self.successful, AUTH_TIMEOUT, self.completed_forms)
            if list_read:
                grid = self.page.locator('smt-data-table:visible')
                expect(grid).to_have_count(1, timeout=AUTH_TIMEOUT)
                expect(grid.locator('.smt-grid-body[aria-busy="true"]')).to_have_count(0, timeout=AUTH_TIMEOUT)
                check_observed_error(self.page)
            if plan.kind == 'model':
                denied = next(r for r in batch if ReadRequest.from_response(r) == plan.request)
                finish_model_recovery(self.page, denied.text().strip(), AUTH_TIMEOUT)
            if list_read or plan.kind == 'lookup':
                _verify_draft(self.page, before_values)
        # A second denial during login/reload must not disappear in clear().
        if len(self.rejected) != len(batch):
            raise SessionRecoveryError('Qayta kirish yoki o‘qishni tiklash vaqtida yana 401 qaytdi')
        if self.page.url != expected_url:
            raise SessionRecoveryError('O‘qishni tiklashda sahifa o‘zgardi')
        if list_read:
            for denied in batch:
                request = ReadRequest.from_response(denied)
                resumed = self.successful.get(request)
                if (request in reads and request.path.endswith(':table') and resumed is not None
                        and resumed.request.timing['startTime'] > denied.request.timing['startTime']):
                    self.resumed_tables[denied] = resumed
        del self.rejected[:len(batch)]
        self.recovering = False
        self.event('recovered', user_id=self.user_id, resumed_read=plan.kind)

    def _verify_user(self):
        session = self.page.request.post(self.server + '/b/biruni/m:session', data={},
            headers={'X-Requested-With': 'XMLHttpRequest', 'lang_code': 'ru'}, timeout=AUTH_TIMEOUT)
        try:
            if session.status != 200:
                raise SessionRecoveryError('Qayta kirgan foydalanuvchi tasdiqlanmadi')
            if str(session.json().get('user', {}).get('user_id')) != self.user_id:
                raise ModuleEnvironmentError('Qayta kirgan user API setup useriga mos emas')
        finally:
            session.dispose()

    @contextmanager
    def verify_report_session(self, reason, user_id, filial_id):
        """A popup GET can be denied without opening a lock on the main page."""
        if (reason != LICENSE_DENIAL or user_id != self.user_id or not filial_id
                or filial_id != self.filial_id or self.failure or self.rejected
                or self.recovering or self.attempts >= self.max_attempts):
            raise SessionRecoveryError('Hisobot HTTP 401 bilan rad etildi. Qayta so‘ralmadi.')
        self.attempts += 1
        self.event('report_denied')
        try:
            self.verify_license()
            self._verify_user()
            if self.rejected or self.password_input.is_visible():
                raise SessionRecoveryError('Hisobot uchun faol UI sessiyasi tasdiqlanmadi')
            yield
            if self.rejected or self.failure:
                raise SessionRecoveryError('Hisobotni qayta olishda sessiya yana uzildi')
        except Exception as error:
            self.event('failed', error_type=type(error).__name__, stage='report_download')
            raise
        self.event('recovered', user_id=self.user_id, resumed_read='report_download')

    def _submit_password(self):
        self.stage = 'password_fill'
        self.password_input.fill(self.password_value(), timeout=AUTH_TIMEOUT)
        self.stage = 'login_submit'
        # Another dialog can mark app-root aria-hidden while the lock is on screen.
        def visible_button(label):
            return self.lock.get_by_role(
                'button', name=label, exact=True, include_hidden=True
            ).filter(visible=True)

        unlock_button = visible_button('Разблокировать')
        login_button = visible_button('Войти')
        expect(unlock_button.or_(login_button)).to_be_visible(timeout=AUTH_TIMEOUT)
        if unlock_button.is_visible():
            unlock_button.click(timeout=AUTH_TIMEOUT)
        else:
            self.submit_legacy_login(login_button)
        expect(self.password_input).to_be_hidden(timeout=AUTH_TIMEOUT)

    def submit_legacy_login(self, login_button):
        login_path = self.origin.path.rstrip('/') + '/b/biruni/s$log_in'

        def is_login(response):
            address = urlsplit(response.url)
            return ((address.scheme, address.netloc) == (self.origin.scheme, self.origin.netloc)
                    and address.path == login_path and response.request.method == 'POST')

        with self.page.expect_response(is_login, timeout=AUTH_TIMEOUT) as login:
            login_button.click(timeout=AUTH_TIMEOUT)
        if login.value.status in (401, 403):
            raise ModuleEnvironmentError(f"Sessiya parolini tasdiqlash HTTP {login.value.status} bilan rad etildi")
        if login.value.status != 200:
            raise SessionRecoveryError(f'Parol tasdig‘i HTTP {login.value.status} bilan tugadi')

    def resolve_table_response(self, response):
        """A response waiter can finish before the next UI action handles the lock."""
        if response.status != 401 or response.text().strip() != LICENSE_DENIAL:
            return response
        if response in self.rejected:
            self.handle_pending_lock(wait_for_prompt=True)
        # Only the exact denied response can be replaced after verified recovery.
        return self.resumed_tables.get(response, response)


@contextmanager
def recover_session(page, **options):
    """Attach before test login and detach after all business steps."""
    if page in ACTIVE_SESSIONS:
        raise SessionRecoveryError('Sahifaga sessiya kuzatuvchisi ikki marta ulanmoqda')
    controller = SessionRecovery(page, **options)
    ACTIVE_SESSIONS[page] = controller
    listening = handling = False
    try:
        page.on('response', controller.capture)
        listening = True
        page.add_locator_handler(controller.password_input, controller.unlock)
        handling = True
        page._smartup_handle_pending_lock = controller.handle_pending_lock
        page._smartup_resolve_table_response = controller.resolve_table_response
        page._smartup_verify_report_session = controller.verify_report_session
        try:
            yield controller
        except Exception as error:
            # Playwright can mask handler exceptions behind a locator timeout.
            if controller.failure is not None:
                raise controller.failure from error
            raise
        if controller.failure is not None:
            raise controller.failure
    finally:
        already_failed = sys.exc_info()[0] is not None
        ACTIVE_SESSIONS.pop(page, None)
        try:
            if listening:
                page.remove_listener('response', controller.capture)
            if handling and not page.is_closed():
                page.remove_locator_handler(controller.password_input)
        except Exception:
            if not already_failed:
                raise
        finally:
            if handling:
                del page._smartup_handle_pending_lock
                del page._smartup_resolve_table_response
                del page._smartup_verify_report_session
