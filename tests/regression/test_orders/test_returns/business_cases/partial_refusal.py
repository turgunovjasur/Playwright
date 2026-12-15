"""N03. Yetkazilgan buyurtmadagi 10 donadan 3 tasini «Отказ» qilish."""
from decimal import Decimal
import re
from urllib.parse import urlsplit

import allure
from playwright.sync_api import expect

from tests.shared.grid_columns import grid_columns
from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.discounts import (
    open_discount_goods, parse_amount, save_discount_draft,
)
from tests.regression.test_orders.helpers.flows.mixed_units import open_saved, select_saved_order
from tests.regression.test_orders.helpers.flows.order import (
    existing_order, open_order_summary, promotion_card, saved_quantities,
)
from tests.regression.test_orders.helpers.flows.settlement import (
    change_order_status, read_debts, read_settlement,
)
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.list_search import find_list_record
from tests.shared.warehouse_reports import check_movement_totals


def _discounted_draft(case):
    base = OrderPage(case.page)
    open_discount_goods(case, 10)
    base.tab(name=re.compile(r"^Акции"))
    offer = promotion_card(case.page, case.promotions["discount"]["name"])
    base.checkbox(locator=offer.get_by_role("switch"), checked=True)
    expect(case.page.locator("article [role='switch'][aria-checked='true']")).to_have_count(1)
    open_order_summary(case.page, expected_total=63000)
    base.input(label="Сумма скидки/наценки", expect_value="-7000")
    return save_discount_draft(case, 63000)


def _refuse_three(case, order):
    page, base = case.page, OrderPage(case.page)
    with allure.step("Filialda «Отказ» hujjati alohida yaratilishini sozlamadan o‘qish"):
        base.navigate_to(tab="Главное", name="Настройки системы")
        base.expect_page(url="trade/pref/system_setting")
        base.tab(name="Заказ")
        in_transit = base.checkbox(label="Разрешить сохранять отказы в пути", return_value=True)
        if not isinstance(in_transit, bool):
            raise AssertionError("Yo‘ldagi rad hujjatlari sozlamasining qiymati aniqlanmadi")
    select_saved_order(case, order, "Заказы")
    base.click(name="Отказ", exact=True)
    base.expect_page(heading="Возврат", url="/a2/anor/mdeal/order/return")
    base.input(label="Клиент", expect_value=case.client)
    base.input(label="Статус", expect_value="Доставлен")
    base.input(label="Сумма заказа", expect_value="63000")
    row = base.grid(case.product, "Основной склад")
    quantity = row.get_by_role("textbox")
    expect(quantity).to_have_count(1)
    def recalculated(response):
        if not urlsplit(response.url).path.endswith("/anor/mdeal/order/return:get_actions"):
            return False
        payload = response.request.post_data_json
        return str(payload["deal_id"]) == order["id"] and payload["quant"] == ["7"]

    with page.expect_response(recalculated) as offers:
        base.input(locator=quantity, value="3", press_tab=True)
    case.check("7 dona uchun aksiya hisoblash javobi", 200, offers.value.status)
    case.check("7 dona uchun qo‘llanadigan aksiya bonuslari", [], offers.value.json()["bonuses"])
    base.wait_for_loader()

    # Oynadagi qiymatni alohida qayd qilamiz. Saqlangach aksiya chegarasi
    # qolgan miqdorga qo‘llanadi.
    preview = parse_amount(base.input(
        label="Сумма заказа", expect_value=re.compile(r"^\s*(?:44\s*100|49\s*000)\s*$"),
        return_value=True,
    ))
    submission = {"order_id": order["id"], "preview": str(preview), "in_transit": in_transit}
    value("refusal_submit", submission)
    base.click(name="Сохранить", exact=True)
    base.confirm_biruni(button_name="Да")
    expect(page.get_by_role("heading", name="Возврат", exact=True)).to_be_hidden()
    return submission


def _check_refusal_document(case, submission):
    page, base = case.page, OrderPage(case.page)
    base.navigate_to(tab="Продажа", name="Заказы")
    base.expect_page(heading="Заказы", url="/a2/trade/tdeal/order/order_list")
    base.page_link("Отказы")
    base.expect_page(heading="Отказы", url="anor/mdeal/order/sales_return_list")
    grid_columns(page, {"id": "ИД заказа", "client": "Клиент"})
    order_id = submission["order_id"]
    record = find_list_record(base, "sales_return_list", "deal_id", order_id, setting_label="ИД заказа")
    case.check("«Отказы» ro‘yxatida aynan shu ID uchun alohida hujjat",
               submission["in_transit"], record is not None)
    if record is not None:
        case.check("Rad hujjatidagi mijoz", case.client, record["person_name"])
        row = base.grid(order_id, case.client)
        expect(row.get_by_text(order_id, exact=True)).to_be_visible()
    else:
        allure.attach("Filialda alohida rad hujjati o‘chirilgan. Bu ijroda hujjat "
                      "yaratilmasligi tekshirildi. Yoqilgan filialdagi holat alohida ijroni talab qiladi.",
                      name="Rad hujjatining filial sozlamasi", attachment_type=allure.attachment_type.TEXT)


def run_partial_refusal(case):
    page, base = case.page, OrderPage(case.page)
    with allure.step("10 dona × 7 000 so‘mlik buyurtmaga 10% miqdor chegirmasini qo‘llash"):
        order_id = existing_order(case) or _discounted_draft(case)
        case.remember_order(order_id)
        order = {"id": order_id, "reference": case.reference}
        status = base.form_view(label="Статус", return_value=True).strip()
    if status == "Черновик":
        base.form_view(label="Сумма заказа", expect_value="63000", remove_spaces=True)
        change_order_status(page, order_id, current="Черновик", target="Доставлен")
        status = "Доставлен"
    if status not in {"Доставлен", "Архив"}:
        raise RetryBlocked(f"Qisman rad qilish uchun buyurtmaning holati mos kelmadi: {status}")

    with allure.step("Yetkazilganda 3 donani rad qilish va tasdiqlash oynasidagi summani qayd etish"):
        quantities = saved_quantities(page, case.product, case.price_type, ["Основной склад"])
        submission = value("refusal_submit")
        if submission is not None:
            if submission["order_id"] != order_id or quantities != (Decimal(7),):
                raise RetryBlocked("Oldingi rad operatsiyasi natijasi tasdiqlanmadi; 3 dona qayta rad qilinmadi")
        else:
            case.check("Rad qilishdan oldingi status", "Доставлен", status)
            case.check("Rad qilishdan oldingi sotuv miqdori", (10,), quantities)
            submission = _refuse_three(case, order)
        allure.dynamic.parameter("Rad etish oynasidagi summa", submission["preview"])

    with allure.step("Buyurtma kartasini qayta ochib 7 dona va miqdor chegarasidan keyingi summani tekshirish"):
        open_saved(case, order, status=status)
        quantities = saved_quantities(page, case.product, case.price_type, ["Основной склад"])
        case.check("3 dona rad qilingach qolgan sotuv miqdori", (7,), quantities)
        total = parse_amount(base.form_view(label="Сумма заказа", return_value=True))
        if status == "Доставлен":
            delivered_total = total
            value("refusal_delivery_total", str(total))
        else:
            previous_total = value("refusal_delivery_total")
            if previous_total is None:
                raise RetryBlocked("Yetkazilgan kartadagi summa arxivlashdan oldin qayd etilmagan")
            delivered_total = Decimal(previous_total)

    with allure.step("Filial sozlamasiga muvofiq alohida rad hujjatini eski ro‘yxatda tekshirish"):
        allure.dynamic.parameter("Отказы в пути", "Yoqilgan" if submission["in_transit"] else "O‘chirilgan")
        if status == "Доставлен":
            _check_refusal_document(case, submission)
            if submission["in_transit"]:
                stock = read_stock(case, "Основной склад")
                case.check("Rad etilgan 3 dona hali yo‘lda; jo‘natilgan 10 donadan omborga qaytgan miqdor",
                           Decimal(0), stock["physical"])
            verified("refusal_delivery_checked")
        elif not reuse("refusal_delivery_checked"):
            raise RetryBlocked("Buyurtma arxivda, lekin «Доставлен» bosqichidagi rad tekshiruvlari tasdiqlanmagan")

    with allure.step("Arxivda aynan shu buyurtma qarzi va ombor hisobotidagi sotilgan miqdor"):
        if status != "Архив":
            change_order_status(page, order_id, current="Доставлен", target="Архив")
        open_saved(case, order, status="Архив")
        archived_total = parse_amount(base.form_view(label="Сумма заказа", return_value=True))
        settlement = read_settlement(page, case.client)
        debts = read_debts(case, settlement=settlement)
        check_movement_totals(case, {"Реализовано": Decimal(7)})
    with allure.step("7 dona 10 donalik aksiyaga yetmaydi. Karta, arxiv va aynan shu ID qarzi 49 000 so‘m"):
        expected_total = Decimal(7) * Decimal(7000)
        case.check("Rad etilgandan keyingi summalar",
                   {"yetkazilgan karta": expected_total, "arxiv": expected_total, "qarz": {order_id: expected_total}},
                   {"yetkazilgan karta": delivered_total, "arxiv": archived_total, "qarz": debts})
