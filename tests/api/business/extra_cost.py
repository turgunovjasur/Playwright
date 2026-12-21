"""Check a posted charge and its item values. The exported purchase does not expose final cost."""
from decimal import Decimal

import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.methods import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one, now, one_after_import
from .receipts import prepare, purchase


def transport_article(state, setup):
    code = "QA23" + state.code
    route = "anor/mkr/expense_article"
    cols = ["article_id", "name", "code", "state"]
    filters = ["code", "=", code]
    name = "QA Transport " + state.code
    if not setup.table(route + "_list:table", cols, filters=filters):
        setup.call(route + "+add:save", {"name": name, "code": code, "state": "A"})
    saved = setup.one(route + "_list:table", cols, filters=filters)
    require_fields(saved, name=name, state="A")
    return saved


def read_cost(external, data):
    saved = one_after_import(external, wh.extra_cost_export, "extra_cost",
                             {"filial_code": data["filial_code"], "external_id": data["external_id"]})
    for key in ("external_id", "article_code", "corr_template_id", "posted", "currency_code",
                "distribution_method", "affects_the_price", "invoice_number"):
        check(key, str(saved[key]), data[key])
    check("QQSsiz xarajat", (Decimal(saved["amount"]), Decimal(saved["vat_amount"] or 0)), (10000, 0))
    check("Xarajat satrlari", len(saved["extra_cost_items"]), 1)
    line = saved["extra_cost_items"][0]
    require_fields(line, product_code=data["extra_cost_items"][0]["product_code"])
    check("Satr qiymatlari", tuple(Decimal(line[k]) for k in ("quantity", "price", "amount")), (10, 1000, 10000))
    return positive_id(saved["extra_cost_id"]), saved["extra_cost_number"]


def cost_data(smartup):
    state, _, setup = smartup
    with allure.step("1 · QQSsiz bitta xarid, transport moddasi va xarajat shabloni"):
        prepared = prepare(smartup)
        ref, supplier, product, _ = prepared
        article = transport_article(state, setup)
        template = setup.one("anor/mkw/extra_cost+add:corr_templates", ["corr_template_id", "name"],
                           filters=["name", "=", "Прочие операционные расходы"])
        source, _ = purchase(smartup, ref, supplier, product)
    data = {"external_id": ref, "filial_code": state["filial_legal_person_code"], "extra_cost_number": ref,
            "extra_cost_date": now().strftime("%d.%m.%Y"), "invoice_number": ref, "article_code": article["code"],
            "affects_the_price": "Y", "distribution_method": "Q", "amount": "10000", "vat_amount": "0",
            "currency_code": "860", "corr_template_id": positive_id(template["corr_template_id"]), "posted": "Y",
            "extra_cost_items": [{"product_code": product["code"], "external_id": ref + "L", "quantity": "10",
                                  "price": "1000", "amount": "10000", "vat_amount": "0", "vat_percent": "0"}]}
    return data, source


def run_transport_cost(smartup):
    external = smartup[1]
    data, source = cost_data(smartup)
    ref = data["external_id"]
    with allure.step("2 · 10 000 so‘mlik xarajatni miqdor bo‘yicha o‘tkazish"):
        import_one(external, wh.extra_cost_import, "extra_cost", data)
        identity, number = read_cost(external, data)
        evidence("Xarajat", charge=identity, purchase=source, number=number, amount=10000)
    with allure.step("3 · Xarajatning birlikka to‘g‘ri keladigan qismi"):
        doc = exported(external, wh.purchase_export, "purchase", ref)
        require_fields(doc, purchase_id=source)
        line, = doc["purchase_items"]
        per_unit = Decimal(data["amount"]) / Decimal(line["quantity"])
        check("Bir donaga xarajat", per_unit, 1000)
        check("Kutilgan narx", Decimal(line["price"]) + per_unit, 6000)
    with allure.step("4 · Takroriy xarajat o‘tmaydi va eksportda bitta hujjat qoladi"):
        external.expect_rejection(wh.extra_cost_import, {"extra_cost": [dict(data, extra_cost_id=identity)]},
                                  reference=ref, reason=r"провед|posted|провест")
        check("Yagona xarajat", read_cost(external, data), (identity, number))
