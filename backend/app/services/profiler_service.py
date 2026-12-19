import csv
import io
import json
import math
from typing import Any


def profile_uploaded_bytes(filename: str, content: bytes) -> dict[str, Any]:
    """Compute real structural & statistical summaries for CSV, JSON, MD, and TXT files."""
    lower = filename.lower()
    text = content.decode("utf-8", errors="replace")

    if lower.endswith(".csv"):
        return _profile_csv(text)
    if lower.endswith(".json"):
        return _profile_json(text)
    return _profile_text(text, lower)


def _profile_csv(text: str) -> dict[str, Any]:
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    fields = reader.fieldnames or []
    col_stats: list[dict[str, Any]] = []

    for col in fields:
        vals = [r.get(col, "") for r in rows]
        non_empty = [v for v in vals if v is not None and str(v).strip() != ""]
        nulls = len(vals) - len(non_empty)
        nums: list[float] = []
        for v in non_empty:
            try:
                nums.append(float(v))
            except (ValueError, TypeError):
                break
        if non_empty and len(nums) == len(non_empty):
            mean = sum(nums) / len(nums)
            var = sum((x - mean) ** 2 for x in nums) / len(nums)
            col_stats.append(
                {
                    "name": col,
                    "dtype": "numeric",
                    "non_null": len(non_empty),
                    "missing": nulls,
                    "min": round(min(nums), 4),
                    "max": round(max(nums), 4),
                    "mean": round(mean, 4),
                    "std": round(math.sqrt(var), 4),
                }
            )
        else:
            unique_count = len(set(non_empty))
            col_stats.append(
                {
                    "name": col,
                    "dtype": "categorical/text",
                    "non_null": len(non_empty),
                    "missing": nulls,
                    "unique": unique_count,
                    "sample": non_empty[:3],
                }
            )

    return {
        "kind": "csv",
        "rows": len(rows),
        "columns": len(fields),
        "column_profiles": col_stats,
        "preview_rows": rows[:5],
    }


def _profile_json(text: str) -> dict[str, Any]:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        return {"kind": "json", "valid": False, "error": str(exc)}

    if isinstance(parsed, list):
        keys = sorted({k for item in parsed[:50] if isinstance(item, dict) for k in item.keys()})
        return {"kind": "json", "valid": True, "root_type": "array", "length": len(parsed), "keys": keys}
    if isinstance(parsed, dict):
        return {"kind": "json", "valid": True, "root_type": "object", "keys": list(parsed.keys())[:30]}
    return {"kind": "json", "valid": True, "root_type": type(parsed).__name__}


def _profile_text(text: str, lower: str) -> dict[str, Any]:
    lines = text.splitlines()
    words = text.split()
    return {
        "kind": "markdown" if lower.endswith(".md") else "text",
        "lines": len(lines),
        "words": len(words),
        "characters": len(text),
        "preview": text[:400],
    }
