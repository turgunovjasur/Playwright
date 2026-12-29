"""SCN-054. Tanlangan mahsulotni o‘chirish va qayta qo‘shish."""
import pytest

from tests.test_orders.helpers.preparations.clients import prepare_workflow_client
from tests.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.test_orders.test_imports.business_cases.goods_import import (
    run_picker, run_invalid_rows, run_import_rows, run_price_type_changed_during_import,
)

GROUP = "goods_import"
pytestmark = [pytest.mark.orders, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, module_case_dir):
    """1. Alohida tovar yaratish. 2. Kodi va IDsi bilan qayta o‘qish."""
    run_prepare_catalog(business_baseline, catalog_data, module_case_dir, GROUP)


@order_report_case(
    "100 USD sotuv narxini belgilash", kind="Tayyorlov",
    purpose="Guruh tovariga AQSH dollari narx turini qo‘llash.",
    expected="Katalogda aynan shu narx turida 100 USD.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, module_case_dir):
    """1. Narx belgilash. 2. Katalogdan tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, module_case_dir, GROUP, initial_price=100, usd=True)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, module_case_dir):
    """1. Kirimni o‘tkazish. 2. Ombordagi mavjud va erkin qoldiqni solishtirish."""
    run_prepare_stock(catalog_order, catalog_data, module_case_dir, GROUP)


@order_report_case(
    "Guruh uchun alohida mijoz", kind="Tayyorlov",
    purpose="Mijozni yaratish va savdo zonasiga ulash.",
    expected="Yagona faol mijoz shu zonada mavjud.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, module_case_dir):
    """1. Mijozni tayyorlash. 2. Ish zonasini tekshirish."""
    prepare_workflow_client(
        business_baseline, workflow_data, purpose=GROUP, kind="sale", directory=module_case_dir,
    )


@order_report_case(
    "Tanlangan mahsulotni o‘chirish va qayta qo‘shish", kind="Biznes testi",
    purpose="Tanlovda bir tovarni ikki marta qo‘shib, orasida olib tashlash.",
    expected="Qoralamada faqat 3 dona va 300 USD.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_picker(workflow_order):
    """1. Tanlash va olib tashlash. 2. Qayta tanlab saqlash."""
    run_picker(workflow_order)


@order_report_case(
    "Fayl va qator xatolarini tekshirish", kind="Biznes testi",
    purpose="Faylsiz, bo‘sh, noma’lum IDli va manfiy miqdorli importni tekshirish.",
    expected="Noma’lum ID ikkinchi qatorda ko‘rsatiladi. Manfiy miqdorli buyurtma yaratilmaydi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_02_invalid_rows(workflow_order, module_case_dir):
    """1. Fayl xatolarini tekshirish. 2. Manfiy miqdorli buyurtma yaratilmaganini tasdiqlash."""
    run_invalid_rows(workflow_order, module_case_dir)


@order_report_case(
    "Mahsulot IDsi bo‘yicha balansdagi qatorni import qilish", kind="Biznes testi",
    purpose="Bir qatorni yuklash va qayta tahrirlashda o‘qish.",
    expected="2 dona, narx 100 USD, jami 200 USD.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_03_valid_row(workflow_order):
    """1. Bir qatorni yuklash. 2. Tahrirda narx va miqdorni tekshirish."""
    run_import_rows(workflow_order, quantities=(2,), ending_row="", expected=(2,))


@order_report_case(
    "Takroriy mahsulotning ikkala qatorini import qilish", kind="Biznes testi",
    purpose="Bir ID bilan 1 va 2 dona yuklash.",
    expected="Oldindan ko‘rishda ikki qator, saqlangach jami 3 dona va 300 USD.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_04_duplicate_rows(workflow_order):
    """1. Bitta ID bilan ikki qator yuklash. 2. Umumiy miqdorni tekshirish."""
    run_import_rows(workflow_order, quantities=(1, 2), ending_row="", expected=(1, 2))


@order_report_case(
    "Importni birinchi qator bilan cheklash", kind="Biznes testi",
    purpose="Takroriy mahsulotdan faqat birinchi qatorni tanlash.",
    expected="1 dona va 100 USD. Ikkinchi qator o‘tmaydi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_05_first_row_only(workflow_order):
    """1. Yuklashni bir qator bilan cheklash. 2. Jami summani tekshirish."""
    run_import_rows(workflow_order, quantities=(1, 2), ending_row="1", expected=(1,))


@order_report_case(
    "Import paytida narx turi almashtirilsa, narx adashmaydi", kind="Biznes testi",
    purpose="Import javobi kelguncha boshqa narx turini tanlash (greenwhite/anor-angular#751).",
    expected="Qator fayl yuborilgan narx turida va 100 USD bilan saqlanadi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_06_price_type_changed_during_import(workflow_order):
    """1. Importni ushlab turib narx turini almashtirish. 2. Saqlangan narx turi va narxni tekshirish."""
    run_price_type_changed_during_import(workflow_order)
