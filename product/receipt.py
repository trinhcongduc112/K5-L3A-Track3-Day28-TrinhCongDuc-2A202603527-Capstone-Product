"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")
_DATE_FORMATS = ((r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"),
                 (r"\d{2}/\d{2}/\d{4}", "%d/%m/%Y"),
                 (r"\d{2}-\d{2}-\d{4}", "%d-%m-%Y"))


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md). """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.match(b["text"].lstrip())
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), list(b["bbox"])
        d = _DATE.match(b["text"].lstrip())
        if d and out["delivered_date"] is None:
            raw = d.group(1)
            for pattern, fmt in _DATE_FORMATS:
                if not re.fullmatch(pattern, raw):
                    continue
                try:
                    value = datetime.strptime(raw, fmt).date().isoformat()
                except ValueError:
                    break
                out["delivered_date"], out["date_bbox"] = value, list(b["bbox"])
                break
    out["ask_back"] = out["delivered_date"] is None
    return out
