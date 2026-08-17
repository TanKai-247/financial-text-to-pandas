"""Canonical, provenance-aware financial-unit normalization."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass


@dataclass(frozen=True, slots=True)
class UnitMetadata:
    raw_unit: str | None
    canonical_unit: str | None
    currency: str | None
    scale: float | None
    source: str | None
    confidence: float | None

    def to_dict(self) -> dict[str, str | float | None]:
        return asdict(self)


def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(char for char in normalized if not unicodedata.combining(char))


UNIT_TOKEN = re.compile(
    r"(?:(?:đơn\s+vị(?:\s+tính)?|don\s+vi(?:\s+tinh)?|đvt|dvt)\s*[:\-]?\s*)?"
    r"((?:nghìn|nghin|ngàn|ngan|triệu|trieu|tỷ|ty)\s*(?:đồng|dong|vnd|vnđ)"
    r"|(?:đồng|dong|vnd|vnđ)|usd|%|phần\s+trăm|phan\s+tram)",
    re.IGNORECASE,
)


def normalize_unit(
    text: str | None,
    *,
    source: str | None = None,
    confidence: float | None = None,
) -> UnitMetadata:
    if not text:
        return UnitMetadata(None, None, None, None, source, None)
    cleaned = re.sub(r"\s+", " ", str(text)).strip()
    without_boards = re.sub(r"(?i)\b(?:hội|hoi|hợp|hop)\s+đồng\b", " ", cleaned)
    match = UNIT_TOKEN.search(without_boards)
    if not match:
        return UnitMetadata(None, None, None, None, source, None)
    raw = match.group(1).strip()
    folded = _fold(raw).replace(".", "")
    if folded in {"%", "phan tram"}:
        return UnitMetadata(raw, "%", None, 0.01, source, confidence or 1.0)
    if folded == "usd":
        return UnitMetadata(raw, "USD", "USD", 1.0, source, confidence or 1.0)
    currency = "VND"
    if any(token in folded for token in ("ty",)):
        scale, canonical = 1e9, "tỷ đồng"
    elif any(token in folded for token in ("trieu",)):
        scale, canonical = 1e6, "triệu đồng"
    elif any(token in folded for token in ("nghin", "ngan")):
        scale, canonical = 1e3, "nghìn đồng"
    else:
        scale, canonical = 1.0, "đồng"
    return UnitMetadata(raw, canonical, currency, scale, source, confidence or 1.0)
