# System va AI Summary

## Mundarija

- [System summary](#system-summary)
- [AI summary](#ai-summary)
- [Safety](#safety)

## System summary

Status: code-confirmed
Verified: 2026-08-05
Source: `scripts/analysis/analyze_test_result.py`, `scripts/run_tests.py`

- System summary AI emas va har run uchun
  `test-results/system-summary.md/json`ga yoziladi.
- U failed test, ichki Allure step, source, error turi va dalilga asoslangan
  qisqa sababni jamlaydi.
- UI page'da HTTP 401 ushlangan bo'lsa, Allure `auth-diagnostic`
  attachmentini o'qib, `LicenseSessionUnauthorized` yoki
  `AuthSessionUnauthorized`ni locator timeoutidan ustun diagnostika qiladi;
  method, querysiz path, status, xavfsiz tanilgan server xabari va UI holatini
  system summary hamda Telegramga uzatadi.
- `forms` runida Allure `form-monitor.json` attachmentidan umumiy
  `form_coverage`, navbar bo‘yicha natijalar va barcha
  muammoli formalarni chiqaradi. Attachment mavjud bo'lmagan eski natijalarda
  numbered Allure steplari fallback sifatida ishlatiladi.
- Failed pytest itemda form-monitor attachment bo'lsa, deterministic sabab
  generic `AssertionError`dan emas, birinchi structured form issue'dan olinadi:
  forma raqami/title, status/reason code, expected path, actual URL/title va
  readiness checklar. Bo'sh Expected/Actual/UI kabi qatorlar Markdown'da
  chiqarilmaydi.
- Form monitor attachmenti suite `finish()` Allure stepida nested bo'lishi
  mumkin; analyzer top-level `attachments` bilangina cheklanmay, butun nested
  step daraxtini ko'radi. Aks holda aniq payload mavjud bo'lsa ham summary
  generic `AssertionError`ga qaytib ketadi.
- Analyzer schema v2 payloadlarni ham defensive o'qiydi; schema v3 inventory
  qo'shimchalari eski result/status maydonlarini o'zgartirmaydi.
- System summary tashqi Markdown/JSON artefakt bo'lib qoladi; Allure test
  totalini sun'iy oshirmaslik uchun alohida passed pseudo-test yozilmaydi.
- Failed testcase ichidagi `00 - Failure Summary` AI'siz asosiy user-facing
  diagnostika bo'lib, system summaryni ochishni majburiy qilmaydi.

## AI summary

Status: code-confirmed
Verified: 2026-12-24
Source: `scripts/runner/run_settings.py`, `scripts/allure/report_lifecycle.py`, `scripts/analysis/analyze_test_result.py`, `.github/workflows/run-smartup-suite.yml`

- [Universal runner](../../run-tests/SKILL.md#universal-runner) va alohida modullar uchun [run_config.toml](../../../run_config.toml) ichidagi `[ai]` bo‘limini sozlang. `enabled` 0 yoki 1, `max_cases` musbat butun son, `model` Gemini modelining nomi.
- Runner analyzerga `AI_ANALYSIS`, `AI_MAX_CASES` va `GEMINI_MODEL`ni uzatadi. Bevosita shell yoki GitHub Actions orqali berilgan qiymatlar ustun. Rejadagi alohida modullar uchun lokal xulosa olinadi. Gemini faqat umumiy natija bo‘yicha ishlaydi.
- AI faqat deterministic natija `FAILED` bo'lganda chaqiriladi. `PASSED`
  natijada flag `1` bo'lsa ham AI chaqirilmaydi va AI artifact yaratilmaydi.
- Provider Gemini; model `GEMINI_MODEL` yoki koddagi defaultdan olinadi.
- Key faqat `GEMINI_API_KEY` environment variable orqali olinadi.
- Natija `test-results/ai-summary.md/json`ga yoziladi va Allure'ga alohida
  `AI xatolik tahlili` itemi sifatida Markdown va JSON attachmentlar bilan
  qo'shiladi.
- Telegram failed final xabarida shu JSONdan `Kuzatilgan`, `Ehtimoliy sabab`
  va Uzbekcha ishonch darajasi ko'rsatiladi; `Cheklov` va `Developer uchun`
  kabi takroriy bo'limlar chiqarilmaydi.
- AI xulosa test pass/fail statusini o'zgartirmaydi va system summary o'rnini bosmaydi.

### Server loglari va AI chegarasi
Status: user-reported
Verified: 2026-08-18
Source: user
- CI va AI tahlil oqimiga Smartup server loglari berilmaydi; AI faqat lokal
  test logi, Allure, trace'dan ajratilgan structured dalil, form monitor va
  system summaryni tahlil qilishi mumkin.
- Failure timestamp developerlar Smartup server loglarini qo'lda topishi uchun
  correlation point hisoblanadi; AI server logini ko'rmagani holda backend root
  cause'ni tasdiqlangan fakt sifatida ko'rsatmasligi kerak.

## Safety

- Key, token, credential, raw request yoki secretli URLni summary/chat/logga yozma.
- Telegram final natijasini AI availability'ga bog'lama.
- Xom provider error yoki uzun stacktrace'ni user-facing asosiy xabar qilma;
  diagnostika logida redacted ko'rinishda saqla.
