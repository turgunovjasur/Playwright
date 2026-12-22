# Orders

## Mundarija

- [Order navigation](#order-navigation)
- [Mavjud order flowlar](#mavjud-order-flowlar)
- [Ombor harakati va xariddan sotuvgacha foydalanuvchi yo‘llari](#ombor-harakati-va-xariddan-sotuvgacha-foydalanuvchi-yollari)
- [Order settlement scenario coverage](#order-settlement-scenario-coverage)
- [Order Beta uchun Telegramdan olingan 23 ta test holati](order-beta-telegram-scenarios.md)
- [Order flow chegarasi](#order-flow-chegarasi--target-architecture)
- [Minimal setup entitylar](#minimal-order-setup-entitylar)
- [Contract limit](#contract-limit-order-case)
- [Payment type](#contract--payment-type-order-case)
- [Consignment](#consignment-order-case)
- [Order list reports](#order-list-накладные-reports)
- [Custom report template](#custom-invoice-report-template)

## Qidiruv Kalitlari

Qidiruv kalitlari: order, order-add, order-list, order-view, product, payment-type, contract-limit

### Order Navigation
Tags: order, navigation
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/helpers/flows/order.py::open_new_order`, `tests/regression/test_orders/helpers/flows/mixed_units.py::open_saved`, `tests/regression/test_orders/test_payments/business_cases/client_offset.py::run_create_order`
- Qayerda: `Продажа > Заказы`.
- URLlar:
  - list: `*/order_list`
  - add: `*/order+add`
  - view: `*/order_view`
- Testda ishlatish: list heading `Заказы`, add content `Заказ (создание)`, view content `Заказ / Просмотр`.

<a id="ombor-harakati-va-xariddan-sotuvgacha-foydalanuvchi-yollari"></a>

### Ombor harakati va xariddan sotuvgacha foydalanuvchi yo‘llari
Tags: order, purchase, stock, inventory, transfer, settlement
Status: user-reported
Verified: pending
Source: user — 2026-11-27, ombor harakati va real foydalanuvchilarning xariddan sotuvgacha yo‘llari

- Ombor qoldig‘i o‘zgarishi mumkin bo‘lgan oltita forma — `Ввод начальных остатков ТМЦ`, `Закупки`, `Инвентаризации`, `Списания`, `Внутренние перемещения` va `Межорг. перемещения`. Ssenariyni tuzishda qaysi hujjat va qaysi bosqichda qaysi ombor qoldig‘i o‘zgarishini aniqlash kerak.
- Asosiy foydalanuvchi yo‘li — `Запросы на закупку → Заказы на закупку → Закупки → Поступления ТМЦ на склад → Заказы → Взаиморасчеты с клиентами`.
- Xarid va ombor tomonida `Дополнительные расходы`, `Возвраты поставщику`, `Списания`, `Инвентаризации` va `Взаиморасчеты с поставщиками` qatnashadigan variantlar bor. Sotuv tomonida `Заявки на заказ` va `Возвраты` orqali o‘tiladigan yo‘llar ham bor.
- Testlarni real vaziyat bo‘yicha ajratish kerak. Har bir yo‘l uchun boshlang‘ich qoldiq, hujjatlar orasidagi bog‘lanish va kutilgan ombor yoki hisob-kitob natijasi ko‘rsatiladi. Bitta yo‘ldan o‘tgan test boshqa variantlarga qamrov bermaydi.

### Mavjud Order Flowlar
Tags: order, flow
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/helpers/flows/order.py`, `tests/regression/test_orders/helpers/flows/settlement.py`, `tests/shared/navigation.py::open_form_from_list`, `tests/regression/test_orders/test_payments/business_cases/client_offset.py::run_create_order`

- [SCN-059](order-settlement-scenarios.md#scn-059-hisob-kitob-oqimi)dagi buyurtma va to‘lov bir mijozga tegishli. To‘rtta test holatni guruhning `workflow_order` obyekti orqali uzatadi.
- [Order regression](../../../tests/regression/test_orders/helpers/flows/order.py)da `open_new_order(page)` ro‘yxatga o‘tadi va [open_form_from_list](../../../tests/shared/navigation.py) orqali formani ochadi. Mijozni `select_order_client`, mahsulotni `select_order_product` tanlaydi.
- `save_order_by_reference` buyurtmani saqlab, TTN bo‘yicha topadi. `reopen_order_goods` tahrirlash uchun mahsulotlar bosqichini ochadi.
- [settlement.py](../../../tests/regression/test_orders/helpers/flows/settlement.py)dagi `search_order_by_id` joriy ro‘yxatda ID bo‘yicha qidiradi. `change_order_status` statusni o‘zgartirib, saqlangan qiymatni kartada tekshiradi.

### Order Settlement Scenario Coverage
Tags: order, settlement, coverage, test-plan
Status: user-reported
Verified: 2026-07-31
Source: user
- Qayerda: order yopish, client payment va o'zaro hisob-kitob test rejalari.
- Qoida: bajarilgan, qisman bajarilgan va yozilmagan ssenariylarning joriy
  registri [order-settlement-scenarios.md](order-settlement-scenarios.md)da
  yuritiladi.
- Testda ishlatish: yangi order/settlement testi yozishdan oldin scenario ID
  tanla, live run natijasidan keyin coverage statusi va test pathini yangila.

### Order flow chegarasi — target architecture
Tags: order, flow, group, base-page, refactor
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/test_payments/business_cases/client_offset.py::run_create_order`, `tests/regression/test_orders/test_imports/business_cases/order_date_import.py::run_order_date_import`, [flow ajratish mezonlari](../../write-test/references/project-rules.md#flow-admission-gate)

- [Umumiy amallar](#mavjud-order-flowlar) navigatsiya va takroriy UI qadamlarini bajaradi. Mahsulot, miqdor, to‘lov turi, kutilgan summa va statusni ssenariyning o‘zi belgilaydi.
- SCN-059 avtomatik to‘lgan maydonlarni va yakuniy summani tekshiradi. SCN-043 importdan keyin har bir buyurtmaning IDsi, sanalari, miqdori va summasini tekshiradi.
- Yangi testda biznes tekshiruvlari va `save_data` hamda `load_data` chaqiruvlarini testning o‘zida saqlang. UI amallari uchun [mavjud page-object metodlarini](ui-patterns.md#page-object-tanlash) ishlating.

### Minimal Order Setup Entitylar
Tags: order, setup
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/smoke/test_setup/test_18_product.py`; `tests/smoke/test_setup/test_19_product_usa.py`; `tests/smoke/test_setup/test_23_init_balance.py`; `tests/regression/test_orders/test_payments/business_cases/client_offset.py::run_create_order`
- Client: `natural_client-pw{code}`
- Room: `room-pw{code}`
- Robot: `robot-pw{code}`
- Products:
  - `product-pw{code}` — `Price Type UZB-pw{code}`, 7000 UZS
  - `product-usa-pw{code}` — `Price Type USA-pw{code}`, 1 USD
- Stock: Setup 23-qadam har ikkala productga 100 donadan boshlang'ich qoldiq
  o‘tkazishni ko‘zlaydi.
- SCN-059 o‘z mahsulotini tayyorlaydi, `Наличные деньги`ni tanlaydi va buyurtmaning boshlang‘ich statusi `Новый` ekanini tekshiradi.

### Order currency va price type mosligi
Tags: order, currency, price-type, mobile, validation
Status: trace-confirmed
Verified: 2026-08-28
Source: `test-results/logs/tests_smoke_test_groups_test_visit_grup_test_02_mobile_visit_with_order.py__test_mobile_visit_with_order_20260828_091633.log`; successful dedicated leaf run
- Qoida: order `currency_id` qiymati item `price_type_id` valyutasi bilan mos
  bo'lishi shart. USD `currency_id` bilan UZS price type yuborilsa server
  `A02-16-011` (`Валюты заказа и тип цены разные`) bilan rad etadi.
- Testda ishlatish: `product-pw{code}` + `price_type_id_uzb` kombinatsiyasida
  `currency_id_uzb` ishlatiladi.

### Contract Limit Order Case
Eski Group A’dagi limit summalari va validatsiya matni [contract reference](contracts.md#contract-sum-limit) orqali topiladi.

### Contract + Payment Type Order Case
To‘lov turining auto-fill va manual almashtirish case’i [contract reference](contracts.md#contract--payment-type)da.

### SCN-053 · USD qoralamasini tahrirlash
Tags: order, edit, status
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/test_editing/business_cases/draft_actions.py::run_edit_metadata`

- ORD-01 o‘z draft orderini yaratadi, saqlangan ID orqali editni ochadi,
  miqdor, TTN va izohni almashtiradi. Qayta ochishda shu ID, uch dona va
  300 USD tekshiriladi. `Новый` bilan saqlash boshqa, eski A-group case’i edi:
  [A va B guruhlarining arxivdagi tekshiruvlari](history.md#order-va-contract-testlarining-eski-qamrovi).

### Consignment Order Case
Konsignatsiya kartasi va uning fieldlari [order-add dossierida](forms/order-add.md). Oldingi B-group 30 kunlik limitni qanday tekshirgani — [A va B guruhlarining arxivdagi tekshiruvlari](history.md#order-va-contract-testlarining-eski-qamrovi).

### Order list view tugmasi
Tags: order, order-list, view, locator
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/shared/navigation.py`, `tests/regression/test_orders/test_payments/business_cases/client_offset.py::run_create_order`, `tests/regression/test_orders/test_imports/business_cases/order_date_import.py::run_order_date_import`

- SCN-059 va SCN-043 [ORDER_VIEW_BUTTON_NAME](../../../tests/shared/navigation.py) orqali `Просмотр` va `Просмотреть` nomlarini qabul qiladi.
- SCN-059 saqlangan buyurtmani TTN bo‘yicha topib, IDni tekshiradi. SCN-043 da mijozning ikkita qatori bor. Test kerakli qatorni summa bo‘yicha ajratadi, sanani tekshiradi va tugmani shu qator yonidagi amallar panelidan qidiradi. Ochilgan kartadagi ID importdagi IDga mos kelishi kerak.

### Consignment Edit And Split Case
B-group tarixiy case’i ikki sana bo‘yicha ajratilgan summalarni tekshirgan. Fixture, chegara va view assertionlari — [A va B guruhlarining arxivdagi tekshiruvlari](history.md#order-va-contract-testlarining-eski-qamrovi).

### Product Chiqmasa
Tags: order, product, balance, booking, setup
Status: code-confirmed
Verified: 2026-11-16
Source: `tests/regression/test_orders/test_stock/business_cases/cancel_reserve.py::run_cancel_reserve`; `tests/smoke/test_setup/test_23_init_balance.py::run_init_balance`

- Diagnostikada shu mahsulot va ombor uchun mavjud hamda bronlangan miqdorni
  tekshir. Stock regression case yangi order miqdorini baseline bilan
  solishtiradi va aynan o‘zi yaratgan order bekor qilingach zaxirani qayta o‘qiydi.
- Setup oqimida UZS va USD mahsulotlariga kirim beruvchi testcase — `test_23_init_balance`.
  Mahsulot ko‘rinmayotganining aniq sababini qoldiq va order dalili bilan ajrat.

### Order ID
Tags: order, view, data-store
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/helpers/flows/mixed_units.py::open_saved`; `tests/regression/test_orders/test_editing/business_cases/draft_actions.py::run_edit_metadata`
- `open_saved` buyurtmani `deal_id` orqali ochadi. `form_view` orqali `ИД заказа`,
  TTN, mijoz va statusni tekshiradi. ORD-01 tahrirdan keyin ham shu IDni kutadi.

### Order viewda buyurtma sanasi vaqtni ko'rsatmaydi
Tags: order, add, view, date
Status: trace-confirmed
Verified: 2026-07-31
Source: 2026-07-31 dagi buyurtma yaratish va kartani ochish arxiv trace’i (Git `54f4718a`, ushbu bo‘lim)
- Qayerda: order add final summary va saqlangandan keyingi `order_view`.
- Qoida: add/final formadagi `Дата заказа` `DD.MM.YYYY HH:mm`, order viewdagi
  shu label esa faqat `DD.MM.YYYY` ko'rinishida chiqadi.
- Testda ishlatish: add/finalda to'liq `deal_time`ni, viewda esa uning sana
  qismini tekshir; viewdan vaqtni talab qilma.

### Order List Накладные Reports
Tags: order, invoice, report, locator
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/test_export/business_cases/invoice_four.py::run_invoice_four`

- SCN-056 (ORD-17) buyurtmani ID bo‘yicha tanlaydi va `Накладная № 4 (2012)`
  HTML hisobotini ochadi. TTN, mahsulot, miqdor, narx va jami summani tekshiradi.
  Eski B-group’dagi popup/download variantlari [arxivda](history.md#order-va-contract-testlarining-eski-qamrovi) saqlangan.

### Custom Invoice Report Template
Tags: order, invoice, report-template, admin
Status: live-ui-confirmed
Verified: 2026-07-21
Source: live UI on `smartup.online` and `app3.greenwhite.uz/xtrade`; historical Group B implementation removed 2026-07-31
- Navigation: `Главное -> Шаблоны накладных`; URL pattern `anor/mr/template_list`.
- Mavjud admin login bilan `Шаблоны накладных` sahifasida `Накладная (заказ)` uchun `Test_invoice_report-{code}` nomli custom invoice report template yaratiladi.
- Precondition: `docs/archive/test_invoice_report.xlsx` repo ichida mavjud bo'lishi kerak; shu Excel fayl template sifatida upload qilinadi.
- Role: template `Админ` rolega attach qilinadi; attachdan oldin shu role uchun detach/no-op qadam bajarilishi mumkin.
- Davomiy tekshiruv: role oynasi yopilgandan keyin admin profildan chiqiladi, `user-pw{code}@<company>` bilan login qilinadi; `Продажа > Заказы` / `order_list`da testcase yaratgan draft order row bosilganda yangi `Счёт-фактуры` buttoni chiqadi. Shu button bosilganda `Test_invoice_report-{code}` optioni ko'rinishi tekshiriladi.
- **е/ё (MUHIM locator nuancei, 2026-06-21):** Order-row buttoni `Счёт-фактуры` deb **`ё`** (U+0451) bilan yoziladi, B-03 report nomlari (`Счет-фактура с НДС`) esa oddiy `е` bilan. `re.IGNORECASE` `е`/`ё` ni tenglashtirmaydi — button regex `r"Сч[её]т-?фактуры"` bo'lishi shart. `r"Счет-?фактуры"` (faqat `е`) button ko'rinib turib ham topa olmay 120s timeout beradi.
- **MUHIM (download emas, viewer):** `Счет-фактуры` custom xlsx template optioni bosilganda **fayl download BO'LMAYDI**. Yangi popup ochilib report endpoint `b/anor/rep/mdeal/order_report:run?...&invoice_view_kind=O&...` ga ketadi (`invoice_view_kind=O` = "Open in **O**nlyOffice"). Bu endpoint `Content-Type: text/html` (SPA shell) qaytaradi, `Content-Disposition: attachment` yo'q; so'ng popup ichiga `office.smartup.online/web-apps/apps/spreadsheeteditor/main/index.html` (OnlyOffice 8.0.x Spreadsheet Editor) iframe yuklanib, xlsx report **brauzerda ko'rsatiladi**.
- Testda tekshirish: `page.context.expect_page()` bilan popup ushlanadi, so'ng `report_page.frames` ichidan URL'i `office.smartup.online` + `spreadsheeteditor` bo'lgan iframe kutiladi. `expect_download` ISHLATILMAYDI — u headless CI da 180s timeout bilan `AssertionError: ... download boshlanmadi` beradi (eski xato). Solishtirish: bu report viewer'da ochiladi, `Экспортировать заказ` esa haqiqiy `attachment` download (B-03, `expect_download` mos).
- CI vs Mac: OnlyOffice editor headless CI da ham yuklanadi (api.js, app.js, Editor.bin), shuning uchun frame-darajadagi tekshiruv ikkala muhitda ham o'tadi; canvas piksellariga bog'lanish shart emas (headless render quirklari).
- **SERVER FARQI HAL QILINDI (2026-06-16):** xtrade'ga OnlyOffice document server o'rnatildi, endi **`app3.greenwhite.uz/xtrade`** ham **`smartup.online`** kabi OnlyOffice editor viewer'da ochadi (download emas). Ikkala serverda B-04 bir xil ishlaydi: `_open_custom_report_in_editor_and_assert` to'liq ishlatiladi, vaqtinchalik host-skip (`XTRADE_ONLYOFFICE_SKIP_HOST`, `if XTRADE_ONLYOFFICE_SKIP_HOST in page.url`) olib tashlandi.
