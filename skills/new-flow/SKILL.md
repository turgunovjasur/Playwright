---
name: new-flow
description: Use when bir xil Smartup Playwright UI ketma-ketligi bir nechta testda takrorlansa yoki reusable flow/helper yaratish, ajratish yoxud o'zgartirish so'ralsa.
---

# Yangi Flow Funksiya Yaratish

Argument: `$ARGUMENTS` (flow nomi va qisqacha tavsif)

## Skill Chegarasi

Bu skill [flow ajratish mezonlariga](../write-test/references/project-rules.md#flow-admission-gate) mos takroriy UI amallarini
egallaydi. Bitta testcase'ning biznes qadamlari va expected resulti `write-test`
ownerligida qoladi. Testni ishga tushirish `run-smoke` authoritysiga bog'liq.

## Flow nima?

Flow — bu bir nechta testlarda qayta ishlatiladigan UI harakatlar ketma-ketligi.
Masalan: `authorization`, `navigate_to_menu`, `open_modal` va hokazo.

## Joylashuv

Flowni shu modulning mavjud `flow_<domain>/` yoki `helpers/flows/` papkasida saqla.
Setup, Order, Visit va Report uchun joriy yo'llar
[project-context.md](../project-guide/references/project-context.md#flow-va-page-object-joylashuvi)da.

## Shablon

```python
import allure
from playwright.sync_api import Page
from utils.base_pages.auto_base_page import AutoBasePage


def <nomi>(page: Page, **kwargs) -> None:
    """<Qisqacha tavsif>."""
    base = AutoBasePage(page)

    with allure.step("1 - <Qadam>"):
        base.navigate_to(tab="<Tab>", name="<Menyu>")

    with allure.step("2 - <Qadam>"):
        base.expect_page(heading="<Heading>", url="<stable-url-slug>")
```

## Qoidalar

- Funksiya `Page` ni birinchi argument sifatida qabul qilsin
- Har bir muhim qadam `allure.step` bilan o'ralsin
- Migratsiyaga mos flow uchun `AutoBasePage` ishlat; explicit legacy/A2
  primitive'lari `BasePage`/`AngularBasePage`da alohida qoladi. Tanlash kontrakti
  [ui-patterns.md](../smartup-guide/references/ui-patterns.md#page-object-tanlash)da.
- Mavjud page-object primitive'ini raw locator yoki local wrapper bilan
  takrorlama. Raw locator faqat mos helper bo'lmagan maxsus action uchun qoladi.
- Shell shartlari va yetishmayotgan base-page API uchun
  [AutoBasePage tasdiq qoidasi](../project-guide/SKILL.md#autobasepage-va-base-page-api-tasdigi)ga amal qil.
- Holatni page-object asserti yoki Playwright `expect()` bilan tekshir; Python
  `assert` bilan UI holatini tekshirma.
- Flow faqat UI harakatlarni bajarsin — ma'lumot saqlash/o'qish test ichida qolsin
- Funksiya nomi `flow_` prefiksi emas, tavsifli ism bo'lsin: `authorization`, `create_room`

## Loyiha Xususiyatlari

### Order flowlarni qayta ishlatish
- Buyurtma testlarida avval [mavjud Order amallarini](../smartup-guide/references/orders.md#mavjud-order-flowlar) tekshir. Regressionda `tests/regression/test_orders/helpers/flows/`dan, Smoke va regression uchun umumiy navigatsiyada `tests/shared/navigation.py`dan foydalan.
- Contract testlari loyiha istisnosi: har biri alohida self-contained test faylda yoziladi va `flow_contract` ga ajratilmaydi.
- Biruni error xabarlari hamma joyda bir xil pattern bilan keladi; error kutish, text tekshirish va modal yopish umumiy flow/helper sifatida ajratilsin.
- Listlarda kerakli ustun/search yoqilmagan bo'lsa, grid setting orqali ustun va searchni yoqadigan reusable flow yozish mumkin.

## Ish tartibi

1. `$ARGUMENTS` ni o'qi — qanday flow kerak?
2. Consumer domainidagi o'xshash mavjud flowlarni va umumiy authorizationni ko'r
3. Legacy yoki A2 DOM kontraktini aniqlab, mos page-objectni tanla
4. Mos domain papkasida flow faylini yarat
5. Consumer call-site va syntaxni statik tekshir; consumer testni faqat user
   aynan `run qil` deganda ishga tushir
6. Qaysi testlarda ishlatilishini ko'rsat
