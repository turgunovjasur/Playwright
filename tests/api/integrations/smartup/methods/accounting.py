"""Smartup public accounting operations."""


def init_manufacture_balance_import(api, payload, **options):
    return api.call("anor/mxsx/mfg/init_manufacture_balance$import", payload, **options)


def payroll_book_import(api, payload, **options):
    return api.call("anor/mxsx/mpr/book$import", payload, **options)
