"""API-28 · Check the same inventory across updates, V2, sale and remaining stock."""
from decimal import Decimal
from uuid import uuid4

import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.core.public_client import accepted, check, evidence, one
from tests.api.contracts.catalog import imported_inventory, inventory_data, qa_measure, read_group, save_group
from tests.api.contracts.checks import selected_row
from .inventory import stock
from tests.api.methods import lists, products
from .payments import archived_order
from .receipts import prepare, receive_purchase
from .sale import prepare_sale


def qa_box(state, setup):
    code = "QAB" + state.code
    route = "anor/mr/product/box_type"
    columns = ["box_type_id", "name", "code", "state"]
    filters = ["code", "=", code]
    if not setup.table(route + "_list:table", columns, filters=filters):
        setup.call(route + "+add:save", {"name": code, "short_name": code, "code": code, "state": "A"})
    row = setup.one(route + "_list:table", columns, filters=filters)
    require_fields(row, name=code, state="A")
    return code, positive_id(row["box_type_id"])


def barcode():
    digits = "29" + str(uuid4().int % 10**10).zfill(10)
    checksum = -sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits)) % 10
    return digits + str(checksum)


def inventory_card(api, code):
    return one(products.inventory_export(api, {"code": code}), "inventory", code=code)


def save_pack(api, item, goods, group, units, codes):
    data = dict(item, box_quant=units, barcodes="|".join(codes))
    accepted(products.inventory_import(api, {"inventory": [data]}), code=goods["code"])
    row = imported_inventory(
        api, goods["code"],
        ready=lambda r: str(r.get("box_quant")) == str(units)
        and sorted((r.get("barcodes") or "").split("|")) == sorted(codes),
    )
    require_fields(row, product_id=goods["id"], box_type_code=data["box_type_code"], state="A")
    check("Qadoq miqdori", Decimal(str(row["box_quant"])), units)
    check("Shtrix-kodlar takrorlanmagan", sorted(row["barcodes"].split("|")), sorted(codes))
    one(row, "groups", group_id=group[0], type_id=group[1], **data["groups"][0])
    evidence("Qadoq", product=goods["id"], units=units, barcodes=codes)


def run_packaging(smartup):
    state, api, setup = smartup
    with allure.step("1 · Bitta tovar, guruh, qadoq turi va ikkita shtrix-kod"):
        box, box_id = qa_box(state, setup)
        prepared = prepare(smartup)
        ref, _, goods, warehouse = prepared
        control = inventory_card(api, state.payload("product")["code"])
        require_fields(control, product_id=state["product_id"])
        save_group(api, products.product_group_import, "product", ref)
        group = read_group(api, products.product_group_export, "product", ref)
        item = inventory_data(state, goods["code"], qa_measure(state, setup, "I"))
        item.update(box_type_code=box, groups=[{"group_code": ref, "type_code": ref + "T"}])
        codes = [barcode(), barcode()]
        check("Ikkita kod", len(set(codes)), 2)
        save_pack(api, item, goods, group, 8, codes)
        save_pack(api, item, goods, group, 12, codes)
        save_pack(api, item, goods, group, 12, codes[1:])
        check("Boshqa tovar kartasi", inventory_card(api, control["code"]), control)
        row = selected_row(api, lists.inventory_list, "product_id", goods["id"])
        require_fields(row, box_type_id=box_id, box_type_name=box)
        units = Decimal(str(row["box_quant"]))
        check("V2 da bir qadoq", units, 12)
        sale = prepare_sale(smartup, prepared)
    receive_purchase(smartup, prepared, (12,), ordered=12)
    with allure.step("4 · V2 dagi bir qadoq miqdorini sotish va qoldiqni o‘qish"):
        order = archived_order(api, prepared, sale, ref, int(units))
        check("12 dona sotilgach qoldiq", stock(api, warehouse, goods), (0, 0))
        evidence("Qadoqli sotuv", product=goods["id"], order=order, units=units, total=84000)
