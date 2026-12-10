"""Purchase regression groups and their runner paths."""

GROUP = "purchase_receipts"
FEATURE = "SCN-030 · Avtomatik va qisman ombor kirimi"
FEATURES = {
    GROUP: FEATURE,
    "supplier_return": "SCN-031 · Yetkazib beruvchiga qaytarish",
    "supplier_payment": "SCN-032 · Yetkazib beruvchiga qisman va to‘liq to‘lov",
    "purchase_request": "SCN-033 · Xarid so‘rovidan sotuvgacha",
    "landed_cost": "SCN-034 · Kirim tannarxiga qo‘shimcha xarajat",
    "purchase_writeoff": "SCN-035 · Bojxonadagi xarid bo‘yicha hisobdan chiqarish",
    "purchase_draft": "SCN-036 · Xarid qoralamasida xarajatni saqlash va qayta taqsimlash",
}
CATEGORIES = {
    "receipts": ("Purchase + ombor kirimi", ("purchase_receipts", "purchase_request")),
    "returns_writeoffs": (
        "Purchase + qaytarish va hisobdan chiqarish", ("supplier_return", "purchase_writeoff"),
    ),
    "payments": ("Purchase + yetkazib beruvchiga to‘lov", ("supplier_payment",)),
    "expenses": ("Purchase + qo‘shimcha xarajat va tannarx", ("landed_cost", "purchase_draft")),
}
CATEGORY_BY_GROUP = {group: key for key, (_, groups) in CATEGORIES.items() for group in groups}


def purchase_epic(group):
    return CATEGORIES[CATEGORY_BY_GROUP[group]][0]


RUNNERS = {
    group: f"tests/regression/test_purchases/test_{CATEGORY_BY_GROUP[group]}/runners/test_{group}_runner.py"
    for group in FEATURES
}
