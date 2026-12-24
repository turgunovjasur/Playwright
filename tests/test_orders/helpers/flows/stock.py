"""Order testlari uchun exact mahsulot/ombor qoldig‘ini UI’dan o‘qish."""
from contextlib import nullcontext
from decimal import Decimal
from urllib.parse import urlsplit, unquote, parse_qs
import allure
from tests.shared.inventory_routes import INVENTORY_VIEW
from tests.shared.grid_columns import require_single_page, grid_columns
from tests.shared.amounts import parse_amount
from tests.shared.inventory import INVENTORY_VIEW_HEADING
from tests.shared.tabs import named_tab, reload_read_only_page
from playwright.sync_api import expect
from utils.base_pages import A2_DOCUMENT_TIMEOUT_MS
from tests.shared.navigation import open_form_from_list
from tests.runners.helpers.retry.reconcile import allow_absent_ui_write
from tests.test_orders.helpers.navigation import OrderPage, save_warehouse


def create_warehouse(page, *, name, code, warehouse_type, room):
    """Omborlar ro'yxatidan yangi ombor ochib, ish zonasiga biriktiradi."""
    base = OrderPage(page)
    with allure.step("2 - Alohida ombor yaratish formasini ochish"):
        allow_absent_ui_write("anor/mkw/warehouse+add$save", identity={"name": name})
        open_form_from_list(page, heading="Склад (создание)", url="warehouse")
    with allure.step("3 - Ombor turini tanlab, ish zonasiga biriktirish va saqlash"):
        base.input(label="Название", value=name)
        base.input(label="Код", value=code)
        base.b_input(label="Тип склада", value=warehouse_type, exact=True)
        base.multiselect(label="Рабочие зоны", value=room)
        save_warehouse(base)


def read_stock(case, warehouse, *, product_id=None, lot=None):
    """Observe this UI's balance response to distinguish a settled zero from loading."""
    product_id = str(product_id or case.baseline["product_id"])
    primary = case.page
    # A stock-only setup can use the initial tab. Preserve an open business
    # form by doing its inventory check in the attempt's inventory tab.
    current = urlsplit(primary.url)
    stock_view = current.path.endswith("/" + INVENTORY_VIEW)
    target = nullcontext(primary) if primary.url == "about:blank" or stock_view else named_tab(primary, "inventory")
    with target as page:
        return _stock_for_product(page, warehouse, product_id, lot)


def _stock_for_product(page, warehouse, product_id, lot):
    observed = {}
    def capture(response):
        if not unquote(urlsplit(response.url).path).endswith(f"/{INVENTORY_VIEW}:balances"):
            return
        try:
            if str(response.request.post_data_json.get("d", {}).get("product_id")) == product_id:
                observed.clear()
                if response.status == 200:
                    observed.update(response.json())
                    observed["columns"] = response.request.post_data_json.get("p", {}).get("column", [])
        except (ValueError, TypeError, AttributeError):
            observed.clear()
    page.on("response", capture)
    try:
        return _read_stock(page, warehouse, product_id=product_id, observed=observed, lot=lot)
    finally:
        page.remove_listener("response", capture)


def _read_stock(page, warehouse, *, product_id, observed, lot):
    """SKU va ombor bo‘yicha jami qoldiqni yoki so‘ralgan partiyani o‘qiydi.

    Pagination to'liq ochilmasa sonlarni qisman snapshot sifatida qaytarmaydi.
    """
    base = OrderPage(page)
    if not product_id.isdigit():
        raise ValueError("Stock readback uchun baseline product_id raqam bo'lishi kerak")
    with allure.step("Setup mahsuloti viewini aniq ID bilan ochish"):
        current = urlsplit(page.url)
        same_product = (current.path.endswith("/" + INVENTORY_VIEW)
                        and parse_qs(current.query).get("product_id") == [product_id])
        balances_open = same_product and page.get_by_text("Доступный остаток", exact=True).first.is_visible()
        if balances_open:
            reload_button = page.locator('main smt-data-table-menu smt-button-group-item[smtvalue="reload"] button').first
            if reload_button.is_visible():
                def fresh(response):
                    return (unquote(urlsplit(response.url).path).endswith(f"/{INVENTORY_VIEW}:balances")
                            and str(response.request.post_data_json.get("d", {}).get("product_id")) == product_id
                            and response.status == 200)
                with page.expect_response(fresh, timeout=A2_DOCUMENT_TIMEOUT_MS) as updated:
                    base.grid_controller(reload=True)
                updated.value.finished()
            else:
                reload_read_only_page(page, page.url)
                balances_open = False
        elif not same_product:
            base.open_route(f"{INVENTORY_VIEW}?product_id={product_id}",
                            heading=INVENTORY_VIEW_HEADING, timeout=A2_DOCUMENT_TIMEOUT_MS)
    with allure.step("Mahsulotning ombor qoldiqlarini ochish"):
        if not balances_open:
            base.tab(name="Остатки")
        base.text("Доступный остаток", "Забронировано", "В наличии")
    scope = f"{warehouse}, {lot}" if lot is not None else warehouse
    with allure.step(f"{scope}: mavjud, band va erkin qoldiqni o‘qish"):
        fields = {"warehouse": "Склад", "physical": "В наличии", "booked": "Забронировано", "available": "Доступный остаток"}
        if lot is not None:
            fields["lot"] = "Номер карточки"
        cols = grid_columns(page, fields)
        require_single_page(base, limit=1000)
        grid = page.locator("smt-data-table:visible").first
        # Bir omborda bir nechta lot qatori bo'lishi mumkin: faqat mavjudlikni
        # kutamiz, barcha qatorlarni pastda yig'amiz; unique row talab qilinmaydi.
        warehouse_rows = grid.locator(".smt-data-row").filter(has=page.get_by_text(warehouse, exact=True))
        base.wait_for_loader()
        if not warehouse_rows.count():
            rows = grid.locator(".smt-data-row")
            if observed.get("count") == 0 and observed.get("data") == []:
                expect(rows).to_have_count(0)
                base.grid(state="empty", root=grid)
                return {key: Decimal("0") for key in ("physical", "booked", "available")}
            balances = observed.get("data", [])
            columns = observed.get("columns", [])
            if "warehouse_name" in columns and observed.get("count") == len(balances):
                index = columns.index("warehouse_name")
                if all(row[index] != warehouse for row in balances):
                    expect(rows).to_have_count(len(balances))
                    return {key: Decimal("0") for key in ("physical", "booked", "available")}
            expect(warehouse_rows.first).to_be_visible()
        result = {key: Decimal("0") for key in ("physical", "booked", "available")}
        matched = 0
        for row in grid.locator(".smt-data-row").all():
            if base.grid_cell(row, cols["warehouse"], return_value=True).strip() != warehouse:
                continue
            if lot is not None and base.grid_cell(row, cols["lot"], return_value=True).strip() != lot:
                continue
            matched += 1
            for key in result:
                value = base.grid_cell(row, cols[key], return_value=True, remove_spaces=True)
                result[key] += parse_amount(value)
        if not matched and lot is None:
            raise AssertionError(f"{warehouse} uchun setup mahsulotining qoldiq qatori topilmadi")
        return result
