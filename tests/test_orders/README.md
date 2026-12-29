# Joriy Order testlari

[Order runneri](run.py) butun Order moduli, biznes guruhi yoki bitta SCNni ishga tushiradi. Agar guruhga tayyorlov kerak bo‘lsa, runner avval shu qadamlarni, keyin biznes testlarini bajaradi.

| Allure guruhi | Papka | SCN |
|---|---|---|
| Order + aksiya | [test_promotions/](test_promotions/) | SCN-002, SCN-004, SCN-012, SCN-017, SCN-028, SCN-055 |
| Order + limit | [test_limits/](test_limits/) | SCN-006, SCN-010 |
| Order + chegirma | [test_discounts/](test_discounts/) | SCN-009, SCN-021, SCN-022, SCN-026 |
| Order + to‘lov va qarz | [test_payments/](test_payments/) | SCN-003, SCN-008, SCN-013, SCN-014, SCN-018, SCN-046, SCN-047, SCN-057, [SCN-059](test_payments/runners/test_client_offset_runner.py) |
| Order + statuslar | [test_statuses/](test_statuses/) | SCN-001, SCN-019, SCN-025 |
| Order + ombor va rezerv | [test_stock/](test_stock/) | SCN-005, SCN-011, SCN-039, SCN-040, SCN-041, SCN-048 |
| Order + narx | [test_prices/](test_prices/) | SCN-016, SCN-020 |
| Order + tahrirlash va tarix | [test_editing/](test_editing/) | SCN-023, SCN-024, SCN-042, SCN-045, SCN-049, SCN-051, SCN-053 |
| Order + qaytarish | [test_returns/](test_returns/) | SCN-007, SCN-038, SCN-044, SCN-058 |
| Order + savdo arizasi | [test_requests/](test_requests/) | SCN-037, SCN-050 |
| Order + import va tanlash | [test_imports/](test_imports/) | SCN-043, SCN-054, [SCN-060](test_imports/runners/test_picker_import_runner.py) |
| Order + eksport va yukxat | [test_export/](test_export/) | SCN-027, SCN-056 |
| Xariddan qaytarishgacha | [Order runneri](runners/test_purchase_to_return_runner.py) | SCN-029 |
| Mahsulotlar va narxlar | [test_products/](test_products/) | SCN-052 |

Masalan, aksiya guruhini `python tests/test_orders/run.py --category promotions` tanlaydi. `--group S2-F4` yoki `--group SCN-017` Excel va bonus ssenariysini bajaradi. Allure uni **S2 · Order + aksiya → S2-F4 · Excel importidan keyin bonus aksiyasi** ostida ko‘rsatadi.

[Har bir SCN uchun runner va testlar soni](runners/README.md)

## SCN-060 · Подбор va Excel import

`./run_tests.sh orders --group SCN-060` tasdiqlangan setup asosida beshta tayyorlov va 34 ta mustaqil biznes testini bajaradi. Guruh o‘z mijozini, 13 ta mahsulotini, ikkinchi omborni, ikkita UZS va bitta USD narx turini yaratadi. Asosiy mahsulotning omborlardagi qoldig‘i 100 va 30 dona, narxlari 1 000 UZS, 2 000 UZS va 1 USD.

- P01–P19 tanlovdagi narx, assortiment, qoldiq, qidiruv, sahifalash, tanlovdan chiqarish, valyuta va yakuniy summani tekshiradi.
- I01–I15 Excel qatorlarini qayta yuklash, eskirgan natijalar, yetishmagan narx yoki qoldiq, valyuta va yakuniy summani tekshiradi. Har tekshiruvdan keyin import ustunlari avvalgi sozlamaga qaytariladi.

Har bir test yangi buyurtma formasini ochadi. Yakuniy summa buyurtmani saqlashdan oldin tekshiriladi.

## SCN-059 · Mijoz bo‘yicha hisob-kitob

[Runner](test_payments/runners/test_client_offset_runner.py) katalog, narx, qoldiq va mijozni tayyorlaydi. [To‘rtta biznes testi](test_payments/business_cases/client_offset.py) bir buyurtmaning IDsi orqali bog‘langan.

1. Yagona setup mijozi bo‘lsa avtomatik tanlanishini tekshiradi. Xonada bir nechta mijoz bo‘lsa, alohida mijoz yaratib tanlaydi. Boshlang‘ich saldo nol bo‘lishi kerak.
2. 7 000 so‘mlik buyurtmani `Новый`dan bevosita `Архив`ga o‘tkazib, qarzini tekshiradi.
3. Naqd kirimda avtomatik hisob-kitob o‘chiqligini tekshiradi. To‘lovdan keyin qarz va avans 7 000 so‘mdan qoladi.
4. `Взаиморасчет` oynasida bugungi sana va to‘rtta belgini tekshiradi. Tasdiqlangach qarz, avans, balans va buyurtmaning hisob-kitob tarixi tekshiriladi.

Test faqat o‘z mijozining so‘mdagi qatorini belgilab, `Взаиморасчет 1` tugmasini bosadi. So‘rovda aynan shu mijoz va valyuta IDlari bo‘lishi kerak. Boshqa mijoz tanlansa yoki so‘rov takrorlansa, test uni serverga yubormaydi.

Guruh to‘liq Order ijrosida boshqa guruhlar ish zonasiga mijoz qo‘shishidan oldin ishlaydi. Alohida ishga tushirish uchun `./.venv/bin/python tests/test_orders/run.py --group SCN-059` buyrug‘idan foydalaning.

<a id="migratsiya"></a>
## Ko‘chirilgan 18 ta ssenariy

[Order guruhlari ro‘yxatida](groups.py) SCN-005 va SCN-019 kengaytirildi.
Qolgan 16 ta ssenariy SCN-052–058 guruhlariga qo‘shildi. [Order runneri](run.py)
ularni modulning boshqa guruhlari bilan birga bajaradi.
Bitta guruhni tanlash uchun SCN yoki Allure kodidan foydalaning, masalan
`--group SCN-053` yoki `--group S8-F7`.

| Avvalgi kod | Runner · Allure | Ssenariylar | Tekshiruv |
|---|---|---:|---|
| ORD-10 | [SCN-005](test_stock/runners/test_stock_runner.py) · S6-F1 | 1 | Bekor qilish va qoralamaga tiklashda 2 dona rezerv va 14 000 so‘mlik ochiq summani tekshirish. |
| ORD-11 | [SCN-019](test_statuses/runners/test_archive_restore_runner.py) · S5-F2 | 1 | Arxivdagi 3 750 so‘mlik qarz, tiklash, bekor qilish va takroriy harakat yo‘qligi. |
| TMZ-01, TMZ-02 | [SCN-052](test_products/runners/test_product_catalog_runner.py) · S19-F1 | 2 | Bitta mahsulot yaratish, beshtasini Excel orqali yuklash, UZS va USD narxlarini qayta ochib tekshirish. |
| ORD-01–03 | [SCN-053](test_editing/runners/test_draft_actions_runner.py) · S8-F7 | 3 | USD qoralamasini tahrirlash, nusxalash, tahrirni bekor qilish, bo‘sh buyurtma, nol miqdor va to‘lov turisiz status o‘tishlari. |
| ORD-05–07, ORD-08a, ORD-08b | [SCN-054](test_imports/runners/test_goods_import_runner.py) · S11-F2 | 5 | Mahsulotni qayta tanlash, to‘g‘ri, xato va takroriy Excel qatorlari, faqat birinchi qatorni yuklash. |
| ORD-12–14 | [SCN-055](test_promotions/runners/test_promotion_bounds_runner.py) · S2-F6 | 3 | 3–5 dona uchun bonus, 300–500 USD uchun chegirma va har uch donaga takroriy bonus. |
| ORD-17 | [SCN-056](test_export/runners/test_invoice_four_runner.py) · S12-F2 | 1 | 4-sonli yukxatdagi TTN, mahsulot, miqdor, narx va jami summani buyurtma bilan solishtirish. |
| ORD-15 | [SCN-057](test_payments/runners/test_payment_reversal_runner.py) · S4-F8 | 1 | Mijoz bilan hisob-kitobni va kassa kirimini bekor qilib, balansni tekshirish. |
| ORD-16 | [SCN-058](test_returns/runners/test_return_reversal_runner.py) · S9-F4 | 1 | Qaytarishni ikki marta arxivlash va qoralamaga tiklash. |

ORD-08 dagi ikkita import usuli alohida hisoblanadi. ORD-11 bitta ssenariy bo‘lib,
yettita ketma-ket biznes qadamidan iborat. Shu sababli 9 ta runnerda jami 34 ta
tayyorlov va 24 ta biznes qadami bor. `@pytest.mark.order_requires(...)` har bir
qadam boshlanishidan avval qaysi testlar o‘tishi kerakligini belgilaydi.

Masalan, SCN-053 mahsulot, narx, qoldiq va mijozni tayyorlaydi. Uchala biznes
testi qoldiq va mijoz tayyor bo‘lgach mustaqil bajariladi. Ulardan biri
[ORD-03](test_editing/business_cases/draft_actions.py) bo‘lib, to‘lov turisiz
buyurtma «Новый» va «В обработке» holatlariga o‘tishini tekshiradi.
«В ожидании», «Отгружен», «Доставлен» va «Архив» uchun `A02-16-047` xatosi
kutiladi. Test yakunida buyurtma qoralamaga qaytariladi.

## Kod tuzilishi

| Papka/fayl | Vazifasi |
|---|---|
| `test_<guruh>/runners/` | Shu guruhning setup va biznes testlari hamda ularning bog‘liqliklari |
| `test_<guruh>/setup_cases/`, `test_<guruh>/business_cases/` | Guruhga xos qadamlar |
| `setup_cases/` | Bir nechta guruh ishlatadigan tayyorlov |
| `business_cases/purchase_to_return.py` | SCN-029 ning xariddan mijoz qaytarishigacha bo‘lgan biznes qadamlari |
| `helpers/flows/` | Takror ishlatiladigan UI amallari |
| `helpers/preparations/` | Klient/aksiya tayyorlov yordamchilari va resurs readiness |
| `groups.py` | SCN kodi, guruh nomi va ishga tushirish tartibi |
| `helpers/ordering.py` | Testlar tartibi va bog‘liqliklarini tekshirish |
| `helpers/reporting.py`, `helpers/run_overview.py` | Allure taqdimoti |
| `helpers/group_auth.py`, `helpers/auth_recovery.py` | Login va sessiyani tiklash |
| `helpers/models.py` | Test konteksti va ma’lumot modeli |
| `conftest.py` | Fixture va pytest hooklar |
| [helpers/order_fixtures.py](helpers/order_fixtures.py) | Orders va Retry uchun umumiy brauzer va to‘lov fixture’lari |
| [Order Retry](../test_retry/test_orders/test_recovery_runner.py) | Nazoratli uzilishlar uchun alohida `./run_tests.sh retry-orders` buyrug‘i |

Guruhdagi birinchi brauzer testi to‘liq login qiladi. Keyingi test saqlangan sessiya bilan o‘ziga kerakli sahifani ochadi. Masalan, SCN-001 status testida avval klientning «Взаиморасчеты с клиентами» sahifasi ochiladi. Sessiya muddati o‘tsa, test qayta login qilib davom etadi.

Test kimga bog‘liqligi runnerdagi `@pytest.mark.order_requires(...)`da yozilgan.
Kerakli prerequisite o‘tmasa test sabab bilan bajarilmaydi. Mustaqil setup
xatosi boshqa mustaqil setupni to‘xtatmaydi.

Guruhlar bir-birining testcase natijasiga bog‘lanmagan, lekin umumiy API baseline
kerak. Har guruh o‘z ma’lumotini tayyorlaydi. Retry mavjud ID va jurnalni tekshiradi;
yozuvlar avtomatik o‘chirilmaydi.

To‘liq yo‘lko‘rsatkich: [modul runnerlari](../runners/README.md).
