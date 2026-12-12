"""Saldo for the named customer after a posted transaction."""
import allure

from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.report_exports import export_rows, records
from utils.base_pages.auto_base_page import AutoBasePage


def check_client_turnover(case, expected):
    with allure.step(f"Обороты по контрагентам · {case.client}"):
        base = OrderPage(case.page)
        base.navigate_to(tab="Финансы", name="Обороты по контрагентам")
        base.expect_page(url="anor/rep/person_turnovers")
        rows = records(export_rows(case.page, "Сформировать"), ("Клиент", "Остаток на конец"))
        # A customer with activity and zero closing balance has a blank amount.
        balances = [r["Остаток на конец"] or 0 for r in rows if r["Клиент"] == case.client]
        case.check("Davr oxirida aynan shu mijozning saldosi", [expected], balances)


def check_supplier_reconciliation(case, supplier, purchase_id, debits):
    with allure.step(f"Акт-сверки · {supplier}"):
        base = AutoBasePage(case.page)
        base.navigate_to(tab="Финансы", name="Акт-сверки")
        base.expect_page(url="anor/rep/mkr/reconciliation_acts")
        base.radio("С поставщиком", click=True)
        base.b_input(label="Контрагент", value=supplier, exact=False)
        rows = export_rows(case.page, "EXCEL")
        heading = next(i for i, row in enumerate(rows) if "Название документа" in row)
        case.check("Dalolatnomadagi yetkazib beruvchi", supplier, rows[heading][4])
        totals = next(i for i in range(heading + 1, len(rows)) if rows[i][0] == "ВСЕГО")
        docs = [r for r in rows[heading + 1:totals] if r[6] == "Узбекский сум" and r[1]]
        purchases = [r for r in docs if r[1] == f"Закупки: {purchase_id}"]
        case.check("Yetkazib beruvchining xarid summasi", [50000], [r[3] for r in purchases])
        actual = sorted((r[1], r[2]) for r in docs if r not in purchases)
        case.check("Dalolatnomadagi barcha debet hujjatlari va summalari", sorted(debits.items()), actual)
        case.check("Yopilmagan xarid summasi", 50000 - sum(debits.values()),
                   (rows[totals][3] or 0) - (rows[totals][2] or 0))
