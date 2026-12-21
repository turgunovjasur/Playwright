"""Smartup public equipment operations."""


def equipment_movement_import(api, payload, **options):
    return api.call("anor/mxsx/mqpf/equipment_movement$import", payload, **options)


def equipment_movement_export(api, payload, **options):
    return api.call("anor/mxsx/mqpf/equipment_movement$export", payload, **options)


def equipment_movement_change_status(api, payload, **options):
    return api.call("anor/mxsx/mqpf/equipment_movement$change_status", payload, **options)


def equipment_request_import(api, payload, **options):
    return api.call("anor/mxsx/mqpf/equipment_request$import", payload, **options)


def equipment_request_export(api, payload, **options):
    return api.call("anor/mxsx/mqpf/equipment_request$export", payload, **options)


def equipment_balance_export(api, payload, **options):
    return api.call("trade/txs/tvt/equipment_balance$export_data", payload, **options)


def equipment_request_change_status(api, payload, **options):
    return api.call("anor/mxsx/mqpf/equipment_request$change_status", payload, **options)
