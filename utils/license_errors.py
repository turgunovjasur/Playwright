"""Smartup license refusal shared by HTTP clients and session recovery."""

LICENSE_DENIAL = "Нет лицензии для входа в систему!"


def is_license_denied(status, text):
    return status == 401 and text.strip() == LICENSE_DENIAL
