"""Smartup public orders operations."""


def order_import(api, payload, **options):
    return api.call("trade/txs/tdeal/order$import", payload, **options)


def order_export(api, payload, **options):
    return api.call("trade/txs/tdeal/order$export", payload, **options)


def order_change_status(api, payload, **options):
    return api.call("trade/txs/tdeal/order$change_status", payload, **options)


def order_attach_data(api, payload, **options):
    return api.call("trade/txs/tdeal/order$attach_data", payload, **options)


def order_attach_marking_codes(api, payload, **options):
    return api.call("anor/mxsx/mdeal/order$import_order_marking_codes", payload, **options)


def marking_code_export(api, payload, **options):
    return api.call("anor/mxsx/mdeal/marking_code$export", payload, **options)


def return_import(api, payload, **options):
    return api.call("anor/mxsx/mdeal/return$import", payload, **options)


def return_export(api, payload, **options):
    return api.call("anor/mxsx/mdeal/return$export", payload, **options)


def order_v3_export(api, payload, **options):
    return api.call("trade/api/v3/tdeal/order$export", payload, **options)
