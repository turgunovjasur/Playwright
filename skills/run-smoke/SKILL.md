---
name: run-smoke
description: Use when Smartup API setup, Order yoki Purchase regression, Smoke, Forms yoki pytest testini ishga tushirish, natija, log, trace va Allure hisobotini o‘qish so‘ralsa.
---

# Smartup testlarini ishga tushirish va natijani o‘qish

Test yoki collection uchun [loyiha ruxsat qoidasiga](../project-guide/SKILL.md#governance)
amal qil. Faqat natija so‘ralsa, mavjud fayllarni o‘qi. Foydalanuvchi tanlagan
guruh, fayl yoki test chegarasini saqla. Lokal ijro uchun CI jadvalini o‘zgartirma.

## API setup va regression

Status: code-confirmed
Verified: 2026-12-22
Source: `.github/workflows/run-smartup-suite.yml`, `run_tests.sh`, `scripts/run_tests.py`, `tests/regression/run.py`, `tests/regression/test_orders/groups.py`, `tests/regression/helpers/group_runtime.py`, `scripts/runner/api_setup_bridge.py`

Repo ildizidan ishlang. Lokal `.env`dagi server va kompaniyani topshiriq bilan
solishtiring. Mac’da quyidagi buyruq API setup muvaffaqiyatli tugagach
Order va Purchase guruhlarini ishga tushiradi.

```bash
./run_tests.sh api-setup && caffeinate -i ./.venv/bin/python tests/regression/run.py
```

Boshqa platformada `caffeinate -i`ni olib tashlang. Wrapper o‘rniga virtual
muhitdagi `python scripts/run_tests.py api-setup`ni ishlatish mumkin.
Tayyor API ma’lumotlari bilan `./.venv/bin/python tests/regression/run.py`ni ishlating.
[Ko‘chirilgan 18 ta ssenariy](../../tests/regression/test_orders/README.md#migratsiya) Order tarkibida bajariladi.
`./run_tests.sh all` UI Smoke oqimini tanlaydi.

Faqat regression so‘ralsa, tayyor API ma’lumotlari shu server va kompaniyaga
mosligini tekshiring. Runner muvaffaqiyat dalili va fayl yaxlitligini tekshiradi.
Boshqa muhit ma’lumotini ko‘chirmang. [Guruh kodlari](../../tests/regression/groups.py)
va [runner parametrlari](../../tests/regression/run.py) bo‘yicha tanlang.

| Maqsad | `tests/regression/run.py` argumentlari |
|---|---|
| Ikkala modul | Argumentsiz |
| Bitta modul | `--suite orders` yoki `--suite purchases` |
| Bitta guruh | `--group SCN-041` yoki `--group S6-F5` |
| Bitta bo‘lim | Masalan, `--suite orders --category payments` |
| Birinchi xatoda qayta urinmay to‘xtash | `--maxfail 1 --order-retries 0` |
| Guruhlar yoki Allure kodi manzili | `--list-groups` yoki `--locate S1-F1-T07` |

Odatiy holatda `--maxfail 0` mustaqil testlarni davom ettiradi, `--order-retries 1`
qayta urinishga mos holatga bitta imkon beradi. `--resume-run` faqat
`product_limit` va `bonus_limit` uchun ishlaydi. Ikkinchisiga `--order-id` ham kerak.
Boshqa guruhlar uchun qolgan testlarni avtomatik davom ettirishni va’da qilmang.

## UI Smoke va Forms

Status: code-confirmed
Verified: 2026-12-15
Source: `run_tests.sh`, `scripts/run_tests.py::TARGETS`, `tests/shared/config.py`

- Mac/Linux’da `./run_tests.sh <target>`, boshqa muhitda `python scripts/run_tests.py <target>`.
  Mac wrapperi uyqu rejimini `caffeinate -i` bilan vaqtincha to‘xtatadi.
- [Target va bog‘liqliklar](../smartup-guide/references/smoke-runner.md#runner-qoidasi)
  bo‘yicha tanlang. [Kompaniya rejimi](../smartup-guide/references/testing-debug.md#company-mode-va-birinchi-authorization)
  va [login qiymatlari](../smartup-guide/references/smoke-runner.md#smoke-credentiallari-majburiy)ni tekshiring.
  Lokal `.env` bo‘lsa server, login va `HEADLESS` qiymatlari undan olinadi.
  U bo‘lmasa `--url`, `--company-code` va rejimga mos `--company-password`
  yoki `--head-email`, `--head-password` ishlatiladi. Qiymatlarni hisobotga yozmang.
- Alohida fayl yoki funksiyani Mac’da `caffeinate -i ./.venv/bin/python -m pytest <nodeid> -v`
  bilan tanlang. Brauzer ko‘rinishi kerak bo‘lsa `HEADLESS=1` yoki `--headless` ishlatmang.
- Lokal Allure natijalari jamlanadi. Yangi hisobot uchun `--new-report`
  (eski nomi `--clean-results`), bevosita pytest uchun `CLEAN_ALLURE_RESULTS=1`.
  Hisobotni `--open-report` yoki `OPEN_REPORT=1`, trace’ni `--show-trace` ochadi.

## Natijani tekshirish

Status: code-confirmed
Verified: 2026-12-15
Source: `scripts/runner/api_setup_bridge.py`, `tests/regression/helpers/retry/suite.py`, `tests/regression/helpers/runtime.py`, `utils/logger.py`

- **API setup** uchun `test-results/api/` ichidagi `setup-runner.xml`,
  `setup-success.json` va `data_store.json`ni birgalikda tekshir. Faqat ma’lumot
  fayli mavjudligidan setup o‘tgan degan xulosa qilma.
- **Regression** uchun `test-results/runs/<run_id>/suite-outcome.json`dan
  `exit_code`, `final_counts`, `cases` va `not_run`ni ol. Har testni `nodeid`
  bo‘yicha bir marta sana. `recovered` yakuniy muvaffaqiyatlar ichida.
  `attempts`dagi tegishli `result.json` yonidan mavjud bo‘lsa xato matni,
  `trace.zip` va `failure.png`ni ol. `--resume-run`da runner yakuniy
  `suite-outcome.json`ni yaratmaydi. `run.json`, urinishlar va jarayonning
  chiqish kodini tekshir. Oddiy ijro tugamagan bo‘lsa, natijani qisman deb ko‘rsat.
- **UI Smoke** uchun `test-results/logs/`, `test-results/traces/` va
  `test-results/allure-results/`ni tekshir. Jamlangan hisobotda ijrolarni ajrat.
- Setup va biznes qadamlarini alohida ko‘rsat. Birinchi urinishda o‘tgan,
  qayta urinishda o‘tgan, yiqilgan, o‘tkazib yuborilgan va boshlanmaganlarni farqla.
  Xato bo‘lsa test, qadam, sabab va maxfiy qiymatlardan tozalangan dalilni ber.
  Sababni [debug-test](../debug-test/SKILL.md) bo‘yicha tekshir.

Mavjud UI Smoke natijalaridan hisobot yaratish va ochish

```bash
./.venv/bin/python scripts/allure/allure_report_cli.py generate test-results/allure-results --output test-results/allure-report --config allurerc.mjs
./.venv/bin/python scripts/allure/open_allure_report.py test-results/allure-report
```

[CI jadvali va Telegram](../maintain-test-infra/references/telegram-ci.md#current-architecture) ·
[Hisobotlarni saqlash](../maintain-test-infra/references/reporting.md#teardown-va-run-artefaktlari-boyicha-tasdiqlangan-kelishuv)
