# Joriy Order testlari

[Order runneri](run.py) butun Order moduli, biznes guruhi yoki bitta SCNni ishga tushiradi. Har bir SCN runnerida avval shu ssenariyning setup testlari, keyin biznes testlari turadi.

| Allure guruhi | Papka | SCN |
|---|---|---|
| Order + aksiya | [test_promotions/](test_promotions/) | SCN-002, SCN-004, SCN-012, SCN-017, SCN-028 |
| Order + limit | [test_limits/](test_limits/) | SCN-006, SCN-010 |
| Order + chegirma | [test_discounts/](test_discounts/) | SCN-009, SCN-021, SCN-022, SCN-026 |
| Order + to‘lov va qarz | [test_payments/](test_payments/) | SCN-003, SCN-008, SCN-013, SCN-014, SCN-018 |
| Order + statuslar | [test_statuses/](test_statuses/) | SCN-001, SCN-019, SCN-025 |
| Order + ombor va rezerv | [test_stock/](test_stock/) | SCN-005, SCN-011 |
| Order + narx | [test_prices/](test_prices/) | SCN-016, SCN-020 |
| Order + tahrirlash va tarix | [test_editing/](test_editing/) | SCN-023, SCN-024 |
| Order + qaytarish | [test_returns/](test_returns/) | SCN-007 |
| Order + eksport | [test_export/](test_export/) | SCN-027 |
| Xariddan qaytarishgacha | [Order runneri](runners/test_purchase_to_return_runner.py) | SCN-029 |

Masalan, aksiya guruhini `python tests/regression/test_orders/run.py --category promotions` tanlaydi. `--group S2-F4` yoki `--group SCN-017` Excel va bonus ssenariysini bajaradi. Allure uni **S2 · Order + aksiya → S2-F4 · Excel importidan keyin bonus aksiyasi** ostida ko‘rsatadi.

[Har bir SCN uchun runner va testlar soni](runners/README.md)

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
| `verification/` | Nazoratli uzilishlar runneri; asosiy suite tarkibiga kirmaydi |

Guruhdagi birinchi brauzer testi to‘liq login qiladi. Keyingi test saqlangan sessiya bilan o‘ziga kerakli sahifani ochadi. Masalan, SCN-001 status testida avval klientning «Взаиморасчеты с клиентами» sahifasi ochiladi. Sessiya muddati o‘tsa, test qayta login qilib davom etadi.

Test kimga bog‘liqligi runnerdagi `@pytest.mark.order_requires(...)`da yozilgan.
Kerakli prerequisite o‘tmasa test sabab bilan bajarilmaydi. Mustaqil setup
xatosi boshqa mustaqil setupni to‘xtatmaydi.

Guruhlar bir-birining testcase natijasiga bog‘lanmagan, lekin umumiy API baseline
kerak. Har guruh o‘z ma’lumotini tayyorlaydi. Retry mavjud ID va jurnalni tekshiradi;
yozuvlar avtomatik o‘chirilmaydi.

To‘liq yo‘lko‘rsatkich: [regression README](../README.md).
