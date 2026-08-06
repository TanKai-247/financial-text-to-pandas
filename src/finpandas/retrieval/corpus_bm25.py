"""Persistent hierarchical BM25 retrieval over the normalized corpus."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from finpandas.domain.enums import ReportScope
from finpandas.domain.retrieval import RetrievalCandidate
from finpandas.retrieval.bm25 import tokenize

INDEX_SCHEMA_VERSION = "1.0"
INDEX_CONFIG = {
    "report_top_k": 5,
    "table_top_k": 20,
    "row_top_k": 30,
    "table_weight": 0.4,
    "row_weight": 0.6,
}

INDEX_SCHEMA_SQL = """
CREATE TABLE index_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE VIRTUAL TABLE report_fts USING fts5(
    report_id UNINDEXED, ticker UNINDEXED, fiscal_year UNINDEXED,
    scope UNINDEXED, text, tokenize='unicode61'
);
CREATE VIRTUAL TABLE table_fts USING fts5(
    table_id UNINDEXED, report_id UNINDEXED, ticker UNINDEXED,
    fiscal_year UNINDEXED, scope UNINDEXED, text, tokenize='unicode61'
);
CREATE VIRTUAL TABLE row_fts USING fts5(
    table_id UNINDEXED, report_id UNINDEXED, row_index UNINDEXED,
    row_label, text, tokenize='unicode61'
);
"""


@dataclass(frozen=True, slots=True)
class BM25IndexBuildResult:
    database_path: Path
    manifest_path: Path
    report_documents: int
    table_documents: int
    row_documents: int
    source_digest: str


@dataclass(frozen=True, slots=True)
class RowCandidate:
    table_id: str
    report_id: str
    row_index: int
    row_label: str
    score: float


@dataclass(frozen=True, slots=True)
class HierarchicalSearchResult:
    reports_considered: int
    tables_considered: int
    report_ids: tuple[str, ...]
    table_candidates: tuple[RetrievalCandidate, ...]
    row_candidates: tuple[RowCandidate, ...]


def _config_hash() -> str:
    payload = json.dumps(
        {"schema": INDEX_SCHEMA_VERSION, **INDEX_CONFIG},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def _folded_text(text: str) -> str:
    return " ".join(tokenize(text))


def _fts_query(text: str) -> str:
    tokens = list(dict.fromkeys(tokenize(text)))
    return " OR ".join(f'"{token}"' for token in tokens)


def _placeholders(values: tuple[Any, ...]) -> str:
    return ",".join("?" for _ in values)


class CorpusBM25IndexBuilder:
    """Build an atomic FTS5 index from retrieval-eligible corpus tables."""

    def __init__(
        self,
        corpus_database: Path | str,
        output_root: Path | str,
    ) -> None:
        self.corpus_database = Path(corpus_database)
        self.output_root = Path(output_root)
        self.database_path = self.output_root / "index.sqlite"
        self.manifest_path = self.output_root / "manifest.json"

    @staticmethod
    def _corpus_meta(connection: sqlite3.Connection) -> dict[str, str]:
        return dict(connection.execute("SELECT key, value FROM corpus_meta"))

    def build(self) -> BM25IndexBuildResult:
        if not self.corpus_database.is_file():
            raise FileNotFoundError(self.corpus_database)
        self.output_root.mkdir(parents=True, exist_ok=True)
        temporary_database = self.database_path.with_suffix(".sqlite.tmp")
        if temporary_database.exists():
            temporary_database.unlink()

        corpus = sqlite3.connect(self.corpus_database)
        index = sqlite3.connect(temporary_database)
        try:
            corpus.row_factory = sqlite3.Row
            meta = self._corpus_meta(corpus)
            source_digest = meta.get("source_digest")
            if not source_digest:
                manifest_path = self.corpus_database.with_name("manifest.json")
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                source_digest = str(manifest["source_digest"])

            index.execute("PRAGMA journal_mode = OFF")
            index.execute("PRAGMA synchronous = OFF")
            index.executescript(INDEX_SCHEMA_SQL)
            report_terms: dict[str, set[str]] = defaultdict(set)
            table_count = 0
            table_batch: list[tuple[str, str, str, int, str, str]] = []
            for row in corpus.execute(
                """
                SELECT t.table_id, t.report_id, t.title, t.context_json, t.unit,
                       r.ticker, r.fiscal_year, r.scope,
                       GROUP_CONCAT(
                           CASE WHEN c.column_index = t.row_label_column
                                     AND TRIM(c.row_label) != ''
                                THEN c.row_label END, ' | '
                       ) AS row_labels
                FROM tables t JOIN reports r ON r.report_id = t.report_id
                LEFT JOIN cells c ON c.table_id = t.table_id
                WHERE t.retrieval_eligible = 1
                GROUP BY t.table_id
                ORDER BY t.report_id, t.ordinal
                """
            ):
                context = " ".join(json.loads(row["context_json"])[-5:])
                text = _folded_text(
                    f"{row['ticker']} {row['fiscal_year']} {row['scope']} "
                    f"{row['title'] or ''} {context} {row['unit'] or ''} "
                    f"{row['row_labels'] or ''}"
                )
                table_batch.append(
                    (
                        str(row["table_id"]),
                        str(row["report_id"]),
                        str(row["ticker"]),
                        int(row["fiscal_year"]),
                        str(row["scope"]),
                        text,
                    )
                )
                report_terms[str(row["report_id"])].update(text.split())
                if len(table_batch) >= 5_000:
                    index.executemany(
                        """
                        INSERT INTO table_fts(
                            table_id, report_id, ticker, fiscal_year, scope, text
                        ) VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        table_batch,
                    )
                    table_count += len(table_batch)
                    table_batch.clear()
            if table_batch:
                index.executemany(
                    """
                    INSERT INTO table_fts(table_id, report_id, ticker, fiscal_year, scope, text)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    table_batch,
                )
                table_count += len(table_batch)

            report_documents: list[tuple[str, str, int, str, str]] = []
            for row in corpus.execute(
                """
                SELECT report_id, ticker, fiscal_year, scope FROM reports
                WHERE status = 'complete' ORDER BY report_id
                """
            ):
                report_id = str(row["report_id"])
                terms = sorted(report_terms.get(report_id, set()))
                text = " ".join(
                    [str(row["ticker"]), str(row["fiscal_year"]), str(row["scope"]), *terms]
                )
                report_documents.append(
                    (
                        report_id,
                        str(row["ticker"]),
                        int(row["fiscal_year"]),
                        str(row["scope"]),
                        text,
                    )
                )
            index.executemany(
                "INSERT INTO report_fts(report_id, ticker, fiscal_year, scope, text) "
                "VALUES (?, ?, ?, ?, ?)",
                report_documents,
            )

            row_count = 0
            row_batch: list[tuple[str, str, int, str, str]] = []
            for row in corpus.execute(
                """
                SELECT c.table_id, t.report_id, c.row_index, c.row_label
                FROM cells c JOIN tables t ON t.table_id = c.table_id
                WHERE t.retrieval_eligible = 1
                  AND c.column_index = t.row_label_column
                  AND TRIM(c.row_label) != ''
                ORDER BY c.table_id, c.row_index
                """
            ):
                label = str(row["row_label"]).strip()
                row_batch.append(
                    (
                        str(row["table_id"]),
                        str(row["report_id"]),
                        int(row["row_index"]),
                        label,
                        _folded_text(label),
                    )
                )
                if len(row_batch) >= 10_000:
                    index.executemany(
                        """
                        INSERT INTO row_fts(table_id, report_id, row_index, row_label, text)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        row_batch,
                    )
                    row_count += len(row_batch)
                    row_batch.clear()
            if row_batch:
                index.executemany(
                    """
                    INSERT INTO row_fts(table_id, report_id, row_index, row_label, text)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    row_batch,
                )
                row_count += len(row_batch)

            index.executemany(
                "INSERT INTO index_meta(key, value) VALUES (?, ?)",
                {
                    "index_schema_version": INDEX_SCHEMA_VERSION,
                    "config_hash": _config_hash(),
                    "source_digest": source_digest,
                    "corpus_schema_version": meta.get("corpus_schema_version", ""),
                    "parser_version": meta.get("parser_version", ""),
                    "quality_version": meta.get("quality_version", ""),
                    "normalization_version": meta.get("normalization_version", ""),
                }.items(),
            )
            index.execute("INSERT INTO report_fts(report_fts) VALUES ('optimize')")
            index.execute("INSERT INTO table_fts(table_fts) VALUES ('optimize')")
            index.execute("INSERT INTO row_fts(row_fts) VALUES ('optimize')")
            integrity = index.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise RuntimeError(f"Index integrity check failed: {integrity}")
            index.commit()
        finally:
            corpus.close()
            index.close()
        temporary_database.replace(self.database_path)
        manifest = {
            "index_schema_version": INDEX_SCHEMA_VERSION,
            "config_hash": _config_hash(),
            "source_digest": source_digest,
            "corpus_schema_version": meta.get("corpus_schema_version"),
            "parser_version": meta.get("parser_version"),
            "quality_version": meta.get("quality_version"),
            "normalization_version": meta.get("normalization_version"),
            "database": self.database_path.name,
            "documents": {
                "reports": len(report_documents),
                "tables": table_count,
                "rows": row_count,
            },
        }
        temporary_manifest = self.manifest_path.with_suffix(".json.tmp")
        temporary_manifest.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        temporary_manifest.replace(self.manifest_path)
        return BM25IndexBuildResult(
            database_path=self.database_path.resolve(),
            manifest_path=self.manifest_path.resolve(),
            report_documents=len(report_documents),
            table_documents=table_count,
            row_documents=row_count,
            source_digest=source_digest,
        )


class HierarchicalBM25Retriever:
    """Search report, table, and row FTS layers with metadata constraints."""

    def __init__(self, index_database: Path | str, corpus_database: Path | str) -> None:
        self.index_database = Path(index_database)
        self.corpus_database = Path(corpus_database)
        self._validate_compatibility()

    @staticmethod
    def _metadata_filters(
        tickers: tuple[str, ...], years: tuple[int, ...], scope: ReportScope
    ) -> tuple[list[str], list[Any]]:
        clauses: list[str] = []
        parameters: list[Any] = []
        if tickers:
            clauses.append(f"ticker IN ({_placeholders(tickers)})")
            parameters.extend(tickers)
        if years:
            clauses.append(f"fiscal_year IN ({_placeholders(years)})")
            parameters.extend(years)
        if scope != ReportScope.UNKNOWN:
            clauses.append("scope IN (?, ?)")
            parameters.extend((scope.value, ReportScope.UNKNOWN.value))
        return clauses, parameters

    def _metadata_report_ids(
        self,
        *,
        tickers: tuple[str, ...],
        years: tuple[int, ...],
        scope: ReportScope,
        limit: int,
    ) -> tuple[str, ...]:
        """Lấy báo cáo trực tiếp bằng metadata để tránh BM25 bỏ sót."""
    
        if not tickers or not years or limit < 1:
            return ()
    
        clauses = [
            "status = 'complete'",
            f"ticker IN ({_placeholders(tickers)})",
            f"fiscal_year IN ({_placeholders(years)})",
        ]
        parameters: list[Any] = [*tickers, *years]
    
        if scope != ReportScope.UNKNOWN:
            clauses.append("scope IN (?, ?)")
            parameters.extend(
                (
                    scope.value,
                    ReportScope.UNKNOWN.value,
                )
            )
    
        with sqlite3.connect(self.corpus_database) as connection:
            connection.row_factory = sqlite3.Row
    
            rows = connection.execute(
                f"""
                SELECT report_id, ticker, fiscal_year, scope
                FROM reports
                WHERE {' AND '.join(clauses)}
                """,
                parameters,
            ).fetchall()
    
        ticker_order = {
            ticker: index
            for index, ticker in enumerate(tickers)
        }
        year_order = {
            year: index
            for index, year in enumerate(years)
        }
    
        if scope == ReportScope.UNKNOWN:
            scope_order = {
                ReportScope.CONSOLIDATED.value: 0,
                ReportScope.SEPARATE.value: 1,
                ReportScope.AGGREGATED.value: 2,
                ReportScope.UNKNOWN.value: 3,
            }
        else:
            scope_order = {
                scope.value: 0,
                ReportScope.UNKNOWN.value: 1,
            }
    
        ranked = sorted(
            rows,
            key=lambda row: (
                ticker_order.get(
                    str(row["ticker"]),
                    len(ticker_order),
                ),
                year_order.get(
                    int(row["fiscal_year"]),
                    len(year_order),
                ),
                scope_order.get(
                    str(row["scope"]),
                    len(scope_order),
                ),
                str(row["report_id"]),
            ),
        )
    
        return tuple(
            str(row["report_id"])
            for row in ranked[:limit]
        )

    def _validate_compatibility(self) -> None:
        with sqlite3.connect(self.index_database) as index:
            index_meta = dict(index.execute("SELECT key, value FROM index_meta"))
        with sqlite3.connect(self.corpus_database) as corpus:
            corpus_meta = dict(corpus.execute("SELECT key, value FROM corpus_meta"))
        corpus_manifest = json.loads(
            self.corpus_database.with_name("manifest.json").read_text(encoding="utf-8")
        )
        expected_digest = str(corpus_manifest["source_digest"])
        if index_meta.get("source_digest") != expected_digest:
            raise ValueError("BM25 index source digest does not match the corpus.")
        for key in (
            "corpus_schema_version",
            "parser_version",
            "quality_version",
            "normalization_version",
        ):
            if index_meta.get(key) != corpus_meta.get(key):
                raise ValueError(f"BM25 index {key} does not match the corpus.")
        if index_meta.get("config_hash") != _config_hash():
            raise ValueError("BM25 index configuration is outdated.")

    def search(
        self,
        query: str,
        *,
        tickers: tuple[str, ...] = (),
        years: tuple[int, ...] = (),
        scope: ReportScope = ReportScope.UNKNOWN,
        report_top_k: int = 5,
        table_top_k: int = 20,
        row_top_k: int = 30,
        final_top_k: int = 10,
    ) -> HierarchicalSearchResult:
        expression = _fts_query(query)
        if not expression:
            return HierarchicalSearchResult(0, 0, (), (), ())
        filters, filter_parameters = self._metadata_filters(tickers, years, scope)
        report_where = " AND ".join(["report_fts MATCH ?", *filters])
        with sqlite3.connect(self.index_database) as connection:
            connection.row_factory = sqlite3.Row
            report_rows = connection.execute(
                f"""
                SELECT report_id, -bm25(report_fts) AS score FROM report_fts
                WHERE {report_where} ORDER BY bm25(report_fts), report_id LIMIT ?
                """,
                [expression, *filter_parameters, max(10, report_top_k * 3)],
            ).fetchall()
            scored_reports = []
            for row in report_rows:
                rid = str(row["report_id"])
                rscore = float(row["score"])
                if scope == ReportScope.CONSOLIDATED and "consolidated" in rid:
                    rscore *= 1.30
                elif scope == ReportScope.SEPARATE and "separate" in rid:
                    rscore *= 1.30
                elif scope == ReportScope.UNKNOWN and "consolidated" in rid:
                    rscore *= 1.15
                scored_reports.append((rscore, rid))
            scored_reports.sort(
                key=lambda item: (-item[0], item[1])
            )

            lexical_report_ids = tuple(
                report_id
                for _, report_id in scored_reports
            )

            metadata_report_ids = self._metadata_report_ids(
                tickers=tickers,
                years=years,
                scope=scope,
                limit=report_top_k,
            )

            report_ids = tuple(
                dict.fromkeys(
                    (
                        *metadata_report_ids,
                        *lexical_report_ids,
                    )
                )
            )[:report_top_k]
            if not report_ids:
                return HierarchicalSearchResult(0, 0, (), (), ())

            report_filter = _placeholders(report_ids)
            table_rows = connection.execute(
                f"""
                SELECT table_id, report_id, -bm25(table_fts) AS score
                FROM table_fts WHERE table_fts MATCH ?
                  AND report_id IN ({report_filter})
                ORDER BY bm25(table_fts), table_id LIMIT ?
                """,
                [expression, *report_ids, table_top_k],
            ).fetchall()
            table_ids = tuple(str(row["table_id"]) for row in table_rows)
            if not table_ids:
                return HierarchicalSearchResult(len(report_ids), 0, report_ids, (), ())

            table_filter = _placeholders(table_ids)
            row_rows = connection.execute(
                f"""
                SELECT table_id, report_id, row_index, row_label,
                       -bm25(row_fts) AS score
                FROM row_fts WHERE row_fts MATCH ?
                  AND table_id IN ({table_filter})
                ORDER BY bm25(row_fts), table_id, CAST(row_index AS INTEGER) LIMIT ?
                """,
                [expression, *table_ids, row_top_k],
            ).fetchall()

        table_scores = {str(row["table_id"]): float(row["score"]) for row in table_rows}
        row_scores: dict[str, float] = defaultdict(float)
        row_candidates = tuple(
            RowCandidate(
                table_id=str(row["table_id"]),
                report_id=str(row["report_id"]),
                row_index=int(row["row_index"]),
                row_label=str(row["row_label"]),
                score=float(row["score"]),
            )
            for row in row_rows
        )
        for row in row_candidates:
            row_scores[row.table_id] = max(row_scores[row.table_id], row.score)
        maximum_table = max(table_scores.values(), default=1.0)
        maximum_row = max(row_scores.values(), default=1.0)
        combined: list[tuple[float, str, str, float, float]] = []
        report_by_table = {str(row["table_id"]): str(row["report_id"]) for row in table_rows}
        for table_id, table_score in table_scores.items():
            normalized_table = table_score / maximum_table if maximum_table else 0.0
            normalized_row = row_scores[table_id] / maximum_row if maximum_row else 0.0
            score = (
                INDEX_CONFIG["table_weight"] * normalized_table
                + INDEX_CONFIG["row_weight"] * normalized_row
            )
            report_id_str = report_by_table[table_id]
            if scope == ReportScope.CONSOLIDATED and "consolidated" in report_id_str:
                score *= 1.20
            elif scope == ReportScope.SEPARATE and "separate" in report_id_str:
                score *= 1.20
            combined.append(
                (score, table_id, report_id_str, table_score, row_scores[table_id])
            )
        combined.sort(key=lambda item: (-item[0], item[1]))
        candidates = tuple(
            RetrievalCandidate(
                table_id=table_id,
                report_id=report_id,
                score=score,
                rank=rank,
                score_details={"table_bm25": table_score, "row_bm25": row_score},
                matched_terms=tokenize(query),
            )
            for rank, (score, table_id, report_id, table_score, row_score) in enumerate(
                combined[:final_top_k], start=1
            )
        )
        return HierarchicalSearchResult(
            reports_considered=len(report_ids),
            tables_considered=len(table_ids),
            report_ids=report_ids,
            table_candidates=candidates,
            row_candidates=row_candidates,
        )
