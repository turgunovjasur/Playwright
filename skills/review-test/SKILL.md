---
name: review-test
description: Use when Smartup Playwright/pytest testi, runneri yoki reusable flowi sifat, barqarorlik, Allure, fixture, page-object, dependency yoxud anti-pattern bo'yicha review qilinishi kerak bo'lsa.
---

# Test Kodni Review Qilish

Fayl: `$ARGUMENTS`

## Skill Chegarasi

Bu skill kod/diffning static sifat review'ini egallaydi va o'z-o'zidan fix
ruxsati bermaydi. Real log, trace yoki failed run root cause'i kerak bo'lsa
`debug-test`; testni ishga tushirish kerak bo'lsa `run-tests`ga handoff qil.

## Review tekshiruv ro'yxati

### 1. Allure integratsiyasi
- [ ] UI leaf va wrapper uchun `pytestmark` hamda `@allure.title` tekshirildi.
- [ ] API setup, Order va Purchase modullarida [umumiy dekorator](../maintain-test-infra/references/reporting.md#api-setup-va-modullarda-test-nomlari)
  nom va tur beradi. Qo‘shimcha `@allure.title` talab qilinmaydi.
- [ ] Muhim qadamlar `with allure.step()` bilan ajratilgan
- [ ] Attach (screenshot, log) kerakli joylarda qo'shilgan

### 2. Artefakt turini aniqlash

- UI leaf — `run_*` va mustaqil `test_*`. Setup va guruh wrapperlari tegishli leaf’ni chaqiradi.
- [Forms](../write-test/references/navbar-form-suite.md#forms-runner) har forma uchun alohida parametr oladi.
- [Order va Purchase](../write-test/SKILL.md#majburiy-invariantlar) uchun registr, tayyorlovlar,
  biznes natijasi va shu guruh ichidagi `order_requires` bog‘liqliklarini solishtir.
- Reusable flow/helper: bir nechta testda ishlatiladigan UI choreography.

Bir turga tegishli qoidani boshqa turga xato sifatida qo'llama.

### 3. Fixture ishlatilishi
- [ ] `session_page` session-scoped testlarda, `page` izolyatsiyali testlarda
- [ ] `code` fixture to'g'ri ishlatilgan (import qilinmagan, parametr sifatida kelgan)
- [ ] `save_data`/`load_data` `utils.data_store`dan import qilingan; pytest
  fixture parametri sifatida so'ralmagan
- [ ] `save_data` faqat downstream consumer bo'lsa ishlatilgan; kerak bo'lmagan
  test majburan data-store'ga yozmaydi
- [ ] Downstream qiymat default fail-fast `load_data` orqali olinadi; optional
  key uchungina `allow_missing=True` beriladi
- [ ] `logger` xato loglash uchun to'g'ri ishlatilgan

### 4. BasePage-first (majburiy)
- [ ] Test/flowdagi UI shell dispatchi va yetishmayotgan API
  [AutoBasePage tasdiq qoidasi](../project-guide/SKILL.md#autobasepage-va-base-page-api-tasdigi) bo'yicha tekshirilgan
- [ ] `AutoBasePage` yoki sahifaga mos explicit `BasePage`/`AngularBasePage`
  ishlatilgan; importlar `utils.base_pages`dan. URL bo'yicha dispatchni
  selector fallbacki bilan aralashtirish deb hisoblama
- [ ] UI primitive uchun mos page-object metodi avval ishlatilgan:
  `expect_page`, `grid`, `grid_cell`, `grid_controller`, `text`, `form_view`,
  `input`, `select`/`b_input`, `switch`/`checkbox`, `confirm_biruni`,
  `close_biruni_alert`, `wait_for_loader`
- [ ] Mos page-object metodi mavjud bo'lsa raw `page.locator()`,
  `page.get_by_role()` yoki local wrapper ishlatilmagan; raw locator faqat helper
  mavjud bo'lmagan UI harakati uchun qolgan

### 5. Locator sifati
- [ ] Maxsus actionga raw locator kerak bo‘lsa, yuqoridagi BasePage tasdiq qoidasi tekshirilgan va Playwright locatori ishlatilgan
- [ ] `expect(locator).to_be_visible()` ishlatilgan (Python `assert` emas)
- [ ] Hard-coded `wait_for_timeout()` ishlatilmagan
- [ ] Locatorlar barqaror (ID, data-testid yoki semantik CSS)

### 6. Test va runner dependency
- [ ] Leaf test boshqa leaf testning pytest wrapperini import qilmaydi
- [ ] Runner tegishli leaf `run_*` funksiyalarini import qilishi mumkin
- [ ] Reusable UI ketma-ketligi flow/helper orqali ulashiladi
- [ ] Test boshqa groupning page state yoki data prefixiga suyanmaydi
- [ ] Test muvaffaqiyatsiz bo'lganda aniq xato xabari chiqadi

### 7. Anti-patternlar
- [ ] `time.sleep()` yo'q (o'rniga `expect(...).to_be_visible()`)
- [ ] `try/except` bilan xatolar yashirilmagan
- [ ] Hardcoded URL/credential yo'q; lokal `.env` mavjud bo'lsa undan, aks
  holda runner/pytest CLI yoki shell env'dan olinadi
- [ ] Testcase-specific biznes qadamlar `run_*` ichida; faqat bir nechta testda
  takrorlanadigan UI choreography flow/helperga ajratilgan
- [ ] Dublikat test qadamlari yoki takrorlanadigan UI flowlar aniqlansa, ularni flow/helperga ajratish bo'yicha foydalanuvchiga xabar berilgan
- [ ] Testcase noto'g'ri, ortiqcha yoki biznes flowga mos kelmasa, muammo alohida ko'rsatilgan

## Natija formati

Har bir muammo uchun:
- **Muammo**: nima xato
- **Joyi**: fayl:qator
- **Yechim**: qanday tuzatish kerak

Oxirida umumiy baho: `Yaxshi / O'rta / Qayta ko'rib chiqish kerak`

## Loyiha Xususiyatlari

### UI run isolation
- Setup/group UI flowlarda har bir `run_*` o'z ro'yxat sahifasiga defensive `navigate_to(...)` qilishi kerak; session/page holatini oldingi qadamdan meros olish flaky dependency hisoblanadi.

### Dalilga asoslangan review
- Muammo sifatida faqat ko'rilgan kod, test natijasi yoki tegishli Smartup dossierida tasdiqlangan holatni yoz; boshqa testdan olingan taxminni fakt sifatida kiritma.

### Legacy va A2 Angular page-object chegarasi
- `BasePage` legacy, `AngularBasePage` A2 DOM primitive'larini saqlaydi.
  `AutoBasePage` joriy URL bo'yicha ulardan birini tanlaydi; xatoda boshqa DOM
  helperiga fallback qilmaydi. To'liq
  [kontrakt](../smartup-guide/references/ui-patterns.md#page-object-tanlash)ni tekshir.

### Forms runner hisoboti
- Menu orqali forma ochadigan batch testlarda Allure va terminal hisobotining
  har bir qatori filial, navbar tab, menu ustuni, tekshirilgan forma, kutilgan
  URL va haqiqiy URLni ko'rsatishi shart; pass summary pytest capture
  tugagach `pytest_terminal_summary` orqali chiqariladi.
