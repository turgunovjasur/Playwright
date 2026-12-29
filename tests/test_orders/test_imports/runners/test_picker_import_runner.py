"""SCN-060. Bir setup, har bir tekshiruv uchun yangi buyurtma formasi."""
import pytest

from tests.test_orders.helpers.preparations.clients import prepare_workflow_client
from tests.test_orders.helpers.reporting import catalog_setup_case, order_report_case
from tests.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.test_orders.setup_cases.picker_import import SKU_COUNT, prepare_prices, prepare_stock
from tests.test_orders.test_imports.business_cases import picker_filters, import_filters
from tests.test_orders.test_stock.setup_cases.two_warehouses import run_prepare_two_warehouses

GROUP = "picker_import"
pytestmark = [pytest.mark.orders, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, module_case_dir):
    """1. Guruh uchun alohida mahsulotlar. 2. Nom, kod va IDlarni tekshirish."""
    run_prepare_catalog(business_baseline, catalog_data, module_case_dir, GROUP, additional_goods=SKU_COUNT - 1)


@order_report_case(
    "Uchta narx turi va assortiment", kind="Tayyorlov",
    purpose="Ikki so‘m va bir dollar narx turini ish zonasiga biriktirish.",
    expected="Barcha mahsulotlarning narxlari va narxsiz turlari tasdiqlanadi.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, workflow_data, module_case_dir):
    """1. Narxlarni yozish. 2. Har mahsulot uchun saqlangan narxlarni solishtirish."""
    prepare_prices(business_baseline, catalog_data, workflow_data, module_case_dir)


@order_report_case(
    "Tanlov va import mijozi", kind="Tayyorlov",
    purpose="Guruh uchun alohida faol mijoz yaratish.", expected="Mijoz ish zonasiga biriktirilgan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, module_case_dir):
    """1. Mijozni yaratish. 2. Ish zonasini tekshirish."""
    prepare_workflow_client(
        business_baseline, workflow_data, purpose=GROUP, kind="sale", directory=module_case_dir,
    )


@order_report_case(
    "Ish zonasida ikki ombor", kind="Tayyorlov",
    purpose="Ikkinchi omborni ochish.", expected="Ikkala ombor shu ish zonasiga tegishli.",
)
@pytest.mark.order_requires("test_00_prepare_client")
def test_01_prepare_warehouses(workflow_order, module_case_dir):
    """1. Omborni yaratish. 2. Ish zonasiga bog‘liqligini tekshirish."""
    run_prepare_two_warehouses(workflow_order, module_case_dir)


@order_report_case(
    "Turli omborlarda farqli qoldiq", kind="Tayyorlov",
    purpose="Guruh mahsulotlari uchun kirim qilish.", expected="Asosiy mahsulot qoldig‘i 100 va 30 dona.",
)
@pytest.mark.order_requires("test_001_prices", "test_01_prepare_warehouses")
def test_002_stock(workflow_order, module_case_dir):
    """1. Har omborga kirim. 2. UI orqali qoldiqni tekshirish."""
    prepare_stock(workflow_order, module_case_dir)


@order_report_case(
    "P01 · Bir mahsulotda narx turini almashtirish", kind="Biznes testi",
    purpose="Qidiruvsiz birinchi ro‘yxatni ochish.",
    expected="O‘sha mahsulotda 1 000 o‘rniga 2 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p01_price(workflow_order):
    """1. Qidiruvsiz birinchi ro‘yxatni ochish. 2. O‘sha mahsulotda 1 000 o‘rniga 2 000 UZS."""
    picker_filters.run_price(workflow_order)


@order_report_case(
    "P02 · Birinchi narx turiga qaytish", kind="Biznes testi",
    purpose="Ikki so‘mlik narxni navbat bilan tanlash.",
    expected="1 000 → 2 000 → 1 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p02_round_trip(workflow_order):
    """1. Ikki so‘mlik narxni navbat bilan tanlash. 2. 1 000 → 2 000 → 1 000 UZS."""
    picker_filters.run_round_trip(workflow_order)


@order_report_case(
    "P03 · Narx turiga mos assortiment", kind="Biznes testi",
    purpose="Faqat bittadan narxga ega ikki mahsulotni solishtirish.",
    expected="Eski mahsulot yo‘qoladi, yangi mahsulot 5 000 UZS bilan chiqadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p03_assortment(workflow_order):
    """1. Faqat bittadan narxga ega ikki mahsulotni solishtirish. 2. Eski mahsulot yo‘qoladi, yangi mahsulot 5 000 UZS bilan chiqadi."""
    picker_filters.run_assortment(workflow_order)


@order_report_case(
    "P04 · Omborga mos qoldiq", kind="Biznes testi",
    purpose="Narx turini saqlagan holda ikkinchi omborni tanlash.",
    expected="Bir xil mahsulotda qoldiq 100 dan 30 ga tushadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p04_warehouse(workflow_order):
    """1. Narx turini saqlagan holda ikkinchi omborni tanlash. 2. Bir xil mahsulotda qoldiq 100 dan 30 ga tushadi."""
    picker_filters.run_warehouse(workflow_order)


@order_report_case(
    "P05 · Ikkinchi omborda yo‘q mahsulot", kind="Biznes testi",
    purpose="Birinchi ombordagi 60 dona mahsulotni tekshirish.",
    expected="Ikkinchi omborda qoldiqsiz mahsulot taklif etilmaydi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p05_empty_stock(workflow_order):
    """1. Birinchi ombordagi 60 dona mahsulotni tekshirish. 2. Ikkinchi omborda qoldiqsiz mahsulot taklif etilmaydi."""
    picker_filters.run_empty_stock(workflow_order)


@order_report_case(
    "P06 · Ombor va narxni birga almashtirish", kind="Biznes testi",
    purpose="Birinchi ombor va birinchi narxdan ikkinchi juftlikka o‘tish.",
    expected="30 dona va 2 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p06_both_filters(workflow_order):
    """1. Birinchi ombor va birinchi narxdan ikkinchi juftlikka o‘tish. 2. 30 dona va 2 000 UZS."""
    picker_filters.run_both_filters(workflow_order)


@order_report_case(
    "P07 · Filtrlarni tozalash", kind="Biznes testi",
    purpose="Narxni, keyin omborni olib tashlash.",
    expected="Eski qatorlar yo‘q, omborsiz narx tanlanmaydi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p07_reset(workflow_order):
    """1. Narxni, keyin omborni olib tashlash. 2. Eski qatorlar yo‘q, omborsiz narx tanlanmaydi."""
    picker_filters.run_reset(workflow_order)


@order_report_case(
    "P08 · Faol qidiruvda narxni yangilash", kind="Biznes testi",
    purpose="Mahsulot kodi bilan qidirib narxni o‘zgartirish.",
    expected="Qidiruv saqlanadi, yagona natija 2 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p08_search(workflow_order):
    """1. Mahsulot kodi bilan qidirib narxni o‘zgartirish. 2. Qidiruv saqlanadi, yagona natija 2 000 UZS."""
    picker_filters.run_search(workflow_order)


@order_report_case(
    "P09 · Ikkinchi sahifadan qisqa ro‘yxatga o‘tish", kind="Biznes testi",
    purpose="11 mahsulotli ro‘yxatning ikkinchi sahifasidan narxni o‘zgartirish.",
    expected="Birinchi sahifada uchta to‘g‘ri mahsulot chiqadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p09_pagination(workflow_order):
    """1. 11 mahsulotli ro‘yxatning ikkinchi sahifasidan narxni o‘zgartirish. 2. Birinchi sahifada uchta to‘g‘ri mahsulot chiqadi."""
    picker_filters.run_pagination(workflow_order)


@order_report_case(
    "P10 · Yangilangan narxni buyurtmaga o‘tkazish", kind="Biznes testi",
    purpose="Narxni o‘zgartirib uch dona tanlash.",
    expected="Buyurtma qatori va yakuniy jami 6 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p10_transfer(workflow_order):
    """1. Narxni o‘zgartirib uch dona tanlash. 2. Buyurtma qatori va yakuniy jami 6 000 UZS."""
    picker_filters.run_transfer(workflow_order)


@order_report_case(
    "P11 · Narx o‘zgargach tanlovni qaytarish", kind="Biznes testi",
    purpose="Eski narxdagi qatorni tanlovdan chiqarish.",
    expected="1 dona tanlanganda 99/100, qaytarilganda 100/100. Mahsulot 2 000 UZS narxda bir marta chiqadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p11_remove_price(workflow_order):
    """1. Narx o‘zgargach 99/100 ni tekshirish. 2. Tanlovni qaytarib, yangi narx va to‘liq qoldiqni tekshirish."""
    picker_filters.run_remove_price(workflow_order)


@order_report_case(
    "P12 · Ombor o‘zgargach tanlovni qaytarish", kind="Biznes testi",
    purpose="Birinchi ombor qatorini tanlovdan chiqarish.",
    expected="Faqat ikkinchi ombor va uning 30 dona qoldig‘i.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p12_remove_warehouse(workflow_order):
    """1. Birinchi ombor qatorini tanlovdan chiqarish. 2. Faqat ikkinchi ombor va uning 30 dona qoldig‘i."""
    picker_filters.run_remove_warehouse(workflow_order)


@order_report_case(
    "P13 · Ikki narx uchun umumiy qoldiq", kind="Biznes testi",
    purpose="Birinchi narxda bir donani tanlab ikkinchi narxga o‘tish.",
    expected="Ikkinchi narxda 100 dona rad etiladi, 99 dona qabul qilinadi. Jami 100 dona.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p13_joint_stock(workflow_order):
    """1. Birinchi narxda 1 dona tanlash. 2. Ikkinchi narxda 100 dona rad etilishini va 99 dona qabul qilinishini tekshirish."""
    picker_filters.run_joint_stock(workflow_order)


@order_report_case(
    "P14 · Narx o‘zgargach barcha tanlovlarni bekor qilish", kind="Biznes testi",
    purpose="Ikki mahsulotni tanlash, narxni o‘zgartirish va tanlovni tozalash.",
    expected="Tanlov tozalangach birinchi mahsulot qoldig‘i 100/100 bo‘ladi va faqat yangi narxdagi uchta mahsulot qoladi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p14_remove_all(workflow_order):
    """1. Ikki mahsulotni tanlab, narxni o‘zgartirish. 2. Tanlovni tozalab, qoldiq va uchta mahsulotni tekshirish."""
    picker_filters.run_remove_all(workflow_order)


@order_report_case(
    "P15 · So‘mdan dollarga o‘tish", kind="Biznes testi",
    purpose="Bo‘sh buyurtmada UZS va USD narxlarini ketma-ket tanlash.",
    expected="Yangi ro‘yxatda 1 USD, so‘mdagi qatorlar yo‘q.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p15_to_usd(workflow_order):
    """1. Bo‘sh buyurtmada UZS va USD narxlarini ketma-ket tanlash. 2. Yangi ro‘yxatda 1 USD, so‘mdagi qatorlar yo‘q."""
    picker_filters.run_to_usd(workflow_order)


@order_report_case(
    "P16 · Dollardan so‘mga o‘tish", kind="Biznes testi",
    purpose="Bo‘sh buyurtmada USD va UZS narxlarini tanlash.",
    expected="Yangi ro‘yxatda 1 000 UZS, dollardagi qatorlar yo‘q.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p16_to_uzs(workflow_order):
    """1. Bo‘sh buyurtmada USD va UZS narxlarini tanlash. 2. Yangi ro‘yxatda 1 000 UZS, dollardagi qatorlar yo‘q."""
    picker_filters.run_to_uzs(workflow_order)


@order_report_case(
    "P17 · Valyutani ikki marta almashtirish", kind="Biznes testi",
    purpose="UZS, USD va yana UZSga o‘tish.",
    expected="Har bosqichda o‘z mahsulotlari va narxlari.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p17_currency_round_trip(workflow_order):
    """1. UZS, USD va yana UZSga o‘tish. 2. Har bosqichda o‘z mahsulotlari va narxlari."""
    picker_filters.run_currency_round_trip(workflow_order)


@order_report_case(
    "P18 · Tanlangan mahsulot valyutasini himoyalash", kind="Biznes testi",
    purpose="So‘mda bir donani tanlab USD turini qidirish.",
    expected="Dollar tanlovga qo‘shilmaydi, avvalgi qator o‘zgarmaydi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p18_mixed_currency(workflow_order):
    """1. So‘mda bir donani tanlab USD turini qidirish. 2. Dollar tanlovga qo‘shilmaydi, avvalgi qator o‘zgarmaydi."""
    picker_filters.run_mixed_currency(workflow_order)


@order_report_case(
    "P19 · Dollar narxini buyurtmaga o‘tkazish", kind="Biznes testi",
    purpose="1 USD dan uch dona tanlash.",
    expected="Buyurtma qatori va yakuniy jami 3 USD.",
)
@pytest.mark.order_requires("test_002_stock")
def test_p19_usd_total(workflow_order):
    """1. 1 USD dan uch dona tanlash. 2. Buyurtma qatori va yakuniy jami 3 USD."""
    picker_filters.run_usd_total(workflow_order)


@order_report_case(
    "I01 · Narx almashganda importni tozalash", kind="Biznes testi",
    purpose="Faylni birinchi narxda yuklab ikkinchisini tanlash.",
    expected="Oldingi qatorni buyurtmaga o‘tkazib bo‘lmaydi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i01_price_reset(workflow_order):
    """1. Faylni birinchi narxda yuklab ikkinchisini tanlash. 2. Oldingi qatorni buyurtmaga o‘tkazib bo‘lmaydi."""
    import_filters.run_price_reset(workflow_order)


@order_report_case(
    "I02 · Bir faylni yangi narxda qayta yuklash", kind="Biznes testi",
    purpose="Bir xil kodni ikkita narxda yuklash.",
    expected="Birinchi narx 1 000, ikkinchisi 2 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i02_price_reload(workflow_order):
    """1. Bir xil kodni ikkita narxda yuklash. 2. Birinchi narx 1 000, ikkinchisi 2 000 UZS."""
    import_filters.run_price_reload(workflow_order)


@order_report_case(
    "I03 · Importda avvalgi narxga qaytish", kind="Biznes testi",
    purpose="Bir faylni uch marta narxni almashtirib yuklash.",
    expected="1 000 → 2 000 → 1 000 UZS, dublikat yo‘q.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i03_round_trip(workflow_order):
    """1. Bir faylni uch marta narxni almashtirib yuklash. 2. 1 000 → 2 000 → 1 000 UZS, dublikat yo‘q."""
    import_filters.run_round_trip(workflow_order)


@order_report_case(
    "I04 · Ombor almashganda importni tozalash", kind="Biznes testi",
    purpose="Yuklangan fayldan so‘ng boshqa omborni tanlash.",
    expected="Eski narx va mahsulotlar tozalanadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i04_warehouse_reset(workflow_order):
    """1. Yuklangan fayldan so‘ng boshqa omborni tanlash. 2. Eski narx va mahsulotlar tozalanadi."""
    import_filters.run_warehouse_reset(workflow_order)


@order_report_case(
    "I05 · Faylni ikkinchi omborda qayta yuklash", kind="Biznes testi",
    purpose="Bir kodni ikki omborda yuklash.",
    expected="Ikkinchi ombordagi 30 dona qoldiq ko‘rsatiladi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i05_warehouse_reload(workflow_order):
    """1. Bir kodni ikki omborda yuklash. 2. Ikkinchi ombordagi 30 dona qoldiq ko‘rsatiladi."""
    import_filters.run_warehouse_reload(workflow_order)


@order_report_case(
    "I06 · Yangi ombor va narx bilan import", kind="Biznes testi",
    purpose="Ikkinchi ombor va ikkinchi narxda qayta yuklash.",
    expected="Yagona qatorda 30 dona qoldiq va 2 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i06_both_filters(workflow_order):
    """1. Ikkinchi ombor va ikkinchi narxda qayta yuklash. 2. Yagona qatorda 30 dona qoldiq va 2 000 UZS."""
    import_filters.run_both_filters(workflow_order)


@order_report_case(
    "I07 · Narxsiz balans va balansdan tashqari qatorlar", kind="Biznes testi",
    purpose="Narxi yo‘q mahsulotni Y va N belgilari bilan yuklash.",
    expected="Har ikkala qatorga tushunarli narx xatosi chiqadi va import bloklanadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i07_missing_price(workflow_order):
    """1. Narxi yo‘q mahsulotni Y va N belgilari bilan yuklash. 2. Har ikkala qatorga tushunarli narx xatosi chiqadi va import bloklanadi."""
    import_filters.run_missing_price(workflow_order)


@order_report_case(
    "I08 · Qoldiqdan ortiq import", kind="Biznes testi",
    purpose="100 dona bor omborda 101 dona yuklash.",
    expected="Ogohlantirish chiqadi, buyurtmaga faqat 100 dona o‘tadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i08_excess(workflow_order):
    """1. 100 dona bor omborda 101 dona yuklash. 2. Ogohlantirish, 100 dona va buyurtma jamini tekshirish."""
    import_filters.run_excess(workflow_order)


@order_report_case(
    "I09 · Eski import xatosini tozalash", kind="Biznes testi",
    purpose="Xato qatoridan keyin mos narxni tanlash.",
    expected="Eski xato qayta yuklashdan oldin yo‘qoladi, yangi qator to‘g‘ri.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i09_error_reset(workflow_order):
    """1. Xato qatoridan keyin mos narxni tanlash. 2. Eski xato qayta yuklashdan oldin yo‘qoladi, yangi qator to‘g‘ri."""
    import_filters.run_error_reset(workflow_order)


@order_report_case(
    "I10 · Yangi ombor va narxni buyurtmaga o‘tkazish", kind="Biznes testi",
    purpose="Ombor va narxni almashtirib uch dona yuklash.",
    expected="Ikkinchi ombor, 2 000 UZS, jami 6 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i10_transfer(workflow_order):
    """1. Ombor va narxni almashtirib uch dona yuklash. 2. Ikkinchi ombor, 2 000 UZS, jami 6 000 UZS."""
    import_filters.run_transfer(workflow_order)


@order_report_case(
    "I11 · So‘mdagi importdan dollarga o‘tish", kind="Biznes testi",
    purpose="1 000 UZS qatoridan USD turiga o‘tish.",
    expected="Avvalgi qatorni yangi valyutada o‘tkazib bo‘lmaydi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i11_to_usd(workflow_order):
    """1. 1 000 UZS qatoridan USD turiga o‘tish. 2. Avvalgi qatorni yangi valyutada o‘tkazib bo‘lmaydi."""
    import_filters.run_to_usd(workflow_order)


@order_report_case(
    "I12 · Dollardagi importdan so‘mga o‘tish", kind="Biznes testi",
    purpose="1 USD qatoridan UZS turiga o‘tish.",
    expected="Eski qator yo‘q, qayta yuklanganda 1 000 UZS.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i12_to_uzs(workflow_order):
    """1. 1 USD qatoridan UZS turiga o‘tish. 2. Eski qator yo‘q, qayta yuklanganda 1 000 UZS."""
    import_filters.run_to_uzs(workflow_order)


@order_report_case(
    "I13 · USDda ayni faylni qayta yuklash", kind="Biznes testi",
    purpose="So‘mdagi faylni dollarda takrorlash.",
    expected="Faqat yangi 1 USD narxidagi qator.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i13_currency_reload(workflow_order):
    """1. So‘mdagi faylni dollarda takrorlash. 2. Faqat yangi 1 USD narxidagi qator."""
    import_filters.run_currency_reload(workflow_order)


@order_report_case(
    "I14 · Dollarda narxi yo‘q mahsulot", kind="Biznes testi",
    purpose="So‘m narxi bor mahsulotni USDda yuklash.",
    expected="USD narxi yo‘qligi ko‘rsatiladi, import bloklanadi.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i14_missing_usd(workflow_order):
    """1. So‘m narxi bor mahsulotni USDda yuklash. 2. USD narxi yo‘qligi ko‘rsatiladi, import bloklanadi."""
    import_filters.run_missing_usd(workflow_order)


@order_report_case(
    "I15 · USD importini buyurtmaga o‘tkazish", kind="Biznes testi",
    purpose="1 USD dan uch dona yuklash.",
    expected="Buyurtma qatori va yakuniy jami 3 USD.",
)
@pytest.mark.order_requires("test_002_stock")
def test_i15_usd_total(workflow_order):
    """1. 1 USD dan uch dona yuklash. 2. Buyurtma qatori va yakuniy jami 3 USD."""
    import_filters.run_usd_total(workflow_order)
