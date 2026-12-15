"""Own tayyorlovlardan keyin bir SKUning ikki omborli orderini qat'iy tekshirish."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)

from tests.regression.test_orders.test_stock.setup_cases.two_warehouses import (
    run_prepare_two_warehouse_client, run_prepare_two_warehouses,
    run_prepare_two_warehouse_stock,
)
from tests.regression.test_orders.test_stock.business_cases.two_warehouses import (
    run_create_two_warehouses, run_reserve_two_warehouses,
    run_reallocate_two_warehouses, run_cancel_two_warehouses, run_ship_two_warehouses,
)

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("two_warehouses")]


from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "two_warehouses")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "two_warehouses")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "two_warehouses")

@order_report_case(
    "Ikki omborli order uchun alohida klient · OW-00", kind="Tayyorlov",
    purpose="Ikki ombor testiga tegishli klient yaratish va ish zonasiga biriktirish.",
    expected="Saved klient IDsi va xona bog‘lanishi mos; boshqa klient va bog‘lanishlar saqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    run_prepare_two_warehouse_client(business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Alohida ikkinchi omborni yaratish · OW-01", kind="Tayyorlov",
    purpose="UI orqali yangi Minor ombor yaratib test ish zonasiga bog‘lash.",
    expected="Yangi faol ombor IDsi qayta o‘qilgan; xonada oldingi omborlar va aynan yangi ombor mavjud.",
)
@pytest.mark.order_requires('test_00_prepare_client')
def test_01_prepare_warehouses(workflow_order, regression_case_dir):
    run_prepare_two_warehouses(workflow_order, regression_case_dir)


@order_report_case(
    "Ikkala ombor uchun yetarli qoldiq · OW-02", kind="Tayyorlov",
    purpose="Asosiy ombordagi yetishmagan qismini 5 donagacha to‘ldirish va yangi omborga 5 dona kiritish.",
    expected="Ikkala omborda kamida 5 dona erkin. Main qoldig‘i faqat kirim miqdoriga oshadi, oldingi rezerv saqlanadi; yangi omborda physical 5, booked 0, available 5.",
)
@pytest.mark.order_requires('test_001_prices', 'test_01_prepare_warehouses')
def test_02_prepare_stock(workflow_order, regression_case_dir):
    run_prepare_two_warehouse_stock(workflow_order, regression_case_dir)


@order_report_case(
    "Bitta SKU ikki omborda 2/3 dona · OW-03", kind="Biznes testi",
    purpose="Bitta orderga asosiy ombordan 2 va ikkinchi ombordan 3 dona bir xil mahsulot qo‘shish.",
    expected="5 × 7 000 = 35 000 so‘mlik Черновик. Ikkala qatorning ombori va miqdori Save/view/reopenda mos; ikkala ombor qoldig‘i o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_02_prepare_stock')
def test_03_create_draft(workflow_order):
    run_create_two_warehouses(workflow_order)


@order_report_case(
    "Новый order: omborlarda alohida 2/3 rezerv · OW-04", kind="Biznes testi",
    purpose="Shu ikki omborli qoralamani Новыйga o‘tkazib har ombor ta’sirini alohida tekshirish.",
    expected="Order 35 000 so‘mligicha qoladi. Main rezervi +2, ikkinchi ombor rezervi +3; physical o‘zgarmaydi, available tegishlicha kamayadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_03_create_draft')
def test_04_reserve_both(workflow_order):
    run_reserve_two_warehouses(workflow_order)


@order_report_case(
    "Tahrir: ombor miqdorlari 2/3→3/2 · OW-05", kind="Biznes testi",
    purpose="Ayni Новый orderning jami miqdorini o‘zgartirmasdan omborlar bo‘yicha taqsimotni almashtirish.",
    expected="Saved order IDsi va 35 000 jami saqlanadi. View/reopenda 3/2 dona; rezervlar baselinega nisbatan +3/+2, physical o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_04_reserve_both')
def test_05_reallocate(workflow_order):
    run_reallocate_two_warehouses(workflow_order)


@order_report_case(
    "Cancel: ikkala ombor rezervi qaytadi · OW-06", kind="Biznes testi",
    purpose="Aynan shu ikki omborli orderni bekor qilib har omborning fresh baseline qoldig‘ini qaytarish.",
    expected="Saved ID, ikki qator va 35 000 summa saqlanadi, status Отменен. Ikkala omborning physical/booked/available qiymatlari baselinega qaytadi; boshqa rezervlar saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_05_reallocate')
def test_06_cancel_both(workflow_order):
    run_cancel_two_warehouses(workflow_order)


@order_report_case(
    "Ikki ombordan jo‘natish", kind="Biznes testi",
    purpose="Bitta buyurtmada 2 va 3 donani rezervlab jo‘natish.",
    expected="Omborlardan 2 va 3 dona chiqadi. Yo‘lda 5 dona, arxivlangach realizatsiya 5 dona.",
)
@pytest.mark.order_requires("test_06_cancel_both")
def test_07_ship_both(workflow_order):
    """Bitta yangi buyurtmadagi 2 va 3 donani ikki ombordan jo‘natish."""
    run_ship_two_warehouses(workflow_order)
