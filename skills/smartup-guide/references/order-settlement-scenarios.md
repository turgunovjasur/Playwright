# Order Va Client Settlement Scenario Coverage

## Mundarija

- [Coverage statuslari](#coverage-statuslari)
- [Group-0 joriy manual settlement oqimi](#group-0-joriy-manual-settlement-oqimi)
- [Group-0 testlar kesimidagi coverage](#group-0-testlar-kesimidagi-coverage)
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

## Group-0 Joriy Manual Settlement Oqimi

### Archive debt, payment va manual offset
Tags: group-0, order, archive, payment, offset, lifecycle
Status: trace-confirmed
Verified: 2026-07-31
Source: `tests/smoke/test_groups/test_a_grup/test_0_group_runner.py`;
`tests/smoke/test_groups/test_a_grup/test_01_create_base_order.py`;
`tests/smoke/test_groups/test_a_grup/test_02_archive_base_order.py`;
`tests/smoke/test_groups/test_a_grup/test_03_post_client_payment.py`;
`tests/smoke/test_groups/test_a_grup/test_04_offset_client_balance.py`;
live Group-0 run (`4 passed`)
- Qayerda: `Заказы`, `Оплаты от клиентов`,
  `Взаиморасчеты с клиентами`.
- Qoida: joriy Group-0 `Новый → Архив → payment (auto-offset o'chiq) →
  manual Взаиморасчет` ssenariysini qoplaydi.
- Testda ishlatish: aniq order ID, baseline-delta settlement summalari va
  debt detaildagi order ID/summa/status tekshiriladi.

Toza client uchun kutiladigan biznes o'tishlari:

| Test | Harakat | Задолженность | Предоплата | Заказ | Баланс |
|---|---|---:|---:|---:|---:|
| `0-01` | Order yaratish | 0 → 0 | 0 → 0 | 0 → summa | 0 → -summa |
| `0-02` | Orderni `Архив` qilish | 0 → summa | 0 → 0 | summa → 0 | -summa → -summa |
| `0-03` | Paymentni `Провести` qilish | summa → summa | 0 → summa | 0 → 0 | -summa → 0 |
| `0-04` | Manual `Взаиморасчет` | summa → 0 | summa → 0 | 0 → 0 | 0 → 0 |

Rerun yoki oldindan ma'lumot mavjud clientda test absolute nollarni emas,
saqlangan `baseline → expected → actual` qiymatlarini ishlatadi.

## Group-0 Testlar Kesimidagi Coverage

| Test | Status | Hozir tekshiriladi | Qolgan yaxshilash |
|---|---|---|---|
| `0-01` | ✅ `DONE` | Order create, list/view, qiymatlar va exact IDni saqlash | Order yaratilgach settlementdagi `Заказ +summa`ni bevosita assert qilish |
| `0-02` | ✅ `DONE` | Exact IDni archive qilish, active listdan yo'qolishi, debt aggregate va debt detail | N/A |
| `0-03` | ✅ `DONE` | Paymentni auto-offsetsiz post qilish, debt saqlanishi va prepayment oshishi | N/A |
| `0-04` | ✅ `DONE` | Manual offset modal defaultlari va debt/prepayment net natijasi | Nol holatda client row qolishi yoki yo'qolishini alohida clean-data case bilan aniqlash |
| Allure state table | ⬜ `NOT_STARTED` | Hozir har bir settlement ustuni `BasePage.grid_cell` bilan alohida tekshiriladi | Har testga `before → expected → actual` jadval attachmenti qo'shish |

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
| SCN-001 | [Smoke Group-0](../../../tests/smoke/test_groups/test_a_grup/test_0_group_runner.py) | DONE | Arxiv, to‘lov va qo‘lda hisob-kitob. Yuqoridagi 31-iyul dalili, regression hisobiga kirmaydi. |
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
