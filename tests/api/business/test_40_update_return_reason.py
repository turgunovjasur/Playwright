"""API-40 · Yangilangan sabab bilan bir dona qaytarish va qarzni tekshirish"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import orders, partners
from tests.api.core.public_client import accepted, check, evidence, import_one, one, records
from tests.api.core.reporting import business_case
from tests.api.helpers.catalog import reason_data
from tests.api.helpers.customer_returns import check_document, check_return_balance, return_data
from tests.api.helpers.payments import archived_order
from tests.api.helpers.reservations import stocked_sale


pytestmark = pytest.mark.api_external


def save_reason(api, session, data):
    accepted(partners.return_reason_import(api, {"return_reason": [data]}), code=data["code"])
    return reason_id(session, data)


def reason_id(session, data):
    row = session.one("anor/mdeal/return/return_reason_list:table", ["reason_id", "name", "code", "state"],
                      filters=["code", "=", data["code"]])
    require_fields(row, **data)
    return positive_id(row["reason_id"])


def run_return_reason(smartup):
    """1–3. Kirim. 4. Sabab. 5–6. Sotuv va qaytarim. 7–9. Autentifikatsiya va filtr."""
    _, api, session = smartup
    prepared, sale = stocked_sale(smartup)
    ref = prepared[0]
    with allure.step("4 · Sababni yaratish va kodi bo‘yicha nomini yangilash"):
        reason = reason_data("R" + ref)
        identity = save_reason(api, session, reason)
        reason["name"] += "-new"
        check("Sabab ID", save_reason(api, session, reason), identity)
        evidence("Qaytarish sababi", reason=identity, code=reason["code"], name=reason["name"])
    with allure.step("5 · To‘rt donalik sotuv va 28 000 so‘m qarz"):
        order = archived_order(api, prepared, sale, ref, 4)
        check_return_balance(api, sale["client"], prepared, order, 28000, 0)
    with allure.step("6 · Yangilangan sabab bilan bir donani qaytarish"):
        data = return_data(prepared, sale, order, reason["code"], ref + "R")
        data["status"] = "A"
        import_one(api, orders.return_import, "return", data)
        returned = check_document(api, data)
        check_return_balance(api, sale["client"], prepared, order, 28000, 7000)
        evidence("Qaytarim", order=order, returned=returned, reason=identity, net=21000)
    with allure.step("7 · Basic Auth bilan sessiyaga mo‘ljallangan eksport yopiq"):
        status = partners.return_reason_basic_status(api, {"code": reason["code"]})
        evidence("Basic Auth eksporti", status=status)
        check("Basic Auth orqali o‘qish rad etildi", status in (401, 403), True)
    with api.export_session() as exporter:
        with allure.step("8 · API serverida shu Admin bilan eksport va sabab ID sini tekshirish"):
            check("Eksport kompaniyasi", exporter.company_id, session.company_id)
            check("Eksportdan oldin", reason_id(exporter, reason), identity)
            try:
                reply = partners.return_reason_export(exporter, {"code": reason["code"]})
                one(reply, "return_reason", return_reason_id=identity, **reason)
            finally:
                check("Eksportdan keyin", reason_id(exporter, reason), identity)
                evidence("Sessiya faol", reason_id=identity)
        with allure.step("9 · Noma’lum kod bilan ID berilsa shu sabab, ID bo‘lmasa to‘liq ro‘yxat qaytadi"):
            unknown = "X" + ref
            reply = partners.return_reason_export(exporter, {"code": unknown, "return_reason_id": int(identity)})
            one(reply, "return_reason", return_reason_id=identity, **reason)
            unfiltered = partners.return_reason_export(exporter, {})
            expected = records(unfiltered, "return_reason", ("return_reason_id", "code"))
            reply = partners.return_reason_export(exporter, {"code": unknown})
            rows = records(reply, "return_reason", ("return_reason_id", "code"))
            expected_ids = sorted(positive_id(r["return_reason_id"]) for r in expected)
            actual_ids = sorted(positive_id(r["return_reason_id"]) for r in rows)
            evidence("Noma’lum kod filtri", code=unknown, fallback_id=identity,
                     unfiltered=len(expected_ids), returned=len(actual_ids))
            check("Sinov kodi ro‘yxatda yo‘q", any(r["code"] == unknown for r in rows), False)
            check("Yangi sabab ro‘yxatda bir marta bor", actual_ids.count(identity), 1)
            check("Filtrsiz ro‘yxat bilan barcha ID lar mos", actual_ids == expected_ids, True)


case = business_case(
    run_return_reason, "API-40 · Yangilangan sabab bilan bir dona qaytarish va qarzni tekshirish",
    allure.tag("Devga yuborilgan"),
)


@case
def test_40_update_return_reason(smartup):
    run_return_reason(smartup)
