"""B08 · QQSli filialda xizmat summasini 4010 debeti bilan taqqoslash."""
import pytest

from tests.regression.helpers.runtime import order_page_context
from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.test_payments.business_cases.service_markup import (
    prepare_markup, run_service_markup, run_markup_journal,
)

GROUP = "service_markup"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@order_report_case(
    "QQSli filialda 1 000 so‘mlik xizmat va 20% ustama", kind="Tayyorlov",
    purpose="Maxsus QA filialida xizmat narxini va mavjud ustamaning ish zonasiga biriktirilganini tekshirish.",
    expected="QQS 12%, xizmat 1 000 so‘m, faol ustama +20%.",
)
@pytest.mark.order_requires()
def test_01_service(session_browser, api_business_baseline, workflow_data, regression_case_dir, request):
    """1. Filial va zona. 2. Ustama. 3. Yangi xizmat narxi."""
    with order_page_context(session_browser, request.node) as admin:
        prepare_markup(admin, api_business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "1 000 so‘mlik xizmatga 20% ustama qo‘yib saqlash", kind="Biznes testi",
    purpose="Yangi qoralamadagi tovarni QQSli xizmat bilan almashtirish.",
    expected="Qoralama IDsi o‘zgarmaydi, tanlangan xizmat saqlanadi.",
)
@pytest.mark.order_requires("test_01_service")
def test_02_draft(session_browser, api_business_baseline, workflow_data, regression_case_dir, request):
    """1. Qoralama. 2. Xizmat va ustama. 3. Saqlangan karta."""
    with order_page_context(session_browser, request.node) as admin:
        run_service_markup(admin, api_business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Xizmat ustamasi bilan 4010 debeti kartadagi jami summaga teng", kind="Biznes testi",
    purpose="Shu xizmatli buyurtmani arxivlash va provodkalarni ochish.",
    expected="QQS 128,57 so‘m. Kartadagi jami va shu ID bo‘yicha mijozning barcha 4010 debetlari 1 200 so‘mdan.",
)
@pytest.mark.order_requires("test_02_draft")
@pytest.mark.skip(reason="SCN-047 · 4010 debeti 21,43 so‘m ortiq. Dasturchi tuzatguncha vaqtincha o‘tkazib yuboriladi.")
def test_03_journal(session_browser, api_business_baseline, workflow_data, regression_case_dir, request):
    """1. Arxiv. 2. Debet va karta summasi. 3. Litsenziya qaytishi."""
    with order_page_context(session_browser, request.node) as admin:
        run_markup_journal(admin, api_business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Foizli xizmat ustamasi yakunlashda saqlanishi", kind="Biznes testi",
    purpose="Yuqoridagi hujjatning saqlashdan oldingi ИТОГО va ustama qiymatlarini qator bilan solishtirish.",
    expected="1 000 so‘mga +20% qo‘shilganda ustama 200, jami 1 200 so‘m.",
)
@pytest.mark.order_requires("test_02_draft")
@pytest.mark.skip(reason="SCN-047 · Yakuniy summa 180 so‘m kam. Dasturchi tuzatguncha vaqtincha o‘tkazib yuboriladi.")
def test_04_preview(workflow_data):
    """1. Yakunlash oynasidan olingan qiymatlar. 2. Mustaqil hisob bilan solishtirish."""
    from decimal import Decimal
    preview = workflow_data["markup_order"]["preview"]
    if Decimal(preview["margin"]) != 200 or Decimal(preview["total"]) != 1200:
        raise AssertionError(f"Xizmat +20%: 200 va 1 200 kutilgan, yakunlashda {preview}")
