# Order Va Client Settlement Scenario Coverage

## Mundarija

- [Coverage statuslari](#coverage-statuslari)
- [SCN-059 hisob-kitob oqimi](#scn-059-hisob-kitob-oqimi)
- [Order yopish va settlement ssenariylari](#order-yopish-va-settlement-ssenariylari)
- [Keyingi ustuvorlik](#keyingi-ustuvorlik)
- [Yangilash qoidasi](#yangilash-qoidasi)

## Coverage Statuslari

### Scenario coverage registrini yuritish
Tags: order, settlement, coverage, scenario, test-plan
Status: user-reported
Verified: 2026-07-31
Source: user
- Qoida: order yopish va client settlement ssenariylari shu registrda
  saqlanadi; yangi test yozilganda qaysi ssenariy bajarilgani va qaysi biri
  qolganligi yangilanadi.
- Testda ishlatish: `DONE` faqat tegishli biznes natijalari assert qilingan va
  test live run orqali o'tganida qo'yiladi.

| Belgi | Status | Ma'nosi |
|---|---|---|
| ✅ | `DONE` | Test mavjud, biznes natijasi assert qilingan va live run o'tgan |
| 🟡 | `PARTIAL` | Oqimning bir qismi bor, lekin muhim biznes natijasi tekshirilmagan |
| 📝 | `IMPLEMENTED / NOT RUN` | Test kodi yozilgan, live PASS hali tasdiqlanmagan |
| ⬜ | `NOT_STARTED` | Alohida test hali yozilmagan |
| 🔍 | `NEEDS_ANALYSIS` | UI mavjud, ammo kutiladigan biznes natija live aniqlanishi kerak |
| 🔴 | `REGRESSION` | Test mavjud, lekin eng so'nggi tasdiqlangan run yiqilgan |

## SCN-059 hisob-kitob oqimi

Status: live-ui-confirmed
Verified: 2026-12-22
Source: SCN-059 Chromium ijrosi `20261222T111328Z-2275c147`, `suite-outcome.json` va `test_04_client_offset` kuzatuvlari, [S4-F9 runneri](../../../tests/regression/test_orders/test_payments/runners/test_client_offset_runner.py), [biznes amallari](../../../tests/regression/test_orders/test_payments/business_cases/client_offset.py), [mijoz tayyorlovi](../../../tests/regression/test_orders/test_payments/setup_cases/offset_client.py)

**DONE.** Chromiumda 4 ta tayyorlov va 4 ta biznes testi birinchi urinishda o‘tdi. Ish zonasida bir nechta mijoz bo‘lgani uchun guruh alohida mijoz yaratdi.

Yangi ish zonasida yagona setup mijozining avtomatik tanlanishi tekshiriladi. Bir nechta mijoz bo‘lsa, guruh o‘z mijozini yaratadi. Boshlang‘ich qarz, avans, ochiq buyurtma va bronlangan avans nol bo‘lishi kerak.

| S4-F9 biznes qadami | Qarz | Avans | Ochiq buyurtma | Balans |
|---|---:|---:|---:|---:|
| 01 · Bitta mahsulot bilan `Новый` buyurtma | 0 | 0 | 7 000 | −7 000 |
| 02 · Shu IDni bevosita `Архив`ga o‘tkazish | 7 000 | 0 | 0 | −7 000 |
| 03 · Avtomatik hisob-kitobsiz kirim | 7 000 | 7 000 | 0 | 0 |
| 04 · `Взаиморасчет` orqali avansni qarzga yo‘naltirish | 0 | 0 | 0 | 0 |

Kirimda `Баланс` va avtomatik hisob-kitobning boshlang‘ich holati tekshiriladi. Test [faqat tanlangan mijoz va valyuta](forms/client-offset.md#flow-and-tests) uchun hisob-kitobni tasdiqlaydi. Oynada bugungi sana va to‘rtta belgi tekshiriladi. Tasdiqlangach, yakuniy saldo bilan birga tarixdagi aynan shu buyurtma va summaga tegishli yozuv ham tekshiriladi.

## Order Yopish Va Settlement Ssenariylari

### Eski jadvaldan amaldagi testni topish

Status: trace-confirmed
Verified: 2026-12-15
Source: [Regression ijrosi](../../../ROADMAP.md), `suite-outcome.json` dagi `cases[].nodeid` va `final`, [Order kodlari](../../../tests/regression/test_orders/groups.py) hamda quyidagi runnerlar.

**Ishga tushirish uchun ikkinchi ustundagi kodni ishlating.** Birinchi ustun
eski hisobotlarni topish uchun saqlandi. Masalan, eski jadvaldagi `SCN-002`
hozir `--group SCN-013` orqali ishlaydi. Bugungi `--group SCN-002` aksiyalarni tekshiradi.

| Eski jadvaldagi ID | Amaldagi guruh | Qamrov | Nima tekshiriladi |
|---|---|---|---|
| SCN-001 | [SCN-059](../../../tests/regression/test_orders/test_payments/runners/test_client_offset_runner.py) | DONE | [Qo‘lda hisob-kitob](#scn-059-hisob-kitob-oqimi) Order regressionga ko‘chirilgan. |
| SCN-002 | [SCN-013](../../../tests/regression/test_orders/test_payments/runners/test_auto_offset_runner.py) | DONE | Kirim aynan shu buyurtmaning 14 000 so‘m qarzini avtomatik yopadi. Avans va balans 0. |
| SCN-003 | [SCN-001](../../../tests/regression/test_orders/test_statuses/runners/test_statuses_runner.py) | DONE | Yetkazilgunga qadar 14 000 so‘m ochiq buyurtmada turadi. «Доставлен»da ham qarz 0. «Архив»da aynan shu buyurtma bo‘yicha 14 000 so‘m qarz paydo bo‘ladi. |
| SCN-004 | [SCN-019](../../../tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py) | DONE | Arxivdan tiklangan buyurtma bekor qilinganda qarz yo‘qoladi va ikki tovarning qoldig‘i tiklanadi. |
| SCN-005 | [SCN-014](../../../tests/regression/test_orders/test_payments/runners/test_prepayment_first_runner.py) | DONE | Oldindan olingan 20 000 so‘mdan 14 000 ajratiladi. Qarz 0, avans va balans 6 000 so‘m. |
| SCN-006 | [SCN-003](../../../tests/regression/test_orders/test_payments/runners/test_payments_runner.py) | PARTIAL | 14 000 kirimdan 6 000 ajratilganda 8 000 qarz qoladi. Kirimning o‘zi qarzdan kichik bo‘lishi alohida shart. |
| SCN-007 | [SCN-008](../../../tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py) | DONE | 35 000 so‘mlik ikki qarz uchun 40 000 kirim qilinadi. 5 000 so‘m avans qoladi. |
| SCN-008 | [SCN-008](../../../tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py) | DONE | Bir kirim ikkita buyurtmaga ketma-ket ajratiladi. Har bosqichda har bir buyurtmaning qarzi ID bo‘yicha tekshiriladi. |
| SCN-009 | — | NEEDS_ANALYSIS | Loyiha, shartnoma yoki to‘lov turiga ko‘ra ajratilgan summani alohida tekshirish kerak. |
| SCN-010 | [SCN-018](../../../tests/regression/test_orders/test_payments/runners/test_consignment_due_dates_runner.py) | DONE | Konsignatsiyaning birinchi to‘lovidan keyin faqat keyingi muddat qoladi. Ikkinchisidan keyin qarz 0, tarixda ikki yozuv. |

## Keyingi Ustuvorlik

- Kirim qarzdan kichik bo‘lganda qolgan qarzni tekshirishni to‘liq kirimdan
  bir qismini ajratish bilan adashtirmang. [SCN-003](../../../tests/regression/test_orders/test_payments/runners/test_payments_runner.py)
  va [keyingi ishlar](../../../ROADMAP.md) bilan solishtiring.
- Loyiha, shartnoma yoki to‘lov turi bo‘yicha tanlovda tegishli qarz kamayishi
  va boshqa qarz o‘zgarmasligi uchun dalil toping.

## Yangilash Qoidasi

- Test yozishdan oldin scenario ID tanlanadi va test docstring/Allure titleda
  uning biznes maqsadi aniq ko'rsatiladi.
- Faqat UI action bosilgani coverage hisoblanmaydi; settlement, debt,
  prepayment, order yoki stockdagi tegishli natija assert qilinishi kerak.
- Live run o'tgach status `DONE`, test path va `Verified` sanasi yangilanadi.
- Testning faqat bir qismi mavjud bo'lsa `PARTIAL` saqlanadi va qolgan assertion
  jadvalda yoziladi.
- Eng so'nggi tasdiqlangan run regressiya bersa `REGRESSION` qo'yiladi; muammo
  tuzatilib qayta o'tmaguncha `DONE`ga qaytarilmaydi.
- Yangi ssenariyning kodini [umumiy registr](../../../tests/regression/groups.py)
  orqali ikkala modulda tekshir. Eski jadval raqamini davom ettirma.
  Bitta guruh bir nechta biznes shartini tekshirsa, uni ijro hisobida bir marta sana.
