"""Smartup public finance operations."""


def cashin_import(api, payload, **options):
    return api.call("trade/txs/tcs/cashin$import", payload, **options)


def cashin_export(api, payload, **options):
    return api.call("trade/txs/tcs/cashin$export", payload, **options)


def cashin_offsetting_cancel(api, payload, **options):
    return api.call("trade/txs/tcs/cashin$offsetting_cancel", payload, **options)


def cash_operation_import(api, payload, **options):
    return api.call("anor/mxsx/mkcs/cash_operation$import", payload, **options)


def cash_operation_export(api, payload, **options):
    return api.call("anor/mxsx/mkcs/cash_operation$export", payload, **options)


def bank_operation_import(api, payload, **options):
    return api.call("anor/mxsx/mkcs/bank_operation$import", payload, **options)


def bank_operation_export(api, payload, **options):
    return api.call("anor/mxsx/mkcs/bank_operation$export", payload, **options)


def reconciliation_acts_export(api, payload, **options):
    return api.call("anor/api/v2/mkr/reconciliation_acts:export", payload, **options)
