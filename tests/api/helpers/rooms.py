"""Add selected entries to a work zone without replacing existing memberships."""
from tests.api.core.client import APIError, positive_id


ROOM = "anor/mrf/room_attachment"


def room_member_key(kind):
    return "person_id" if kind == "natural_person" else kind + "_id"


def room_rows(api, room_id, kind, *, attached=True, with_names=True, filters=None):
    columns = [room_member_key(kind)]
    if with_names:
        columns.append("name")
    return api.table(ROOM + ":table_" + kind, columns, filters=filters,
                     data={"room_id": room_id, "attached": "Y" if attached else "N"})


def room_snapshot(api, room_id):
    kinds = ("natural_person", "payment_type", "warehouse", "cashbox", "price_type")
    return {kind: {positive_id(row[room_member_key(kind)]): row["name"] for row in room_rows(api, room_id, kind)}
            for kind in kinds}


def attach_to_room(api, room_id, kind, identities):
    """The API expects a scalar for people and price types, a list for other attachments."""
    if not identities or (kind != "payment_type" and len(identities) != 1):
        raise APIError(f"Expected one baseline {kind} to attach")
    value = identities[0] if kind in ("natural_person", "price_type") else identities
    api.call(ROOM + "$attach_" + kind, api.context(room_id=room_id, **{room_member_key(kind): value}))


def ensure_room_member(api, room_id, kind, identity):
    key = room_member_key(kind)
    table = ROOM + ":table_" + kind
    data = {"room_id": room_id, "attached": "Y"}
    match = [key, "=", identity]
    if not room_rows(api, room_id, kind, filters=match, with_names=False):
        api.one(table, [key], filters=match, data={**data, "attached": "N"})
        attach_to_room(api, room_id, kind, [identity])
    api.one(table, [key], filters=match, data=data)
