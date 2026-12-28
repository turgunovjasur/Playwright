"""Publish complete local files with a same-directory atomic rename."""
import json
from pathlib import Path
from uuid import uuid4


def write_atomic(path, content):
    path = Path(path)
    temp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    options = {} if isinstance(content, bytes) else {"encoding": "utf-8"}
    mode = "xb" if isinstance(content, bytes) else "x"
    output = temp.open(mode, **options)
    try:
        with output:
            output.write(content)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def write_json_atomic(path, data, *, indent=2, ensure_ascii=False, newline=True):
    content = json.dumps(data, ensure_ascii=ensure_ascii, indent=indent)
    write_atomic(path, content + ("\n" if newline else ""))
