"""API-37 · Buyurtma mijozning ikkinchi shartnomasiga bog‘lanadi"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import orders
from tests.api.core.public_client import check, evidence, import_one, now
from tests.api.core.reporting import business_case
from tests.api.helpers.order_contracts import contract_data, read_contract, save_contract, verify_conflict
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import order_data, verify_order


pytestmark = pytest.mark.api_external


def run_order_contracts(smartup):
    """1–3. Kirim. 4–5. Shartnomalar va muddat. 6. Sotuv. 7. Zid ID lar."""
    _, api, _ = smartup
    prepared, sale = stocked_sale(smartup)
    ref = prepared[0]
    start = now().date()
    with allure.step("4 · Bir mijozning 30 va 60 kunlik ikkita shartnomasi"):
        first = contract_data(ref + "A", sale["client"], start, 30)
        second = contract_data(ref + "B", sale["client"], start, 60)
        ids = (save_contract(api, first), save_contract(api, second))
        check("Ikkita shartnoma", ids[0] != ids[1], True)
        evidence("Shartnomalar", first=ids[0], second=ids[1], customer=sale["client"])
    with allure.step("5 · Faqat ikkinchi shartnomani 90 kungacha uzaytirish"):
        second = contract_data(ref + "B", sale["client"], start, 90)
        check("Ikkinchi shartnoma ID", save_contract(api, second), ids[1])
        check("Birinchi muddat o‘zgarmadi", read_contract(api, first), ids[0])
    with allure.step("6 · Sotuvga ikkinchi shartnomani biriktirib, kartani eksport qilish"):
        data = order_data(prepared, sale, units=2, status="A")
        data["contract_code"] = second["code"]
        order = positive_id(import_one(api, orders.order_import, "order", data)["deal_id"])
        row = verify_order(api, prepared, sale, order, "A", units=2)
        require_fields(row, contract_code=second["code"], contract_number=second["contract_number"])
        evidence("Shartnomali sotuv", order=order, contract=ids[1], expiry=second["expiry_date"])
    with allure.step("7 · Zid ichki va tashqi ID rad etiladi, ikkala muddat saqlanadi"):
        verify_conflict(api, first, second, ids)


case = business_case(
    run_order_contracts, "API-37 · Buyurtma mijozning ikkinchi shartnomasiga bog‘lanadi",
    pending.contract_external_id,
)


@case
def test_37_order_contract(smartup):
    run_order_contracts(smartup)
