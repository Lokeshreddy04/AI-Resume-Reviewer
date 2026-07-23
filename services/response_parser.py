from __future__ import annotations

import json
import re
from typing import Any, Dict


def parse_structured_response(content: str) -> Dict[str, Any]:
    """Extract a JSON object from an LLM response."""
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.S)
        if not match:
            raise ValueError("Malformed LLM response")
        return json.loads(match.group(0))
