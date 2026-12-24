# Project Context

Bu fayl repo bo'ylab ishlatiladigan, secret bo'lmagan joriy loyiha kontekstini
saqlaydi. Batafsil test topology va runtime qoidalari tegishli owner
reference'larda qoladi.

## Framework Va Yo'llar

Status: code-confirmed
Verified: 2026-12-24
Source: `scripts/run_tests.py::TARGETS`, `tests/runners/groups.py`, `tests/runners/module_cli.py`, `tests/test_action/`, `tests/test_suppliers/`, `tests/test_retry/test_orders/`

Python, Playwright va pytest ishlatiladi. Avval so‘ralgan oqimni aniqlang.

| Oqim | Qayerdan boshlash kerak |
|---|---|
| Universal runner | [run_config.toml](../../../run_config.toml), [tanlash tartibi](../../run-tests/SKILL.md#universal-runner) va [reja](../../../scripts/runner/run_plan.py) |
| API tayyorlovi | [API setup runner](../../../tests/api/setup/test_0_setup_runner.py). B filialini va qabul qiluvchi foydalanuvchini 25-qadam tayyorlaydi. |
| Order va Purchase | [Order](../../../tests/test_orders/run.py), [Purchase](../../../tests/test_purchases/run.py) va [guruhlar](../../../tests/runners/groups.py). Har modul o‘z `groups.py` faylida kod, bo‘lim va runner yo‘lini belgilaydi. |
| Order Retry | [SCN-015](../../../tests/test_retry/test_orders/test_recovery_runner.py) va [umumiy Order fixture’lari](../../../tests/test_orders/helpers/order_fixtures.py). [Alohida ijro](../../run-tests/SKILL.md#order-retry). |
| UI modullari | [UI setup](../../../tests/test_setup/test_0_setup_runner.py), [Visit](../../../tests/test_visit/), [Reports](../../../tests/test_reports/), [Forms](../../../tests/test_forms/) va [bog‘liqliklar](../../smartup-guide/references/module-runners.md#runner-qoidasi). |
| Alohida UI testlari | [Aksiyalar](../../../tests/test_action/) va [yetkazib beruvchilar](../../../tests/test_suppliers/) uchun `action` yoki `suppliers`. |

Buyruqlar va natija fayllari [run-tests](../../run-tests/SKILL.md)da.
Qamrov rejalari uchun [yo‘l xaritasi](autotest-roadmap.md)ga qarang.

## Flow Va Page-object Joylashuvi

Status: code-confirmed
Verified: 2026-12-22
Source: `tests/shared/authorization.py`, `tests/shared/config.py`, `tests/test_action/flow_action/flow_action.py`, `tests/test_purchases/setup_cases/supplier.py::run_prepare_supplier`

- Login va konfiguratsiya `tests/shared/authorization.py` va `tests/shared/config.py`da.
- Setup UI flowlari: `tests/test_setup/flow_setup/`.
- [Order yordamchilari](../../../tests/test_orders/helpers/flows/) buyurtma yaratish, qidirish va statusni o‘zgartirishni boshqaradi. Ro‘yxatdan formaga o‘tish uchun umumiy navigatsiya [navigation.py](../../../tests/shared/navigation.py)da. [Order amallari](../../smartup-guide/references/orders.md#mavjud-order-flowlar).
- Visit API, authorization va navigatsiya: `tests/test_visit/flow_visit/`.
- Report helperlari: `tests/test_reports/flow_report/`.
- Aksiya formasining umumiy amallari `tests/test_action/flow_action/`da.
- Supplier testi va Purchase `tests/test_suppliers/flow_supplier/creation.py::fill_new_supplier` funksiyasini ishlatadi.
- Page-objectlar: `utils/base_pages/`; `BasePage` legacy, `AngularBasePage` A2,
  `AutoBasePage` esa URL asosida mos implementationni tanlaydi.
- Har bir concrete faylning current importi consumer kodidan tekshiriladi;
  eski root-level page-object va global domain flow yo'llari ishlatilmaydi.

## Runtime Konteksti

[UI kodi va saqlangan ma’lumotlar](../../smartup-guide/references/testing-debug.md#code-fixture)
hamda [kompaniya va login rejimi](../../smartup-guide/references/testing-debug.md#company-mode-va-birinchi-authorization)
UI setupga tegishli. [Universal runner](../../run-tests/SKILL.md#universal-runner) tanlangan Setup natijasini ishlatadi.
Alohida Order va Purchase uchun [API tayyorlovi](../../run-tests/SKILL.md#api-setup-va-modullar) natijasini tekshiring.
