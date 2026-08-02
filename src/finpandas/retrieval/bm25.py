"""Small dependency-free BM25 baseline for table retrieval."""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field

from finpandas.domain.enums import ReportScope
from finpandas.domain.retrieval import RetrievalCandidate

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    folded = "".join(character for character in normalized if not unicodedata.combining(character))
    return TOKEN_PATTERN.findall(folded)


@dataclass(frozen=True, slots=True)
class TableDocument:
    table_id: str
    report_id: str
    text: str
    ticker: str | None = None
    fiscal_year: int | None = None
    scope: ReportScope = ReportScope.UNKNOWN
    metadata: dict[str, str] = field(default_factory=dict)


class BM25TableIndex:
    """In-memory lexical index intended as a transparent first baseline."""

    def __init__(self, documents: list[TableDocument], *, k1: float = 1.5, b: float = 0.75) -> None:
        self.documents = documents
        self.k1 = k1
        self.b = b
        self._tokens = [tokenize(document.text) for document in documents]
        self._frequencies = [Counter(tokens) for tokens in self._tokens]
        self._average_length = (
            sum(map(len, self._tokens)) / len(self._tokens) if self._tokens else 0.0
        )
        self._document_frequency = Counter(
            token for tokens in self._tokens for token in set(tokens)
        )

    def search(
        self,
        query: str,
        *,
        top_k: int = 10,
        tickers: set[str] | None = None,
        years: set[int] | None = None,
        scope: ReportScope | None = None,
    ) -> list[RetrievalCandidate]:
        if top_k < 1:
            return []
        query_sequence = tokenize(query)
        query_tokens = Counter(query_sequence)
        scored: list[tuple[float, TableDocument, list[str]]] = []
        document_count = len(self.documents)
        for document, frequencies, tokens in zip(
            self.documents, self._frequencies, self._tokens, strict=True
        ):
            if tickers and document.ticker not in tickers:
                continue
            if years and document.fiscal_year not in years:
                continue
            if scope and scope != ReportScope.UNKNOWN and document.scope != scope:
                continue
            score = 0.0
            matched: list[str] = []
            length_ratio = len(tokens) / self._average_length if self._average_length else 0.0
            for token, query_frequency in query_tokens.items():
                term_frequency = frequencies[token]
                if not term_frequency:
                    continue
                matched.append(token)
                frequency = self._document_frequency[token]
                inverse_frequency = math.log(
                    1 + (document_count - frequency + 0.5) / (frequency + 0.5)
                )
                denominator = term_frequency + self.k1 * (1 - self.b + self.b * length_ratio)
                score += (
                    inverse_frequency
                    * term_frequency
                    * (self.k1 + 1)
                    / denominator
                    * query_frequency
                )
            if len(query_sequence) > 1:
                query_phrase = " ".join(query_sequence)
                document_text = " ".join(tokens)
                if query_phrase in document_text:
                    score += 2.0 * len(query_sequence)
                cell_tokens = [tokenize(cell) for cell in document.text.split("|")]
                if query_sequence in cell_tokens:
                    score += 10.0
                elif any(cell[: len(query_sequence)] == query_sequence for cell in cell_tokens):
                    score += 3.0
            if score > 0:
                scored.append((score, document, matched))

        scored.sort(key=lambda item: (-item[0], item[1].table_id))
        return [
            RetrievalCandidate(
                table_id=document.table_id,
                report_id=document.report_id,
                score=score,
                rank=rank,
                matched_terms=matched,
            )
            for rank, (score, document, matched) in enumerate(scored[:top_k], start=1)
        ]
