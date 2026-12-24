"""Create and verify the test's own 3 000 UZS capitalised expense."""
import re
from urllib.parse import unquote, urlsplit

from playwright.sync_api import expect

from tests.shared.grid_columns import grid_columns
from tests.api.core.client import require_fields
from tests.runners.helpers.retry.checkpoints import value
from tests.runners.helpers.retry.reconcile import ui_row
from tests.runners.helpers.retry.state import RetryBlocked
from tests.test_orders.helpers.navigation import OrderPage
from tests.test_purchases.flows.receipts import guard_submit
from tests.shared.list_search import search_list_by_field
from tests.shared.navigation import open_form_from_list


def select_expense_dimension(case, base, article):
    with case.page.expect_response(
        lambda response: unquote(urlsplit(response.url).path).endswith("/extra_cost+add:template_info")
    ) as template:
        base.b_input(label="Вид движения", value="Прочие операционные расходы", lookup_route=":corr_templates")
    if article is not None:
        base.b_input(label="Расход", value=article)
        return

    dimensions = template.value.json()["ref_types"]
    flags = [dimension["is_required"] for dimension in dimensions if dimension["ref_type_name"] == "Расход"]
    case.check("Hisob shablonida «Расход» ixtiyoriy", ["N"], flags)
    base.b_input(label="Расход", expect_value="")
    expect(case.page.get_by_text(re.compile(r"^Расход\s*\*$"))).to_have_count(0)


def select_expense_article(case, base, article):
    """On retry, recover only this test's saved article without submitting it twice."""
    submitted = value("expense_article_submit")
    if submitted:
        row = ui_row(case.page, "anor/mkr/expense_article_list:table",
                     ["article_id", "name", "code", "state"], "code", case.reference)
        if submitted != article or not row:
            raise RetryBlocked("Avvalgi xarajat moddasi kod bo‘yicha tasdiqlanmadi")
        require_fields(row, name=article, code=case.reference, state="A")
        base.b_input(label="Статья расходов", value=article, lookup_route=":articles")
    else:
        base.b_input(label="Статья расходов", action="open")
        base.click(name="Добавить", exact=True, root="body")
        heading = "Статья расходов (создание)"
        base.expect_page(heading=heading, root="body")  # navigation: same-url - Expense article opens inside a lookup drawer.
        drawer = case.page.locator("smt-drawer").filter(has=case.page.get_by_role("heading", name=heading, exact=True))
        base.input(label="Код", value=case.reference, root=drawer)
        base.input(label="Название", value=article, root=drawer)
        guard_submit("expense_article", article)
        base.click(name="Сохранить", exact=True, root=drawer)
        expect(drawer).to_be_hidden()
    base.b_input(label="Статья расходов", expect_value=article)


def post_expense(case, method, *, fill_dimension=True):
    base = OrderPage(case.page)
    article = "QA-Cost-" + case.reference
    number = value("extra_cost_number")
    if not number:
        base.navigate_to(tab="Склад", name="Дополнительные расходы")
        base.expect_page(heading="Дополнительные расходы", url="extra_cost_list")
        identity = value("extra_cost_id")
        if not identity:
            open_form_from_list(case.page, heading="Дополнительный расход (создание)", url=re.compile(r"extra_cost(?:%2[bB]|\+)add"))
            base.input(label="Номер счет-фактуры", value=case.reference)
            base.input(label="Сумма", value="3000", press_tab=True)
            select_expense_article(case, base, article)
            select_expense_dimension(case, base, article if fill_dimension else None)
            base.checkbox(label="Включить в себестоимость ТМЦ", checked=True)
            base.radio(method, click=method != "Сумма", expect_checked=True)
            guard_submit("extra_cost", case.reference)
            with case.page.expect_response(lambda r: unquote(urlsplit(r.url).path).endswith("/extra_cost+add$post")) as posted:
                base.click(name="Провести", exact=True)
            response = posted.value
            identity = str(response.json()["extra_cost_id"])
            if not fill_dimension:
                payload = response.request.post_data_json
                case.check("O‘tkazilgan hujjatda bo‘sh analitika", ([], []),
                           (payload["ref_type"], payload["ref_id"]))
            value("extra_cost_id", identity)
            base.expect_page(heading="Дополнительные расходы", url="extra_cost_list")
        search_list_by_field(base, "extra_cost_list", "extra_cost_id", identity, setting_label="ИД")
        columns = grid_columns(case.page, {"number": "Номер", "article": "Статья расходов"})
        row = base.grid(article, "3 000", "Да")
        number = base.grid_cell(row, columns["number"], return_value=True)
        value("extra_cost_number", number)
    return number, article
