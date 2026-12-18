"""F02. Both tabs see the same unit before either confirmed save reaches Smartup."""
from contextlib import ExitStack

import allure

from tests.regression.helpers.retry.reconcile import endpoint_path, is_retry, ui_row
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.flows.order import open_new_order, open_order_summary, select_client_product
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.flows.settlement import search_order_by_id
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.tabs import named_tab


SAVE = "anor/mdeal/order/order+add$save"


def _prepare(page, case, client, reference):
    open_new_order(page)
    select_client_product(page, client, case.product, case.price_type)
    base = OrderPage(page)
    base.input(label="Кол-во", value="1", press_tab=True)
    open_order_summary(page, expected_total=7000)
    base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
    base.input(label="Номер товарно-транспортной накладной", value=reference)
    base.ui_select(label="Статус", value="Новый")
    base.click(name="Сохранить", exact=True)


def _submit_pair(pages):
    # Keep both requests in the browser until both real UI confirmations.
    # fallback() still goes through the suite's normal write guard and journal.
    pending, arrivals = [], []

    def hold(route):
        arrivals.append(route.request)
        pending.append(route)
        if len(pending) == 2:
            pair = pending[:]
            pending.clear()
            for request in pair:
                request.fallback()

    def save_url(url):
        return endpoint_path(url) == SAVE

    def save_response(response):
        return response.request.method == "POST" and save_url(response.url)

    with ExitStack() as stack:
        for page in pages:
            page.route(save_url, hold)
            stack.callback(page.unroute, save_url, hold)
        try:
            with ExitStack() as events:
                responses = [events.enter_context(page.expect_response(save_response)) for page in pages]
                for page in pages:
                    OrderPage(page).confirm_biruni("Сохранить?")
        finally:
            for request in pending:
                request.abort()
    if len(arrivals) != 2 or any(item.value.request not in arrivals for item in responses):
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
            base.open_route(f"trade/tdeal/order/order_view?deal_id={oid}", heading="Заказ / Просмотр")
            base.form_view(label="ИД заказа", expect_value=oid)
            base.form_view(label="Клиент", expect_value=clients[winner])
            base.form_view(label="Номер ТТН", expect_value=references[winner])
            base.form_view(label="Сумма заказа", expect_value="7000", remove_spaces=True)
            base.grid(case.product, case.price_type, "Основной склад")
            case.check("Bir dona faqat bir marta band", {"physical": 1, "booked": 1, "available": 0},
                       read_stock(case, "Основной склад"))
