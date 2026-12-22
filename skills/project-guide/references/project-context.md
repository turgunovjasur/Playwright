# Project Context

Bu fayl repo bo'ylab ishlatiladigan, secret bo'lmagan joriy loyiha kontekstini
saqlaydi. Batafsil test topology va runtime qoidalari tegishli owner
reference'larda qoladi.

## Framework Va Yo'llar

Status: code-confirmed
Verified: 2026-12-22
Source: `scripts/run_tests.py::TARGETS`, `tests/regression/groups.py`, `tests/regression/run.py`, `tests/test_action/`, `tests/test_suppliers/`

Python, Playwright va pytest ishlatiladi. Avval so‘ralgan oqimni aniqlang.

| Oqim | Qayerdan boshlash kerak |
|---|---|
| API tayyorlovi | [API setup runner](../../../tests/api/setup/test_0_setup_runner.py). B filialini va qabul qiluvchi foydalanuvchini 25-qadam tayyorlaydi. |
| Order va Purchase regression | [Umumiy runner](../../../tests/regression/run.py) va [guruhlar](../../../tests/regression/groups.py). Har modul o‘z `groups.py` faylida kod, bo‘lim va runner yo‘lini belgilaydi. |
| UI Smoke va Forms | [UI setup](../../../tests/smoke/test_setup/test_0_setup_runner.py), [targetlar](../../../scripts/run_tests.py) va [bog‘liqliklar](../../smartup-guide/references/smoke-runner.md#runner-qoidasi). |
| Alohida UI testlari | [Aksiyalar](../../../tests/test_action/) (5 ta) va [yetkazib beruvchilar](../../../tests/test_suppliers/) (1 ta) papkalarini pytest orqali alohida ishga tushiring. Smoke va regression runnerlari bu testlarni chaqirmaydi. |

Buyruqlar va natija fayllari [run-smoke](../../run-smoke/SKILL.md)da.
Qamrov rejalari uchun [yo‘l xaritasi](autotest-roadmap.md)ga qarang.

## Flow Va Page-object Joylashuvi

Status: code-confirmed
Verified: 2026-12-22
Source: `tests/shared/authorization.py`, `tests/shared/config.py`, `tests/smoke/flows/flow_authorization.py`, `tests/test_action/flow_action/flow_action.py`, `tests/regression/test_purchases/setup_cases/supplier.py::run_prepare_supplier`

- Login va konfiguratsiya `tests/shared/authorization.py` va `tests/shared/config.py`da.
  Smoke’dagi `flow_authorization.py` va `smoke_config.py` eski importlarni qo‘llaydi.
- Setup UI flowlari: `tests/smoke/test_setup/flow_setup/`.
- [Order regression yordamchilari](../../../tests/regression/test_orders/helpers/flows/) buyurtma yaratish, qidirish va statusni o‘zgartirishni boshqaradi. Ro‘yxatdan formaga o‘tish uchun umumiy navigatsiya [navigation.py](../../../tests/shared/navigation.py)da. [Order amallari](../../smartup-guide/references/orders.md#mavjud-order-flowlar).
- Visit API, authorization va navigatsiya: `tests/smoke/test_groups/test_visit_grup/flow_visit/`.
- Report helperlari: `tests/smoke/test_groups/test_report_grup/flow_report/`.
- Aksiya formasining umumiy amallari `tests/test_action/flow_action/`da.
- Supplier testi va Purchase regression `tests/test_suppliers/flow_supplier/creation.py::fill_new_supplier` funksiyasini ishlatadi.
- Page-objectlar: `utils/base_pages/`; `BasePage` legacy, `AngularBasePage` A2,
  `AutoBasePage` esa URL asosida mos implementationni tanlaydi.
- Har bir concrete faylning current importi consumer kodidan tekshiriladi;
  eski root-level page-object va global domain flow yo'llari ishlatilmaydi.

## Runtime Konteksti

[UI kodi va saqlangan ma’lumotlar](../../smartup-guide/references/testing-debug.md#code-fixture)
hamda [kompaniya va login rejimi](../../smartup-guide/references/testing-debug.md#company-mode-va-birinchi-authorization)
UI setupga tegishli. Regression uchun [API tayyorlovi](../../run-smoke/SKILL.md#api-setup-va-regression) natijasini tekshiring.
