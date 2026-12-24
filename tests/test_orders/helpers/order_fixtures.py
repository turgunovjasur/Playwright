"""Order fixtures shared by the business and retry runners."""
from contextlib import ExitStack, contextmanager

import pytest

from tests.runners.helpers.group_runtime import _base_promotions, _context
from tests.test_orders.helpers.auth_recovery import order_session_recovery


@pytest.fixture
def order_user_page(order_user_page, api_business_baseline, module_case_dir, order_group_login, request):
    """Add named tabs to the shared page for Order test attempts."""
    with _order_tabs(order_user_page, api_business_baseline, module_case_dir, order_group_login, request.node):
        yield order_user_page


@contextmanager
def _order_tabs(order_user_page, api_business_baseline, module_case_dir, order_group_login, node):
    from tests.shared.browser import browser_page
    from tests.shared.tabs import NamedTabs

    @contextmanager
    def open_tab():
        with browser_page(order_user_page.context, alongside=order_user_page) as page:
            with order_session_recovery(
                page, api_business_baseline, module_case_dir,
                on_authenticated=lambda: order_group_login.refresh_cookies(page),
            ) as recovery:
                order_group_login.prepare_page(page, api_business_baseline, module_case_dir)
                yield page
                report = getattr(node, "rep_call", None)
                if recovery.failure and report and report.failed and str(recovery.failure) in str(report.longrepr):
                    recovery.failure = None

    with ExitStack() as stack:
        tabs = NamedTabs(stack, open_tab)
        order_user_page._named_tabs = tabs
        yield tabs


@pytest.fixture(scope="module")
def payment_clients(request):
    from tests.runners.helpers.retry.state import fixture_state
    return fixture_state(request, "payment_clients")


def require_payment_client(clients, key):
    client = clients.get(key, {})
    if client.get("status") != "passed":
        pytest.skip(f"BLOCKED: {key} to'lov klienti tayyorlanmagan; test_payment_clients kerak")
    return client


@pytest.fixture
def ordinary_order(order_user_page, business_baseline, module_case_dir, request):
    with _context(order_user_page, business_baseline, _base_promotions(business_baseline),
                  module_case_dir, request.node) as case:
        yield case


@pytest.fixture
def catalog_order(order_user_page, business_baseline, module_case_dir, request):
    with _context(order_user_page, business_baseline, _base_promotions(business_baseline),
                  module_case_dir, request.node) as case:
        yield case


@pytest.fixture
def ordinary_payment_order(order_user_page, business_baseline, payment_clients,
                           module_case_dir, request):
    client = require_payment_client(payment_clients, "ordinary")
    with _context(order_user_page, business_baseline, _base_promotions(business_baseline),
                  module_case_dir, request.node, client=client) as case:
        yield case
