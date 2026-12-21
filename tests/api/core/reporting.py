"""Use the same method hierarchy and case numbers for a single node or a full run."""
import allure
import pytest


MODULES = {
    "accounting": "Buxgalteriya", "campaigns": "Aksiyalar", "equipment": "Uskunalar",
    "finance": "Moliya", "lists": "Ro‘yxatlar", "logistics": "Logistika", "orders": "Buyurtmalar",
    "partners": "Hamkorlar va shtatlar", "products": "Tovarlar", "visits": "Tashriflar",
    "warehouse": "Ombor",
}


def _case(run, title, *marks):
    """The runner and standalone wrapper share the same steps, labels and skips."""
    def decorate(test):
        test.__doc__ = run.__doc__
        test.api_scenario = run
        for mark in marks:
            mark(test)
        return allure.title(title)(test)
    return decorate


def business_case(run, title, *marks):
    return _case(
        run, title, *marks,
        allure.epic("API biznes jarayonlari"),
        allure.tag("Business flow"),
        allure.link("https://api.greenwhite.uz/#/", name="Smartup API hujjatlari"),
    )


def method_case(run, story, title, url, *marks):
    # The leaf module identifies the domain even when the shared runner is selected.
    domain = run.__module__.split(".")[-2]
    kind = {"POS": "Positive", "NEG": "Negative"}[title.split("-", 1)[0]]
    return _case(
        run, title, *marks, pytest.mark.api_method,
        allure.epic("API metodlari"), allure.feature(MODULES[domain]), allure.story(story),
        allure.tag(kind), allure.link(url, name="Metod hujjati"),
    )
