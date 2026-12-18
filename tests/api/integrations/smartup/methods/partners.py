"""Smartup public partners operations."""
import allure

from utils.http_reporting import public_method


def legal_person_import(api, payload, **options):
    return api.call("anor/mxsx/mr/legal_person$import", payload, **options)


def legal_person_export(api, payload, **options):
    return api.call("anor/mxsx/mr/legal_person$export", payload, **options)


def natural_person_import(api, payload, **options):
    return api.call("anor/mxsx/mr/natural_person$import", payload, **options)


def natural_person_export(api, payload, **options):
    return api.call("anor/mxsx/mr/natural_person$export", payload, **options)


def person_group_import(api, payload, **options):
    return api.call("anor/mxsx/mr/person_group$import", payload, **options)


def person_group_export(api, payload, **options):
    return api.call("anor/mxsx/mr/person_group$export", payload, **options)


def room_import(api, payload, **options):
    return api.call("anor/mxsx/mrf/room$import", payload, **options)


def room_export(api, payload, **options):
    return api.call("anor/mxsx/mrf/room$export", payload, **options)


def robot_import(api, payload, **options):
    return api.call("anor/mxsx/mrf/robot$import", payload, **options)


def robot_export(api, payload, **options):
    return api.call("anor/mxsx/mrf/robot$export", payload, **options)


def contract_import(api, payload, **options):
    return api.call("anor/mxsx/mkf/contract$import", payload, **options)


def contract_export(api, payload, **options):
    return api.call("anor/mxsx/mkf/contract$export", payload, **options)


def return_reason_import(api, payload, **options):
    return api.call("anor/mxsx/mdeal/return_reason$import", payload, **options)


RETURN_REASON_EXPORT = "anor/mxsx/mdeal/return_reason$export"


def return_reason_export(session_api, payload):
    """This route requires a session authenticated on the API host."""
    with allure.step(f"POST /b/{RETURN_REASON_EXPORT}"), public_method():
        return session_api.call(RETURN_REASON_EXPORT, payload)


def return_reason_basic_status(api, payload):
    """Keep the HTTP status even when a session-only method rejects Basic auth without JSON."""
    return api.post("b/" + RETURN_REASON_EXPORT, json=payload, allow_redirects=False).status_code
