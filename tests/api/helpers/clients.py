"""Client creation and independent person and client readbacks."""
from tests.api.core.client import positive_id, require_fields
from tests.api.core.state import CONTRACTS


def create_client(api, payload):
    result = api.call(CONTRACTS["natural_client"]["endpoint"], payload)
    return positive_id(result["person_id"])


def verify_person(api, person_id, *, name, code):
    view = api.model("anor/mr/person/natural_person_view", person_id=person_id)
    require_fields(view, name=name, code=code, state="A")


def verify_client(api, person_id, *, name):
    row = api.one("anor/mrf/client_list:table", ["client_id", "name"],
                  filters=["client_id", "=", person_id])
    require_fields(row, client_id=person_id, name=name)
