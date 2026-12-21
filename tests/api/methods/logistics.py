"""Smartup public logistics operations."""


def logistics_import(api, payload, **options):
    return api.call("trade/txs/tdeal/logistics$import", payload, **options)


def logistics_export(api, payload, **options):
    return api.call("trade/txs/tdeal/logistics$export", payload, **options)


def logistics_attach_cash_register(api, payload, **options):
    return api.call("trade/txs/tdeal/logistics$attach_cash_register", payload, **options)


def logistics_detach_cash_register(api, payload, **options):
    return api.call("trade/txs/tdeal/logistics$detach_cash_register", payload, **options)
