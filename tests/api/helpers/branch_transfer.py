"""One licensed QA seat. Prepare B's catalog, send and receive over public HTTP."""
from decimal import Decimal

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one, now
from tests.shared.inventory_routes import SECTOR_INVENTORIES, SECTOR_PRODUCT_LIST


def ensure_receiver_inventory(admin, sector_id, product_id, name):
    """Attach one verified inventory item to the destination sector, then read it back."""
    sector_id, product_id = positive_id(sector_id), positive_id(product_id)
    filters = ["product_id", "=", product_id]
    columns = ["product_id", "name"]
    data = {"sector_id": sector_id, "attached": "Y", "product_kind": "I"}
    if not admin.table(SECTOR_INVENTORIES, columns, data=data, filters=filters):
        candidate = admin.one(SECTOR_INVENTORIES, columns, data=dict(data, attached="N"), filters=filters)
        require_fields(candidate, product_id=product_id, name=name)
        admin.call(SECTOR_PRODUCT_LIST + "$attach", {"sector_id": sector_id, "product_ids": [product_id]})
    attached = admin.one(SECTOR_INVENTORIES, columns, data=data, filters=filters)
    require_fields(attached, product_id=product_id, name=name)


def transfer_data(state, prepared, sale, reference, units):
    lot, _, product, source = prepared
    return {
        "from_filial_code": state["filial_legal_person_code"], "to_filial_code": state["receiver"]["filial_legal_person_code"],
        "external_id": reference, "delivery_number": reference, "status": "D",
        "from_robot_person_code": sale["manager"], "from_room_code": sale["room"], "from_robot_code": sale["robot"],
        "from_warehouse_code": source["code"], "from_time": now().strftime("%d.%m.%Y %H:%M:%S"),
        "currency_code": "860", "price_type_code": sale["price"], "payment_type_code": sale["payment"],
        "movement_items": [{"product_code": product["code"], "card_code": lot, "external_id": reference + "L",
                            "from_inventory_kind": "G", "on_balance": "Y", "quantity": str(units), "price": "7000",
                            "margin_kind": "P", "margin_value": "0", "vat_percent": "0", "vat_amount": "0"}],
    }


def verify_transfer(api, data, status, identity=None):
    doc = exported(api, wh.branch_movement_export, "movement", data["external_id"],
                   ready=lambda row: row["status"] == status)
    for key in ("from_filial_code", "to_filial_code", "from_warehouse_code", "delivery_number", "currency_code"):
        check(key, doc[key], data[key])
    if status == "C":
        require_fields(doc, to_warehouse_code=data["to_warehouse_code"], to_payment_type_code=data["to_payment_type_code"])
    saved = positive_id(doc["movement_id"])
    if identity is not None:
        check("O‘sha ko‘chirish IDsi", saved, identity)
    check("Ko‘chirish holati", doc["status"], status)
    line, = doc["movement_items"]
    expected = data["movement_items"][0]
    require_fields(line, product_code=expected["product_code"], card_code=expected["card_code"])
    units = Decimal(expected["quantity"])
    check("Miqdor, narx va hujjat summasi", (Decimal(line["quantity"]), Decimal(line["price"]), Decimal(doc["amount"])),
          (units, 7000, units * 7000))
    evidence("Filiallararo hujjat", movement=saved, status=status, units=units, reference=data["external_id"])
    return saved


def submit_draft(api, data):
    import_one(api, wh.branch_movement_import, "movement", data)
    return verify_transfer(api, data, "D")


def change_status(api, data, identity, status):
    payload = {"movement": [{"movement_id": identity, "status": status}]}
    result = wh.branch_movement_change_status(api, payload)
    check("Statusi o‘zgargan hujjatlar soni", len(result["successes"]), 1)
    verify_transfer(api, data, status, identity)
