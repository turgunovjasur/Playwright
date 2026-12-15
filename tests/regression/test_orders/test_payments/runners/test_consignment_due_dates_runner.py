"""SCN-018. Ikki muddatli konsignatsiya, shartnoma va to‘lov jurnali."""
import pytest

from tests.regression.test_orders.test_payments.business_cases.consignment_dates import run_consignment_dates
from tests.regression.test_orders.test_payments.business_cases.consignment_settlement import run_consignment_settlement
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices, run_prepare_stock
from tests.regression.test_orders.test_payments.setup_cases.consignment_bank import run_prepare_consignment_bank
from tests.regression.test_orders.test_payments.setup_cases.consignment_contract import run_prepare_consignment_project_contract

GROUP = "consignment_due_dates"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@order_report_case(
    "Filialda konsignatsiyani yoqish", kind="Tayyorlov",
    purpose="Test filialining oldingi sozlamasini o‘qib, zarur bo‘lsa vaqtincha yoqish.",
    expected="Konsignatsiya faol. Guruh yakunida dastlabki qiymati tiklanadi.",
)
@pytest.mark.order_requires()
def test_000_prepare_consignment(consignment_enabled):
    if not consignment_enabled:
        raise AssertionError("Filialda konsignatsiya yoqilmadi")


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Konsignatsiya mahsulotining narxi", kind="Tayyorlov",
    purpose="Guruh mahsuloti uchun boshlang‘ich narxni belgilash.",
    expected="Katalogdagi narx 1 000 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1000)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Konsignatsiya uchun alohida klient", kind="Tayyorlov",
    purpose="Yangi klientni guruh xonasiga biriktirish.",
    expected="Faol klientning IDsi va bog‘lanishi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="consignment", kind="due-dates", directory=regression_case_dir,
    )


@order_report_case(
    "Klientga tegishli loyiha va shartnoma", kind="Tayyorlov",
    purpose="Ish zonasiga loyiha va konsignatsiya klientiga UZS shartnoma tayyorlash.",
    expected="Buyurtma uchun guruhning loyihasi va shu klientning faol shartnomasi mavjud.",
)
@pytest.mark.order_requires("test_00_prepare_client")
def test_01_prepare_contract(workflow_order):
    run_prepare_consignment_project_contract(workflow_order)


@order_report_case(
    "Bank orqali to‘lash uchun test hisobi", kind="Tayyorlov",
    purpose="Filialning UZS test hisobini xona va bank o‘tkazmasi to‘lov turiga biriktirish.",
    expected="To‘lov oynasi guruhning aynan shu hisobini tanlashga ruxsat beradi.",
)
@pytest.mark.order_requires("test_00_prepare_client")
def test_02_prepare_bank(workflow_order, consignment_bank_binding):
    run_prepare_consignment_bank(workflow_order)
    consignment_bank_binding.ensure()


@order_report_case(
    "Ikki to‘lov muddatini saqlash va tahrirlash", kind="Biznes testi",
    purpose="2 000 so‘mlik qoralamada 1 000 + 1 000 jadvalini saqlash. 750 + 1 250 ni bekor qilish, so‘ng saqlab tekshirish va dastlabki bo‘linishni tiklash.",
    expected="Saqlangan ikki sana va mos summalar View hamda Edit’da to‘g‘ri ko‘rinadi.",
)
@pytest.mark.order_requires("test_000_prepare_consignment", "test_002_stock", "test_01_prepare_contract")
def test_001_consignment_dates(workflow_order, consignment_enabled):
    run_consignment_dates(workflow_order)


@order_report_case(
    "Har bir muddatning qarzini alohida yopish", kind="Biznes testi",
    purpose="Orderni arxivlash va ikki sanaga tegishli 1 000 so‘mlik bank to‘lovlarini ketma-ket o‘tkazish.",
    expected="Birinchi to‘lovdan keyin faqat keyingi muddat qoladi. Ikkinchisidan keyin qarz 0, tarixda ikkita alohida yozuv.",
)
@pytest.mark.order_requires("test_001_consignment_dates", "test_02_prepare_bank")
def test_002_consignment_settlement(workflow_order, consignment_enabled, consignment_bank_binding):
    consignment_bank_binding.ensure()
    run_consignment_settlement(workflow_order)
