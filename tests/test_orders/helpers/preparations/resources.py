"""Readiness belongs to one prepared resource, never to its unrelated siblings."""

import json

import allure


def resource_ready(data, name):
    """Only a completed resource verification is a usable precondition."""
    return data.get("ready", {}).get(name) == "passed"


def resource_status(data, name, status):
    if status not in {"process", "passed", "failed"}:
        raise ValueError("Noma’lum tayyorlov resursi holati")
    data.setdefault("ready", {})[name] = status


def finish_preparation(state, data, directory, *, persist, caption):
    try:
        persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), caption, allure.attachment_type.JSON)
    finally:
        state.close()
