# Цены / Narx turi (Price Type) — yaratish

Price type = **Цена** / narx turi. Setup smoke testda ikkita sotuv narxi
yaratiladi va `room-pw{code}` ga biriktiriladi:

| Nomi | Kod | Valyuta | Downstream |
|---|---|---|---|
| `Price Type UZB-pw{code}` | `c_p_t_uzb_pw{code}` | `Узбекский сум` | `product-pw{code}` — 7000 UZS |
| `Price Type USA-pw{code}` | `c_p_t_usa_pw{code}` | `Доллар США` | `product-usa-pw{code}` — 1 USD |

## Mundarija

- [Quick Lookup](#quick-lookup)
- [Screenshot Paths](#screenshot-paths)
- [Known Locators](#known-locators)
- [Flow And Tests](#flow-and-tests)
- [Business Rules](#business-rules)
- [Known Issues](#known-issues)
- [Navigatsiya](#navigatsiya)
- [A2 grid setting](#a2-grid-setting)
- [Forma maydonlari](#forma-maydonlari)
- [Label Helper Mapping](#label-helper-mapping)
- [NPS Survey modali](#nps-survey-modali)
- [Saqlash](#saqlash)
- [Room bilan munosabat](#room-bilan-munosabat)
- [Test](#test)
- [USA price type downstream](#2026-07-30--usa-price-type-downstream-ishlatildi)

## Quick Lookup

### Navigatsiya

- Menyu: **Справочники → Цены**, list `anor/mkr/price_type_list`.
- Ro'yxat heading: `Цены`
- Yaratish heading: `Цена (создание)`

## A2 Grid Setting

Tags: price-type, a2, grid-setting, column, search
Status: live-ui-confirmed
Verified: 2026-08-27
Source: live UI; `https://kernel.greenwhite.uz/anor/mkr/price_type_list`;
`utils/base_pages/angular_base_page.py`

- A2 list `smt-data-table` ishlatadi; actions menyusi
  `smt-button-group-item[smtvalue="menu"]` ichidagi button bilan ochiladi.
- Menu actionlari `menuitem`: `Сортировка`, `Настройка таблицы`,
  `Настройки поиска`, `Скачать в Excel`.
- `Настройка таблицы` route emas, `Настройки таблицы` dialogini ochadi.
  Dialog sectionlari `Активные поля` va `Неактивные поля`; ID fieldining live
  nomi `table.id`. Inactive field button bosilganda active listga o'tadi va
  `Сохранить` bilan saqlanadi.
- `Настройки поиска` alohida dialog; `table.id` checkboxi yoqilib
  `Подтвердить` bilan saqlanadi.
- Legacy `Дополнительные поля` / `Настройки поиска` Biruni formasi va uning
  `.gs-main-list` / `.gs-extra-list` locatorlari A2 uchun ishlatilmaydi.

## Known Locators

### Forma maydonlari

| Maydon | Locator | Qiymat |
|---|---|---|
| Код | `#anor183-input-text-code` textbox | `c_p_t_uzb_pw{code}` yoki `c_p_t_usa_pw{code}` |
| Название | `#anor183-input-text-name` textbox | `Price Type UZB-pw{code}` yoki `Price Type USA-pw{code}` |
| Рабочие зоны | `b-input.filter("Выбранных").get_by_placeholder("Поиск")` → `room-pw{code}` → Escape | `room-pw{code}` |
| Валюта | `BasePage.b_input(label="Валюта", ...)` | UZB uchun `Узбекский сум`, USA uchun `Доллар США` |

Room tanlanganidan keyin **"Цена продажи"** avtomatik tanlangan bo'lishi kerak. Live trace
(2026-07-13): `input[name="price_type_kind"][value="S"]` (`Цена продажи`) `checked=true`,
`value="P"` (`Цена закупки`) esa `checked=false`. Tekshiruv:
`BasePage(page).radio("Цена продажи", expect_checked=True)`. Faqat matn ko'rinishini
tekshirish yoki umumiy `BasePage.text("Цена продажи")` false-positive berishi mumkin.

## Label Helper Mapping

Tags: price-type, locator, helper
Status: code-confirmed
Verified: 2026-11-16
Source: `tests/smoke/test_setup/test_13_price_type_uzb.py:40`; `tests/smoke/test_setup/test_14_price_type_usa.py`
- Setup `Код` va `Название`ni nomlangan inputlar orqali to‘ldiradi. `Рабочие зоны` uchun `multiselect`, `Валюта` uchun `b_input`, `Цена продажи` uchun `radio(expect_checked=True)` ishlatiladi.
- Legacy add formaning label auditiga tegishli rasm [Screenshot Paths](#screenshot-paths)da.

## Known Issues

### NPS Survey modali

Tags: nps, modal, timeout
Status: code-confirmed
Verified: 2026-12-12
Source: [NPS helperi](../../../../tests/shared/nps_survey.py), [UZS setup](../../../../tests/smoke/test_setup/test_13_price_type_uzb.py) va [USD setup](../../../../tests/smoke/test_setup/test_14_price_type_usa.py).

UZS va USD setup testlari `handle_nps_survey(page, action="submit_10")` orqali
ixtiyoriy modalni kutadi. Modal kutish vaqtida ochilmasa, setup davom etadi.
Ochilsa, helper 10 ballni tanlaydi, javobni yuboradi va oyna yopilganini
tekshiradi. Shu amallardan biri muvaffaqiyatsiz bo‘lsa, test xato beradi.
Regressiyada shu helperning `action="close"` rejimi modal paydo bo‘lganda uni yopadi.

## Saqlash

`base.click(name="Сохранить", exact=True)` →
`base.expect_page(heading="Цены")`; Biruni confirm yo'q va `expect_page`
loader overlay yo'qolishini ham kutadi.

Natijada ikkala price type ham alohida qidirilib, gridda tekshiriladi.

- `price_type_name_UZB` → `Price Type UZB-pw{code}`
- `price_type_name_USA` → `Price Type USA-pw{code}`

### View URLdan price type IDni olish

Tags: price-type, view, id, data-store
Status: live-ui-confirmed
Verified: 2026-08-27
Source: live UI; `tests/smoke/test_setup/test_13_price_type_uzb.py`;
`tests/smoke/test_setup/test_14_price_type_usa.py`

- Price type view headingi `Цена (просмотр)`, URL patterni
  `anor/mkr/price_type_view?price_type_id=<id>`.
- Setup testlar view ochilgach IDni musbat integer sifatida tekshiradi va
  `price_type_id_uzb` yoki `price_type_id_usa` kaliti bilan saqlaydi.

## Business Rules

### Room bilan munosabat

UZB va USA price type'lar yaratish formasidagi `Рабочие зоны` orqali
`room-pw{code}` ga ulanadi (room formasidagi "Выбранных" rooms, room
prikreplenie "Тип цены" tabidan farqli).

Room prikreplenie "Тип цены" tabida esa `Акция` narx turi ulanadi — bu boshqa. Qarang: [room.md](room.md), [action.md](action.md).

## Flow And Tests

### Test

- `tests/smoke/test_setup/test_13_price_type_uzb.py` →
  `run_price_type_uzb(page, code, logger)`; setup zanjiridagi optional
  NPS Survey modalini shu run birinchi qadamda qayta ishlaydi.
- `tests/smoke/test_setup/test_14_price_type_usa.py` →
  `run_price_type_usa(page, code)`.
- Setup 15-qadam `run_currency` bilan bugungi USD kursini 10000 qilib saqlaydi.
- UZB, USA va Currency setup runnerda uchta alohida pytest case sifatida collect qilinadi.

## 2026-07-30 — USA price type downstream ishlatildi

Tags: price-type, usd, product, setup
Status: live-ui-confirmed
Verified: 2026-07-30
Source: `tests/smoke/test_setup/test_0_setup_runner.py`; `smartup.online` headless
Setup run `20 passed, 1 deselected`

- `Price Type USA-pw{code}` faqat yaratilmaydi: USD product setup qadamidagi
  `product-usa-pw{code}` narxi aynan shu row orqali `1 USD` qilib qo'yiladi.

## Screenshot Paths

[Legacy narx turini yaratish formasi](screenshots/price-type/price-type__add-default__desktop-mcp-20260626.png).
