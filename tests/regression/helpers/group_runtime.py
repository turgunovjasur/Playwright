"""Shared pytest fixtures and lifecycle for registered regression groups."""
import json
import os
from contextlib import contextmanager
from functools import partialmethod
from pathlib import Path
from tests.regression.helpers.retry.state import stable_uuid as uuid4

import allure
import pytest

from scripts.runner.api_setup_bridge import select_api_baseline, validate_api_baseline
from tests.api.helpers.currency import currency_lock
from tests.regression.helpers.environment import RegressionEnvironmentError
from tests.regression.test_orders.helpers.reporting import GROUP_FEATURES, order_report_title
from tests.regression.test_orders.helpers.models import OrderContext, _json_value
from tests.regression.test_orders.helpers.auth_recovery import order_session_recovery
from tests.regression.helpers.session_recovery import bind_lookup_context, bind_grid_settings_context
from utils.base_pages import A2_ORDER_LOADER_APPEARANCE_MS
from utils.data_store import load_data_file
from tests.regression.test_orders.helpers.ordering import (
    check_previous_steps, record_step, validate_and_order,
)


@pytest.fixture(autouse=True)
def order_loader_appearance_window(monkeypatch, request):
    """Use the Order appearance window only for marked cases."""
    if request.node.get_closest_marker("order_group") is not None:
        from utils.base_pages.angular_base_page import AngularBasePage
        monkeypatch.setattr(
            AngularBasePage, "_wait_for_loader",
            partialmethod(AngularBasePage._wait_for_loader, appear_timeout=A2_ORDER_LOADER_APPEARANCE_MS),
        )


@pytest.fixture(autouse=True)
def regression_lookup_recovery(monkeypatch, request):
    """Register the current b_input once; no testcase-specific login code."""
    if request.node.get_closest_marker("order_group") is not None:
        bind_lookup_context(monkeypatch)
        bind_grid_settings_context(monkeypatch)


@pytest.fixture(scope="session")
def api_business_baseline():
    root = Path(__file__).resolve().parents[3]
    try:
        select_api_baseline(root, os.environ)
        baseline = load_data_file()
        verified = validate_api_baseline(root, os.environ)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise RegressionEnvironmentError("API setup manifesti yoki baseline yaroqsiz; qayta tayyorlash kerak") from error
    if baseline != verified:
        raise RegressionEnvironmentError(
            "Tasdiqlangan API baseline kerak; avval API setupni muvaffaqiyatli yakunlang"
        )
    from tests.regression.helpers.retry.state import ACTIVE, digest, read, write
    journal = ACTIVE.get()
    if journal:
        config = journal.item.config
        plan = getattr(config, "_retry_plan", {})
        signature = digest(baseline)
        if plan and plan.get("baseline_signature") != signature:
            raise RegressionEnvironmentError("Retry API baseline dastlabki urinishga mos emas")
        from tests.regression.helpers.runtime import run_directory
        manifest = run_directory(config) / "retry-manifest.json"
        if manifest.exists():
            data = read(manifest)
            data["baseline_signature"] = signature
            write(manifest, data)
    with currency_lock(baseline):
        yield baseline


@pytest.fixture(scope="module")
def order_group_login(api_business_baseline):
    from tests.regression.test_orders.helpers.group_auth import GroupLogin
    login = GroupLogin(api_business_baseline)
    try:
        yield login
    finally:
        login.clear()


@pytest.fixture
def order_user_page(session_browser, regression_case_dir, request, order_group_login):
    from tests.regression.helpers.runtime import order_page_context
    with order_page_context(session_browser, request.node, storage_state=order_group_login.snapshot()) as page:
        page._order_group_login = order_group_login
        yield page


@pytest.fixture(scope="module")
def catalog_data(request):
    from tests.regression.helpers.retry.state import fixture_state
    return fixture_state(request, "catalog_data")


@pytest.fixture
def business_baseline(api_business_baseline, catalog_data):
    """Group-local copy; never write own SKU IDs into the API setup baseline."""
    from copy import deepcopy
    from tests.regression.helpers.retry.state import digest
    baseline = deepcopy(api_business_baseline)
    baseline["_baseline_signature"] = digest(api_business_baseline)
    for kind, field, name in (("goods", "product_id", "product_name"),
                              ("bonus", "product_id_usa", "bonus_product_name")):
        if kind in catalog_data:
            baseline[field] = catalog_data[kind]["id"]
            baseline[name] = catalog_data[kind]["name"]
    if "sale_price_type" in catalog_data:
        baseline["_sale_price_type"] = catalog_data["sale_price_type"]
    return baseline


@contextmanager
def _context(page, baseline, promotions, directory, node, *, client=None):
    code = str(baseline["code"])
    client = client or {
        "name": f"natural_client-pw{code}",
        "person_id": str(baseline["client_person_id"]),
    }
    price_type = baseline.get("_sale_price_type", {
        "id": str(baseline["price_type_id_uzb"]), "name": f"Price Type UZB-pw{code}",
    })
    case = OrderContext(
        page=page, baseline=baseline, code=code, room=f"room-pw{code}",
        staff=f"robot-pw{code}", client=client["name"], client_id=str(client["person_id"]),
        product=baseline.get("product_name", f"product-pw{code}"),
        bonus_product=baseline.get("bonus_product_name", f"product-usa-pw{code}"),
        price_type=price_type["name"], reference="B" + uuid4("order_reference").hex[:11],
        promotions=promotions,
    )
    from tests.regression.helpers.retry.state import ACTIVE
    journal = ACTIVE.get()
    if journal:
        journal.case = case
    ledger_path = directory / "case-data.json"

    def persist():
        data = {
            "case": node.nodeid, "baseline_code": code, "reference": case.reference,
            "client": client, "order_ids": case.orders, "payments": case.payments,
            "allocations": case.allocations, "returns": case.returns,
            "workflow": _json_value(case.workflow),
            "observations": case.observations, "server": baseline["url"],
            "company": baseline["company_code"], "filial_id": baseline["filial_id"],
            "setup_run_id": promotions.get("run_id"),
            "mandatory_setup": {key: promotions[key] for key in ("prices", "payments", "actions") if key in promotions} if "actions" in promotions else {},
            "bonus_limit_setup": promotions if "limit" in promotions else {},
            "promotion_ids": {
                key: promotions[key]["action_id"]
                for key in ("bonus", "discount", "cyclic") if promotions.get(key, {}).get("action_id")
            },
            "fixtures": {
                "product": {"id": str(baseline["product_id"]), "name": case.product},
                "bonus_product": {"id": str(baseline["product_id_usa"]), "name": case.bonus_product},
                "room": {"id": str(baseline["room_id"]), "name": case.room},
                "staff_name": case.staff,
                "warehouse_id": str(baseline["warehouse_id"]),
                "price_type": next((value for value in promotions.get("prices", {}).values() if value["name"] == case.price_type),
                                   dict(price_type, name=case.price_type)),
            },
            "retention": "retained",
        }
        content = json.dumps(data, ensure_ascii=False, indent=2)
        temporary = ledger_path.with_suffix(".json.tmp")
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(ledger_path)

    case.checkpoint = persist
    case.checkpoint()
    try:
        login = page._order_group_login
        with order_session_recovery(
            page, baseline, directory, on_authenticated=lambda: login.refresh_cookies(page)
        ) as recovery:
            login.prepare_page(page, baseline, directory)
            if "prepare" not in node.name and node.name not in {"test_000_catalog", "test_001_prices", "test_002_stock"}:
                from tests.regression.helpers.preparation.readiness import verify_retry_preparations
                verify_retry_preparations(case, node, directory)
            yield case
            # Pytest resumes a yield fixture after recording the call result.
            # A handler error already reported by the call is not a cleanup error.
            report = getattr(node, "rep_call", None)
            if (recovery.failure is not None and report is not None and report.failed
                    and str(recovery.failure) in str(report.longrepr)):
                recovery.failure = None
    finally:
        case.checkpoint()
        allure.attach(ledger_path.read_text(encoding="utf-8"),
                      "Order, klient va to'lov IDlari", allure.attachment_type.JSON)


def _base_promotions(baseline):
    return {"unit_price": "7000"}


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_collection_modifyitems(config, items):
    # Boshqa hooklar, jumladan -k/-m filtrlari tugagach to'liq guruhni tekshirish.
    initial = [item for item in items if item.get_closest_marker("order_positive")]
    yield
    validate_and_order(config, items, initial)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    # Pytest fixture/login/browser setupidan oldin zanjirni tekshirish.
    check_previous_steps(item)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    record_step(item, outcome.get_result(), call)
    group = item.get_closest_marker("order_group")
    if (call.when == "call" and (getattr(item.config, "_retry_plan", None)
                               or getattr(item, "_order_inline_source", None))
            and group and group.args[0] in GROUP_FEATURES):
        allure.dynamic.title(order_report_title(group.args[0], item.name, rerun=True))


@pytest.fixture(scope="module")
def workflow_data(request):
    """Faqat shu qat'iy runnerning tayyorlov va biznes qadamlariga tegishli."""
    from tests.regression.helpers.retry.state import fixture_state
    return fixture_state(request, "workflow_data")


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    if item.get_closest_marker("order_positive") is None:
        yield
        return
    from tests.regression.helpers.retry.hooks import start, finish
    token = start(item)
    try:
        yield
    finally:
        finish(item, token)


@pytest.hookimpl(tryfirst=True, specname="pytest_runtest_protocol")
def pytest_order_attempt_protocol(item, nextitem):
    from tests.regression.helpers.retry.immediate import execute_protocol
    return execute_protocol(item, nextitem)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_teardown(item, nextitem):
    from tests.regression.helpers.retry.immediate import finish_teardown
    yield from finish_teardown(item)


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    from tests.regression.helpers.retry.immediate import run_loop
    return run_loop(session)


@pytest.hookimpl(tryfirst=True)
def pytest_report_teststatus(report, config):
    if report.outcome == "rerun":
        return "rerun", "R", "RETRY"


@pytest.fixture(autouse=True)
def regression_retry_capture(monkeypatch, request):
    if request.node.get_closest_marker("order_positive") is None:
        yield
        return
    from tests.api.core.client import SmartupAPI
    from tests.regression.helpers.retry.reconcile import api_send
    from tests.regression.helpers.retry.hooks import attach_attempt
    original = SmartupAPI._send
    def observed(api, endpoint, *, payload=None, form=None, timeout=None):
        return api_send(original, api, endpoint, payload=payload, form=form, timeout=timeout)
    monkeypatch.setattr(SmartupAPI, "_send", observed)
    attach_attempt(request)
    yield
    journal = request.node._retry_journal
    allure.attach.file(str(journal.directory / "retry-journal.json"),
                       "Urinish jurnali — yaratilgan/qayta ishlatilgan yozuvlar", allure.attachment_type.JSON)


@pytest.hookimpl(tryfirst=True)
def pytest_pyfunc_call(pyfuncitem):
    if pyfuncitem.get_closest_marker("order_positive") is not None:
        from tests.regression.helpers.preparation.repair import execute_selected_repair
        return execute_selected_repair(pyfuncitem)
    return None
