"""Order-only fixtures for sales scenarios."""
from contextlib import contextmanager

import pytest

from tests.runners import configure_business_plugins
from tests.runners.helpers.group_runtime import _base_promotions, _context
from tests.test_orders.helpers import order_fixtures
from tests.test_orders.helpers.preparations.resources import resource_ready

catalog_order = order_fixtures.catalog_order
order_user_page = order_fixtures.order_user_page
ordinary_order = order_fixtures.ordinary_order
ordinary_payment_order = order_fixtures.ordinary_payment_order
payment_clients = order_fixtures.payment_clients


def pytest_configure(config):
    configure_business_plugins(config)


@pytest.fixture(scope="module")
def order_settings_page(session_browser, api_business_baseline, order_group_login, module_run_dir, request):
    """Fresh branch-authenticated settings page for acquisition and finalization."""
    from tests.test_orders.helpers.preparations.consignment_setting import order_settings_lock
    delivery = request.module.GROUP == "delivery_address"
    logs = module_run_dir / ("delivery-address-settings" if delivery else "consignment-settings")

    @contextmanager
    def open_page():
        with settings_browser.new_context(storage_state=order_group_login.snapshot()) as context:
            page = context.new_page()
            order_group_login.prepare_page(page, api_business_baseline, logs)
            yield page
    with order_settings_lock(api_business_baseline, delivery_addresses=delivery):
        # Finance settings must stay outside the business trace and visible window.
        with session_browser.browser_type.launch(headless=True) as settings_browser:
            yield open_page


@pytest.fixture(scope="module")
def consignment_enabled(order_settings_page, api_business_baseline):
    from tests.test_orders.helpers.preparations.consignment_setting import temporary_consignment
    with temporary_consignment(order_settings_page, api_business_baseline["filial_id"]) as enabled:
        yield enabled


@pytest.fixture(scope="module")
def consignment_bank_binding(order_settings_page, api_business_baseline, workflow_data):
    from tests.test_orders.test_payments.setup_cases.consignment_bank import ConsignmentBankBinding
    binding = ConsignmentBankBinding(order_settings_page, api_business_baseline, workflow_data)
    try:
        yield binding
    finally:
        binding.close()


@pytest.fixture(scope="module")
def delivery_addresses_enabled(order_settings_page, api_business_baseline, module_run_dir):
    from tests.test_orders.helpers.preparations.delivery_address_setting import temporary_delivery_addresses
    with temporary_delivery_addresses(order_settings_page, api_business_baseline, module_run_dir):
        yield True


@pytest.fixture(scope="module")
def business_promotions(request):
    from tests.runners.helpers.retry.state import fixture_state
    return fixture_state(request, "business_promotions")


def _require_resources(data, names):
    missing = [name for name in names if not resource_ready(data, name)]
    if missing:
        pytest.skip("BLOCKED: zarur resurs tayyor emas: " + ", ".join(missing))


@pytest.fixture
def promoted_order(order_user_page, business_baseline, business_promotions,
                   module_case_dir, request):
    required = ("discount",) if request.node.name == "test_01_quantity_discount" else ("bonus", "discount")
    _require_resources(business_promotions, required)
    with _context(order_user_page, business_baseline, business_promotions,
                  module_case_dir, request.node) as case:
        yield case


@pytest.fixture
def promoted_payment_order(order_user_page, business_baseline, business_promotions,
                           payment_clients, module_case_dir, request):
    _require_resources(business_promotions, ("bonus", "discount"))
    client = order_fixtures.require_payment_client(payment_clients, "promoted")
    with _context(order_user_page, business_baseline, business_promotions,
                  module_case_dir, request.node, client=client) as case:
        yield case


@pytest.fixture(scope="module")
def mandatory_data(request):
    from tests.runners.helpers.retry.state import fixture_state
    return fixture_state(request, "mandatory_data")


@pytest.fixture
def mandatory_order(order_user_page, business_baseline, mandatory_data, module_case_dir, request):
    required = ["prices"]
    dependencies = {node.rsplit("::", 1)[-1] for node in request.node._order_required_steps}
    for test, resource in (("test_01_prepare_bank_action", "bank_action"),
                           ("test_02_prepare_terminal_action", "terminal_action")):
        if test in dependencies:
            required.append(resource)
    _require_resources(mandatory_data, required)
    with _context(order_user_page, business_baseline, mandatory_data, module_case_dir, request.node) as case:
        yield case


@pytest.fixture(scope="module")
def bonus_limit_data(request):
    from tests.runners.helpers.retry.state import fixture_state
    return fixture_state(request, "bonus_limit_data")


@contextmanager
def _limit_context(page, baseline, data, directory, node, client_kind):
    _require_resources(data, ("price", "bonus"))
    client = data["clients"][client_kind]
    if client.get("status") != "passed":
        pytest.skip("BLOCKED: bonus limiti klienti tekshirilmagan")
    with _context(page, baseline, data, directory, node, client=client) as case:
        case.price_type = data["prices"]["quota"]["name"]
        case.checkpoint()
        yield case


@pytest.fixture
def first_limit_order(order_user_page, business_baseline, bonus_limit_data, module_case_dir, request):
    with _limit_context(order_user_page, business_baseline, bonus_limit_data, module_case_dir, request.node, "first") as case:
        yield case


@pytest.fixture
def second_limit_order(order_user_page, business_baseline, bonus_limit_data, module_case_dir, request):
    with _limit_context(order_user_page, business_baseline, bonus_limit_data, module_case_dir, request.node, "second") as case:
        yield case


@pytest.fixture
def workflow_order(order_user_page, business_baseline, workflow_data, module_case_dir, request):
    client = workflow_data.get("client", {})
    if client.get("status") != "passed":
        pytest.skip("BLOCKED: guruh uchun alohida klient tayyorlanmagan")
    promotions = workflow_data.get("promotions", _base_promotions(business_baseline))
    with _context(order_user_page, business_baseline, promotions, module_case_dir,
                  request.node, client=client) as case:
        case.workflow = workflow_data
        case.orders = workflow_data.setdefault("order_ids", [])
        case.payments = workflow_data.setdefault("payments", [])
        case.allocations = workflow_data.setdefault("allocations", [])
        case.returns = workflow_data.setdefault("returns", [])
        case.checkpoint()
        yield case


@pytest.fixture(scope="module")
def mixed_promotions_data(request):
    from tests.runners.helpers.retry.state import fixture_state
    return fixture_state(request, "mixed_promotions_data")


@pytest.fixture
def mixed_order(order_user_page, business_baseline, mixed_promotions_data, module_case_dir, request):
    _require_resources(mixed_promotions_data, ("price", "bonus", "discount"))
    with _context(order_user_page, business_baseline, mixed_promotions_data, module_case_dir, request.node) as case:
        case.price_type = mixed_promotions_data["prices"]["mixed"]["name"]
        case.checkpoint()
        yield case


@pytest.fixture(scope="module")
def product_limit_data(request):
    from copy import deepcopy
    plan = getattr(request.config, "_order_resume", None)
    if plan:
        return deepcopy(plan.workflow)
    from tests.runners.helpers.retry.state import fixture_state
    return fixture_state(request, "product_limit_data")


@pytest.fixture
def product_limit_order(order_user_page, business_baseline, api_business_baseline, product_limit_data, module_case_dir, request):
    plan = getattr(request.config, "_order_resume", None)
    if plan:
        plan.verify_baseline(api_business_baseline)
    client = product_limit_data.get("client", {})
    if (client.get("status") != "passed" or not product_limit_data.get("product")
            or (not plan and not resource_ready(product_limit_data, "product"))):
        pytest.skip("BLOCKED: TMZ limiti mahsulot va klient tayyorlovi bajarilmagan")
    baseline = {**business_baseline, "product_id": product_limit_data["product"]["id"]}
    with _context(order_user_page, baseline, {"unit_price": "7000"}, module_case_dir, request.node, client=client) as case:
        case.product = product_limit_data["product"]["name"]
        case.price_type = product_limit_data["price"]["name"]
        case.workflow = product_limit_data
        case.orders = product_limit_data.setdefault("order_ids", [])
        case.checkpoint()
        if plan:
            from tests.runners.helpers.resume import attach_resume
            from tests.test_orders.test_limits.business_cases.product_limit import verify_resume_state
            attach_resume(plan)
            if not plan.preflight_done:
                verify_resume_state(case)
                plan.preflight_done = True
                case.checkpoint()
        yield case
