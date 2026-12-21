"""Smartup public visits operations."""


def visit_export(api, payload, **options):
    return api.call("trade/txs/tvt/visit$export", payload, **options)


def visit_aggregated_export(api, payload, **options):
    return api.call("trade/txs/tvt/visit:aggregated_export", payload, **options)


def displays_export(api, payload, **options):
    return api.call("trade/txs/tvt/displays$export", payload, **options)


def planned_visits_export(api, payload, **options):
    return api.call("trade/txs/tvt/planned_visits$export", payload, **options)


def planograms_export(api, payload, **options):
    return api.call("trade/txs/tvt/planograms$export", payload, **options)


def price_tags_export(api, payload, **options):
    return api.call("trade/txs/tvt/price_tags$export", payload, **options)


def shelf_shares_export(api, payload, **options):
    return api.call("trade/txs/tvt/shelf_shares$export", payload, **options)
