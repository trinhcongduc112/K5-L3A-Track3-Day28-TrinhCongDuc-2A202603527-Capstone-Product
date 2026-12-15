"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\bdh[\s-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"\bđê\s+hát\b", re.I)
_TOKEN = re.compile(r"\s+|[^\s,.!?;:]+")


def parse(transcript: str) -> dict:
    """Trả mã đơn đầy đủ cuối cùng và đoạn transcript chứa mã."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates = [(m.start(), m.end(), m.group(1), 0.95) for m in _WRITTEN.finditer(transcript)]
    for prefix in _SPOKEN.finditer(transcript):
        digits = []
        end = prefix.end()
        while token := _TOKEN.match(transcript, end):
            word = token.group().lower()
            end = token.end()
            if word in WORD2DIGIT:
                digits.append(WORD2DIGIT[word])
                if len(digits) == 3:
                    candidates.append((prefix.start(), end, "".join(digits), 0.8))
                    break
            elif not word.isspace() and word not in FILLERS:
                break
    if candidates:
        start, end, digits, confidence = max(candidates)
        out.update(order_id=f"DH-{digits}", confidence=confidence, evidence=transcript[start:end], ask_back=False)
    return out
