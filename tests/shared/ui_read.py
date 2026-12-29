"""Read Smartup data in the same signed-in browser, company and branch."""


def ui_headers(request):
    """Keep the Biruni context only. Playwright manages cookies for the page."""
    allowed = {"company_id", "filial_id", "user_id", "project_code", "lang_code", "x-requested-with"}
    return {key: value for key, value in request.all_headers().items() if key.lower() in allowed}


def ui_session(request):
    root, separator, _ = request.url.partition("/b/")
    if not separator:
        raise ValueError("Smartup so‘rovida /b/ yo‘li topilmadi")
    return root + separator, ui_headers(request)


def read_ui_json(page, session, endpoint, payload, *, error=AssertionError):
    """Read a table or model without copying response bodies into error reports."""
    root, headers = session
    response = page.request.post(root + endpoint, headers=headers, data=payload, max_retries=0)
    try:
        if response.status != 200:
            raise error(f"{endpoint} ma’lumotlarini o‘qib bo‘lmadi (HTTP {response.status})")
        return response.json()
    finally:
        response.dispose()
