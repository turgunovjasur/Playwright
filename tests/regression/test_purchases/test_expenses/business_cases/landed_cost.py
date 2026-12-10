"""SCN-034. Capitalise 3 000 UZS on the received six units and verify stock value."""
from decimal import Decimal

from tests.regression.helpers.retry.checkpoints import reuse, verified
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.expenses import post_expense
from tests.regression.test_purchases.flows.receipts import WAREHOUSE, post_purchase, post_receipt, check_stock
from tests.regression.test_purchases.flows.reports import check_material_report, check_receipt_report
from tests.shared.list_search import search_list_by_field


def landed_cost(case):
    base = OrderPage(case.page)
    lot = "L" + case.reference
    supplier = case.workflow["purchase_supplier"]
    purchase = post_purchase(case, supplier, lot)
    number, article = post_expense(case, "Сумма")
    if not reuse("cost_receipt_posted"):
        post_receipt(case, supplier, purchase, lot, case.reference, quantity=6, expense=(number, article, 3000))
        verified("cost_receipt_posted")
    check_stock(case, 6)
    base.navigate_to(tab="Склад", name="Остатки ТМЦ")
    base.expect_page(heading="Остатки ТМЦ", url="balance")
    base.grid_controller(search=case.product)
    base.grid(case.product, WAREHOUSE, click=True)
    base.click(name="Детали", exact=True)
    base.expect_page(heading="Остатки ТМЦ (детали)", url="balance")
    response = search_list_by_field(base, "balance_list+detail", "product_name", case.product,
                                    query="table_detail", setting_label="Название")
    base.grid(case.product, lot, WAREHOUSE)
    columns = response.request.post_data_json["p"]["column"]
    rows = [dict(zip(columns, fields)) for fields in response.json()["data"]]
    amounts = [(Decimal(row["balance_quant"]), Decimal(row["balance_amount"])) for row in rows
               if row["product_name"] == case.product and row["card_code"] == lot and row["warehouse_name"] == WAREHOUSE
               and row["currency_name"] == "Узбекский сум"]
    case.check("Shu partiyaning miqdori va ombordagi tannarxi", [(Decimal(6), Decimal(33000))], amounts)
    check_receipt_report(case, purchase, [(case.reference, 6, 30000)], expense=3000)
    check_material_report(case, 6, expense=500)
