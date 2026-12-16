"""Independent purchases with manual or automatic receipts in the QA warehouse."""
from contextlib import contextmanager
from decimal import Decimal
from uuid import uuid4

import allure

from tests.api.client import APIError, positive_id, require_fields
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.list_search import search_list_by_field
from tests.shared.warehouse_reports import material_line, material_report

from .client import check, evidence, now
from .inventory import stock, verify_web_stock, warehouse_list


WAREHOUSE = "anor/mxsx/mkw/"


def import_one(api, path, key, item):
    """No mutation retries. A successful response must account for the one submitted document."""
    result = api.call(path + "$import", {key: [item]})
    successes = result.get("successes")
    if not isinstance(successes, list) or len(successes) != 1:
        raise APIError(f"{key} · {item['external_id']} uchun bitta tasdiq kutilgan")
    return successes[0]


def exported(api, path, key, reference):
    rows = api.rows(path + "$export", key, {"external_id": reference})
    matching = [r for r in rows if r.get("external_id") == reference]
    check(f"{key} · {reference} saqlangan hujjatlar soni", len(matching), 1)
    return matching[0]


def coded_warehouses(state, web):
    attached = web.table("anor/mrf/room_attachment:table_warehouse", ["warehouse_id"],
                         data={"room_id": state["room_id"], "attached": "Y"})
    ids = {str(r["warehouse_id"]) for r in attached}
    candidates = [w for w in warehouse_list(web) if w["code"] and str(w["warehouse_id"]) in ids]
    return sorted(candidates, key=lambda w: int(w["warehouse_id"]))


def prepare(smartup, *, warehouses=None):
    state, _, web = smartup
    reference = "QA" + uuid4().hex[:12]
    supplier = "S" + reference
    product_code = "G" + reference
    candidates = coded_warehouses(state, web) if warehouses is None else warehouses
    if not candidates:
        raise APIError("Ish zonasida tashqi kodi bor QA ombori kerak")
    warehouse = candidates[0]
    evidence("Tayyorlov", reference=reference, warehouse=warehouse["warehouse_id"], product=product_code)
    vendor = state.send(web, "legal_person", name=supplier, code=supplier, is_supplier="Y")
    supplier_id = positive_id(vendor["person_id"])
    item = state.send(web, "product", name=product_code, code=product_code, supplier_id=[supplier_id])
    product = {"id": positive_id(item["product_id"]), "code": product_code}
    require_fields(web.model("anor/mr/product/inventory_view", product_id=product["id"]),
                   code=product_code, state="A")
    evidence("QA ma’lumotlari", product_id=product["id"], supplier=supplier)
    return reference, supplier, product, warehouse


@contextmanager
def purchase_status(web):
    """Populate only an empty QA status code, preserving any concurrent edit."""
    route = "anor/mkw/purchase/purchase_status"
    row = web.one(route + "_list:table", ["status_id", "name", "code", "pcode", "state"],
                  filters=["pcode", "=", "ANOR:5"])
    require_fields(row, name="Завершено", state="A")
    if row["code"]:
        yield row["code"]
        return

    def read():
        return web.model(route + "+edit", status_id=row["status_id"])

    def save(snapshot, code):
        fields = {k: snapshot[k] for k in ("status_id", "name", "state", "order_no", "color")}
        web.call(route + "+edit:save", {**fields, "code": code})

    original = read()
    require_fields(original, pcode="ANOR:5", code="", state="A")
    temporary = "QA" + uuid4().hex[:10]
    try:
        save(original, temporary)
        require_fields(read(), code=temporary)
        yield temporary
    finally:
        current = read()
        if current.get("code") == temporary:
            save(current, original["code"])
        require_fields(read(), code=original["code"])
        evidence("Xarid statusi kodi tiklandi", status_id=row["status_id"])


def purchase_data(reference, supplier, product, warehouse=None):
    data = {"external_id": reference, "purchase_number": reference, "invoice_number": reference,
            "purchase_time": now().strftime("%d.%m.%Y %H:%M:%S"), "currency_code": "860",
            "supplier_code": supplier, "posted": "Y",
            "purchase_items": [{"product_code": product["code"], "inventory_kind": "G",
                                "on_balance": "Y", "quantity": "10", "price": "5000",
                                "card_code": reference, "external_id": reference + "L"}]}
    if warehouse is not None:
        data.update(warehouse_code=warehouse["code"], input_date=data["purchase_time"])
    return data


def purchase(smartup, reference, supplier, product, *, warehouse=None):
    _, external, web = smartup
    data = purchase_data(reference, supplier, product, warehouse)
    with purchase_status(web) as code:
        import_one(external, WAREHOUSE + "purchase", "purchase", {**data, "status_code": code})
    saved = exported(external, WAREHOUSE + "purchase", "purchase", reference)
    require_fields(saved, supplier_code=supplier, purchase_number=reference, posted="Y", currency_code="860")
    if warehouse is not None:
        require_fields(saved, warehouse_code=warehouse["code"])
    elif saved.get("warehouse_code"):
        raise APIError("Alohida kirim uchun xaridga ombor biriktirilmasligi kerak")
    check("Xarid qatorlari", len(saved["purchase_items"]), 1)
    item = saved["purchase_items"][0]
    require_fields(item, product_code=product["code"])
    check("Xarid miqdori va narxi", (Decimal(item["quantity"]), Decimal(item["price"])), (10, 5000))
    pid = positive_id(saved["purchase_id"])
    line = positive_id(item["purchase_item_id"])
    internal = web.one("anor/mkw/purchase/purchase_list:table",
                       ["purchase_id", "purchase_number", "supplier_name", "status_name", "posted"],
                       filters=["purchase_id", "=", pid])
    require_fields(internal, purchase_number=reference, supplier_name=supplier, posted="Y", status_name="Завершено")
    evidence("Xarid", id=pid, line=line, quantity=10, amount=50000)
    return pid, line


def receipt_data(warehouse, source, number, units, *, status="C"):
    pid, line = source
    item = {"purchase_id": pid, "purchase_item_id": line, "quantity": str(units),
            "external_id": number + "L"}
    doc = {"external_id": number, "input_number": number, "warehouse_code": warehouse["code"],
           "input_time": now().strftime("%d.%m.%Y %H:%M:%S"), "status": status, "input_items": [item]}
    return doc


def receive(external, warehouse, product, source, number, units):
    doc = receipt_data(warehouse, source, number, units)
    import_one(external, WAREHOUSE + "input", "input", doc)
    saved = exported(external, WAREHOUSE + "input", "input", number)
    require_fields(saved, input_number=number)
    return verify_receipt(saved, warehouse, product, source, units)


def verify_receipt(saved, warehouse, product, source, units):
    pid, line = source
    require_fields(saved, warehouse_code=warehouse["code"], status="C")
    check("Kirim qatorlari", len(saved["input_items"]), 1)
    row = saved["input_items"][0]
    require_fields(row, purchase_id=pid, purchase_item_id=line, product_code=product["code"])
    check("Kirim miqdori va narxi", (Decimal(row["quantity"]), Decimal(row["price"])), (units, 5000))
    receipt_id = positive_id(saved["input_id"])
    evidence("Kirim", id=receipt_id, source=pid, quantity=units, amount=units*5000)
    return receipt_id


def receive_purchase(smartup, prepared, parts):
    _, external, _ = smartup
    reference, supplier, product, warehouse = prepared
    with allure.step("2 · 10 dona xaridni ombor kodisiz o‘tkazish va qayta o‘qish"):
        check("Dastlabki qoldiq", stock(external, warehouse, product), (0, 0))
        source = purchase(smartup, reference, supplier, product)
        check("Xariddan keyin", stock(external, warehouse, product), (0, 0))
    total, ids = 0, []
    for pos, units in enumerate(parts, 1):
        with allure.step(f"3.{pos} · {units} dona kirim va qoldiqni tekshirish"):
            number = f"{reference}R{pos}"
            ids.append(receive(external, warehouse, product, source, number, units))
            total += units
            check("Kirimdan keyin jami va erkin qoldiq", stock(external, warehouse, product), (total, total))
            evidence("Ombor", total=total, free=total)
    check("Kirimlar alohida saqlangan", len(set(ids)), len(parts))
    check("Jami kirim", total, 10)


def read_documents(page, prepared, parts, *, automatic_number=None):
    reference, supplier, _, warehouse = prepared
    base = OrderPage(page)
    with allure.step("Web · xarid summasi va statusi"):
        base.navigate_to(tab="Склад", name="Закупки")
        base.expect_page(heading="Закупки", url="purchase_list")
        search_list_by_field(base, "purchase_list", "supplier_name", supplier, setting_label="Поставщик")
        base.grid(reference, supplier, "Завершено", "50000")
    with allure.step("Web · ombor kirimlari"):
        base.navigate_to(tab="Склад", name="Поступления ТМЦ на склад")
        base.expect_page(heading="Поступления ТМЦ на склад", url="input_list")
        for pos, units in enumerate(parts, 1):
            number = automatic_number or f"{reference}R{pos}"
            search_list_by_field(base, "input_list", "input_number", number, setting_label="Номер")
            base.grid(number, supplier, warehouse["name"], "Завершено", str(units * 5000))


def confirm_stock(page, prepared, total):
    _, _, product, warehouse = prepared
    with allure.step("Web · tovar kartasi va «Материальный отчет»"):
        verify_web_stock(page, warehouse, product, total, total)
        line = material_line(material_report(page), warehouse["name"], product["code"])
        actual = tuple(line[k] for k in ("ИТОГО", "Забронировано", "Доступный остаток"))
        check("Материальный отчет", actual, (total, 0, total))
        evidence("Материальный отчет", total=actual[0], reserved=actual[1], free=actual[2])


def run_receipts(smartup, open_web):
    with allure.step("1 · Alohida tovar va yetkazib beruvchini tayyorlash"):
        prepared = prepare(smartup)
    receive_purchase(smartup, prepared, (6, 4))
    page = open_web()
    read_documents(page, prepared, (6, 4))
    confirm_stock(page, prepared, 10)


def run_automatic_receipt(smartup, open_web):
    _, external, _ = smartup
    with allure.step("1 · Noyob tovarning qoldig‘i nol"):
        prepared = prepare(smartup)
        reference, supplier, product, warehouse = prepared
        check("Dastlabki qoldiq", stock(external, warehouse, product), (0, 0))
    with allure.step("2 · Ombor bilan bitta xarid yuborish"):
        source = purchase(smartup, reference, supplier, product, warehouse=warehouse)
    with allure.step("3 · Avtomatik kirim, uning xarid qatori va 50 000 so‘mni tekshirish"):
        day = now().strftime("%d.%m.%Y")
        rows = external.rows(WAREHOUSE + "input$export", "input", {
            "begin_input_date": day, "end_input_date": day,
        })
        matches = [r for r in rows if any(str(i["purchase_id"]) == source[0] for i in r["input_items"])]
        check("Xaridga bog‘langan kirimlar", len(matches), 1)
        receipt = matches[0]
        verify_receipt(receipt, warehouse, product, source, 10)
        check("Avtomatik kirimdan so‘ng", stock(external, warehouse, product), (10, 10))
    page = open_web()
    read_documents(page, prepared, (10,), automatic_number=receipt["input_number"])
    confirm_stock(page, prepared, 10)
