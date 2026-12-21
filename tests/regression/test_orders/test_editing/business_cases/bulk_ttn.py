"""MIG-15 · One action on two of three isolated drafts."""
from dataclasses import replace
from urllib.parse import parse_qs, urlsplit

import allure
from playwright.sync_api import expect

from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.flows.mixed_units import check_line, open_saved, save_draft, start_goods
from tests.regression.test_orders.helpers.flows.order import product_loaded
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.grid_columns import grid_columns
from tests.shared.list_search import search_list_by_field


TTN = "Номер товарно-транспортной накладной"


def run_bulk_ttn(case):
    """1. Uch yangi TTN. 2. Faqat ikkitasini yangilash. 3. Uchta ID bo‘yicha nazorat."""
    if is_retry():
        raise RetryBlocked("Ommaviy TTNni takroran almashtirmang. Yangi guruh ma’lumotlari kerak.")
    require_available(case, 6)
    page, base = case.page, OrderPage(case.page)
    drafts = []
    for quantity in (1, 2, 3):
        with allure.step(f"1 - {quantity} dona tovar bilan alohida qoralama"):
            draft = replace(case, reference=case.reference[:-1] + str(quantity))
            with product_loaded(page, case.baseline["product_id"], case.baseline["price_type_id_uzb"]):
                start_goods(draft)
            base.input(label="Кол-во", value=str(quantity), press_tab=True)
            oid = save_draft(draft, quantity * 7000)
            case.remember_order(oid)
            order = {"id": oid, "reference": draft.reference}
            drafts.append(order)
            open_saved(case, order)
    case.check("Uch xil buyurtma", 3, len({draft["id"] for draft in drafts}))
    with allure.step("2 - Birinchi va ikkinchi qoralamani belgilash"):
        base.navigate_to(tab="Продажа", name="Заказы")
        base.expect_page(heading="Заказы", url="order_list")
        grid_columns(page, {"id": "ИД заказа", "client": "Клиент"})
        search_list_by_field(base, "order_list", "person_name", case.client)
        expect(page.locator("smt-data-table:visible .smt-data-row")).to_have_count(3)
        for draft in drafts[:2]:
            base.grid(draft["id"], case.client, "Черновик", checkbox="row")
        base.click(name="Прикрепить к заказам (2)", exact=True)
        base.expect_page(heading="Заказ (прикрепление)", url="order_attach_data")
        selected = parse_qs(urlsplit(page.url).query).get("deal_id", [])
        case.check("Tanlovdagi ikkita ID", sorted(x["id"] for x in drafts[:2]), sorted(selected))
    with allure.step("3 - Belgilanganlarga bir xil yangi TTN berish"):
        shared = case.reference[:-1] + "4"
        base.checkbox(label=TTN, checked=True)
        # Here the caption labels the checkbox. The separate text field has a form name.
        base.input(locator=page.locator('input[name$=".delivery_number"]'), value=shared, press_tab=True)
        # This form applies the change immediately and reports each selected order.
        with page.expect_response(lambda r: urlsplit(r.url).path.endswith("/order_attach_data:save")) as saved:
            base.click(name="Сохранить", exact=True)
        outcome = saved.value.json()
        case.check("Ommaviy TTN bo‘yicha jami, saqlangan, rad etilgan", [2, 2, 0],
                   [int(outcome[k]) for k in ("total_count", "success_count", "errors_count")])
        base.expect_page(heading="Заказы", url="order_list")
    for quantity, original in enumerate(drafts, 1):
        wanted = shared if quantity < 3 else original["reference"]
        with allure.step(f"4 - №{original['id']} qayta ochilganda TTN {wanted} va {quantity} dona"):
            open_saved(case, {**original, "reference": wanted})
            check_line(case, case.product, case.price_type, quantity=quantity, price=7000,
                       discount=0, net=quantity * 7000)
