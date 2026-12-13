"""Smartup page-object modullari va sahifa diagnostikasi."""

from scripts.meros_profile import configured_server, is_meros

_SLOW_SERVER = is_meros(configured_server())
UI_TIMEOUT_MS = 180_000 if _SLOW_SERVER else 60_000
ROLE_PERMISSIONS_SAVE_TIMEOUT_SECONDS = 1_200
ROLE_FORMS_GRANT_TIMEOUT_MS = 240_000
A2_DOCUMENT_TIMEOUT_MS = 300_000 if _SLOW_SERVER else 120_000
A2_LOADER_APPEARANCE_MS = 8_000
A2_ORDER_LOADER_APPEARANCE_MS = 250
