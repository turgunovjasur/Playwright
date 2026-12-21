"""Use explicitly provisioned one-time QA markings only. No national marking service calls."""
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path

import pytest

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.endpoints import orders
from tests.api.core.public_client import check, one, read_after_import, records
from tests.api.helpers.warehouse_rooms import coded_warehouses


def marking_seed(smartup, section):
    state, _, setup = smartup
    if setup.model("anor/mr/product/inventory+add")["use_marking"] != "Y":
        pytest.skip("Oddiy QA filialida mm moduli va Marking litsenziyasi kerak (use_marking=N)")
    path = os.getenv("SMARTUP_QA_MARKINGS")
    if not path:
        pytest.skip(f"SMARTUP_QA_MARKINGS faylida {section} uchun bir martalik QA kodi kerak")
    data = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    require_fields(data, company_code=state["company_code"], filial_id=state["filial_id"])
    if data.get("qa_only") is not True:
        raise APIError("Faqat maxsus QA uchun ajratilgan kodlardan foydalanish mumkin")
    if section not in data:
        pytest.skip(f"QA faylida {section} uchun sinov ma’lumoti yo‘q")
    if "order" in data and "aggregate" in data:
        lot = data["aggregate"]
        if data["order"]["serial"] == lot["parent"] or data["order"]["serial"] in lot["children"]:
            raise APIError("Buyurtma kodi sinov qutisi va uning ichki kodlaridan alohida bo‘lishi kerak")
    return data[section]


def claim_code(state, serial):
    """Refuse a second write on the same local setup, including after a lost response."""
    if not isinstance(serial, str) or not serial.strip():
        raise APIError("Bo‘sh markirovka kodi yuborilmaydi")
    folder = Path(__file__).resolve().parents[3] / "test-results" / "api" / "used-markings"
    folder.mkdir(parents=True, exist_ok=True)
    key = sha256(f"{state['company_code']}:{serial}".encode()).hexdigest()
    try:
        (folder / key).touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        pytest.skip("Bu kod bilan so‘rov avval boshlangan. Yangi QA kodi kerak")


def order_markings(api, identity):
    reply = read_after_import(
        lambda: orders.order_export(api, {"deal_id": identity, "include_markings": "Y"}),
        lambda result: bool(result["order"]),
    )
    card = one(reply, "order", deal_id=identity)
    product = one(card, "order_products")
    check("Buyurtmada bitta dona", Decimal(str(product["order_quant"])), 1)
    return card, product


def marked_order(smartup):
    _, api, _ = smartup
    seed = marking_seed(smartup, "order")
    identity = positive_id(seed["deal_id"])
    line = positive_id(seed["product_unit_id"])
    number = seed["delivery_number"]
    if not isinstance(number, str) or not number.startswith("QA"):
        raise APIError("Maxsus QA buyurtmasining raqami kerak")
    card, product = order_markings(api, identity)
    require_fields(card, delivery_number=number, status="B#N", marking_attaching_method="O", with_marking="Y")
    require_fields(product, product_unit_id=line)
    if "sold_quant" in product:
        check("Sotiladigan miqdor", Decimal(str(product["sold_quant"])), 1)
    check("Buyurtma qatoriga avval kod ulanmagan", not product.get("marking_codes"), True)
    check("Kodlar eksporti biriktirishdan oldin bo‘sh", marking_rows(api, identity), [])
    return identity, line, seed["serial"]


def marking_rows(api, identity):
    reply = orders.marking_code_export(api, {"deal_id": identity, "limit": 2, "offset": 0})
    rows = records(reply, "data", ("product_unit_id", "marking_code", "package_type"))
    check("Kodlar soni", str(reply["count"]), str(len(rows)))
    return rows


def verify_marking(api, identity, line, serial):
    card, product = order_markings(api, identity)
    require_fields(card, status="B#W")
    require_fields(product, product_unit_id=line)
    codes = product.get("marking_codes")
    if not isinstance(codes, list) or len(codes) != 1:
        raise APIError("B#W holatidagi buyurtma qatoriga aynan bitta kod yozilishi kerak")
    code = codes[0].get("marking_code") if isinstance(codes[0], dict) else codes[0]
    check("Aynan yuborilgan kod shu qatorda", code == serial, True)
    rows = marking_rows(api, identity)
    check("Eksportda bitta kod", len(rows), 1)
    require_fields(rows[0], product_unit_id=line, marking_code=serial)


def aggregate_lot(smartup):
    state, _, setup = smartup
    seed = marking_seed(smartup, "aggregate")
    parent, children = seed["parent"], seed["children"]
    if (not isinstance(children, list) or not children
            or not all(isinstance(c, str) and c.strip() for c in children)
            or parent in children or len(set(children)) != len(children)):
        raise APIError("Agregat kodi va unga tegishli alohida ichki kodlar kerak")
    warehouses = coded_warehouses(state, setup)
    matches = [w for w in warehouses if w["code"] == seed["warehouse_code"] and w["state"] == "A"]
    check("Sinov ombori joriy filial va ish zonasiga biriktirilgan", len(matches), 1)
    return matches[0]["code"], parent


def marking_request(identity, line, code):
    return {"deal_id": int(identity), "products": [{"product_unit_id": int(line), "marking_codes": [code]}]}
