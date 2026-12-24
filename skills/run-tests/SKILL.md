---
name: run-tests
description: Use when Smartup run_config.toml rejasi, API yoki UI setup, Order, Order Retry, Purchase, Visit, Reports, Forms, Action, Suppliers yoki pytest testini ishga tushirish, natija, log, trace va Allure hisobotini o‘qish so‘ralsa.
---

# Smartup testlarini ishga tushirish va natijani o‘qish

Test yoki collection uchun [loyiha ruxsat qoidasiga](../project-guide/SKILL.md#governance)
amal qil. Faqat natija so‘ralsa, mavjud fayllarni o‘qi. Foydalanuvchi tanlagan
guruh, fayl yoki test chegarasini saqla. Lokal ijro uchun CI jadvalini o‘zgartirma.

## Universal runner

Status: code-confirmed
Verified: 2026-12-24
Source: [run_config.toml](../../run_config.toml), [Setup va ijro sozlamalari](../../scripts/runner/run_settings.py), [reja](../../scripts/runner/run_plan.py), [Setup tekshiruvi](../../scripts/runner/api_setup_bridge.py), [UI ma’lumotlari](../../tests/test_setup/plan_data.py)

- Repo ildizida `./run_tests.sh --dry-run` ijro sozlamalari va tanlangan modullarni ko‘rsatadi. U login, pytest va collectionni boshlamaydi.
- [Telegram `/run`](../maintain-test-infra/references/telegram-ci.md#current-architecture)
  [alohida reja](../../telegram_bot/ui_regression.toml) ishlatadi. Tarkibini
  `./run_tests.sh --config telegram_bot/ui_regression.toml --dry-run` bilan tekshiring.
- `./run_tests.sh` yoki `python scripts/run_tests.py` joriy rejani bajaradi. `--config <fayl.toml>` boshqa to‘liq rejani o‘qiydi. `--open-report` yakuniy Allure hisobotini ochadi.
- `[setup]` ichida `ui` va `api`dan faqat bittasiga `1` qo‘ying. `new_code` va `disable_license_policy` ham shu bo‘limda. Usul tanlashda faqat `ui` va `api` hisoblanadi. Barcha tanlovlar butun son `0` yoki `1` bo‘lishi kerak.
- `setup.new_code = 1` tanlangan Setupni bir marta bajaradi. ERP o‘rni yangi QA foydalanuvchisiga o‘tishi mumkin.
- `setup.new_code = 0` universal rejada avval tasdiqlangan Setupni tekshiradi. UI uchun `test-results/data/ui-setup-success.json` va unga tegishli JUnit, API uchun [API tasdig‘i](#natijani-tekshirish) kerak. Server, kompaniya, Setup turi yoki modulga zarur IDlar mos kelmasa ijro to‘xtaydi. Saqlangan nusxa bo‘lmasa avtomatik yangi Setup boshlanmaydi.
- Universal rejada mavjud kompaniya ishlatiladi va `setup.disable_license_policy = 0` qoladi. `1` faqat [yangi kompaniya yaratishda](../smartup-guide/references/module-runners.md#00-company) ishlaydi.
- `[business]` ichidagi `orders`, `purchases`, `visit`, `action`, `suppliers`, `reports` ketma-ket bajariladi. Keyin `[api]` ichidagi `business` va `methods`, `[forms]` ichidagi `enabled`, `[retry]` ichidagi `orders` tekshiriladi. 0 qo‘yilgan modul tashlab ketiladi. Retry kaliti faqat [SCN-015](#order-retry)ga tegishli.
- Hamma modul o‘chirilsa, faqat Setup yoki uning tekshiruvi bajariladi. `[execution]` ichida faqat `headless` brauzer oynasini boshqaradi.
- `[report]` ichida `open_report` va `show_trace` sozlanadi. [AI sozlamalari](../maintain-test-infra/references/summaries.md#ai-summary) ham TOML ichida. Server, kompaniya, parollar va API kaliti `.env` yoki CI muhitida qoladi.
- `business.reports` hisobotlar modulini tanlaydi. [Report-06](../../tests/test_reports/test_06_integration_two.py) o‘z [Monolith rejimi va XML manzilini](../smartup-guide/references/forms/integration-reports.md#endpoint-preconditioni-va-xml-natijalari) boshqaradi.
- UI tanlansa biznes modullari uchun yetishmagan IDlar tekshiriladi. Orders, API Business yoki Methods uchun qabul qiluvchi filial API yordamida tayyorlanadi. API integratsiyalari uchun QA bank hisobi UI orqali qo‘shiladi. Server va kompaniya cheklovi Setup boshlanishidan avval tekshiriladi.
- Modullar alohida jarayonlarda joriy Setup nusxasini ishlatadi. Natijalar `test-results/plans/<id>/allure-results/`da to‘planadi. [Hisobot qoidalari](../maintain-test-infra/references/reporting.md)ga qarang.

## API setup va modullar

Status: code-confirmed
Verified: 2026-12-24
Source: `scripts/run_tests.py`, `tests/runners/module_cli.py`, `tests/runners/helpers/group_runtime.py`, `scripts/runner/api_setup_bridge.py`

Alohida tanlov uchun `./run_tests.sh <modul>` yoki `python scripts/run_tests.py <modul>` ishlating.
Aniq target berilganda TOMLdagi modul tanlovi chetlab o‘tiladi. Ijro sozlamalari saqlanadi. [Order](../../tests/test_orders/run.py) va
[Purchase](../../tests/test_purchases/run.py) o‘z [guruhlarini](../../tests/runners/groups.py) bajaradi.
Lokal `.env`, server va kompaniyani tekshiring. Buyurtma va xaridlar uchun
aynan shu muhitdagi muvaffaqiyatli API tayyorlovi kerak. Tayyor ma’lumot
mavjud bo‘lsa uni qayta yaratmang. [Ko‘chirilgan 18 ta ssenariy](../../tests/test_orders/README.md#migratsiya)
Order tarkibida bajariladi.

| Maqsad | Buyruq |
|---|---|
| API tayyorlovi | `./run_tests.sh api-setup` |
| API biznes ssenariylari va metodlari | `./run_tests.sh api-business` yoki `./run_tests.sh api-methods` |
| Bitta modul | `./run_tests.sh orders` yoki `./run_tests.sh purchases` |
| Bitta guruh | `./run_tests.sh orders --group SCN-059` |
| Bitta bo‘lim | `./run_tests.sh purchases --category receipts` |
| Birinchi xatoda qayta urinmay to‘xtash | `./run_tests.sh orders --maxfail 1 --order-retries 0` |
| Guruhlar yoki Allure kodi manzili | Modul nomidan keyin `--list-groups` yoki `--locate S1-F1-T07` |

Odatiy holatda `--maxfail 0` mustaqil testlarni davom ettiradi, `--order-retries 1`
qayta urinishga mos holatga bitta imkon beradi. `--resume-run` faqat
`product_limit` va `bonus_limit` uchun ishlaydi. Ikkinchisiga `--order-id` ham kerak.
Boshqa guruhlar uchun qolgan testlarni avtomatik davom ettirishni va’da qilmang.

## Order Retry

Status: code-confirmed
Verified: 2026-12-24
Source: `scripts/run_tests.py::TARGETS`, [SCN-015](../../tests/test_retry/test_orders/test_recovery_runner.py), [fixture’lar](../../tests/test_retry/test_orders/conftest.py), [pytest hooklari](../../tests/runners/module_plugin.py)

`./run_tests.sh retry-orders` faqat SCN-015 (`S18-F1`) ni ishga tushiradi.
Alohida buyruqqa tasdiqlangan API setup kerak. [Rejada](#universal-runner) tanlangan Setup ishlatiladi. 5 ta tayyorlov va
11 ta tekshiruvni bitta guruh sifatida bajaring. Dastlabki urinishda ataylab
uzilishlar hosil qilinadi. Birinchi xatoda to‘xtatmang. Guruh tugagach, pytest
plagini bir marta qayta urinadi. Yakuniy [natijani tekshiring](#natijani-tekshirish).

## UI modullari

`setup`, `company`, `visit`, `reports`, `forms`, `action` va `suppliers` alohida tanlanadi.

Status: code-confirmed
Verified: 2026-12-24
Source: `run_tests.sh`, `scripts/run_tests.py::TARGETS`, `tests/shared/config.py`, `scripts/runner/run_settings.py`

- Mac/Linux’da `./run_tests.sh <target>`, boshqa muhitda `python scripts/run_tests.py <target>`.
  Mac wrapperi uyqu rejimini `caffeinate -i` bilan vaqtincha to‘xtatadi.
- [Target va bog‘liqliklar](../smartup-guide/references/module-runners.md#runner-qoidasi)
  bo‘yicha tanlang. [Kompaniya rejimi](../smartup-guide/references/testing-debug.md#company-mode-va-birinchi-authorization)
  va [login qiymatlari](../smartup-guide/references/module-runners.md#ui-credentiallari-majburiy)ni tekshiring.
  Lokal `.env` bo‘lsa server va login undan olinadi.
  U bo‘lmasa `--url`, `--company-code` va rejimga mos `--company-password`
  yoki `--head-email`, `--head-password` ishlatiladi. Qiymatlarni hisobotga yozmang.
- Alohida fayl yoki funksiyani Mac’da `caffeinate -i ./.venv/bin/python -m pytest <nodeid> -v`
  bilan tanlang. Brauzer ko‘rinishi uchun `execution.headless = 0` tanlang. CLI flaglari va shell orqali berilgan qiymatlar TOMLdan ustun. Eski `.env`dagi ijro sozlamalari e’tiborga olinmaydi.
- Lokal Allure natijalari jamlanadi. Yangi hisobot uchun `--new-report`
  (eski nomi `--clean-results`), bevosita pytest uchun `CLEAN_ALLURE_RESULTS=1`.
  Hisobotni `--open-report` yoki `report.open_report = 1`, trace’ni `--show-trace` yoki `report.show_trace = 1` ochadi.

## Natijani tekshirish

Status: code-confirmed
Verified: 2026-12-15
Source: `scripts/runner/api_setup_bridge.py`, `tests/runners/helpers/retry/suite.py`, `tests/runners/helpers/runtime.py`, `utils/logger.py`

- **API setup** uchun `test-results/api/` ichidagi `setup-runner.xml`,
  `setup-success.json` va `data_store.json`ni birgalikda tekshir. Faqat ma’lumot
  fayli mavjudligidan setup o‘tgan degan xulosa qilma.
- **Order yoki Purchase** uchun `test-results/runs/<run_id>/suite-outcome.json`dan
  `exit_code`, `final_counts`, `cases` va `not_run`ni ol. Har testni `nodeid`
  bo‘yicha bir marta sana. `recovered` yakuniy muvaffaqiyatlar ichida.
  `attempts`dagi tegishli `result.json` yonidan mavjud bo‘lsa xato matni,
  `trace.zip` va `failure.png`ni ol. `--resume-run`da runner yakuniy
  `suite-outcome.json`ni yaratmaydi. `run.json`, urinishlar va jarayonning
  chiqish kodini tekshir. Oddiy ijro tugamagan bo‘lsa, natijani qisman deb ko‘rsat.
- **UI** uchun `test-results/logs/`, `test-results/traces/` va
  `test-results/allure-results/`ni tekshir. Jamlangan hisobotda ijrolarni ajrat.
- Setup va biznes qadamlarini alohida ko‘rsat. Birinchi urinishda o‘tgan,
  qayta urinishda o‘tgan, yiqilgan, o‘tkazib yuborilgan va boshlanmaganlarni farqla.
  Xato bo‘lsa test, qadam, sabab va maxfiy qiymatlardan tozalangan dalilni ber.
  Sababni [debug-test](../debug-test/SKILL.md) bo‘yicha tekshir.

Mavjud UI natijalaridan hisobot yaratish va ochish

```bash
./.venv/bin/python scripts/allure/allure_report_cli.py generate test-results/allure-results --output test-results/allure-report --config allurerc.mjs
./.venv/bin/python scripts/allure/open_allure_report.py test-results/allure-report
```

[CI jadvali va Telegram](../maintain-test-infra/references/telegram-ci.md#current-architecture) ·
[Hisobotlarni saqlash](../maintain-test-infra/references/reporting.md#teardown-va-run-artefaktlari-boyicha-tasdiqlangan-kelishuv)
