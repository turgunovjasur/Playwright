"""Create opening stock in the test's own branch without buying a license."""
from contextlib import nullcontext

import allure

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.state import CONTRACTS
from tests.api.helpers.license import receiver_license
from tests.api.helpers.operators import operator_session
from tests.api.helpers.stock import BALANCES, find_balance, post_balance, save_balance
from tests.regression.helpers.retry.checkpoints import value
from tests.regression.test_orders.helpers.discounts import parse_amount


QUANTITY = 10


@allure.step("API setup operatori rolida boshlang‘ich qoldiq yaratish huquqini tekshirish")
def check_stock_role(api, role_id):
    """Check role access before creating the operator or moving a license."""
    rows = api.table("biruni/md/role_form_list:form_table", ["form"],
                     data={"role_id": role_id, "attached": "Y"})
    required = {"/" + BALANCES, "/" + CONTRACTS["init_balance_uzb"]["endpoint"].split("$")[0]}
    missing = required.difference(row["form"] for row in rows)
    if missing:
        raise APIError("QA operatori rolida kirim uchun formalar yetishmaydi: " + ", ".join(sorted(missing)))


def _document(api, number, warehouse):
    return find_balance(api, number, warehouse=warehouse, currency="Узбекский сум")


def _post_stock(api, state, products, warehouse, number, previous):
    saved = _document(api, number, warehouse)
    if previous != saved:
        raise APIError(f"{number}: admin va ombor operatori ko‘rgan kirim bir xil emas")
    if saved is None:
        payload = state.payload("init_balance_uzb")
        payload["balance_number"] = number
        item = payload["items"][0]
        payload["items"] = [dict(item, product_id=product, price="1120", quantity=QUANTITY)
                            for product in products.values()]
        save_balance(api, payload)
        saved = _document(api, number, warehouse)
        if saved is None:
            raise APIError(f"{number}: kirim saqlangani tasdiqlanmadi")
    identity = positive_id(saved["balance_id"])
    value("vat_stock_id", identity)
    if saved["posted"] == "N":
        post_balance(api, identity)
    elif saved["posted"] != "Y":
        raise APIError(f"{number}: kirim holati noma’lum")
    current = _document(api, number, warehouse)
    if current is None:
        raise APIError(f"{number}: o‘tkazilgan kirim topilmadi")
    require_fields(current, balance_id=identity, posted="Y")


@allure.step("QQS filialida ombor operatori orqali test tovarlarini kirim qilish")
def prepare_stock(admin, state, baseline, products, warehouse):
    number = state.code + "-stock"
    previous = _document(admin, number, warehouse)
    expected_id = value("vat_stock_id")
    if expected_id and (not previous or positive_id(previous["balance_id"]) != expected_id):
        raise APIError(f"{number}: oldingi kirim IDsi mos kelmadi. Yangi kirim yuborilmadi")
    if previous is None or previous["posted"] != "Y":
        # The built-in admin may save a draft but cannot post stock. Use the
        # same temporary QA license handoff as the inter-branch setup.
        seat = nullcontext()
        if baseline.get("license_id"):
            seat = receiver_license(baseline, state.code, state["user_id"])
        with seat:
            operator, info = operator_session(state)
            filials = {str(f[0]) for project in info.get("projects", []) if project.get("code") == operator.project_code
                       for f in project.get("filials", []) if f}
            if state["filial_id"] not in filials:
                raise APIError(f"{state['branch']}: ombor operatorining SFA sessiyasida test filiali yo‘q")
            _post_stock(operator, state, products, warehouse, number, previous)
    with allure.step("Asosiy ombordagi erkin qoldiqni har bir tovar uchun qayta o‘qish"):
        for suffix, product in products.items():
            rows = admin.table("anor/mr/product/inventory_view:balances", ["warehouse_name", "quant_free"],
                               filters=["warehouse_name", "=", warehouse], data={"product_id": product})
            available = sum(parse_amount(str(row["quant_free"] or 0)) for row in rows)
            required = QUANTITY if previous is None else 2
            if available < required:
                raise APIError(f"{state['branch']}, {warehouse}: {state.code}-{suffix} uchun "
                               f"{required} dona kerak, erkin qoldiq {available}")
