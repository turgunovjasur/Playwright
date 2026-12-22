# Contracts

## Qidiruv Kalitlari

Qidiruv kalitlari: contract, contract-add, contract-list, contract-view, limit, payment-type, currency

### Contract Navigation
Tags: contract, navigation
Status: code-confirmed
Verified: 2026-11-16
Source: `tests/smoke/test_forms/inventory/finansy.py:109`; [Contract view arxivi](forms/contract-view.md#screenshot-paths)
- `Финансы → Справочники → Договоры` list yo‘li inventarda
  `anor/mkf/contract_list` deb berilgan. Arxivdagi view manzili va readonly
  maydonlar [contract-view dossierida](forms/contract-view.md).

### Minimal Order Contract
Eski Group A contract yaratish uchun kod, raqam, mijoz, valyuta va summani to‘ldirgan. Aniq fixture va assertionlar — [A va B guruhlarining arxivdagi tekshiruvlari](history.md#order-va-contract-testlarining-eski-qamrovi).

### Orderda Contract Tanlash
Tags: contract, order, b-input
Status: code-confirmed
Verified: 2026-12-22
Source: `tests/regression/test_orders/test_payments/setup_cases/consignment_contract.py::run_prepare_consignment_project_contract`, `tests/regression/test_orders/test_payments/business_cases/consignment_dates.py::_create_order`

- Konsignatsiya uchun tayyorlov shartnoma nomini `case.workflow["consignment_contract"]`da, IDni esa alohida saqlaydi.
- [Buyurtma yaratishda](../../../tests/regression/test_orders/test_payments/business_cases/consignment_dates.py) mijoz va loyiha tanlangach, `base.b_input(label="Договор", value=case.workflow["consignment_contract"], clear=True)` shartnomani nomi bo‘yicha tanlaydi.

### Contract Sum Limit
Limitdan oshgan va limit ichida qolgan order uchun tekshirilgan tarixiy testcase hamda kutilgan xato matni — [A va B guruhlarining arxivdagi tekshiruvlari](history.md#order-va-contract-testlarining-eski-qamrovi).

### Contract + Payment Type
Contract tanlangach to‘lov turini tekshirish va o‘zgartirishning eski Group A case’i — [A va B guruhlarining arxivdagi tekshiruvlari](history.md#order-va-contract-testlarining-eski-qamrovi).

### Contract Currency
Ochiq savol: boshqa valyutadagi contract tanlanganda tanlangan TMC va
productlar ro‘yxati qanday o‘zgaradi? Eski qaydda ikkala effekt kutilgan.
Ularni tasdiqlaydigan assertion yoki trace topilmadi.
[Tekshirilgan eski manba](history.md#order-va-contract-testlarining-eski-qamrovi).
