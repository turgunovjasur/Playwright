"""Smartup public campaigns operations."""


def action_export(api, payload, **options):
    return api.call("anor/api/v2/mcg/action:export", payload, **options)
