"""Independent purchases with manual or automatic receipts in the QA warehouse."""
from contextlib import contextmanager
from decimal import Decimal
from uuid import uuid4

import allure

from tests.api.client import APIError, positive_id, require_fields
from tests.api.license import license_admin, members

from .methods import warehouse as wh
from .client import check, evidence, exported, import_one, now
from .inventory import stock
from .warehouse_rooms import ensure_warehouses


def create_goods(state, setup, code, supplier, **extra):
    item = state.send(setup, "product", name=code, code=code, supplier_id=[supplier], **extra)
    product = {"id": positive_id(item["product_id"]), "code": code}
    require_fields(setup.model("anor/mr/product/inventory_view", product_id=product["id"]),
                   code=code, state="A")
    return product


def prepare(smartup, *, warehouses=None):
    state, _, setup = smartup
    reference = "QA" + uuid4().hex[:12]
    supplier = "S" + reference
    product_code = "G" + reference
    candidates = ensure_warehouses(smartup) if warehouses is None else warehouses
    if not candidates:
        raise APIError("Ish zonasida tashqi kodi bor QA ombori kerak")
    warehouse = candidates[0]
    evidence("Tayyorlov", reference=reference, warehouse=warehouse["warehouse_id"], product=product_code)
    vendor = state.send(setup, "legal_person", name=supplier, code=supplier, is_supplier="Y")
    supplier_id = positive_id(vendor["person_id"])
    product = create_goods(state, setup, product_code, supplier_id)
    evidence("QA ma’lumotlari", product_id=product["id"], supplier=supplier)
    return reference, supplier, product, warehouse


def _read_purchase_status(state, setup, endpoint):
    def read():
        return setup.one(endpoint, ["status_id", "name", "code", "pcode", "state"],
                         filters=["pcode", "=", "ANOR:5"])

    try:
        return read()
    except APIError as error:
        if str(error) != f"POST {endpoint}: HTTP 401 — Нет лицензии для входа в систему!":
            raise
        # A license denial can interrupt an already authenticated session.
        # Never change seat ownership or repeat a save/import on this path.
        with allure.step("HTTP 401 · ERP litsenziyasini tekshirish va xarid holatini qayta o‘qish"):
            user = str(state["user_id"])
            filial = str(state["filial_id"])
            if setup.user_id != user or setup.filial_id != filial:
                raise APIError("Xarid sessiyasi QA foydalanuvchisi yoki filialiga mos emas") from error
            with license_admin(state.values) as (admin, license_id):
                if user not in members(admin, license_id):
                    raise APIError("Faol ERP litsenziyasi QA foydalanuvchisiga biriktirilmagan") from error
                # SetupState reuses this client's cookies and verifies the logged-in user ID.
                if state.user(fresh=True) is not setup or setup.filial_id != filial:
                    raise APIError("Qayta kirishda xarid sessiyasi yoki filial o‘zgardi") from error
                return read()


@contextmanager
def purchase_status(smartup):
    """Populate only an empty QA status code, preserving any concurrent edit."""
    state, _, setup = smartup
    route = "anor/mkw/purchase/purchase_status"
    row = _read_purchase_status(state, setup, route + "_list:table")
    require_fields(row, name="Завершено", state="A")
    if row["code"]:
        yield row["code"]
        return

    def read():
        return setup.model(route + "+edit", status_id=row["status_id"])

    def save(snapshot, code):
        fields = {k: snapshot[k] for k in ("status_id", "name", "state", "order_no", "color")}
        setup.call(route + "+edit:save", {**fields, "code": code})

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
        restored = read()
        for key in ("status_id", "name", "state", "order_no", "color", "code", "pcode"):
            check(f"Xarid statusi · {key}", restored[key], original[key])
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


def purchase(smartup, reference, supplier, product, *, warehouse=None, units=10):
    _, external, _ = smartup
    data = purchase_data(reference, supplier, product, warehouse)
    data["purchase_items"][0]["quantity"] = str(units)
    with purchase_status(smartup) as code:
        import_one(external, wh.purchase_import, "purchase", {**data, "status_code": code})
    saved = exported(external, wh.purchase_export, "purchase", reference)
    require_fields(saved, supplier_code=supplier, purchase_number=reference, posted="Y", currency_code="860")
    if warehouse is not None:
        require_fields(saved, warehouse_code=warehouse["code"])
    elif saved.get("warehouse_code"):
        raise APIError("Alohida kirim uchun xaridga ombor biriktirilmasligi kerak")
    check("Xarid qatorlari", len(saved["purchase_items"]), 1)
    item = saved["purchase_items"][0]
    require_fields(item, product_code=product["code"])
    check("Xarid miqdori va narxi", (Decimal(item["quantity"]), Decimal(item["price"])), (units, 5000))
    pid = positive_id(saved["purchase_id"])
    line = positive_id(item["purchase_item_id"])
    evidence("Xarid", id=pid, line=line, quantity=units, amount=units * 5000)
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
    import_one(external, wh.input_import, "input", doc)
    saved = exported(external, wh.input_export, "input", number)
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


def receive_purchase(smartup, prepared, parts, *, ordered=10, verify_purchase_stock=False):
    """Keep the two pre-receipt stock snapshots in API-02. All callers verify every receipt."""
    state, external, _ = smartup
    # Single-lot preparation can sum the currency rows. Reserve the classic export
    # for the actual scenarios and the before/after comparison in API-02.
    by_currency = len(parts) == 1 and not verify_purchase_stock
    reference, supplier, product, warehouse = prepared
    with allure.step(f"2 · {ordered} dona xaridni ombor kodisiz o‘tkazish va qayta o‘qish"):
        if verify_purchase_stock:
            check("Dastlabki qoldiq", stock(external, warehouse, product), (0, 0))
        source = purchase(smartup, reference, supplier, product, units=ordered)
        if verify_purchase_stock:
            check("Xariddan keyin", stock(external, warehouse, product), (0, 0))
    total, ids, ending_stock = 0, [], None
    for pos, units in enumerate(parts, 1):
        with allure.step(f"3.{pos} · {units} dona kirim va qoldiqni tekshirish"):
            number = f"{reference}R{pos}"
            ids.append(receive(external, warehouse, product, source, number, units))
            total += units
            ending_stock = stock(external, warehouse, product,
                                 currency_filial=state["filial_legal_person_code"] if by_currency else None)
            check("Kirimdan keyin jami va erkin qoldiq", ending_stock, (total, total))
            evidence("Ombor", total=ending_stock[0], free=ending_stock[1])
    check("Kirimlar alohida saqlangan", len(set(ids)), len(parts))
    check("Jami kirim", total, ordered)
    return ending_stock


def run_receipts(smartup):
    with allure.step("1 · Alohida tovar va yetkazib beruvchini tayyorlash"):
        prepared = prepare(smartup)
    ending_stock = receive_purchase(smartup, prepared, (6, 4), verify_purchase_stock=True)
    with allure.step("4 · Ikki kirimning yakuniy qoldig‘i"):
        check("Ombor", ending_stock, (10, 10))


def run_automatic_receipt(smartup):
    _, external, _ = smartup
    with allure.step("1 · Noyob tovarning qoldig‘i nol"):
        prepared = prepare(smartup)
        reference, supplier, product, warehouse = prepared
        check("Dastlabki qoldiq", stock(external, warehouse, product), (0, 0))
    with allure.step("2 · Ombor bilan bitta xarid yuborish"):
        source = purchase(smartup, reference, supplier, product, warehouse=warehouse)
    with allure.step("3 · Avtomatik kirim, uning xarid qatori va 50 000 so‘mni tekshirish"):
        day = now().strftime("%d.%m.%Y")
        rows = external.rows(wh.input_export, "input", {
            "begin_input_date": day, "end_input_date": day,
        })
        matches = [r for r in rows if any(str(i["purchase_id"]) == source[0] for i in r["input_items"])]
        check("Xaridga bog‘langan kirimlar", len(matches), 1)
        receipt = matches[0]
        verify_receipt(receipt, warehouse, product, source, 10)
        check("Avtomatik kirimdan so‘ng", stock(external, warehouse, product), (10, 10))
