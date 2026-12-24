# Smartup Knowledge History

Bu fayl faqat superseded qoidalar, eski implementatsiya kontraktlari va tarixiy
verification natijalari uchun. Agent joriy test yoki locator yozishda bu
fayldagi ma'lumotni current truth sifatida ishlatmasin.

## Mundarija

- [Avtotest qo‘llanmalarining eski holati](#avtotest-qollanmalarining-eski-holati)
- [Oldingi Git ish tartibi](#oldingi-git-ish-tartibi)
- [Entry formati](#entry-formati)
- [Order va contract testlarining eski qamrovi](#order-va-contract-testlarining-eski-qamrovi)
- [Forms inventari va filial tanlashning eski natijalari](#forms-inventari-va-filial-tanlashning-eski-natijalari)
- [Forma testlarining eski qamrovi](#forma-testlarining-eski-qamrovi)
- [Skills auditida ajratilgan eski kontraktlar](#skills-auditida-ajratilgan-eski-kontraktlar)
- [Superseded runner scope](#superseded-runner-scope)
- [Removed Forms Monitor checklari](#removed-forms-monitor-checklari)
- [Superseded Forms Monitor title modeli](#superseded-forms-monitor-title-modeli)
- [Removed runner va test entrypointlari](#removed-runner-va-test-entrypointlari)
- [Removed legacy Scenario 1 catalog](#removed-legacy-scenario-1-catalog)
- [Removed session recovery helper](#removed-session-recovery-helper)
- [Removed BasePage helperlari](#removed-basepage-helperlari)
- [Superseded locator qoidalari](#superseded-locator-qoidalari)
- [Eski server xatti-harakati](#eski-server-xatti-harakati)
- [Superseded Allure server lifecycle](#superseded-allure-server-lifecycle)

## Entry formati

```markdown
### <mavzu>
Status: superseded
Observed: YYYY-MM-DD
Superseded: YYYY-MM-DD
Source: <fayl, trace yoki live UI>
Replaced by: <joriy reference heading yoki kod path>
- Old behavior: <eski qoida>
```

## Avtotest qo‘llanmalarining eski holati

Status: superseded
Superseded: 2026-12-15
Source: Git `8d6c81c2` dagi `skills/` va [9-noyabr ijrolari](evidence/order-settlement-20261109.json)
Superseded by [Hisob-kitoblar](order-settlement-scenarios.md#order-yopish-va-settlement-ssenariylari), [Order katalogi](../../write-test/references/order-test-coverage.md), [ijro tartibi](../../run-tests/SKILL.md) va [Forms](../../write-test/references/navbar-form-suite.md#forms-runner).

- Eski hisob-kitob jadvalidagi SCN-002 va SCN-005 9-noyabrda mos ravishda
  6/6 va 7/7 o‘tgan. Ular avvalgi raqamlar bilan arxivlangan. Oqimni
  `auto_offset` va `prepayment_first` kaliti bilan topish mumkin.
- Iyuldagi Order katalogi importni ochiq degan, A/B/C guruhlarini ko‘chirish
  va D guruhi yaratishni taklif qilgan. Bu reja joriy regression ro‘yxatini aks ettirmaydi.
- Avvalgi yo‘riqnoma Forms uchun besh umumiy natija, `smoke_config` orqali
  avtomatik runner tanlash va faqat Smoke/Forms bot menyusini tasvirlagan.
  Eski Smoke login va konfiguratsiya modullari moslik uchun saqlangan.
- Eski Allure qo‘llanmasi har qayta urinishga alohida ijro papkasini izlagan.
  Avval `retry_mode`ni tekshiring.

## Oldingi Git ish tartibi

Status: superseded
Superseded: 2026-12-15
Source: `ffe7016e` dagi `skills/project-guide/SKILL.md`, foydalanuvchi tasdiqlagan yangi tartib
Replaced by: [Git ish tartibi](../../project-guide/SKILL.md#git-ish-tartibi)

Avval boshqa branch aytilmasa bevosita `dev`da ishlash belgilangan edi.

### Har bir vazifa uchun alohida branch ochish

Status: superseded
Observed: 2026-12-15
Superseded: 2026-12-22
Source: `2b457e15` dagi `skills/project-guide/SKILL.md`, foydalanuvchining yangi Git qoidasi
Replaced by: [Git ish tartibi](../../project-guide/SKILL.md#git-ish-tartibi)

Ilgari Smartup Online uchun yangi ishni yangilangan `dev`dan ochilgan qisqa muddatli vazifa branchida boshlash talab qilingan.

## Order va contract testlarining eski qamrovi

Status: superseded
Source: Git `0b229249` dagi `tests/test_A_grup/` va
`order_helpers.py`. Eski testlar
`aa0b95d8` o‘zgarishida olib tashlangan. Quyidagilar o‘sha koddagi
kutilmalar. Joriy serverda qayta bajarilgan run sifatida ishlatilmasin.

- `test_create_contract.py` contract kodini va raqamini alohida kiritgan,
  jismoniy shaxs, UZS va 500 000 summani tanlagan. Saqlagach kod orqali
  qidirgan va view’da nom, kod, klient, valyuta, summani o‘qigan.
- `test_contract_limit_validation_and_valid_order.py` 100 dona × 7 000 uchun
  «Сумма заказа превышает сумму остатка по договору» xabarini va add formasi
  ochiq qolganini tekshirgan. Qolgan limit o‘zgaruvchan bo‘lgan. Bir dona
  mahsulot bilan 7 000 summali order saqlanganini view’da tekshirgan.
- `test_create_contract_with_payment_type.py` va
  `test_order_uses_contract_payment_type.py` contractdagi «Перечисление»
  orderga o‘tishini, uni «Наличные деньги»ga almashtirib saqlash mumkinligini
  tekshirgan. `test_edit_order_and_save_as_new.py` edit oqimini «Новый»
  statusida yakunlagan.
- B-group konsignatsiya case’i limitni 30 kun, dastlabki orderni 5 dona va
  35 000 summa bilan tayyorlagan. Keyingi edit case’i o‘sha orderga bog‘langan.
  Miqdorni 4 ga tushirganda «Общая сумма консигнаций не должна быть больше суммы
  заказа» xabarini, keyin summa va sana maydonlari bo‘shaganini tekshirgan.
  Yetkazish sanasi +31 kun rad etilishi, +30 kun chegarasi va ikki qatorda
  14 000 dan saqlanishi kutilgan. Limit `q.consignment_day_limit`dan o‘qilgan.
- O‘sha B-group helperi «Накладные» row menyusida HTML popup, «Экспортировать
  заказ» download va «Чек-лист (80 мм)» uchun faqat ochish/yopishni ajratgan.
  Bugungi ORD-17 ning aniq qamrovi [orders.md](orders.md#order-list-накладные-reports)da.
- Boshqa valyutadagi contract tanlanganda TMC ro‘yxati filtrlanishi va eski
  qatorlar tozalanishi haqidagi matn Git `524a84b8`dagi `contracts.md`ga
  borib taqaladi. Ko‘rib chiqilgan test kodida yoki saqlangan trace’da aynan
  shu o‘tish tasdiqlanmadi. Holat [ochiq savol](contracts.md#contract-currency).

## Forms inventari va filial tanlashning eski natijalari

Status: superseded
Source: Git `fa8adcf5` dagi `legacy-form-navigation.md` run qaydi va
`test_spravochniki_menu_forms.py` inventari.

- 2026-07-29 qaydida 100/100 yo‘l uchun 256.97 s va 11 ta yo‘l
  chiqarilgach 89/89 uchun 229.90 s ko‘rsatilgan. O‘sha kod 89 ta aktiv
  yo‘lni sanaydi. Screenshot operatsion menyuni ko‘rsatadi. Raqamlar
  o‘sha davrning yozma natijasi, bugungi Forms-05 run o‘lchovi emas.
- 2026-07-27 qaydi `30264090893` CI runida loyiha nomi filial sifatida
  tanlanganini va tuzatishdan keyin 22 forma ochilganini bildiradi. Git
  `9e6364c5` diffida legacy qidiruv butun dropdown’dan `.filial-list`ga
  toraytirilgani ko‘rinadi. [Joriy tanlov](a2-migrated-forms.md#legacy-dropdown-linklarini-filial-deb-qabul-qilish-regressiyasi-2026-07-27)
  shell page-objectiga topshiriladi.

### Smoke’dagi buyurtma va hisob-kitob zanjiri
Status: superseded
Observed: 2026-07-31
Superseded: 2026-12-22
Source: Git `54f4718a` dagi Smoke runneri va 2026-07-31 dagi to‘rtta muvaffaqiyatli test qaydi
Replaced by: [SCN-059](order-settlement-scenarios.md#scn-059-hisob-kitob-oqimi)

- Eski guruh ID va boshlang‘ich saldoni UI setup fayli orqali uzatgan. Regressionda to‘rtta biznes qadamining bog‘liqliklari runnerda ko‘rsatilgan. Tarixiy natija yangi regression ijrosiga tegishli emas.

### Alohida Order Life Cycle testlari
Status: superseded
Observed: 2026-12-22
Superseded: 2026-12-22
Source: Git `6255482b` dagi Order Basic va Order Add Column testlari
Replaced by: [Order guruhlari](../../../tests/test_orders/README.md#migratsiya) va [ID bo‘yicha qidiruv](forms/order-list-view-settings.md#flow-and-tests)

- Eski test 7 000 so‘mlik qoralamada TTNni o‘zgartirib, shu buyurtmani olti
  bosqichda arxivga o‘tkazgan. Ikkinchi test ID ustuni va qidiruvini yoqqan.
  Joriy SCN-001 statuslar va SCN-053 tahrirni alohida tekshiradi.

### Smoke’dagi eski Order yordamchilari
Status: superseded
Observed: 2026-12-22
Superseded: 2026-12-22
Source: Git `2afb89e0` dagi Smoke buyurtmalar ro‘yxati va status oynasi yordamchilari
Replaced by: [Order amallari va umumiy navigatsiya](orders.md#mavjud-order-flowlar)

- Eski modul ro‘yxatdan yaratish formasini ochish va qator amallarini birlashtirgan. Status oynasini yopganda yordamchi funksiya o‘z izohiga teskari qiymat qaytargan. Joriy regression o‘zgarishdan so‘ng buyurtma kartasidagi statusni tekshiradi.

## Forma testlarining eski qamrovi

Status: superseded
Source: Git `b905e216` dagi `test_legal_person.py`,
`test_natural_person.py`, `test_room.py`; eski forma dossierlarining Git tarixi.

- Legal-person setup oldin owner va director yaratish, region daraxti, GPS,
  rahbarlar, bank hisobi, kontakt va view tablarini qamragan. Bugungi minimal
  setup qamrovi [legal-person](forms/legal-person.md)da. Iyun/iyuldagi
  eski run izohlari joriy suite qamrovini belgilamaydi.
- Natural-person va room testlarida qo‘lda to‘ldirish, qidirish va eski DOM
  rootlariga bog‘langan chaqiruvlar ishlatilgan. Bugungi autocomplete, view
  va tab qoidalari [natural-person](forms/natural-person.md) va
  [room](forms/room.md) dossierlarida.
- Login dossierining `b4660f48` versiyasida 2026-07-13 kungi UCP-29
  hodisasi qayd etilgan. Xom trace qayta topilmadi. Bugungi login manzili
  va tekshiruvlar uchun [login](forms/login.md) ishlatiladi.
- 2026-07-14 init-balance qaydida eski label resolver «Склад» o‘rniga
  «Валюта»ni topgani aytilgan. Hozirgi field chaqiruvlari
  [init-balance](forms/init-balance.md)da. Company-client uchun eski
  operatsion filialdagi access error va joriy filial tanlash tartibi
  [company-client](forms/company-client.md)da alohida izohlangan.
- Monolith uchun eski dossierda foydalanuvchi «Экспорт заказа» paytida
  Biruni xato modali chiqqanini bildirgan. [Joriy Report-06](forms/integration-reports.md#integration-two--monolith-integration_two)
  oltita rejimning har birida, jumladan shu rejimda ham, XML faylini tekshiradi.

### Group-only login va eski diagnostika

- Git `aa0b95d8` dagi `testing-debug.md` setup qatnashmagan run yangi
  code tanlaganda login POST 400 qaytganini qayd etgan. Hozirgi
  `tests/conftest.py::code` setup yo‘q bo‘lsa mavjud baseline’ni tekshiradi.
- Git `a9d41f7b` davridagi Room qaydida yashirin `.pt-3.px-2` elementi
  va o‘sha vaqtdagi Telegram failure formati tasvirlangan.
  Joriy implementatsiyalar — `utils/base_pages/base_page.py::switch_filial`
  va `telegram_bot/progress_details.py::_failed_entry_lines`.
- Git `21bdc3c9`dagi order yozuvi Save tugmasini qisman matn bilan
  tanlash sababini o‘sha UI’dagi ikonka bilan bog‘lagan. Eski DOM
  izohidan bugungi render haqida xulosa chiqarilmaydi.

## Superseded Allure server lifecycle

### Global Allure open subprocessi
Status: superseded
Observed: 2026-07
Superseded: 2026-08-24
Source: eski PyCharm/direct pytest reporting hooki
Replaced by: `skills/maintain-test-infra/references/reporting.md#local-allure-lifecycle`
- Old behavior: global Allure CLI Java serveri `allure open` subprocessi orqali
  ochilar va browser yopilgach server processi qolib ketishi mumkin edi.
- Current behavior: project-local Allure Report 3 HTML yaratadi;
  `scripts/allure/open_allure_report.py` heartbeat va grace period bilan lokal static
  server lifecycle'ini boshqaradi.

## Superseded runner scope

### Telegram botda modul tanlash
Status: superseded
Observed: 2026-12-24
Superseded: 2026-12-24
Source: Git `7da4b7fe`, `telegram_bot/handlers.py`, `telegram_bot/telegram_ci_config.json`
Superseded by [Telegram CI](../../maintain-test-infra/references/telegram-ci.md#current-architecture)
- Avval lokal konfiguratsiyada bot pauzada edi. `/run` serverdan oldin modul tanlashni so‘ragan.

### Setup sozlamalarining oldingi joylashuvi
Status: superseded
Observed: 2026-12-24
Superseded: 2026-12-24
Source: Git `ba0613b0`, `run_config.toml`, `scripts/runner/run_settings.py`
Superseded by [Universal runner](../../run-tests/SKILL.md#universal-runner)
- Avval `new_code` va `disable_license_policy` kalitlari `[execution]` bo‘limida bo‘lgan.
  `[setup]` faqat UI yoki API tanlovini saqlagan.

### Telegram bot jadvalining eski sozlamasi
Status: superseded
Observed: 2026-12-24
Superseded: 2026-12-24
Source: Git `7a19c7d2`, `telegram_bot/telegram_ci_settings.py`
Superseded by [Telegram CI kunlik jadvali](../../maintain-test-infra/references/telegram-ci.md#current-architecture)
- Eski bot kunlik jadvalni yoqish qiymatini muhit o‘zgaruvchisidan olgan.
  Vaqt, server va modul JSON faylida saqlangan.

### Report-06 sozlamalari
Status: superseded
Observed: 2026-12-24
Superseded: 2026-12-24
Source: Git `0d321396` dagi `run_config.toml`, `.env.example` va `scripts/runner/run_settings.py`
Superseded by [Report-06 test sozlamalari](forms/integration-reports.md#endpoint-preconditioni-va-xml-natijalari)
- Oldingi runner Monolith demo rejimini TOMLdan olgan. XML manzili lokal muhitdan o‘qilgan.

### Lokal ijro flaglari
Status: superseded
Observed: 2026-12-24
Superseded: 2026-12-24
Source: Git `c8feeab6` dagi `.env.example`, `tests/shared/config.py` va `scripts/run_tests.py`
Superseded by [universal runner sozlamalari](../../run-tests/SKILL.md#universal-runner)
- Oldingi runner brauzer, test kodi, litsenziya, hisobot, trace, AI va Integration Two demo qiymatlarini lokal `.env`dan olgan. Universal reja doim yangi Setup yaratgan.
- Joriy ijro sozlamalari `run_config.toml`da. Aniq modul tanlansa ham ijro sozlamalari qo‘llanadi.

### Global smoke/regression scope
Status: superseded
Observed: 2026-05
Superseded: 2026-07
Source: historical smoke skill/reference entries
Replaced by: `scripts/run_tests.py` target modeli va
`skills/smartup-guide/references/module-runners.md`
- Old behavior: runner `--regression` yoki `--scope=regression` orqali global
  mode uzatgan.
- Current behavior: `scripts/run_tests.py` argumentsiz [TOML rejasini](../../run-tests/SKILL.md#universal-runner) ishlatadi. Aniq modul yoki fayl alohida bajariladi.

### Alohida A2 forma tekshiruvlari
Status: superseded
Observed: 2026-12-22
Superseded: 2026-12-22
Source: Git `6255482b` dagi A2Angular testi, uning menyu ro‘yxati va modul izohlari
Replaced by: [Navbar bo‘yicha Forms tekshiruvlari](a2-migrated-forms.md#test)

- Avval bitta A2Angular testi bir nechta menyudagi 23 ta yo‘lni jamlagan.
  21 tasi faol bo‘lgan, ikkitasi umumiy skip ro‘yxatiga kirgan. Eski
  `setup-a2-admin` buyrug‘i shu testni UI tayyorlovidan keyin bajargan.
- Eski test avval `Администрирование` filialiga o‘tib, texnik A2 dashboard
  orqali filialni sinxronlagan. OAuth klientlari ro‘yxati faqat menyudan
  ochilgan. Bu tayyorlov joriy Forms runneriga tegishli emas.
- Quyidagi uch yo‘l alohida test bilan birga qamrovdan chiqarilgan.
  Ular beshta navbar bo‘limi ro‘yxatiga ko‘chirilmagan.

| Yo‘l | Avvalgi menyu |
|---|---|
| `trade/rep/mbi/tmcg/shelf_share` | Торговый маркетинг → Отчеты → Конструктор отчётов по доле на полке |
| `anor/rep/mbi/mqpf/request` | Оборудование → Дополнительное → Конструктор отчетов по заявкам на оборудование |
| `biruni/plg/plugin_catalog` | Плагин → Plugin Marketplace (ustunsiz) |

#### Eski A2 ro‘yxatidagi nomzodlar

Quyidagi yo‘llar avvalgi modul izohida reja sifatida ko‘rsatilgan.
Ularni qayta ishlatishdan oldin tegishli kompaniya va filialda tekshiring.

`Администрирование` filialiga tegishli deb ko'rsatilgan LEAF nomzodlari:

| Path | Hujjatdagi user track |
|---|---|
| `biruni/kauth/client_list` | Главное → Дополнительное → Клиенты API/OAuth2 сервера |
| `biruni/kauth/security_settings` | Главное → Дополнительное → Настройки безопасности |
| `biruni/md/audit_setting` | Главное → Дополнительное → Настройки истории изменений |
| `biruni/md/company_list` | Главное → Дополнительное → Компании |
| `biruni/md/contact_info_setting` | Главное → Дополнительное → Контактная информация |
| `biruni/md/feedback_list` | Главное → Дополнительное → Фидбеки |
| `biruni/md/log_list` | Главное → Дополнительное → Логи |
| `biruni/md/query_executor` | Главное → Дополнительное → Запросы к базе данных |
| `biruni/md/request_limit_template_list` | Главное → Дополнительное → Шаблоны лимитов |
| `biruni/ms/announcement_list` | Главное → Админ → Объявления |

Shu listlardan ochiladigan LIST-ACTION nomzodlari:

| Path | Hujjatdagi list → action |
|---|---|
| `biruni/kauth/client+add` | Клиенты API/OAuth2 сервера → Создать |
| `biruni/kauth/client+edit` | Клиенты API/OAuth2 сервера → qator → Изменить |
| `biruni/md/company_add` | Компании → Создать |
| `biruni/md/company_edit` | Компании → qator → Изменить |
| `biruni/md/company_view` | Компании → qator → Просмотр |
| `biruni/md/request_limit_template+add` | Шаблоны лимитов → Создать |
| `biruni/md/request_limit_template+edit` | Шаблоны лимитов → qator → Изменить |
| `biruni/md/request_limit_template_view` | Шаблоны лимитов → qator → Просмотр |
| `biruni/md/request_limit_template_audit_details` | Шаблоны лимитов → История изменений → detail |
| `biruni/ms/announcement+add` | Объявления → Создать |
| `biruni/ms/announcement+copy` | Объявления → qator → Копировать |
| `biruni/ms/announcement+edit` | Объявления → qator → Изменить |

Operatsion filial LEAF nomzodi: `billing/blda/operational_dashboard` —
Главное → Основное → Операционный дашборд.

Menyu yo‘li avvalgi ro‘yxatda ko‘rsatilmagan formalar orasida `anor/rep/mbi/mfa/purchase`,
`biruni/ker/setting+add`, `biruni/ker/setting+edit`,
`biruni/ker/head_template_list+attach`, `biruni/md/company_audit_info_audit`,
`biruni/md/company_audit_info_audit_details` bor edi.

### Forms-03 rejasidagi `+add` creation formalari
Status: superseded
Observed: 2026-08-04
Superseded: 2026-08-04
Source: user; `test_02_prodaja_menu_forms.py`
Replaced by:
`skills/smartup-guide/references/legacy-form-navigation.md#продажа-page-link-va-add-inventari-2026-08-04-live`
- Old behavior: Forms-03 rejasiga uchta `+add` ikonka-link case
  (`Заказ (создание)`, `Возврат (создание)`, `Лид (создание)`) kirgan va jami
  41 navigation tekshirilgan; `Возврат (создание)` uchun `allowed_warnings`
  berilgan edi.
- Current behavior: foydalanuvchi qaroriga ko'ra `+add` tekshiruvi olib
  tashlandi; Forms-03 faqat 26 direct + 12 page-link = 38 navigation tekshiradi.

### Leaf-owned legacy forma inventorylari
Status: superseded
Observed: 2026-08-07
Superseded: 2026-08-10
Source: user; eski `test_01_spravochniki_menu_forms.py` va
`test_02_prodaja_menu_forms.py` strukturasi
Replaced by: `tests/test_forms/inventory/` va
`skills/write-test/references/project-rules.md` → `Form-opening UI suite arxitekturasi`
- Old behavior: har oddiy legacy leaf test barcha literal forma definitionlarini
  o'z faylida saqlar, shu sabab execution va katta ro'yxatlar aralashib ketardi.
- Current behavior: legacy forma definitionlari navbar modullariga bo'lingan
  markaziy inventory package'ida turadi; leaf faqat o'z `NAVBAR_TAB`i bilan
  query qiladi.

### Leaf-owned legacy Forms orchestrationi
Status: superseded
Observed: 2026-08-07
Superseded: 2026-08-10
Source: user; eski `run_spravochniki_forms` va `run_prodaja_forms` strukturasi
Replaced by: `tests/test_forms/monitoring/suite_runner.py::run_legacy_form_monitoring`
va `skills/write-test/references/project-rules.md` → `Form-opening UI suite arxitekturasi`
- Old behavior: har legacy leaf login/filial negative handling, menu/section
  loopi, skip attach va `monitor.finish()`ni o'zida takrorlardi.
- Current behavior: leaf `run_legal_person` kabi admin login, inventory va
  monitoringni raqamlangan uchta ochiq qadamda bajaradi; umumiy filial/menu,
  skip va monitor lifecycle'i bitta façade'da turadi. O‘sha paytda alohida A2 testi saqlangan.

## Removed Legacy Scenario 1 Catalog

### Eski `tests/ui` 84-case katalogi

Status: superseded
Observed: 2026-02
Superseded: 2026-08-14
Source: removed `docs/developer_testcases_scenario1.md`; eski `tests/ui/`
Replaced by: joriy `tests/test_setup/`, `tests/` va
`skills/write-test/references/order-test-coverage.md`

- Old behavior: yo'q qilingan `tests/ui/` va `test_ui_runner.py` asosida 84 ta
  setup, order, purchase, supplier, warehouse va integration scenario katalogi
  saqlangan edi.
- Current behavior: u katalog current automation coverage yoki current UI truth
  emas. Amaldagi setup/group runnerlar actual coverage source of truth'i;
  Order backlogi alohida canonical coverage reference'da turadi.

## Removed Forms Monitor checklari

### JavaScript exception hard-checki
Status: superseded
Observed: 2026-08-05
Superseded: 2026-08-06
Source: synthetic legacy/A2 browser probes; 147-form baseline; user decision
Replaced by: `skills/smartup-guide/references/ui-patterns.md` →
`User-reported: kuzatilgan Smartup xatolari BiruniAlert ichida ko'rsatiladi`
- Old behavior: legacy shell'da Playwright `pageerror`, A2 shell'da esa
  capture-fazali init-script window JS exceptionlarni yig'ar va topilgan signal
  formani `OPENED_WITH_DEFECT / JS_ERROR` qilardi.
- Old evidence: sun'iy `throw` detector ishlashini ko'rsatgan, ammo 147-forma
  baseline runida tabiiy JS exception topilmagan.
- Current behavior: FormMonitor'da `javascript` hard check, `JS_ERROR`,
  `pageerror` listeneri va window JS exception capture'i yo'q. Ko'rinadigan
  Smartup application xatolari `APPLICATION_ERROR` orqali tekshiriladi.

## Removed Forms Monitor observation diagnostikalari

### Busy, resource, promise va title-metadata diagnostikalari
Status: superseded
Observed: 2026-08-05
Superseded: 2026-08-10
Source: user decision; `tests/test_forms/form_diagnostics/`;
`form_monitor.py`
Replaced by: `skills/maintain-test-infra/references/reporting.md` →
`Forms central monitoring`
- Old behavior: FormMonitor `[aria-busy=true]`, `img/script/link` resource load
  errorlari, `unhandledrejection` va title metadata'ni observation-only
  diagnostika sifatida yig'ar edi.
- Current behavior: faqat HTTP `4xx/5xx` `failed_requests` diagnostikasi qolgan.
  U `form_diagnostics/failed_requests.py` modulida, extensible registry va
  lifecycle esa `form_diagnostics/core.py`da turadi.

## Superseded Forms Monitor title modeli

### Snapshot title check va Legacy silent pass
Status: superseded
Observed: 2026-08-03
Superseded: 2026-08-06
Source: `core.py` va eski
`flow.py`; user-approved title contract
Replaced by: `skills/smartup-guide/references/form-monitor/check-title.md`
- Old behavior: `settle_form_open()` title transitionini kutar, keyin pure
  snapshot check alohida pass/fail chiqarardi. Legacy heading topilmasa title
  taqqoslanmasdan pass bo'lishi mumkin edi; boshqa title `TITLE_MISMATCH`
  sifatida yozilardi.
- Current behavior: mustaqil `check_title()` kutish va exact taqqoslashning
  yagona authoritysi. Missing/partial title yagona `TITLE_NOT_REACHED` reasoni
  bilan failure; `settle_form_open()` va silent unverified-pass yo'li yo'q.

## Removed runner va test entrypointlari

### Outer `test_all_runner.py`
Status: superseded
Observed: 2026-05
Superseded: 2026-07-21
Source: historical smoke run va A-group trace yozuvlari
Replaced by: `scripts/run_tests.py`, `tests/test_setup/test_0_setup_runner.py`
va [modul runnerlari](module-runners.md#runner-qoidasi)
- Old behavior: setup va grouplar `test_all_runner.py` outer chaini
  orqali bitta yoki bir nechta wrapper test sifatida ishga tushirilgan.
- Old evidence: 2026-05-25 run 21 passed bo'lgan; 2026-07-20 A-group locator
  tuzatishi outer runner orqali tekshirilgan.
- Current behavior: har setup/group case alohida pytest item; `scripts/run_tests.py`
  kerakli runner fayllarini bevosita collect qiladi.

### Bitta `test_license.py` moduli
Status: superseded
Observed: 2026-06
Superseded: 2026-07
Source: historical setup structure
Replaced by: `tests/test_setup/test_10_buy_license.py` va
`tests/test_setup/test_11_attach_license.py`
- Old behavior: license sotib olish va userga ulash bitta
  `test_license.py` modulida saqlangan.

### A2 URL-only diagnostika harnessi
Status: superseded
Observed: 2026-07-07
Superseded: 2026-07-27
Source: Git `66f78a04` dagi `test_a2_new_forms.py`
Replaced by: `tests/test_forms/test_0_forms_runner.py` va `tests/test_forms/inventory/`
- Old behavior: 53 ta A2 route `direct`, `via_list` va `skip` modelida URL
  orqali admin/head profillarda diagnostika qilingan.
- Current behavior: faqat real menu/page-link yo'li yozilgan formalar current
  coverage hisoblanadi; 53 formalik inventar joriy test docstringida backlog
  konteksti sifatida saqlanadi.

### 2026-07 runner migratsiya verifikatsiyalari
Status: superseded
Observed: 2026-07-14..2026-07-21
Superseded: 2026-07-30
Source: historical setup va group run natijalari
Replaced by: `skills/smartup-guide/references/module-runners.md` current runner
qoidalari
- Old evidence: compact entity codelari bilan setup 02–19 o'tgan, Init Balance
  warehouse preconditionida to'xtagan.
- Old evidence: setup wrapperlari va A/B/C/Report caselari alohida Allure
  testlarga migratsiya qilinganda vaqtinchalik collection sonlari qayd etilgan.
- Current behavior: collection tarkibi `scripts/run_tests.py` targetlari va
  joriy runner fayllaridan olinadi; eski collection sonini hard-code qilma.

## Removed session recovery helper

### `install_session_keepalive()` avtomatik overlay recovery
Status: superseded
Observed: 2026-06-12
Superseded: 2026-07-02
Source: git commits `21bdc3c`, `f94b377`
Replaced by:
`skills/smartup-guide/references/forms/login.md#joriy-kodda-sessiya-qulf-recovery-handleri-yoq`
- Old behavior: har `login()`dan keyin `page.add_locator_handler(...)`
  o'rnatilib, timeout-warningda `Продолжить`, lock holatida esa parolni
  Angular modelga commit qilib `Войти` bosilar va overlay yopilishi kutilar edi.
- Current behavior: helper va uning `login()` caller'i `f94b377` refaktorida
  olib tashlangan; CI head `0670b8f`da avtomatik session-lock recovery yo'q.

## Superseded Filial Form Kontrakti

### Filial formasini A2 deb noto'g'ri tasniflash
Status: superseded
Observed: 2026-08-13
Superseded: 2026-08-13
Source: user; eski `skills/smartup-guide/references/forms/filial.md`
Replaced by: `skills/smartup-guide/references/forms/filial.md`
- Superseded xulosa: Filial list/add/view `smt-*` komponentli A2 forma deb
  tasniflanib, test `AngularBasePage`ga migratsiya qilingan.
- Current behavior: Filial test legacy Biruni `BasePage`ga qaytarildi va
  relevant setup run bilan tasdiqlandi.

## Superseded License Form Kontrakti

### License formasini A2 deb noto'g'ri tasniflash
Status: superseded
Observed: 2026-08-13
Superseded: 2026-08-13
Source: user; `test-results/allure-results/d9911418-1c48-4e7f-ab31-e5b6ec17f96a-result.json`
Replaced by: `skills/smartup-guide/references/forms/license.md`
- Superseded xulosa: license forma `/a2/...` route va `smt-*` komponentli deb
  tasniflanib, Buy/Attach `AngularBasePage`ga migratsiya qilingan.
- Current behavior: real route `/#/!<session>/biruni/kl/license_list`; forma
  legacy Biruni/AngularJS `b-*` komponentlarida va Buy/Attach `BasePage` bilan
  ishlaydi. Faqat serverga bog'liq skip policy yangi holatda saqlanadi.

## Superseded setup/group/Forms test naming qoidalari

### Setup/group/Forms runner va leaf fayllarini eski usulda nomlash
Status: superseded
Observed: 2026-07-31
Superseded: 2026-07-31
Source: user
Replaced by: `skills/write-test/references/project-rules.md` → `Setup, group va Forms runner/leaf fayllarini tartib bilan nomlash`
- Old behavior: setup runner `test_setup_runner.py`, setup leaf fayllari raqamsiz edi.
- Old behavior: group leaf fayllari raqamsiz, tartib faqat runner wrapper va Allure title ichida yozilar edi.
- Old behavior: runner fayli group nomini takrorlab `test_<group>_group_runner.py` ko'rinishida bo'lishi mumkin edi.
- Old behavior: Forms runner `test_forms_runner.py`, Forms leaf modullari raqamsiz edi.
- Current behavior: setup runner `test_0_setup_runner.py`, group runner `test_0_reports_runner.py`, Forms runner `test_0_forms_runner.py`; barcha leaf fayllar runner wrapper raqamiga mos prefix oladi.

## Removed BasePage helperlari

### Birlashtirilgan `save_and_expect_heading()` transition helperi
Status: superseded
Observed: 2026-07-01
Superseded: 2026-07-31
Source: user; `utils/base_page.py`; legacy test call-site'lari
Replaced by: `skills/smartup-guide/references/ui-patterns.md` →
`Legacy Save Transition Ochiq Yoziladi`
- Old behavior: legacy save, optional Biruni confirm, loader va target heading
  bitta ko'p parametrli `BasePage.save_and_expect_heading()` ichida
  birlashtirilgan edi.
- Current behavior: test action va assertionni ochiq yozadi:
  `base.click(name="Сохранить", exact=...)`, kerak bo'lsa
  `base.confirm_biruni(...)`, keyin `base.expect_page(heading=..., url=...)`.

## Superseded locator qoidalari

### Change Password uchun raw `#id.fill()` majburiy degan qoida
Status: superseded
Observed: 2026-07
Superseded: 2026-07-30
Source: `test_change_password.py`; local
`scripts/run_tests.py setup --headless` (`20 passed, 1 deselected`)
Replaced by: `skills/smartup-guide/references/forms/user.md`
- Old behavior: validation overlay `BasePage.input()` clickini to'sishi
  mumkinligi sabab raw `#current_password`/`#new_password`/
  `#rewritten_password.fill()` majburiy deb yozilgan edi.
- Current behavior: `BasePage.input(label=...)`, jumladan `Новый пароль`
  uchun `press_tab=True`, fresh user bilan to'liq Setup runida muvaffaqiyatli
  o'tdi.

### `Возврат (создание)` alertini application error deb hisoblash
Status: superseded
Observed: 2026-08-04
Superseded: 2026-08-04
Source: live UI; user correction
Replaced by:
`skills/smartup-guide/references/legacy-form-navigation.md#возврат-создание-administrator-draft-ogohlantirishi`
- Old behavior: `Возврат (создание)` ochilganda ko'ringan administrator draft
  cheklovi alerti Forms-03 uchun haqiqiy `APPLICATION_ERROR` deb qabul qilingan.
- Current behavior: foydalanuvchi bu xabar application error emas, balki admin
  faqat `Черновик` statusida saqlashi mumkinligini bildiradigan kutilgan biznes
  ogohlantirishi ekanini aniqlashtirdi.

## Eski server xatti-harakati

### PnL menyusining eski nomi va legacy route holati
Status: superseded
Observed: 2026-07-24
Superseded: 2026-08-04
Source: `app3.greenwhite.uz/xtrade` live UI; `smartup.online` live UI
Replaced by: `skills/smartup-guide/references/forms/pnl.md#quick-lookup`
- Old behavior: operatsion filialdagi `Финансы → Отчеты` yo'lida exact
  `PnL` menu itemi kuzatilgan va u
  `anor/rep/mkr/profit_and_loss` legacy route'ini bergan; test esa
  `menu_item="PnL"` bilan `/a2/anor/rep/mkr/pnl`ni kutgan.
- Current behavior: A2 `anor/rep/mkr/pnl` leaf matni
  `Отчет о прибылях и убытках`; exact `PnL` menuitem joriy UI'da yo'q.
  `Прибыль и убыток (PnL)` esa alohida legacy route bo'lib qolgan.

### Xtrade OnlyOffice ulanmagan davr
Status: superseded
Observed: 2026-06-12
Superseded: 2026-06-16
Source: CI run 27402337118
Replaced by: `skills/smartup-guide/references/orders.md` Custom Invoice Report
Template qoidasi
- Old behavior: xtrade'da custom invoice report endpointi OnlyOffice viewer
  o'rniga `.xlsx` attachment qaytargan; popup `url=':'`da qolgan.
- Current behavior: xtrade va smartup.online ikkalasida report OnlyOffice
  spreadsheet iframe ichida ochiladi.

## Superseded FormMonitor URL va shell qoidalari

### Forms-02 A2 precondition bloklanishi
Status: superseded
Observed: 2026-08-03
Superseded: 2026-08-11
Source: `test-results/logs/tests_smoke_test_forms_test_0_forms_runner.py__test_forms_02_a2_admin_20260803_142617.log`
Replaced by: `skills/smartup-guide/references/a2-migrated-forms.md`;
`skills/smartup-guide/references/forms/company-client.md`
- Old behavior: texnik `/a2/trade/intro/dashboard`da project `SFA` ko'rinsa
  ham eski helper `TRADE` triggerini kutib, A2 filial syncini bloklagan;
  birinchi case `TEST_BLOCKED`, qolgan 21 case `NOT_CHECKED` bo'lgan.
- Filialni tanlashning joriy tartibi [Forms qo‘llanmasida](a2-migrated-forms.md#test) keltirilgan.

### Canonical path exact tengligi va inventory shell authoritysi
Status: superseded
Observed: 2026-08-06
Superseded: 2026-08-11
Source: user; `tests/test_forms/monitoring/checks/url.py`;
`tests/test_forms/monitoring/monitor.py`;
`tests/test_forms/monitoring/suite_runner.py`
Replaced by: `skills/smartup-guide/references/form-monitor/check-url.md`;
`skills/smartup-guide/references/form-monitor/check-title.md`
- Old behavior: URL check canonical pathni inventory pathga exact tenglashtirar,
  keyingi title check esa suite/inventory bergan shellga tayanar edi.
- Current behavior: inventory path actual URL ichida mavjud bo'lishi yetarli;
  destination shell actual URLdan bir marta aniqlanib loader,
  application-error, content-ready va title checklarga parametr sifatida
  uzatiladi.

### Record-dependent Forms caselarini target bo'yicha ajratish
Status: superseded
Observed: 2026-08-18
Superseded: 2026-08-18
Source: user; user correction
Replaced by:
`skills/write-test/references/project-rules.md#user-reported-form-crud-coverage-ui-testlarda-kengaytiriladi`
- Old behavior: `_edit` va `_view` alohida pytest case bo'lib, har biri `_add`
  orqali o'z recordini yaratishi kerak deb talqin qilingan edi.
- Current behavior: form-specific UI testcase o'zi yaratgan record bilan
  `list -> add/save -> view -> edit/save -> final view` lifecycle'ini boshidan
  oxirigacha bajaradi.

### Alohida universal CRUD Forms subsystemi
Status: superseded
Observed: 2026-08-18
Superseded: 2026-08-18
Source: user; user correction
Replaced by:
`skills/write-test/references/project-rules.md#user-reported-form-crud-coverage-ui-testlarda-kengaytiriladi`
- Old behavior: yangi `test_crud_forms` mexanizmi bitta form familyning `list`,
  `add`, `view` va `edit` holatlarini FormMonitor orqali boshqarishi kerak deb
  rejalashtirilgan edi.
- Current behavior: alohida universal CRUD framework yaratilmaydi; kerakli CRUD
  qadamlar mavjud yoki yangi form-specific business UI testlarga qo'shiladi.

## Superseded integration report qoidalari

### CisLink global skip va legacy settings modal
Status: superseded
Observed: 2026-06-12
Superseded: 2026-08-20
Source: `smartup.online` live Chromium UI
Replaced by: `skills/smartup-guide/references/forms/cislink.md`
- Old behavior: Smartup Online CisLink formasida `Настройки` inline paneli bor,
  Xtrade'da esa template-based forma bo'lgani uchun deploymentlar farqi sabab
  Report-01 global skip qilinishi kerak deb yozilgan edi.
- Current behavior: `smartup.online` ham template-based main formaga migratsiya
  qilingan; `Настройки` yo'q, `Шаблоны` orqali alohida template list/create
  formasi ochiladi va global skip olib tashlangan.

### Optimum `Все филиалы` va sticky loader gap
Status: superseded
Observed: 2026-07-23
Superseded: 2026-08-20
Source: `smartup.online` live Chromium UI
Replaced by: `skills/smartup-guide/references/forms/integration-reports.md#optimum-optimum`
- Old behavior: main formada `Все филиалы` default checked va birinchi generate
  ortidan sticky overlay ikkinchi generate'ni bloklaydi deb qabul qilingan.
- Current behavior: joriy main formada `Все филиалы` controli yo'q; test real
  period, settings va bitta ZIP export kontraktini tekshiradi.

### Integration Two to'rtta XML download flowi
Status: superseded
Observed: 2026-07-23
Superseded: 2026-08-20
Source: `smartup.online` live Chromium UI
Replaced by: `skills/smartup-guide/references/forms/integration-reports.md#integration-two--monolith-integration_two`
- Old behavior: `URL=https` saqlab to'rtta exchange mode uchun XML download
  kutilgan; balance va internal movement modelari qamrab olinmagan.
- Current behavior: [Report-06](forms/integration-reports.md#endpoint-preconditioni-va-xml-natijalari)
  tanlangan rejimga mos URLni tekshiradi va oltita XML fayl yuklanishini talab qiladi.

### CisLinkni faqat side-effectsiz forma kontrakti sifatida tekshirish
Status: superseded
Observed: 2026-08-20
Superseded: 2026-08-20
Source: user correction; live Chromium UI
Replaced by: `skills/smartup-guide/references/forms/cislink.md#end-to-end-test-flowi`
- Old behavior: template yo'q filialda Report-01 create formasini ochib,
  hech narsa saqlamasdan yopar va generate/download qilmas edi.
- Current behavior: test code'ga tegishli template yaratadi yoki tanlaydi,
  report sanasini beradi va CisLink ZIP downloadni majburiy tekshiradi.

### `b_input(select_first=True)` qidiruv natijasini tanlashi
Status: superseded
Observed: 2026-08-20
Superseded: 2026-08-20
Source: user correction; `utils/base_page.py`; `utils/angular_base_page.py`
Replaced by: `skills/smartup-guide/references/ui-patterns.md#select_first-va-search_text-kontrakti`
- Old behavior: `select_first=True` bilan `search_text` birga berilib, qidiruvdan
  keyingi birinchi visible option tanlanar edi.
- Current behavior: `select_first=True` qidiruvsiz birinchi optionni tanlaydi;
  non-empty `search_text`ning o'zi qidirib, qaytgan birinchi optionni tanlaydi.

### Template-based reportda mavjud template'ni qayta ishlatish
Status: superseded
Observed: 2026-08-20
Superseded: 2026-08-20
Source: user correction; `tests/test_reports/test_01_cislink.py`; `test_03_saleswork.py`; `test_05_spot.py`
Replaced by: `skills/smartup-guide/references/forms/cislink.md#end-to-end-test-flowi`; `skills/smartup-guide/references/forms/integration-reports.md#saleswork-saleswork`; `skills/smartup-guide/references/forms/integration-reports.md#spot2d-spot`
- Old behavior: CisLink, SalesWork va Spot2D testlari code'ga tegishli template
  mavjud bo'lsa uni qayta ishlatar, faqat topilmasa yangi template yaratar edi.
- Current behavior: uchala template-based report har bir run uchun UUID suffixli
  yangi template yaratadi, aynan shu template tanlanganini tekshiradi va shu
  bilan reportni download qiladi.

### Har bir listda table fieldni search field sifatida yoqish
Status: superseded
Observed: 2026-08-27
Superseded: 2026-08-27
Source: live UI `*/a2/trade/tvt/visit_list`
Replaced by: `skills/smartup-guide/references/ui-patterns.md#list-va-grid-setting`;
`skills/smartup-guide/references/forms/visit-list.md`
- Old behavior: grid settingdagi har qanday table field shu nom bilan search
  settingda ham mavjud deb qabul qilinar edi.
- Current behavior: search fieldlar formaga bog'liq; Visit listda `ИД` table
  fieldi mavjud, ammo `Настройки поиска` dialogida `ИД` yo'q.


## Skills auditida ajratilgan eski kontraktlar

### Eski scheduler va UI timeout ko‘rsatmalari
Status: superseded
Superseded: 2026-11-16
Source: avvalgi `telegram-ci.md` va `testing-debug.md` yozuvlari
- Eski CI hujjatida dispatch har soatning 17-daqiqasida deb yozilgan.
  Joriy [kunlik jadval](../../maintain-test-infra/references/telegram-ci.md#current-architecture)
  bot konfiguratsiyasidan olinadi.
- Eski debug hujjatida context uchun 10/20 soniya va helperlarda lokal
  timeoutlar ko‘rsatilgan. [Joriy UI timeout](testing-debug.md#browser-va-page-object-uchun-ui-timeout)
  context hamda page-objectlar ishlatadigan umumiy qiymatni ko‘rsatadi.

### Company mode, flow yo'llari va runner defaultlari
Status: superseded
Observed: 2026-08
Superseded: 2026-09-18
Source: audit oldidan current skill reference'lari; joriy `scripts/runner/environment.py`, `scripts/run_tests.py`, `pytest.ini`
Replaced by: `skills/project-guide/references/project-context.md`; `skills/smartup-guide/references/module-runners.md`
- Old behavior: `CREATE_COMPANY=1` / `--create-company` create rejimini
  tanlagan; `COMPANY_CODE=0` saqlangan company kodiga sentinel sifatida yozilgan.
  Joriy validator `COMPANY_CODE=0`ni rad etadi; create mode `COMPANY_CODE=1`.
- Old guidance: page-objectlar `utils/*.py`, domain flowlar
  `tests/flows/` ichida edi. Joriy joylashuv `utils/base_pages/` va
  consumer domaini yonidagi flow papkalari.
- Old guidance: GitHub cron va eski Setup + buyurtma CI Smoke targeti, pytest
  `--maxfail=3`. Joriy [Telegram CI](../../maintain-test-infra/references/telegram-ci.md#current-architecture)
  va modul runnerlari `--maxfail=0` ishlatadi. Audit sanasi deploy/migratsiya sanasi emas.

### Integration report default load timeouti
Status: superseded
Observed: 2026-08-24
Superseded: 2026-09-18
Source: avvalgi `testing-debug.md` trace-confirmed entrysi
Replaced by: `tests/test_reports/flow_report/report_helpers.py::open_report`
- Eski helper `page.goto()`da default `load`ni 20 sekund kutgan; caller
  timeouti faqat keyingi `expect_page()`ga uzatilgan. Trace'da forma allaqachon
  render bo'lgan, ammo navigation timeout bo'lgan. Joriy helper `commit`ni
  kutadi va ikkala bosqichga explicit timeout uzatadi.

### A2 URL-only va eski menu-track natijalari
Status: superseded
Observed: 2026-07-07..2026-07-29
Superseded: 2026-09-18
Source: avvalgi `a2-migrated-forms.md` run qaydlari; historical A2 URL-only harness
Replaced by: `skills/smartup-guide/references/a2-migrated-forms.md#test`
- 2026-07-07 URL diagnostikasi: admin kompaniyada 30 yozuv (28 direct,
  1 via-list, 1 skip), head kompaniyada 23 yozuv (14 direct, 8 via-list,
  1 skip); umumiy 2 pytest item passed deb qayd etilgan.
- Eski qayddagi “barcha A2 formalar sog'lom” xulosasi faqat o'sha muhit va
  vaqtdagi diagnostikaga tegishli; joriy dostup/coverage dalili emas.
- 2026-07-08 menyu auditi 24 route/actionni qayd etgan. Keyingi inventory
  va add/edit coverage o'zgargani sabab bu son hozirgi case soni emas.
- 2026-07-27 menu-track runlarida dastlab 20/20, keyin 22/22 (123.45s)
  passed qayd etilgan. 2026-07-29 Forms-02 runlari 22/22 (137.19s va
  reporting verificationda 136.83s) passed bo'lgan.
- Joriy Forms runneri `FormMonitor` va `run_form_cases`dan foydalanadi.
  Sarlavhani alohida tekshiradi.
- 2026-07 live title kuzatuvi: PnL title'i `PnL`, shelf-share title'i
  `Конструктор отчётов по доле на полке`. Menyu matni va document title bir
  xil bo'lishi shart emas; joriy qoida title check reference'ida.

### Natural person view helperi
Status: superseded
Observed: 2026-07
Superseded: 2026-09-18
Source: avvalgi natural-person dossier; joriy `tests/test_setup/flow_setup/flow_natural_person.py`
Replaced by: `skills/smartup-guide/references/forms/natural-person.md#test-arxitekturasi`
- Eski `check_natural_person_view` helperi va create ichida list/add ochilishi
  haqidagi tavsif joriy kodga mos emas. Hozir list/create/view/close alohida
  `step_name` qabul qiladigan flowlar; biznes assertionlar testcase ichida.
