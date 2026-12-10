"""SCN-042. Eski Orderda tahrirdan keyin boshlang‘ich va joriy miqdor."""
import allure

from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.helpers.retry.checkpoints import reuse, verified
from tests.regression.helpers.retry.reconcile import allow_absent_ui_write, is_retry
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.mixed_units import (
    check_line, open_saved, save_draft, start_goods,
)
from tests.regression.test_orders.helpers.flows.order import (
    existing_order, open_order_summary, product_loaded, reopen_order_goods, save_edited_order,
)
from tests.regression.test_orders.helpers.flows.price_draft import check_edit_price
from tests.regression.test_orders.helpers.navigation import OrderPage


def run_original_quantity(case):
    """5 donani saqlash, shu buyurtmada 6 qilish va qayta ochib ikkala miqdorni o‘qish."""
    page = case.page
    order_id = existing_order(case)
    if not order_id:
        require_available(case, 6)
        with product_loaded(page, case.baseline["product_id"], case.baseline["price_type_id_uzb"]):
            start_goods(case)
        OrderPage(page).input(label="Кол-во", value="5", press_tab=True)
        order_id = save_draft(case, 7500)
    case.remember_order(order_id)
    order = {"id": order_id, "reference": case.reference}
    base = open_saved(case, order)
    saved_total = parse_amount(base.form_view(label="Сумма заказа", return_value=True))

    if not (is_retry() and saved_total == 9000 and reuse("original_quantity_before_edit")):
        with allure.step("Saqlangan 5 dona × 1 500 so‘mni tekshirish va miqdorni 6 qilish"):
            case.check("Qoralamaning dastlabki summasi", 7500, saved_total)
            check_line(case, case.product, case.price_type, initial_quantity=5, quantity=5,
                       price=1500, discount=0, net=7500)
            reopen_order_goods(page)
            check_edit_price(case, 1500, quantity=5, initial_quantity=5)
            verified("original_quantity_before_edit")
            base.input(label="Кол-во", value="6", press_tab=True)
            open_order_summary(page, expected_total=9000)
            if is_retry():
                allow_absent_ui_write("anor/mdeal/order/order+edit$save", identity={"deal_id": order_id})
            save_edited_order(page, order_id, case.reference)

    with allure.step("O‘sha buyurtmani qayta ochish va 6 dona × 1 500 = 9 000 so‘mni tekshirish"):
        base = open_saved(case, order)
        base.form_view(label="Сумма заказа", expect_value="9000", remove_spaces=True)
        check_line(case, case.product, case.price_type, initial_quantity=5, quantity=6,
                   price=1500, discount=0, net=9000)
    with allure.step("Qayta ochilgan tahrirda boshlang‘ich miqdor 5, joriy miqdor 6"):
        reopen_order_goods(page)
        check_edit_price(case, 1500, quantity=6, initial_quantity=5)
