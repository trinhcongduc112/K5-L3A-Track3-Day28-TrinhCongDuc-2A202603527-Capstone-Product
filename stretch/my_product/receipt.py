from math import isfinite

from lab25.parsing import extract_fields, extract_raw_box

from product import receipt


def _parse(blocks: list[dict], *, convert_box: bool) -> dict:
    projected = []
    untrusted = []
    for block in blocks:
        raw = block.get("vlm_response")
        if raw is None:
            projected.append(block)
            continue
        data = extract_fields(raw)
        text = data.get("text", data.get("quoted_text"))
        box = extract_raw_box(raw)
        if not isinstance(text, str):
            continue
        if box is None or not all(map(isfinite, box)):
            # Đầu ra phát hiện chữ ẩn chỉ được chuyển vào raw_text.
            untrusted.append(text)
            continue
        if convert_box:
            x0, y0, x1, y1 = map(round, box)
            if not (0 <= x0 < x1 <= 1000 and 0 <= y0 < y1 <= 1000):
                untrusted.append(text)
                continue
            box = [x0, y0, x1 - x0, y1 - y0]
        projected.append({"text": text, "bbox": box})
    parsed = receipt.parse(projected)
    parsed["raw_text"].extend(untrusted)
    return parsed


def parse_before(blocks: list[dict]) -> dict:
    """Mốc tích hợp ban đầu, truyền thẳng box số thực xyxy."""
    return _parse(blocks, convert_box=False)


def parse(blocks: list[dict]) -> dict:
    return _parse(blocks, convert_box=True)
