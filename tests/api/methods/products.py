"""Smartup public products operations."""


def inventory_import(api, payload, **options):
    return api.call("anor/mxsx/mr/inventory$import", payload, **options)


def inventory_export(api, payload, **options):
    return api.call("anor/mxsx/mr/inventory$export", payload, **options)


def product_price_import(api, payload, **options):
    return api.call("anor/api/v2/mkf/product_price$import", payload, **options)


def product_price_export(api, payload, **options):
    return api.call("anor/api/v2/mkf/product_price$export", payload, **options)


def price_type_import(api, payload, **options):
    return api.call("anor/api/v2/mkr/price_type$import", payload, **options)


def price_type_export(api, payload, **options):
    return api.call("anor/api/v2/mkr/price_type$export", payload, **options)


def service_import(api, payload, **options):
    return api.call("anor/mxsx/mr/service$import", payload, **options)


def service_export(api, payload, **options):
    return api.call("anor/mxsx/mr/service$export", payload, **options)


def product_group_import(api, payload, **options):
    return api.call("anor/mxsx/mr/product_group$import", payload, **options)


def product_group_export(api, payload, **options):
    return api.call("anor/mxsx/mr/product_group$export", payload, **options)


def producer_import(api, payload, **options):
    return api.call("anor/mxsx/mr/producer$import", payload, **options)


def producer_export(api, payload, **options):
    return api.call("anor/mxsx/mr/producer$export", payload, **options)


def product_photo_import(api, payload, **options):
    return api.call("anor/mxsx/mr/product_photo$import", payload, **options)
