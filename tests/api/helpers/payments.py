"""Check submitted order references, exported payment documents and client totals."""
from decimal import Decimal

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import finance as finance_api, orders
from tests.api.core.public_client import check, evidence, exported, import_one, now
from tests.api.helpers.sale import order_data, verify_order


def archived_order(external, prepared, sale, number, units, *, price=7000):
    data = order_data(prepared, sale, number=number, units=units, status="A", price=price)
    saved = import_one(external, orders.order_import, "order", data)
    identity = positive_id(saved["deal_id"])
    evidence("Sotuv", order=identity, units=units, amount=units * price)
    verify_order(external, prepared, sale, identity, "A", number=number, units=units, price=price)
    return identity


def verify_cash_in(external, number, payment, amount):
    saved = exported(external, finance_api.cashin_export, "cashin", number)
    require_fields(saved, cashin_id=payment, posted="Y", cashin_number=number, currency_code="860")
    check("Saqlangan pul", Decimal(str(saved["amount"])), amount)
    return saved


def cash_movements(external, sale):
    day = now().strftime("%d.%m.%Y")
    rows = external.rows(finance_api.cash_operation_export, "cash_operation", {
        "begin_operation_date": day, "end_operation_date": day,
    })
    # The counterparty may be stored as an analytic reference, not corr_person_code.
    return [r for r in rows if r.get("corr_person_code") == sale["client"] or any(
        str(ref["ref_id"]) == sale["person_id"] for ref in r["ref_codes"]
    )]
