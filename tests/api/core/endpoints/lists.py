"""Smartup public lists operations."""


def order_list(api, payload, **options):
    return api.call("anor/api/v2/mdeal/order$list", payload, **options)


def order_products_list(api, payload, **options):
    return api.call("anor/api/v2/mdeal/order$list_products", payload, **options)


def inventory_list(api, payload, **options):
    return api.call("anor/api/v2/mr/inventory$list", payload, **options)


def legal_person_list(api, payload, **options):
    return api.call("anor/api/v2/mr/legal_person$list", payload, **options)


def natural_person_list(api, payload, **options):
    return api.call("anor/api/v2/mr/natural_person$list", payload, **options)


def person_group_list(api, payload, **options):
    return api.call("anor/api/v2/mr/person_group$list", payload, **options)


def person_type_list(api, payload, **options):
    return api.call("anor/api/v2/mr/person_type$list", payload, **options)


def product_group_list(api, payload, **options):
    return api.call("anor/api/v2/mr/product_group$list", payload, **options)


def product_type_list(api, payload, **options):
    return api.call("anor/api/v2/mr/product_type$list", payload, **options)
