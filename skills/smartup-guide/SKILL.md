---
name: smartup-guide
description: Use when Smartup sahifasi, formasi, biznes qoidasi, UI joylashuvi, contract/order flowi, locator, modal, grid, navigation yoki domain xatti-harakati bilan ishlash kerak bo'lsa.
---

# Smartup Guide

Bu skill Smartup bo'yicha bilimlarni tez topish uchun index vazifasini bajaradi. Batafsil bilimlar `references/` ichida domainlarga bo'lingan.

## Mundarija

- [Qidirish tartibi](#qidirish-tartibi)
- [Ishonchlilik modeli](#ishonchlilik-modeli)
- [Skill chegarasi](#skill-chegarasi)
- [Reference xarita](#reference-xarita)
- [Form dossier ro'yxati](#form-dossier-royxati-toliq)
- [Form dossier qoidasi](#form-dossier-qoidasi)
- [Bilim qo'shish formati](#bilim-qoshish-formati)
- [Tekshirish](#tekshirish)
- [Asosiy eslatma](#asosiy-eslatma)

## Qidirish Tartibi

1. User so'rovidagi domainni aniqlash: contract, order, list/grid, Biruni error, setup/debug.
2. Agar so'rov aniq forma haqida bo'lsa, avval `references/forms/<form-slug>.md` dossier faylini o'qi.
3. Foydalanuvchi formani UI'da qayerdan topishi, qaysi filialda ko'rinishi yoki
   menu/page-link/dropdown yo'lini so'rasa,
   `references/legacy-form-navigation.md`ni o'qi.
4. Forma rasmi kerak bo'lsa, avval shu skill ichidagi `references/forms/screenshots/<form-slug>/` papkasidan ol; `test-results` vaqtinchalik output bo'lgani uchun doimiy bilim manbasi sifatida ishlatilmasin.
5. Keyin kerak bo'lsa quyidagi domain reference fayllardan faqat keraklisini o'qi.
6. Agar kerakli bilim topilmasa, ruxsat etilgan UI/kod/trace dalilidan aniqlab,
   natijani ayt. Dossier/reference'ga yozish faqat `learn`dagi write-back
   tasdig'i mavjud bo'lsa bajariladi; savolga javob berish avtomatik yozish emas.

## Ishonchlilik Modeli

Dalil kuchini [project-guide](../project-guide/SKILL.md#authority) bo‘yicha bahola.

- `user-reported` bilimni test/kod o'zgartirish uchun tasdiqlangan fakt sifatida
  ishlatma; avval code, trace yoki live UI bilan tekshir.
- `code-confirmed` UI aynan shunday render bo'lishini emas, faqat joriy kod
  kontraktini tasdiqlaydi.
- `Verified` sanasi eski bo'lsa bilim avtomatik noto'g'ri bo'lmaydi, lekin
  locator, menu, URL va serverga bog'liq xatti-harakatni qayta tekshir.
- `Status`, `Verified`, `Source` to'liq bo'lmagan eski entryni joriy bilimga
  nomzod deb ol, ammo riskli qarordan oldin manbasini qayta tasdiqla.
- `references/history.md` faqat tarixiy kontekst; undagi qoidani current truth
  sifatida ishlatma.
- Dalillar zid bo‘lsa, javobda eng kuchli joriy manbaga tayan. Eskirgan fakt
  va ownerini bildir. Reference va tarixni faqat [learn](../learn/SKILL.md)
  bo‘yicha write-back tasdiqlanganda yangila.

## Skill Chegarasi

Bu yerda Smartup formalari va biznes qoidalari saqlanadi. Kod yozish, ishga
tushirish va diagnostika uchun [vazifaga mos skillni tanla](../project-guide/SKILL.md#ownership-va-routing).
Ish tartibini domain fayllariga ko‘chirma.

## Reference Xarita

- Forma dossierlari: [references/forms/](references/forms/)
- Contract va contract shartlari: [references/contracts.md](references/contracts.md)
- Order biznes qoidalari va flowlar: [references/orders.md](references/orders.md)
- [Order Beta uchun Telegramdagi QA ssenariylari](references/order-beta-telegram-scenarios.md)
- Order yopish va client settlement scenario coverage:
  [references/order-settlement-scenarios.md](references/order-settlement-scenarios.md)
- UI runner setup zanjiri: [references/module-runners.md](references/module-runners.md)
- Smartup UI, locator, modal, grid patternlari: [references/ui-patterns.md](references/ui-patterns.md)
- Legacy formalarni foydalanuvchi UI'da topish yo'llari, filial ko'rinishi,
  page-link va dropdown actionlari:
  [references/legacy-form-navigation.md](references/legacy-form-navigation.md)
- A2 (migratsiya qilingan yangi) formalar, A2 menu-tracklari va URL/error
  signallari: [references/a2-migrated-forms.md](references/a2-migrated-forms.md)
- Test setup, debug va screenshot arxivi: [references/testing-debug.md](references/testing-debug.md)
- FormMonitor hard-check kontraktlari:
  [references/form-monitor/](references/form-monitor/)
  - [check_url](references/form-monitor/check-url.md)
  - [check_loader](references/form-monitor/check-loader.md)
  - [check_application_error](references/form-monitor/check-application-error.md)
  - [check_content_ready](references/form-monitor/check-content-ready.md)
  - [check_title](references/form-monitor/check-title.md)
- Superseded qoidalar va tarixiy dalillar: [references/history.md](references/history.md)

## Form Dossier Ro'yxati (to'liq)

Setup formalar:
- [company.md](references/forms/company.md) — Company yaratish, shablonlar, security sozlama
- [license.md](references/forms/license.md) — Litsenziya sotib olish va foydalanuvchiga ulash
- [filial.md](references/forms/filial.md) — Filial yaratish
- [sector.md](references/forms/sector.md) — Наборы ТМЦ yaratish
- [product.md](references/forms/product.md) — ТМЦ yaratish va narx belgilash
- [robot.md](references/forms/robot.md) — Штат (xodim) yaratish
- [payment-type.md](references/forms/payment-type.md) — Типы оплат ulash
- [price-type.md](references/forms/price-type.md) — Narx turi yaratish
- [currency-view.md](references/forms/currency-view.md) — Valyuta ko'rish va kurs qo'shish modali
- [room.md](references/forms/room.md) — Рабочая зона yaratish va prikreplenie
- [warehouse.md](references/forms/warehouse.md) — Asosiy ombor view'i va ID olish
- [user.md](references/forms/user.md) — Foydalanuvchi, rol, ruxsatlar, parol
- [legal-person.md](references/forms/legal-person.md) — Yuridik shaxs
- [natural-person.md](references/forms/natural-person.md) — Jismoniy shaxs
- [login.md](references/forms/login.md) — Login sahifasi

Biznes formalar:
- [supplier.md](references/forms/supplier.md) — A2 supplier CRUD, row amallari, TМЦ biriktirish va purchase-tab xatosi
- [visit-list.md](references/forms/visit-list.md) — A2 vizitlar ro'yxati, ID ustuni va web verification
- [order-list.md](references/forms/order-list.md) — Order ro'yxati, row selection va action tugmalari
- [order-add.md](references/forms/order-add.md) — Order yaratish
- [client-payment.md](references/forms/client-payment.md) — Client to'lovi yaratish va o'tkazish
- [client-offset.md](references/forms/client-offset.md) — Client qarzi, oldindan to'lov va o'zaro hisob-kitob
- [order-list-view-settings.md](references/forms/order-list-view-settings.md) — Order list table va widget ko'rinishi sozlamalari
- [order-product-list.md](references/forms/order-product-list.md) — Order uchun ommaviy TMC tanlash
- [order-import.md](references/forms/order-import.md) — Excel orqali order TMC importi
- [contract-view.md](references/forms/contract-view.md) — Kontrakt ko'rish
- [company-client.md](references/forms/company-client.md) — Kompaniya OAuth2 klientlari, A2/filial konteksti
- [pnl.md](references/forms/pnl.md) — PnL menyu yo'li va legacy/A2 migratsiya holati
- [init-balance.md](references/forms/init-balance.md) — Boshlang'ich TMC qoldiq hujjati
- [action.md](references/forms/action.md) — Акция (aksiya/chegirma)
- [cislink.md](references/forms/cislink.md) — CIS link integratsiya
- [integration-three.md](references/forms/integration-three.md) — Integration Three hisobotlar
- [integration-reports.md](references/forms/integration-reports.md) — Integratsiya hisobotlari
- [marking-stocktaking-list.md](references/forms/marking-stocktaking-list.md) — Markirovka inventarizatsiyasi ro'yxati va test dostup holati

## Form Dossier Qoidasi

Har bir muhim forma uchun bitta dossier fayl bo'lsin:

```text
references/forms/<form-slug>.md
```

Dossier ichida shu mavzu bo'yicha bir harakatda kerak bo'ladigan ma'lumotlar turadi:

- `Quick Lookup`: form slug, URL pattern va navigation
- `Screenshot Paths`: aniq asset pathlari yoki `N/A`
- `Known Locators`: asosiy locatorlar yoki `N/A`
- `Flow And Tests`: mavjud flow/helper/test fayllari yoki `N/A`
- `Business Rules`: forma bilan bog'liq joriy qoidalar
- `Known Issues`: debug note yoki `N/A`

Yangi dossierda shu olti bo'limni ishlat. Mavjud dossierga tegilganda yetishmagan
bo'limlarni bosqichma-bosqich to'ldir. Buni validator
`dossiers_without_canonical_sections` ratcheti majburlaydi: kanonik bo'limi
yetishmagan dossier soni ko'paysa error beradi, kamaysa esa baseline'ni shu
o'zgarishda pasaytirishni talab qiladi. Screenshotlarni doim
`references/forms/screenshots/<form-slug>/` ichida arxivla va dossierda aniq
filename bilan ko'rsat; faqat papka nomini yozish yetarli emas.

Misol: contract view haqida so'ralganda avval [references/forms/contract-view.md](references/forms/contract-view.md) o'qiladi.

## Bilim Qo'shish Formati

[Umumiy yozuv shakli](../learn/SKILL.md#entry-formati)ga Smartup uchun
`Tags`, forma yoki oqim nomi va testda tekshiriladigan natijani qo‘sh.
Bir nechta dalil bo‘lsa, eng kuchli statusni tanla va barcha manbalarni
`Source`da ko‘rsat.

## Tekshirish

Har qanday skill yoki bilim bazasi o‘zgarishidan keyin repo validatorini
ishga tushir. U Smartup bilim bazasi tekshiruvlarini ham bajaradi.

```bash
./.venv/bin/python skills/scripts/validate_skills.py
```

Validator Markdown havolalari, dossier indeksi, repo yo‘llari, dalil manbalari,
mundarija va skrinshotlarni tekshiradi. Legacy provenance, JSON sidecar va
kanonik dossier bo'limlari qarzi ratchet bilan nazorat qilinadi: kamayishi
mumkin, lekin yangi o'zgarishda ko'paymasligi kerak. Qarzni kamaytirsang
validator ichidagi baseline'ni ham shu o'zgarishda pasaytir. Errorlarni
tuzatmasdan ishni yakunlama.

## Asosiy Eslatma

- Smartup bo'yicha yangi biznes qoida, UI xatti-harakati, xato sababi yoki
  locator topilsa, `learn` orqali mos owner va write-back tasdig'ini tekshir.
  Tasdiq bo'lsa mos reference'ga yoz; avval berilgan aniq ruxsatni qayta so'rama.
- Legacy formaning navbar/menu/page-link/dropdown yo'li va filial ko'rinishi
  global navigatsiya bilimidir: uni `references/legacy-form-navigation.md`ga
  yoz, forma A2 bo'lmasa `a2-migrated-forms.md`ga qo'shma.
- Reference/dossierlarga **statik/literal test data yozilmaydi**. Qiymatlar
  doim parametrik ko'rinishda yoziladi: `user-pw{code}@<company>`,
  `product-pw{code}`, `room-pw{code}`. Konkret session qiymatlari
  `data_store.json`da turadi, dossierda emas.
- Dublikat kod, noto'g'ri testcase yoki flowga ajratilishi kerak bo'lgan takrorlanish ko'rinsa, foydalanuvchiga alohida xabar ber.
- Current reference fayllarda faqat joriy, tasdiqlangan xatti-harakat tursin.
  Faqat foydalanuvchi aytgan va hali tekshirilmagan bilim `user-reported`
  statusida alohida saqlansin; superseded qoida `references/history.md`ga ko'chirilsin.
- Answer/review-only vazifada yangi bilim topilmasa knowledge-base'ni shunchaki
  suhbat yakuni uchun o'zgartirma. Yangi loyiha bilimi topilsa AGENTS.md va
  `learn` qoidasi bo'yicha yoz.
- Screenshot faqat yangi/o'zgargan visual state tasdiqlanganda va keyingi
  locator/debug ishiga real qiymat qo'shganda arxivlansin. Bir xil state'ning
  dublikat rasmini yaratma; mavjud screenshotni dossierdan link qil.
- Test muvaffaqiyatli ishlasa, o'zgargan testcase qadamlariga tegishli docstring
  va current knowledge bir-biriga zid emasligini tekshir.
