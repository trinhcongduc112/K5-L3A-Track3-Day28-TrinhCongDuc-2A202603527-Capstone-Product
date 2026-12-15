import json
from pathlib import Path
from tempfile import TemporaryDirectory

from memory_store import UserProfileStore

from product import memory as ledger


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Đọc ghi chú qua hồ sơ cô lập theo khách của N18."""
    events = memory.get(customer_id, [])
    notes = [{key: event[key] for key in ("text", "by", "at")}
             for event in events if event["type"] == "note"]
    system_events = [event for event in events if event["type"] != "note"]
    verified = ledger.history({customer_id: system_events}, customer_id, order_id)
    with TemporaryDirectory() as directory:
        store = UserProfileStore(Path(directory))
        store.write_text(customer_id, json.dumps(notes, ensure_ascii=False))
        verified["notes"] = json.loads(store.read_text(customer_id))
    return verified
