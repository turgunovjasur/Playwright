"""Order guruhlarining SCN kodi, biznes nomi va bajarilish tartibi."""

FLOW_CATALOG = {
    # Check single-client defaults before other groups attach their customers.
    "client_offset": ("S4-F9", "SCN-059 · Mijoz qarzi va avansini qo‘lda hisobga olish"),
    "statuses": ("S5-F1", "SCN-001 · Order statuslari"),
    "promotions": ("S2-F1", "SCN-002 · Order aksiyalari va chegirmalari"),
    "payments": ("S4-F1", "SCN-003 · Order to‘lovlari"),
    "mandatory": ("S2-F2", "SCN-004 · Majburiy aksiyalar"),
    "stock": ("S6-F1", "SCN-005 · Order ombor rezervi"),
    "bonus_limit": ("S3-F1", "SCN-006 · Ikki klient uchun umumiy bonus limiti"),
    "returns": ("S9-F1", "SCN-007 · Bonus va chegirmali orderni qaytarish"),
    "multi_payments": ("S4-F2", "SCN-008 · Bir klientning bir nechta orderini to‘lash"),
    "manual_discounts": ("S1-F1", "SCN-009 · Tayyor va qo‘lda chegirma"),
    "product_limit": ("S3-F2", "SCN-010 · Ikki order uchun kunlik TMZ limiti"),
    "two_warehouses": ("S6-F2", "SCN-011 · Bitta orderda ikki ombor"),
    "mixed_promotions": ("S2-F3", "SCN-012 · Majburiy va ixtiyoriy aksiyalar birga"),
    "auto_offset": ("S4-F3", "SCN-013 · Kirimda order qarzini avtomatik yopish"),
    "prepayment_first": ("S4-F4", "SCN-014 · Orderdan oldin olingan avans"),
    "recovery": ("S18-F1", "SCN-015 · Retry va dublikatdan himoya"),
    "catalog_price_history": ("S7-F1", "SCN-016 · Katalog narxi o‘zgarganda order summasi"),
    "excel_import_promotion": ("S2-F4", "SCN-017 · Excel importidan keyin bonus aksiyasi"),
    "consignment_due_dates": ("S4-F5", "SCN-018 · Konsignatsiya qarzini muddati bo‘yicha yopish"),
    "archive_restore": ("S5-F2", "SCN-019 · Arxivdan tiklash va bekor qilish"),
    "bulk_missing_price": ("S7-F2", "SCN-020 · Narxi yo‘q mahsulotda eski narx turini saqlash"),
    "fractional_quantity": ("S1-F2", "SCN-021 · Kasr miqdoridagi KG chegirmasi"),
    "discount_apply_all": ("S1-F3", "SCN-022 · Chegirmani barcha qatorlarga qo‘llash"),
    "delivery_address": ("S8-F1", "SCN-023 · Buyurtmaning yetkazish manzili"),
    "line_history": ("S8-F2", "SCN-024 · KG qatori o‘zgarishlari tarixi"),
    "service_status": ("S5-F3", "SCN-025 · Xizmatli buyurtma statuslari"),
    "goods_service_discount": ("S1-F4", "SCN-026 · Tovar va xizmatga umumiy chegirma"),
    "order_xml": ("S12-F1", "SCN-027 · Ikki buyurtmani XMLga eksport qilish"),
    "bonus_recalculation": ("S2-F5", "SCN-028 · Narx turi almashganda bonusni qayta hisoblash"),
    "purchase_to_return": ("S13-F1", "SCN-029 · Xariddan mijoz qaytarishigacha"),
    "interorg_transfer": ("S6-F5", "SCN-041 · Tashkilotlararo ko‘chirish"),
    "unpaid_return": ("S9-F2", "SCN-038 · Qarzi ochiq sotuvdan qaytarish"),
    "stock_transfer": ("S6-F3", "SCN-039 · Sotuv omboriga ko‘chirish"),
    "stocktaking": ("S6-F4", "SCN-040 · Ombordagi mahsulotni sanash"),
    "order_request": ("S10-F1", "SCN-037 · Savdo arizasidan buyurtma"),
    "original_quantity": ("S8-F3", "SCN-042 · Tahrirdan keyingi dastlabki va joriy miqdor"),
    "order_date_import": ("S11-F1", "SCN-043 · Ikki yetkazish sanasi bilan buyurtmalar importi"),
    "partial_refusal": ("S9-F3", "SCN-044 · Yetkazishda qisman rad etish"),
    "exchange_warehouse": ("S8-F4", "SCN-045 · Tovar almashuvida qaytarim omborini qayta tanlash"),
    "short_advance": ("S4-F6", "SCN-046 · Ikki qarz uchun yetarli bo‘lmagan avans"),
    "service_markup": ("S4-F7", "SCN-047 · QQSli xizmat ustamasi va 4010 debeti"),
    "last_unit": ("S6-F6", "SCN-048 · Oxirgi donani ikki oynadan band qilish"),
    "repeat_save": ("S8-F5", "SCN-049 · Ikki oynadagi takroriy saqlash"),
    "partial_request": ("S10-F2", "SCN-050 · Arizadan qisman buyurtma va qoldiqni tiklash"),
    "bulk_ttn": ("S8-F6", "SCN-051 · Tanlangan ikki qoralamaga ommaviy TTN berish"),
    "product_catalog": ("S19-F1", "SCN-052 · Mahsulot yaratish, import va ikki valyutada narxlash"),
    "draft_actions": ("S8-F7", "SCN-053 · USD buyurtmani nusxalash, tahrirlash va tekshirish"),
    "goods_import": ("S11-F2", "SCN-054 · Mahsulot tanlash va Excel qatorlarini tekshirish"),
    "promotion_bounds": ("S2-F6", "SCN-055 · Miqdor, summa va siklik aksiya chegaralari"),
    "invoice_four": ("S12-F2", "SCN-056 · Buyurtma va 4-sonli yukxatni solishtirish"),
    "payment_reversal": ("S4-F8", "SCN-057 · Hisob-kitob va mijoz kirimini bekor qilish"),
    "return_reversal": ("S9-F4", "SCN-058 · Qaytarishni ikki marta arxivlash va qoralamaga tiklash"),
}
GROUP_FEATURES = {group: title for group, (_, title) in FLOW_CATALOG.items()}

VERIFICATION_RUNNERS = {"recovery": "tests/regression/test_orders/verification/test_recovery_runner.py"}
GROUP_NAMES = tuple(group for group in GROUP_FEATURES if group not in VERIFICATION_RUNNERS)

# CLI kaliti, Allure nomi va guruhga tegishli ssenariylar.
CATEGORIES = {
    "promotions": ("Order + aksiya", ("promotions", "mandatory", "mixed_promotions", "excel_import_promotion", "bonus_recalculation", "promotion_bounds")),
    "limits": ("Order + limit", ("bonus_limit", "product_limit")),
    "discounts": ("Order + chegirma", ("manual_discounts", "fractional_quantity", "discount_apply_all", "goods_service_discount")),
    "payments": ("Order + to‘lov va qarz", ("client_offset", "payments", "multi_payments", "auto_offset", "prepayment_first", "consignment_due_dates", "short_advance", "service_markup", "payment_reversal")),
    "statuses": ("Order + statuslar", ("statuses", "archive_restore", "service_status")),
    "stock": ("Order + ombor va rezerv", ("stock", "two_warehouses", "stock_transfer", "stocktaking", "interorg_transfer", "last_unit")),
    "prices": ("Order + narx", ("catalog_price_history", "bulk_missing_price")),
    "editing": ("Order + tahrirlash va tarix", ("delivery_address", "line_history", "original_quantity", "exchange_warehouse", "repeat_save", "bulk_ttn", "draft_actions")),
    "returns": ("Order + qaytarish", ("returns", "unpaid_return", "partial_refusal", "return_reversal")),
    "requests": ("Order + savdo arizasi", ("order_request", "partial_request")),
    "imports": ("Order + import va tanlash", ("order_date_import", "goods_import")),
    "export": ("Order + eksport va yukxat", ("order_xml", "invoice_four")),
    "purchase_to_return": ("Xariddan qaytarishgacha", ("purchase_to_return",)),
    "products": ("Mahsulotlar va narxlar", ("product_catalog",)),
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
