---
name: write-test
description: Use when Smartup Playwright yoki pytest uchun API setup, Order va Purchase regression, Smoke, Forms testlarini yozish, moslash yoki Selenium testini migratsiya qilish so‘ralsa.
---

# Smartup testini yozish

## Skill Chegarasi

Bu skill testcase behaviori, test artifacti va unit-test scope'ini egallaydi.
Bir nechta testda takrorlanadigan UI choreography `new-flow`ga topshiriladi;
test execution va run summary `run-smoke` ownerligida qoladi.

## Avval o'qish

Yangi autotest qamrovini tanlashda [Smartup QA yo‘l xaritasi](../project-guide/references/autotest-roadmap.md)dan tegishli chorak va biznes natijasini ol.

### Biznes testi uchun UI yoki API tanlash

Status: user-reported
Verified: 2026-11-27
Source: foydalanuvchi — biznes testini tanlash va setupni tezlashtirish qoidasi

- Biznes amalini boshidan oxirigacha UI’da bajarib, natijasini tekshirish mumkin bo‘lsa, testni UI’da yoz. Shu amalni alohida API testi bilan takrorlama.
- Amalni UI’da bajarish imkoni bo‘lmasa yoki tashqi tizim bilan ma’lumot almashinuvi tekshirilsa, tegishli bosqichni API orqali tekshir.
- Bir xil amal ko‘p marta kerak bo‘lsa, birinchi bajarilishini UI’da tekshir. Keyingi takrorlarni tezlashtirish uchun API’dan foydalanish mumkin.
- Kundalik runlarda API setup test ma’lumotlarini tez tayyorlaydi. Relizda UI setup ham ishga tushiriladi.

### Vazifaga mos manbalar

1. Smartup forma/UI vazifasida `skills/smartup-guide/SKILL.md` va aniq
   `references/forms/<slug>.md` dossierini o'qi.
2. Batafsil loyiha qoidalari uchun
   [references/project-rules.md](references/project-rules.md)dagi faqat
   relevant bo'limni o'qi:
   - oddiy setup/leaf test → `Test fayl shabloni`, `Asosiy qoidalar`;
   - runner/fixture/dependency → `Runnerga qo'shish`, `Loyiha xususiyatlari`;
   - Selenium/codegen → `Selenium migratsiya source fayli`;
   - yangi navbar Forms suite → avval
     [references/navbar-form-suite.md](references/navbar-form-suite.md), so'ng
     `Form-opening smoke suite arxitekturasi`;
   - forma uchun funksional avtotest (validatsiya, lookup, Save/Cancel,
     qayta ochish yoki import) → `references/form-regression.md`;
   - Order regression scope yoki yangi Order testcase →
     [references/order-test-coverage.md](references/order-test-coverage.md);
   - har qanday kod/test o'zgarishi → `Unit test qo'shmaslik va run qilmaslik`;
   - group test → `Group testcase mustaqilligi, flow chegarasi va
     BasePage-first`, undagi `API va Web testcase chegarasi`, so'ng
     `Setup va Group test execution modeli`.
3. O'xshash amaldagi test, flow va mos page-object API'larini tekshir.

## Majburiy invariantlar

- Smoke leaf uchun `run_<name>` va mustaqil `test_<name>` shablonini ishlat.
  [Mustaqil Smoke testlari](references/project-rules.md#group-testcase-mustaqilligi)
  boshqa test yaratgan holatga suyanmaydi.
- Regressionda [Order](../../tests/regression/test_orders/groups.py) yoki
  [Purchase](../../tests/regression/test_purchases/groups.py) registrini tanla.
  Guruhlar bir-biridan mustaqil. Bitta guruh ichidagi qadamlar
  [aniq e’lon qilingan bog‘liqliklar](references/order-test-coverage.md#yangi-order-biznes-oqimini-suitega-qoshish)
  orqali ishlaydi. [Runner va biznes funksiyalari](../../tests/regression/README.md)ni ajrat.
- Flow testcase'ni yashirmaydi: faqat ko'p test uchun majburiy yoki aynan bir
  xil takrorlanadigan UI choreography flowga chiqariladi. Scenario tayyorlash,
  biznes validation va expected resultlar `run_*` ichida qoladi.
- Migratsiyaga mos testlarda `AutoBasePage` joriy URLga qarab mos
  `BasePage`/`AngularBasePage`ni tanlaydi; explicit DOM primitive'lari alohida
  qoladi. [Page-object kontrakti](../smartup-guide/references/ui-patterns.md#page-object-tanlash)ga amal qil.
- Mavjud page-object helperi bo'lsa raw locator/local wrapper yozma.
- Shell shartlari va yetishmayotgan base-page API uchun
  [AutoBasePage tasdiq qoidasi](../project-guide/SKILL.md#autobasepage-va-base-page-api-tasdigi)ga amal qil.
- Har testda `pytestmark`, o‘qiladigan Allure nomi, raqamlangan docstring qadamlar
  va mos `allure.step`lar bo‘lsin. API setup va regressiya uchun
  [Allure nomlash qoidasiga](../maintain-test-infra/references/reporting.md#api-setup-va-regressiyada-test-nomlari) amal qiling.
- Har bir yangi page/form/modal ochilishi alohida `with allure.step(...)`
  chegarasida bo'lsin: transition actioni va undan keyingi
  `base.expect_page(heading=...)` bir step ichida turadi; bitta step ichida
  ketma-ket ikki yangi sahifa ochilmaydi.
- Fixture'ni import qilma. `save_data`/`load_data` fixture emas, ular
  `utils.data_store`dan import qilinadi. `save_data` setup baseline'ni group testlarga
  uzatish yoki tashqi artefakt uchun ishlatiladi; group testcase sibling
  consumer uchun data saqlamaydi.
- URL/credential hardcode qilma. Lokal `.env` mavjud bo'lsa u yutadi; aks
  holda runner/pytest CLI va shell env ishlaydi.
- User unit testni aynan so'ramasa yangi unit test qo'shma va mavjud unit test
  fixture/expectationlarini o'zgartirma; implementatsiya buyrug'i bunga ruxsat emas.
- `time.sleep`, hardcoded timeout va UI holati uchun Python `assert` ishlatma.

## Ish tartibi

1. API setup, regression, UI Smoke, Forms yoki mustaqil test turini aniqlash.
2. Test data, shared setup baseline va testcase ichidagi preconditionlarni
   belgilash; sibling testcase dependency yaratmaslik.
3. Mos dossier va mavjud koddan navigation, locator va page-objectni tanlash.
4. `run_*` + `test_*` yoki runner wrapperni yozish.
5. Kerak bo'lsa runner target/path mappinglarini yangilash.
6. Tekshirishda `run-smoke` skillidagi user-reported execution qoidasiga amal qilish.
7. Yangi Smartup faktini va ownerini bildir. Dossier/reference tahriri ham
   tasdiqlangan bo‘lsa [learn](../learn/SKILL.md) orqali yoz.
