"""Smartup public warehouse operations."""


def branch_movement_import(api, payload, **options):
    return api.call("anor/mxsx/mfm/movement$import", payload, **options)


def branch_movement_export(api, payload, **options):
    return api.call("anor/mxsx/mfm/movement$export", payload, **options)


def branch_movement_change_status(api, payload, **options):
    return api.call("anor/mxsx/mfm/movement$change_status", payload, **options)


def movement_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/movement$import", payload, **options)


def movement_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/movement$export", payload, **options)


def stocktaking_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/stocktaking$import", payload, **options)


def stocktaking_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/stocktaking$export", payload, **options)


def writeoff_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/writeoff$import", payload, **options)


def writeoff_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/writeoff$export", payload, **options)


def supplier_return_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/return$import", payload, **options)


def supplier_return_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/return$export", payload, **options)


def input_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/input$import", payload, **options)


def input_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/input$export", payload, **options)


def purchase_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/purchase$import", payload, **options)


def purchase_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/purchase$export", payload, **options)


def extra_cost_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/extra_cost$import", payload, **options)


def extra_cost_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/extra_cost$export", payload, **options)


def warehouse_import(api, payload, **options):
    return api.call("anor/mxsx/mkw/warehouse$import", payload, **options)


def warehouse_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/warehouse$export", payload, **options)


def marking_disaggregation(api, payload, **options):
    return api.call("anor/mxsx/mkw/marking_disaggregation$disaggregate", payload, **options)


def balance_export(api, payload, **options):
    return api.call("anor/mxsx/mkw/balance$export", payload, **options)


def balance_export_two(api, payload, **options):
    return api.call("anor/mxsx/mkw/balance$export_two", payload, **options)


def inventory_balance_export(api, payload, **options):
    return api.call("anor/api/v2/mkw/inventory_balance:export", payload, **options)
