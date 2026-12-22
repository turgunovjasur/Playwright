# Order List View Settings

Order listning table column va widget ko'rinishini boshqaruvchi ikkita setting
formasi.

## Quick Lookup

- Form slug: `order-list-view-settings`
- Table setting URL: `*/biruni/md/biruni/grid_setting?name=table`
- Table heading: `Настройка таблицы: Заказы`
- Widget modal heading: `Настройки виджетов`
- Navigation: order list grid settings menu yoki widget settings ikonka

## Screenshot Paths

- N/A — 2026-07-31 tekshiruvda preference o'zgartirilmadi.

## Known Locators

- Table actions: `Сохранить`, `По умолчанию`, `Закрыть`.
- Table selected list: `#deal_id`; additional field list; search-setting
  checkboxlari.
- Widget save/close: `saveWidgetSettingModal()`,
  `closeWidgetSettingModal()`.
- Widget position: `p.widget_bar_position_config` (`T` yoki `B`).

## Flow And Tests

- Order regressionda `tests/regression/test_orders/helpers/flows/settlement.py::search_order_by_id`
  buyurtma IDsi bo‘yicha qidiradi. `tests/shared/grid_columns.py::grid_columns` yetishmagan
  `ИД заказа` ustunini yoqadi. `tests/shared/list_search.py::search_list_by_field`
  so‘rovdagi filtrni tekshiradi va kerak bo‘lsa ID orqali qidirishni yoqadi.
- SCN-053 da `tests/regression/test_orders/test_editing/business_cases/draft_actions.py::run_order_validation`
  topilgan qatordagi IDni saqlangan buyurtma IDsi bilan solishtiradi.
- Widget settings uchun alohida avtomatlashtirilgan test 2026-07-31 holatida
  topilmadi.

## Business Rules

### Table column setting
Tags: order, list, view-setting, grid, column
Status: live-ui-confirmed
Verified: 2026-07-31
Source: live UI; `tests/smoke/test_life_cycle/flow_order/flow_order_list.py`
- Qayerda: `Настройка таблицы: Заказы`.
- Qoida: default selected fieldlar room, client, staff, order/delivery date,
  currency, amount va status. Qo'shimcha fieldlardan order ID, source,
  contract, payment/price type, warehouse, product, weights, addresses,
  invoice/TTN, marking, consignment, audit va boshqa order atributlari
  tanlanadi. Selected fieldlar remove/reorder qilinadi; default reset mavjud.
- Testda ishlatish: add/remove/reorder/default/save/close, reload va yangi login
  persistence, shuningdek search-setting checkboxlarining grid qidiruviga
  ta'sirini tekshir.

### Widget setting
Tags: order, list, view-setting, widget, status, payment-type
Status: live-ui-confirmed
Verified: 2026-07-31
Source: live UI
- Qayerda: `Настройки виджетов` modal.
- Qoida: widget bar yuqori/pastga joylanadi; total orders, gross/net weight,
  liters, all-deals, status va payment-type widgetlari yoqib/o'chiriladi.
  All-deals/status/payment-type guruhlarida quantity va amount child toggles
  mavjud.
- Testda ishlatish: parent-child dependency, quantity/amount kombinatsiyalari,
  position, save/close va reload/login persistence'ni tekshir.

## Known Issues

- Table settings va widget settings alohida persistence mexanizmlaridir;
  bitta formadagi save ikkinchisiga ta'sir qilmasligi kerak.
- Setting testlari shared user preference'ni o'zgartiradi; parallel run uchun
  alohida user yoki teardown/default restore talab qilinadi.

### Table setting uchun umumiy BasePage helper

Tags: order, grid-setting, helper, locator, base-page
Status: code-confirmed
Verified: 2026-08-27
Source: `utils/base_pages/base_page.py`; `utils/base_pages/angular_base_page.py`; `tests/smoke/test_life_cycle/flow_order/flow_order_list.py`

- `BasePage.grid_setting(menu_name, field_name, search_name=None)` form-specific
  `#deal_id` locatorisiz `Дополнительные поля`dan ustun qo'shadi va ixtiyoriy
  `Настройки поиска` checkboxini yoqadi.
- Helper oldindan yoqilgan field/searchni qayta o'zgartirmaydi, saqlagach listga
  qaytadi va `grid_cell` uchun ustun indeksini beradi.
- Order wrapper tarixiy `colum_name` parametrini consumer compatibility uchun
  saqlaydi, lekin ichkarida umumiy BasePage helperini chaqiradi.
