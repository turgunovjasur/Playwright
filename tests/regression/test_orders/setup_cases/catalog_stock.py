"""Explicit per-group catalog, price and stock steps; API baseline is immutable."""
from contextlib import contextmanager
from copy import deepcopy
from decimal import Decimal
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.state import CONTRACTS
from tests.regression.helpers.preparation.models import PreparationSpec, PreparationResult
from tests.regression.helpers.preparation.registry import Registry
from tests.regression.helpers.preparation.ensure import ensure_preparation
from tests.regression.helpers.retry.reconcile import exact_row
from tests.regression.helpers.retry.state import digest, RetryBlocked
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState
from tests.regression.test_orders.helpers.flows.stock import read_stock

BUDGETS = {"interorg_transfer": (10, 0), "stock_transfer": (10, 0), "stocktaking": (10, 0), "order_request": (2, 0), "statuses": (2, 0), "promotions": (10, 1), "payments": (12, 1),
    "mandatory": (10, 1), "stock": (2, 0), "bonus_limit": (40, 2),
    "returns": (20, 2), "multi_payments": (5, 0), "manual_discounts": (10, 1),
    "two_warehouses": (5, 0), "mixed_promotions": (10, 1), "recovery": (4, 0),
    "auto_offset": (2, 0), "prepayment_first": (2, 0), "catalog_price_history": (4, 0),
    "excel_import_promotion": (18, 18), "consignment_due_dates": (8, 0),
    "discount_apply_all": (3, 1), "delivery_address": (1, 0), "line_history": (12, 0),
    "fractional_quantity": (12, 0), "bulk_missing_price": (12, 12),
    "original_quantity": (6, 0),
    "bulk_ttn": (6, 0),
    "partial_request": (10, 0),
    "repeat_save": (12, 0),
    "last_unit": (1, 0),
    "short_advance": (3, 0),
    "order_date_import": (4, 0),
    "partial_refusal": (10, 0),
    "archive_restore": (12, 12), "order_xml": (4, 0), "goods_service_discount": (2, 0),
    "supplier_return": (0, 0), "supplier_payment": (0, 0), "purchase_request": (0, 0), "landed_cost": (0, 0),
    "purchase_writeoff": (0, 0), "purchase_draft": (0, 0),
    "automatic_receipt": (0, 0), "partial_receipts": (0, 0),
    "unpaid_return": (0, 0), "purchase_to_return": (0, 0),  # Qoldiq faqat web xaridi va ombor qabuli orqali keladi.
    "bonus_recalculation": (16, 2)}


def run_prepare_catalog(baseline, data, directory, group, *, kg_goods=False, additional_goods=0):
    """1. Exact code lookup. 2. Create only missing own SKU. 3. Saved identity."""
    registry = Registry(baseline)
    parameters = {"bonus": BUDGETS[group][1] > 0}
    if kg_goods:
        parameters["goods_measure"] = "кг"
    if additional_goods:
        parameters["additional_goods"] = additional_goods
    spec = PreparationSpec("catalog", group, parameters)
    suffix = digest({"root": registry.data["root_run"], "group": group})[:12]
    wanted = {"goods": {"name": f"Order {group} goods-{suffix}", "code": f"rg-{suffix}-a"}}
    for index in range(2, 2 + additional_goods):
        wanted[f"goods_{index}"] = {"name": f"Purchase {group} goods {index}-{suffix}", "code": f"rg-{suffix}-g{index}"}
    if BUDGETS[group][1]:
        second_kind = "piece" if kg_goods else "bonus"
        wanted["bonus"] = {"name": f"Order {group} {second_kind}-{suffix}", "code": f"rg-{suffix}-b"}
    state = RegressionSetupState(directory / "catalog-api-state.json", deepcopy(baseline))
    try:
        api = state.user()
        if kg_goods:
            kg_id = positive_id(api.one("anor/mr/product/inventory+add:measures", ["measure_id"],
                                        filters=["short_name", "=", "кг"])["measure_id"])
        def probe(entry):
            found = {}
            for kind, target in wanted.items():
                row = exact_row(api, "anor/mr/product/inventory_list:table", "product_id", "code", target["code"])
                if not row:
                    if kind in entry["entities"]:
                        raise RetryBlocked("Oldin tasdiqlangan own TMZ hozir topilmadi; yangi ID bilan almashtirilmadi")
                    continue
                identity = positive_id(row["product_id"])
                model = api.model("anor/mr/product/inventory_view", product_id=identity)
                require_fields(model, name=target["name"], code=target["code"], state="A")
                if kg_goods:
                    edit = api.model("anor/mr/product/inventory+edit", product_id=identity)
                    expected_measure = kg_id if kind == "goods" else baseline["measure_id"]
                    require_fields(edit["data"], measure_id=expected_measure)
                found[kind] = {**target, "id": identity}
            registry.checkpoint(spec, **found)
            return PreparationResult("ready" if len(found) == len(wanted) else "partial" if found else "missing",
                                     found, "Own mahsulot ID, kod, nom va faol holat tekshirildi")
        def prepare(entry):
            for kind, target in wanted.items():
                if kind in entry["entities"]:
                    continue
                payload = state.payload("product_usa" if kind == "bonus" else "product")
                payload.update(**target)
                if kg_goods and kind == "goods":
                    payload["measure_id"] = kg_id
                with allure.step(f"{group}: {kind} uchun alohida TMZ yaratish"):
                    result = api.call(CONTRACTS["product"]["endpoint"], payload)
                    registry.checkpoint(spec, **{kind: {**target, "id": positive_id(result["product_id"])}})
        result = ensure_preparation(spec, registry=registry, probe=probe, prepare=prepare)
        data.update(result.entities, group=group, status="catalog_ready")
    finally:
        state.close()


def run_prepare_prices(baseline, data, directory, group, *, initial_price=7000):
    """1. Read current price. 2. Set only own SKU price. 3. Verify the requested starting price."""
    registry = Registry(baseline)
    price_id = str(baseline["price_type_id_uzb"])
    products = {kind: data[kind] for kind in ("goods", "bonus") if kind in data}
    spec = PreparationSpec("prices", group,
        {"products": {k: v["id"] for k, v in products.items()}, "price_type": price_id, "price": str(initial_price)}, ("catalog",))
    state = RegressionSetupState(directory / "prices-api-state.json", deepcopy(baseline))
    try:
        api = state.user()
        def values():
            found = {}
            for kind, product in products.items():
                rows = api.model("anor/mr/product/product_set_price", product_id=product["id"])["prices"]
                matches = [row for row in rows if str(row[0]) == price_id and str(row[3]) == "-1"]
                if len(matches) > 1:
                    raise RetryBlocked("Own TMZ uchun narx qatori yagona emas")
                # The model includes attached price types before a price is set.
                raw = matches[0][5] if matches else None
                found[kind] = Decimal(str(raw)) if raw not in (None, "") else None
            return found
        def probe(entry):
            actual = values()
            return PreparationResult("ready" if all(v == Decimal(initial_price) for v in actual.values()) else "partial",
                detail=f"Guruh mahsulotlarining kutilgan narxi {initial_price} so‘m", evidence={k: str(v) for k, v in actual.items()})
        def prepare(entry):
            for kind, actual in values().items():
                if actual == Decimal(initial_price):
                    continue
                if actual is not None:
                    raise RetryBlocked("Own mahsulot narxi kutilmaganda o‘zgargan; ustidan yozilmadi")
                api.call("anor/mr/product/product_set_price$save", {"product_id": products[kind]["id"],
                    "prices": [{"price_type_id": price_id, "card_id": "-1", "price": str(initial_price)}]})
        ensure_preparation(spec, registry=registry, probe=probe, prepare=prepare)
        data["status"] = "prices_ready"
    finally:
        state.close()


@contextmanager
def _posted_stock(baseline, data, directory, group, *, goods_on_balance, second_sale_product=False):
    """1. Own fixed documents. 2. Resume posting. 3. Yield the API for readback.

    Replaying this step never adds another document to compensate business usage.
    Returns deliberately have two source lots (9 + 11), exercising 7 + 1 later.
    """
    registry = Registry(baseline)
    goods, bonus = BUDGETS[group]
    targets = [("goods", q, i) for i, q in enumerate((9, 11) if group == "returns" else (goods,))]
    if group == "stocktaking":
        targets.extend((kind, goods, 0) for kind in ("goods_2", "goods_3"))
    if bonus:
        targets.append(("bonus", bonus, 0))
    parameters = {"warehouse": str(baseline["warehouse_id"]),
                  "targets": [(k, data[k]["id"], q, i) for k, q, i in targets]}
    if goods_on_balance not in {"Y", "N"}:
        raise ValueError("goods_on_balance qiymati Y yoki N bo‘lishi kerak")
    if goods_on_balance == "N":
        parameters["goods_on_balance"] = goods_on_balance
    if second_sale_product:
        parameters["second_sale_product"] = True
    spec = PreparationSpec("stock", group, parameters, ("prices",))
    state = RegressionSetupState(directory / "stock-api-state.json", deepcopy(baseline))
    route = "anor/mkw/init_balance/init_inventory_balance_list"
    try:
        api = state.user()
        docs = []
        for kind, quantity, index in targets:
            suffix = digest({"root": registry.data["root_run"], "scope": group, "kind": kind, "lot": index})[:12]
            docs.append({"number": "RG" + suffix, "kind": kind, "product_id": data[kind]["id"],
                         "quantity": str(quantity), "card_code": "RG" + suffix})
        def lookup(document):
            row = exact_row(api, route + ":table", "balance_id", "balance_number", document["number"])
            if not row:
                return None
            saved = api.one(route + ":table", ["balance_id", "balance_number", "warehouse_name", "posted"],
                            filters=["balance_id", "=", row["balance_id"]])
            require_fields(saved, balance_number=document["number"], warehouse_name="Основной склад")
            return saved
        def probe(entry):
            found = {}
            ready = True
            for document in docs:
                row = lookup(document)
                if row:
                    found[document["number"]] = {**document, "id": positive_id(row["balance_id"]), "posted": row["posted"]}
                if not row or row["posted"] != "Y":
                    ready = False
            registry.checkpoint(spec, **found)
            return PreparationResult("ready" if ready else "partial" if found else "missing", found,
                                     "Own kirim hujjatlari va posted holati tekshirildi")
        def prepare(entry):
            for document in docs:
                row = lookup(document)
                if not row:
                    is_sale_product = document["kind"] != "bonus" or second_sale_product
                    payload = state.payload("init_balance_uzb" if is_sale_product else "init_balance_usa")
                    payload["balance_number"] = document["number"]
                    if is_sale_product:
                        payload["items"][0]["on_balance"] = goods_on_balance
                    payload["items"][0].update(product_id=document["product_id"], quantity=document["quantity"], card_code=document["card_code"])
                    api.call(CONTRACTS["init_balance_uzb"]["endpoint"], payload)
                    row = lookup(document)
                    if not row:
                        raise RetryBlocked("Save’dan keyin own kirim topilmadi; ikkinchi Save yuborilmadi")
                registry.checkpoint(spec, **{document["number"]: {**document, "id": str(row["balance_id"]), "posted": row["posted"]}})
                if row["posted"] == "N":
                    api.call(route + ":post", {"balance_id": str(row["balance_id"])})
                elif row["posted"] != "Y":
                    raise RetryBlocked("Kirim posted holati noma’lum")
        result = ensure_preparation(spec, registry=registry, probe=probe, prepare=prepare)
        data["documents"] = result.entities
        yield api
    finally:
        state.close()


def run_prepare_stock(case, data, directory, group, *, goods_on_balance="Y", second_sale_product=False):
    with _posted_stock(case.baseline, data, directory, group, goods_on_balance=goods_on_balance,
                       second_sale_product=second_sale_product):
        goods, bonus = BUDGETS[group]
        targets = [("goods", goods), ("bonus", bonus)]
        if group == "stocktaking":
            targets.extend((kind, goods) for kind in ("goods_2", "goods_3"))
        for kind, quantity in targets:
            if not quantity:
                continue
            actual = read_stock(case, "Основной склад", product_id=data[kind]["id"])
            if second_sale_product:
                data.setdefault("opening_stock", {})[kind] = {key: str(value) for key, value in actual.items()}
            # This explicit setup step runs before the group's business mutations.
            case.check(f"{group}/{kind}: boshlang‘ich fizik, rezerv va erkin qoldiq",
                {"physical": Decimal(quantity), "booked": Decimal(0), "available": Decimal(quantity)}, actual)
        data["status"] = "passed"


def run_prepare_promotion_stock(baseline, data, directory, group):
    """Check the posted stock for both unique SKUs before the promotion flow."""
    warehouse = "Основной склад"
    with _posted_stock(baseline, data, directory, group, goods_on_balance="N") as api:
        for kind, quantity in zip(("goods", "bonus"), BUDGETS[group]):
            with allure.step(f"{kind}: ombordagi fizik, band va erkin qoldiqni API orqali tekshirish"):
                rows = api.table("anor/mr/product/inventory_view:balances",
                                 ["warehouse_name", "balance_quant", "quant_booked", "quant_free"],
                                 filters=["warehouse_name", "=", warehouse], data={"product_id": data[kind]["id"]})
                actual = dict.fromkeys(("balance_quant", "quant_booked", "quant_free"), Decimal(0))
                for row in rows:
                    require_fields(row, warehouse_name=warehouse)
                    for key in actual:
                        actual[key] += Decimal(str(row[key] or 0))
                expected = {"balance_quant": Decimal(quantity), "quant_booked": Decimal(0), "quant_free": Decimal(quantity)}
                if actual != expected:
                    raise AssertionError(f"{kind}: kutilgan qoldiq {expected}; serverdagi qoldiq {actual}")
        data["status"] = "passed"
