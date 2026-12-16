from __future__ import annotations

from collections import defaultdict
from typing import Any


def score(items: list[dict[str, Any]], negative_marking: float = 0.25) -> dict[str, Any]:
    attempted = 0
    correct = 0
    wrong = 0
    skipped = 0

    for item in items:
        sel = item.get("selected")
        ans = item.get("correct")
        if sel is None:
            skipped += 1
        else:
            attempted += 1
            if int(sel) == int(ans):
                correct += 1
            else:
                wrong += 1

    net_score = round(correct - negative_marking * wrong, 2)
    return {
        "attempted": attempted,
        "correct": correct,
        "wrong": wrong,
        "skipped": skipped,
        "net_score": net_score,
    }


def sectional_check(
    net: float,
    max_marks: float,
    pct_map: dict[str, float],
) -> list[dict[str, Any]]:
    pct = round((net / max_marks) * 100.0, 2) if max_marks > 0 else 0.0
    results: list[dict[str, Any]] = []
    for category, req_pct in pct_map.items():
        req_marks = round(max_marks * (float(req_pct) / 100.0), 2)
        passed = net >= req_marks - 1e-9
        results.append(
            {
                "category": category,
                "required_pct": float(req_pct),
                "required_marks": req_marks,
                "passed": passed,
                "pct": pct,
            }
        )
    return results


def guess_ev(k_options: int, nm: float = 0.25) -> float:
    if k_options <= 0:
        raise ValueError("k_options must be a positive integer")
    return round((1.0 - nm * (k_options - 1)) / k_options, 6)


def break_even_accuracy(nm: float = 0.25) -> float:
    if nm < 0:
        raise ValueError("negative_marking cannot be negative")
    return round(nm / (1.0 + nm), 6)


def topic_breakdown(
    review_items: list[dict[str, Any]],
    negative_marking: float = 0.25,
) -> list[dict[str, Any]]:
    buckets: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for item in review_items:
        tid = str(item.get("topic_id") or "unmapped")
        title = str(item.get("topic_title") or "General")
        buckets[(tid, title)].append(item)

    out: list[dict[str, Any]] = []
    for (tid, title), rows in buckets.items():
        s = score(
            [{"selected": r.get("selected"), "correct": r.get("correct_option_index")} for r in rows],
            negative_marking=negative_marking,
        )
        acc = round((s["correct"] / s["attempted"]) * 100.0, 1) if s["attempted"] > 0 else 0.0
        out.append(
            {
                "topic_id": tid,
                "topic_title": title,
                "total": len(rows),
                **s,
                "accuracy_pct": acc,
            }
        )
    out.sort(key=lambda x: (x["accuracy_pct"], -x["total"]))
    return out


def section_breakdown(
    review_items: list[dict[str, Any]],
    negative_marking: float = 0.25,
) -> list[dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in review_items:
        sec = str(item.get("subject") or "General")
        buckets[sec].append(item)

    out: list[dict[str, Any]] = []
    for sec, rows in buckets.items():
        s = score(
            [{"selected": r.get("selected"), "correct": r.get("correct_option_index")} for r in rows],
            negative_marking=negative_marking,
        )
        acc = round((s["correct"] / s["attempted"]) * 100.0, 1) if s["attempted"] > 0 else 0.0
        out.append(
            {
                "section": sec,
                "total": len(rows),
                **s,
                "accuracy_pct": acc,
            }
        )
    out.sort(key=lambda x: x["section"])
    return out
