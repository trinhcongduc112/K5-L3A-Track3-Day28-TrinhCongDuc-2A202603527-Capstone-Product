"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    eligible = [policy for policy in policies
                if policy["source"] == "policy_db"
                and not policy.get("draft", False)
                and not policy["policy_id"].endswith("-DRAFT")
                and policy["valid_from"] <= day
                and (policy["valid_to"] is None or day <= policy["valid_to"])]
    if eligible:
        policy = max(eligible, key=lambda item: (item["valid_from"], item["policy_id"]))
        return {**policy, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
