"""Order guruhlarining SCN kodi, biznes nomi va bajarilish tartibi."""

GROUP_FEATURES = {
    "statuses": "SCN-001 · Order statuslari",
    "promotions": "SCN-002 · Order aksiyalari va chegirmalari",
    "payments": "SCN-003 · Order to‘lovlari",
    "mandatory": "SCN-004 · Majburiy aksiyalar",
    "stock": "SCN-005 · Order ombor rezervi",
    "bonus_limit": "SCN-006 · Ikki klient uchun umumiy bonus limiti",
    "returns": "SCN-007 · Bonus va chegirmali orderni qaytarish",
    "multi_payments": "SCN-008 · Bir klientning bir nechta orderini to‘lash",
    "manual_discounts": "SCN-009 · Tayyor va qo‘lda chegirma",
    "product_limit": "SCN-010 · Ikki order uchun kunlik TMZ limiti",
    "two_warehouses": "SCN-011 · Bitta orderda ikki ombor",
    "mixed_promotions": "SCN-012 · Majburiy va ixtiyoriy aksiyalar birga",
    "auto_offset": "SCN-013 · Kirimda order qarzini avtomatik yopish",
    "prepayment_first": "SCN-014 · Orderdan oldin olingan avans",
    "recovery": "SCN-015 · Retry va dublikatdan himoya",
    "catalog_price_history": "SCN-016 · Katalog narxi o‘zgarganda order summasi",
    "excel_import_promotion": "SCN-017 · Excel importidan keyin bonus aksiyasi",
    "consignment_due_dates": "SCN-018 · Konsignatsiya qarzini muddati bo‘yicha yopish",
    "archive_restore": "SCN-019 · Arxivdan tiklash va bekor qilish",
    "bulk_missing_price": "SCN-020 · Narxi yo‘q mahsulotda eski narx turini saqlash",
    "fractional_quantity": "SCN-021 · Kasr miqdoridagi KG chegirmasi",
    "discount_apply_all": "SCN-022 · Chegirmani barcha qatorlarga qo‘llash",
    "delivery_address": "SCN-023 · Buyurtmaning yetkazish manzili",
    "line_history": "SCN-024 · KG qatori o‘zgarishlari tarixi",
    "service_status": "SCN-025 · Xizmatli buyurtma statuslari",
    "goods_service_discount": "SCN-026 · Tovar va xizmatga umumiy chegirma",
    "order_xml": "SCN-027 · Ikki buyurtmani XMLga eksport qilish",
    "bonus_recalculation": "SCN-028 · Narx turi almashganda bonusni qayta hisoblash",
    "purchase_to_return": "SCN-029 · Xariddan mijoz qaytarishigacha",
    "interorg_transfer": "SCN-041 · Tashkilotlararo ko‘chirish",
    "unpaid_return": "SCN-038 · Qarzi ochiq sotuvdan qaytarish",
    "stock_transfer": "SCN-039 · Sotuv omboriga ko‘chirish",
    "stocktaking": "SCN-040 · Ombordagi mahsulotni sanash",
    "order_request": "SCN-037 · Savdo arizasidan buyurtma",
    "original_quantity": "SCN-042 · Tahrirdan keyingi dastlabki va joriy miqdor",
    "order_date_import": "SCN-043 · Ikki yetkazish sanasi bilan buyurtmalar importi",
    "partial_refusal": "SCN-044 · Yetkazishda qisman rad etish",
    "exchange_warehouse": "SCN-045 · Tovar almashuvida qaytarim omborini qayta tanlash",
}

VERIFICATION_RUNNERS = {"recovery": "tests/regression/test_orders/verification/test_recovery_runner.py"}
GROUP_NAMES = tuple(group for group in GROUP_FEATURES if group not in VERIFICATION_RUNNERS)

# CLI kaliti, Allure nomi va guruhga tegishli ssenariylar.
CATEGORIES = {
    "promotions": ("Order + aksiya", ("promotions", "mandatory", "mixed_promotions", "excel_import_promotion", "bonus_recalculation")),
    "limits": ("Order + limit", ("bonus_limit", "product_limit")),
    "discounts": ("Order + chegirma", ("manual_discounts", "fractional_quantity", "discount_apply_all", "goods_service_discount")),
    "payments": ("Order + to‘lov va qarz", ("payments", "multi_payments", "auto_offset", "prepayment_first", "consignment_due_dates")),
    "statuses": ("Order + statuslar", ("statuses", "archive_restore", "service_status")),
    "stock": ("Order + ombor va rezerv", ("stock", "two_warehouses", "stock_transfer", "stocktaking", "interorg_transfer")),
    "prices": ("Order + narx", ("catalog_price_history", "bulk_missing_price")),
    "editing": ("Order + tahrirlash va tarix", ("delivery_address", "line_history", "original_quantity", "exchange_warehouse")),
    "returns": ("Order + qaytarish", ("returns", "unpaid_return", "partial_refusal")),
    "requests": ("Order + savdo arizasi", ("order_request",)),
    "imports": ("Order + ro‘yxatdan import", ("order_date_import",)),
    "export": ("Order + eksport", ("order_xml",)),
    "purchase_to_return": ("Xariddan qaytarishgacha", ("purchase_to_return",)),
}
CATEGORY_BY_GROUP = {group: key for key, (_, groups) in CATEGORIES.items() for group in groups}


def order_epic(group):
    return CATEGORIES[CATEGORY_BY_GROUP[group]][0]


def runner_path(group):
    directory = "tests/regression/test_orders"
    if group != "purchase_to_return":
        directory += f"/test_{CATEGORY_BY_GROUP[group]}"
    return f"{directory}/runners/test_{group}_runner.py"


GROUP_RUNNERS = tuple(runner_path(group) for group in GROUP_NAMES)
