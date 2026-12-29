"""Expand the named API request variants once, before per-run rendering."""
from copy import deepcopy
import json
from pathlib import Path


def load_contracts():
    definitions = json.loads(Path(__file__).with_name("request_templates.json").read_text(encoding="utf-8"))
    contracts = {}
    for name, spec in definitions.items():
        if "variant_of" not in spec:
            contracts[name] = spec
            continue
        # Always copy a complete captured request. Variants never share mutable lists.
        source = definitions[spec["variant_of"]]
        payload = deepcopy(source["payload"])
        for path, value in spec["overrides"].items():
            *parents, field = path.split(".")
            target = payload
            for key in parents:
                target = target[int(key)] if isinstance(target, list) else target[key]
            if field not in target and field != "extra_value":
                raise ValueError(f"{name}: unknown request field {path}")
            target[field] = value
        contracts[name] = {
            "endpoint": source["endpoint"],
            "payload": payload,
            "source_request_index": spec["source_request_index"],
        }
    return contracts
