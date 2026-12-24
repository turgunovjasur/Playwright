---
name: maintain-test-infra
description: Use when Smartup runner targetlari, UI config, Telegram CI, GitHub Actions, Allure lifecycle, progress yoki system/AI summary infrasi bilan ishlash kerak bo'lsa.
---

# Test Infrani Saqlash

## Skill Chegarasi

Bu skill runner, collection, CI, Allure lifecycle va reporting subsystemini
egallaydi. Bitta testning kuzatilgan failure root cause'i — `debug-test`;
testni ishga tushirish va run summary — `run-tests`; test artifactini yozish —
`write-test`. Owner skillga havola ruxsat scope'ini kengaytirmaydi.

## Vazifa turini aniqlash

- [Oqim va runner xaritasi](../project-guide/references/project-context.md)dan boshlang.
  [Universal runner](../run-tests/SKILL.md#universal-runner) uchun [run_config.toml](../../run_config.toml)
  bilan [Setup va ijro sozlamalari](../../scripts/runner/run_settings.py) hamda [modullar tartibi](../../scripts/runner/run_plan.py)ni birga tekshiring.
  `[setup]` qiymatlari [umumiy sozlamalar](../../tests/shared/config.py) orqali
  [UI](../../tests/conftest.py) va [API](../../tests/api/conftest.py) fixture’lariga qanday uzatilishini tekshiring.
  UI tanlovi uchun `scripts/run_tests.py` va `tests/runners/ui_plugin.py`ni,
  Order va Purchase uchun `tests/runners/module_cli.py` va `tests/runners/groups.py`ni,
  API tayyorlovini tekshirish uchun `scripts/runner/api_setup_bridge.py`ni o‘qing.
- Telegram bot yoki GitHub Actions uchun [Telegram CI qo‘llanmasini](references/telegram-ci.md#current-architecture)
  o‘qing. Bot pauzasi va kunlik jadvalni [bot konfiguratsiyasida](../../telegram_bot/telegram_ci_config.json) tekshiring.
- Allure, failure artifact yoki terminal progress → [references/reporting.md](references/reporting.md)ni o'qi.
- System/Gemini summary → [references/summaries.md](references/summaries.md)ni o'qi.
- Har qanday infra kod o'zgarishi →
  [unit test qoidasini](../write-test/references/project-rules.md#unit-test-qoshmaslik-va-run-qilmaslik)
  va `skills/run-tests/SKILL.md`dagi user-reported execution qoidasini o'qi;
  reference'dagi verification commandlarini ruxsat deb qabul qilma.

## Ish tartibi

1. User so'ragan infra komponentini va uning consumerlarini aniqlash.
2. Tegishli reference va amaldagi kodni o'qish; reference'ni koddan ustun qo'ymaslik.
3. Secret, production dispatch yoki doimiy server processiga tegmasdan read-only
   diagnostika bilan sababni isbotlash.
4. So‘ralgan infra o‘zgarishini kirit. Reference tahriri ham tasdiqlangan bo‘lsa
   [learn](../learn/SKILL.md) orqali yangila. Aks holda eskirgan fakt va ownerini
   foydalanuvchiga bildir. Unit-test scope'i uchun `write-test` qoidasiga amal qil.
5. Default verificationni syntax/config parse, linter, read-only inspection va
   `git diff --check` bilan chekla. `pytest`, test collection yoki boshqa test
   commandini faqat user aynan `run qil` deganda ishlat.
6. Production workflow dispatch, Telegram xabar yuborish yoki Windows process
   restarti kerak bo'lsa userning explicit so'rovi/authoritysi bo'lmasa bajarmaslik.

## Kontraktlar

- Credential/token/password qiymatini kod, skill, chat yoki logga yozma.
- Telegram va GitHub API response'larini userga chiqarishda tokenli URL yoki
  request payloadni redact qil.
- Runner CLI/help, target mapping va skill commandlarini solishtir. Skill
  commandlarini yangilashda yuqoridagi write-back qoidasiga amal qil.
- Telegram progress, terminal summary va Allure bir xil test identity
  (`group`, `runner`, `test`, `Allure title`, nested step)dan foydalansin.
- Implementatsiya va execution authoritysi uchun
  [project-guide](../project-guide/SKILL.md#governance)ga amal qil.
- Infra knowledge'ni current behavior va historical evidence sifatida ajrat;
  eski kontraktni joriy qoida sifatida qoldirma.
