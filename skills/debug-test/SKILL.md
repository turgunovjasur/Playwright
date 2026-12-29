---
name: debug-test
description: Use when Smartup Playwright yoki pytest testi xato, timeout, locator, fixture, session-state, log, trace yoki Allure diagnostikasini talab qilsa.
---

# Muvaffaqiyatsiz Testni Debug Qilish

Test: `$ARGUMENTS`

## Skill Chegarasi

Bu skill mavjud failure artifactidan root cause topishni egallaydi. Testni
ishga tushirish yoki run summary — `run-tests`; runner/CI/reporting subsystemi
muammosi — `maintain-test-infra`; failure bo'lmagan static review —
`review-test`. Faqat diagnostika so'ralgan bo'lsa kodni o'zgartirma.

## Tahlil tartibi

### 1. Xato dalilini topish

[Oqimga mos natija faylini](../run-tests/SKILL.md#natijani-tekshirish) tanla.
Order va Purchase uchun aynan shu ijro va testning birinchi muvaffaqiyatsiz urinishini
och. `blocked_by` bo‘lsa, avval to‘sqinlik qilgan qadamga qayt.
Qayta urinish natijasini dastlabki xato bilan solishtir.

### 2. Xato turini aniqlash

| Xato | Sabab | Yechim |
|------|-------|--------|
| `TimeoutError` | Element ko'rinmayapti | Locator tekshir, sahifa yuklangan-yuklangani |
| `StrictModeViolation` | Bir nechta element topildi | Locator aniqroq qil |
| `ElementNotFound` | Element yo'q | Page state tekshir, flow tartibini ko'r |
| `AssertionError` | Qiymat mos kelmayapti | Kutilgan vs haqiqiy qiymatni solishtir |
| `AssertionError: ... buzilgan JSON` (`JSONDecodeError` cause) | `data_store.json` buzilgan | Backup qil; qayta yaratish runi faqat aniq so'ralganda |
| `pytest.exit` (`code` fixture) | UI baseline to‘liq emas yoki boshqa muhitga tegishli | Xabardagi sababni va joriy server/company mosligini tekshir. Baseline tayyorlash uchun run ruxsati `run-tests` bo‘yicha olinadi. |

### 3. Smartup kontekstini o'qi

- Aniq forma bo'lsa avval `skills/smartup-guide/references/forms/<slug>.md` dossierini o'qi.
- Locator/modal/grid muammosi uchun `skills/smartup-guide/references/ui-patterns.md`ni o'qi.
- Fixture, runner va data-store muammosi uchun `skills/smartup-guide/references/testing-debug.md`ni o'qi.
- Dossierdagi tasdiqlangan helper yoki locator mavjud bo'lsa, qayta ixtiro qilma.

#### Smartup xatosida ruxsatlarni tekshirish

Status: user-reported
Verified: 2026-12-25
Source: foydalanuvchi, Xtrade’da «Импорт по датам» ko‘rinmagan holat

- Har bir Smartup muammosida server, kompaniya, filial va profilni aniqlab, tegishli amal uchun ruxsatlarni tekshir. Ayniqsa menyu yoki tugma yo‘qolsa, forma ochilmasa yoki HTTP 403 qaytsa, testni o‘zgartirishdan yoki Smartup xatosi deb belgilashdan oldin shu tekshiruvni bajar.
- Avval Head’da aynan shu kompaniyaning [mahsulotlari va qo‘shimcha ruxsatlarini](../smartup-guide/references/forms/company.md#kompaniya-uchun-qoshimcha-ruxsatlar) tekshir. Keyin [rol va foydalanuvchiga biriktirilgan formalarni](../smartup-guide/references/forms/user.md) tekshir. Admin va userda bir xil muammo chiqsa ham kompaniya ruxsatini alohida tekshir.
- Shu filialda tegishli profil bilan menyuni va aynan kerakli formaning ochilishini qayta tekshir. Hisobotda qaysi bosqichda ruxsat borligi, qayerda yetishmasligi yoki qaysi bosqichni tekshirib bo‘lmaganini yoz. Faqat diagnostika so‘ralganda ruxsatlarni o‘zgartirma.

### 4. Xavfsiz diagnostika

- Avval read-only tekshiruvlar bilan sababni isbotla.
- Buzilgan `test-results/data/data_store.json`ni darhol o'chirma. Uni
  `data_store.corrupt-<timestamp>.json` nomiga backup qilgandan keyingina runner
  orqali yangi fayl yarat.
- `session_page` yoki group page ishlatilsa oldingi testdan modal, route yoki
  filial state qolganini tekshir.
- Precondition qiymati data-store'da mavjud bo'lsa, muammoga aloqasiz upstream
  entityni qayta yaratma.

### 5. Natija yoki tuzatish

1. Xato sababini dalil bilan ko'rsat.
2. Faqat diagnostika so'ralgan bo'lsa shu yerda to'xta.
3. Tuzatish ham so'ralgan bo'lsa minimal kod o'zgarishini qil.
4. Faqat user aynan `run qil` degan bo'lsa eng tor relevant testni qayta ishga
   tushir; oddiy `tuzat` buyrug'i execution authoritysi emas.
5. Tizim muammosi bo'lsa (server, env, credential, dependency) kodni taxminiy
   o'zgartirma; muammoni aniq ajratib ko'rsat.

## Chiqish formati

```
Xato turi: <TimeoutError / AssertionError / ...>
Joyi: <fayl>:<qator>
Sabab: <nima bo'ldi>
Yechim: <nima qilish kerak>
```

## Bilimni yangilash

Yangi xatti-harakatni dalili va owneri bilan bildir. Bilim bazasiga yozish
tasdiqlangan bo‘lsa [learn](../learn/SKILL.md) orqali saqla.
