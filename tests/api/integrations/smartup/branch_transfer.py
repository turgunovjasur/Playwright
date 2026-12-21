"""One licensed QA seat. Prepare B's catalog, send and receive over public HTTP."""
from contextlib import closing, contextmanager
from decimal import Decimal

import allure

from tests.api.client import positive_id, require_fields
from tests.api.license import license_admin, members, receiver_license
from tests.api.state import SetupState

from .methods import warehouse as wh
from .client import ExternalAPI, PublicHTTPError, check, evidence, exported, import_one, now, read_after_import
from .inventory import balances, quantity, stock
from .reservations import stocked_sale
from .warehouse_rooms import ensure_warehouses, warehouse_list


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


def sender_license(state):
    with license_admin(state.values) as (admin, license_id):
        attached = members(admin, license_id)
        check("ERP litsenziyasi A da", str(state["user_id"]) in attached, True)
        check("B litsenziyani bo‘shatdi", str(state["receiver"]["user_id"]) in attached, False)
        evidence("A litsenziyasi tekshirildi", user=state["user_id"], license=license_id)


@contextmanager
def receiver(state):
    branch = state["receiver"]
    values = dict(branch, company_code=state["company_code"], url=state["url"])
    with closing(SetupState(state.path.parent / "receiver.json", values)) as target:
        check("B boshqa filial", target["filial_id"] != state["filial_id"], True)
        with receiver_license(state.values, target.code, target["user_id"]):
            # Confirm B's identity on both handoffs, including the final receipt.
            target.user()
            api = ExternalAPI(target)
            with closing(api.session):
                yield target, api


def receiver_stock(target, api, dest, goods, *, created=False, received=False):
    """Only read balances while B holds the verified seat. Never replay a transfer."""
    refreshed = False

    def read():
        nonlocal refreshed
        try:
            return stock(api, dest, goods)
        except PublicHTTPError as error:
            if (refreshed or error.status != 401
                    or error.endpoint not in {"anor/mxsx/mkw/balance$export", "anor/api/v2/mkw/inventory_balance:export"}
                    or str(error) != f"{error.endpoint} HTTP 401 · Нет лицензии для входа в систему!"):
                raise
            with allure.step("B · HTTP 401 dan so‘ng sessiyani tekshirish va qoldiqni qayta o‘qish"):
                refreshed = True
                target.user(fresh=True)
                return stock(api, dest, goods)

    if received:
        return read_after_import(read, lambda result: result == (4, 4))
    if created:
        return read_after_import(read, lambda result: result is not None,
                                 pending=("anor/mxsx/mkw/balance$export", 400, "A02-24-012"))
    return read()


def prepare_destination(state, goods):
    """Attach the new item to B's setup sector and select an isolated coded warehouse."""
    destination = state["receiver"]
    admin = state.admin(head_filial=True)
    table = "anor/mr/sector_product_list"
    sector = positive_id(destination["sector_id"])
    item_filter = ["product_id", "=", goods["id"]]
    data = {"sector_id": sector, "attached": "Y", "product_kind": "I"}
    columns = ["product_id", "name"]
    if not admin.table(table + ":inventories", columns, data=data, filters=item_filter):
        candidate = admin.one(table + ":inventories", columns, data=dict(data, attached="N"), filters=item_filter)
        require_fields(candidate, name=goods["code"], product_id=goods["id"])
        admin.call(table + "$attach", {"sector_id": sector, "product_ids": [goods["id"]]})
    with receiver(state) as (target, api):
        setup = target.user()
        item = setup.one("anor/mr/product/inventory_list:table", columns, filters=item_filter)
        require_fields(item, name=goods["code"], product_id=goods["id"])
        payment = setup.one("anor/mkr/payment_type_list:table", ["code", "state"],
                            filters=["payment_type_id", "=", target["payment_type_id"]])
        require_fields(payment, state="A")
        active = warehouse_list(setup)
        dest = ensure_warehouses((target, api, setup), active=active)[0]
        created = str(dest["warehouse_id"]) not in {str(row["warehouse_id"]) for row in active}
        check("B boshlang‘ich qoldiq", receiver_stock(target, api, dest, goods, created=created), (0, 0))
        return dest, payment["code"]


def transit(api, warehouse, goods):
    return quantity(balances(api, warehouse, conditions=["T"]), warehouse, goods)


def run_branch_transfer(smartup):
    state, api, _ = smartup
    sender_license(state)
    prepared, sale = stocked_sale(smartup)
    ref, _, goods, warehouse = prepared
    with allure.step("4 · B katalogi va boshlang‘ich qoldiq"):
        destination, payment = prepare_destination(state, goods)
        sender_license(state)
    with allure.step("5 · Alohida qoralama bekor qilinadi, A da 10 dona qoladi"):
        cancel = transfer_data(state, prepared, sale, ref + "X", 1)
        change_status(api, cancel, submit_draft(api, cancel), "L")
        check("Bekor qilishdan so‘ng", stock(api, warehouse, goods), (10, 10))
    with allure.step("6 · Qoralamada 10 dona, jo‘natilganda A da 6 va yo‘lda 4 dona"):
        data = transfer_data(state, prepared, sale, ref, 4)
        identity = submit_draft(api, data)
        check("Qoralama qoldig‘i", stock(api, warehouse, goods), (10, 10))
        change_status(api, data, identity, "S")
        check("A dagi qoldiq", stock(api, warehouse, goods), (6, 6))
        check("Yo‘lda", transit(api, warehouse, goods), 4)
    with allure.step("7 · Shu ID orqali B omboriga kirim va qabul nazorati"):
        # Import S can finish the movement. Dispatch only through change_status above.
        sent = exported(api, wh.branch_movement_export, "movement", ref)
        line, = sent["movement_items"]
        completed = dict(data, status="C", movement_id=identity, to_warehouse_code=destination["code"],
                         to_time=now().strftime("%d.%m.%Y %H:%M:%S"), to_payment_type_code=payment,
                         movement_items=[dict(data["movement_items"][0], to_inventory_kind="G",
                                              movement_unit_id=positive_id(line["movement_unit_id"]))])
        import_one(api, wh.branch_movement_import, "movement", completed)
        verify_transfer(api, completed, "C", identity)
        with receiver(state) as (target, recipient):
            check("B · qabul", receiver_stock(target, recipient, destination, goods, received=True), (4, 4))
    with allure.step("8 · Litsenziya A da, qoldiq 6 dona, yo‘lda 0"):
        sender_license(state)
        check("A dagi yakuniy qoldiq", stock(api, warehouse, goods), (6, 6))
        check("Yo‘lda", transit(api, warehouse, goods), 0)
        evidence("Filiallar qoldig‘i", movement=identity, sender=6, receiver=4, transit=0)
