"""F02. Both tabs see the same unit before either confirmed save reaches Smartup."""
from contextlib import ExitStack
import re

import allure

from tests.test_orders.helpers.flows.order import (
    expect_order_identity,
    fill_order_reference,
    open_new_order,
    open_order_summary,
    select_client_product,
)
from tests.test_orders.helpers.navigation import open_order_view, OrderPage
from tests.runners.helpers.retry.reconcile import is_retry, ui_row
from tests.runners.helpers.retry.state import RetryBlocked
from tests.test_orders.helpers.flows.stock import read_stock
from tests.test_orders.helpers.flows.settlement import search_order_by_id
from tests.shared.tabs import named_tab


SAVE = re.compile(r"/b/anor/mdeal/order/order(?:\+|%2[Bb])add(?:\$|%24)save(?:\?.*)?$")


def _prepare(page, case, client, reference):
    open_new_order(page)
    select_client_product(page, client, case.product, case.price_type)
    base = OrderPage(page)
    base.input(label="Кол-во", value="1", press_tab=True)
    open_order_summary(page, expected_total=7000)
    base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
    fill_order_reference(base, reference, "Новый")
    base.click(name="Сохранить", exact=True)


def _submit_pair(pages):
    # Both carts share one context. A page-level URL callback intercepts even
    # the winner's list navigation while the page routes are being removed.
    context = pages[0].context
    pending, arrivals = [], {}

    def hold(route):
        request = route.request
        if request.method != "POST" or request.frame.page not in pages:
            return route.fallback()
        if request.frame.page in arrivals:
            route.abort()
            raise AssertionError("Bitta oynadan takroriy saqlash so‘rovi keldi")
        arrivals[request.frame.page] = request
        pending.append(route)
        if len(arrivals) == len(pages):
            # Release once, through the runner's existing write guard and journal.
            while pending:
                pending.pop(0).fallback()

    def save_response(response):
        return response.request.method == "POST" and SAVE.search(response.url) is not None

    with ExitStack() as stack:
        context.route(SAVE, hold)
        stack.callback(context.unroute, SAVE, hold)
        try:
            with ExitStack() as events:
                responses = [events.enter_context(page.expect_response(save_response)) for page in pages]
                for page in pages:
                    OrderPage(page).confirm_biruni("Сохранить?")
        finally:
            for route in pending:
                route.abort()
    if any(item.value.request != arrivals.get(page) for page, item in zip(pages, responses)):
        raise AssertionError("Ikkala saqlash so‘rovi birgalikda yuborilmadi")
    return [result.value for result in responses]


def run_last_unit(case):
    """1. Bitta erkin dona. 2. Bir vaqtdagi ikki saqlash. 3. Yagona rezerv va karta."""
    if is_retry():
        raise RetryBlocked("Ikki oynadagi tasdiqlashni qayta yubormang. Yangi guruh ma’lumotlari kerak.")
    case.check("Bitta yangi partiya, yagona erkin dona", {"physical": 1, "booked": 0, "available": 1},
               read_stock(case, "Основной склад"))
    with named_tab(case.page, "second-cart") as second:
        pages = [case.page, second]
        case.check("Ikki mustaqil oyna", True, second is not case.page)
        clients = [case.client, case.workflow["competitor"]["name"]]
        references = [case.reference[:-1] + suffix for suffix in ("A", "B")]
        for page, client, ref in zip(pages, clients, references):
            with allure.step(f"1 - {client} uchun bir dona mahsulotni saqlashga tayyorlash"):
                _prepare(page, case, client, ref)
        with allure.step("2 - Ikki oynadagi saqlashlarni birga yuborish"):
            responses = _submit_pair(pages)
            success = [i for i, response in enumerate(responses) if response.ok]
            case.check("Ikki so‘rovdan faqat bittasi muvaffaqiyatli", 1, len(success))
            winner = success[0]
            loser = 1 - winner
            refusal = responses[loser].json()
            code = refusal.get("error_code")
            message = refusal.get("message", "")
            case.check("Qoldiq yetishmagani uchun rad javobi", 400, responses[loser].status)
            case.check(f"Qoldiq xatosi ({code}) shu mahsulotga tegishli", True,
                       code in {"A02-02-023", "A02-02-024"} and case.product in message)
            OrderPage(pages[loser]).close_biruni_alert(code)
        with allure.step("3 - Ikkala TTNni qidirib, saqlangan yagona IDni tekshirish"):
            current = pages[winner]
            base = OrderPage(current)
            base.expect_page(heading="Заказы", url="order_list")
            saved = [ui_row(current, "trade/tdeal/order/order_list:table", ["deal_id", "delivery_number"],
                            "delivery_number", ref) for ref in references]
            case.check("Rad etilgan buyurtma ro‘yxatda yo‘q", None, saved[loser])
            case.check("Qabul qilingan buyurtma ro‘yxatda bor", True, saved[winner] is not None)
            oid = str(saved[winner]["deal_id"])
            case.remember_order(oid)
            search_order_by_id(current, oid)
            base.grid(oid, clients[winner], "Новый")
        with allure.step("4 - Yangi buyurtmaning mijozini, summasini va ombor rezervini tasdiqlash"):
            open_order_view(base, oid)
            expect_order_identity(base, oid, clients[winner])
            base.form_view(label="Номер ТТН", expect_value=references[winner])
            base.form_view(label="Сумма заказа", expect_value="7000", remove_spaces=True)
            base.grid(case.product, case.price_type, "Основной склад")
            case.check("Bir dona faqat bir marta band", {"physical": 1, "booked": 1, "available": 0},
                       read_stock(case, "Основной склад"))
