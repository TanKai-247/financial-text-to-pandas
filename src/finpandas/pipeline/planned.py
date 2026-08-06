"""Persistent evidence planning, multi-table linking, compilation, and replay."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from finpandas.codegen import CompiledProgram, compile_plan
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable
from finpandas.ingestion import ViFinQADataset
from finpandas.planning import CalculationPlanResult, build_calculation_plan
from finpandas.domain.planning import flatten_plan_inputs
from finpandas.query_understanding import parse_query_intent
from finpandas.retrieval import (
    CoverageAwareEvidencePlanner,
    CoverageSearchResult,
    HierarchicalBM25Retriever,
)
from finpandas.schema_linking import MultiTableLinkResult, link_coverage_slots
from finpandas.storage import CorpusStore
from finpandas.submission import execute_pandas_query


@dataclass(frozen=True, slots=True)
class PlannedAnswer:
    question: Question
    intent: QueryIntent
    coverage: CoverageSearchResult
    links: MultiTableLinkResult
    calculation: CalculationPlanResult
    program: CompiledProgram
    bindings: dict[str, str]
    answer: float
    tables: dict[str, ExtractedTable]


@dataclass(frozen=True, slots=True)
class PreparedEvidence:
    """Question understanding, retrieval, and schema links prepared for calculation."""

    question: Question
    intent: QueryIntent
    coverage: CoverageSearchResult
    links: MultiTableLinkResult
    tables: dict[str, ExtractedTable]


class CorpusAnswerEngine:
    """Reusable planned-answer engine for latency-sensitive batch execution."""

    def __init__(
        self,
        dataset: ViFinQADataset,
        corpus_database: Path | str,
        index_database: Path | str,
    ) -> None:
        self.dataset = dataset
        self.companies = dataset.load_companies()
        self.corpus = CorpusStore(corpus_database)
        self.retriever = HierarchicalBM25Retriever(index_database, corpus_database)
        self.evidence_planner = CoverageAwareEvidencePlanner(self.retriever, self.corpus)

    def prepare(self, question: Question) -> PreparedEvidence:
        """Retrieve and link evidence without requiring a compilable calculation."""
        intent = parse_query_intent(question, self.companies)
        coverage = self.evidence_planner.search(question, intent)
        tables = {
            candidate.table_id: self.corpus.load_extracted_table(candidate.table_id)
            for candidate in coverage.table_candidates
        }
        links = link_coverage_slots(question, intent, coverage, tables)
        return PreparedEvidence(question, intent, coverage, links, tables)

    def answer(
        self,
        question: Question,
        *,
        minimum_link_score: float = 0.55,
    ) -> PlannedAnswer:
        """Answer one question while reusing the persistent retrieval resources."""
        prepared = self.prepare(question)
        calculation = build_calculation_plan(
            question,
            prepared.intent,
            prepared.links,
            minimum_link_score=minimum_link_score,
        )
        plan_inputs = flatten_plan_inputs(calculation.plan)
        table_ids = tuple(
            dict.fromkeys(
                reference.table_id
                for reference in plan_inputs.values()
            )
        )
        bindings = {table_id: f"df{index}" for index, table_id in enumerate(table_ids, 1)}
        program = compile_plan(calculation.plan, bindings)
        frames = {
            variable: prepared.tables[table_id].dataframe for table_id, variable in bindings.items()
        }
        answer = execute_pandas_query(program.code, frames)
        return PlannedAnswer(
            question,
            prepared.intent,
            prepared.coverage,
            prepared.links,
            calculation,
            program,
            bindings,
            answer,
            prepared.tables,
        )


def answer_from_corpus(
    dataset: ViFinQADataset,
    corpus_database: Path | str,
    index_database: Path | str,
    question: Question,
    *,
    minimum_link_score: float = 0.55,
) -> PlannedAnswer:
    """Answer one directly computable question using persistent multi-table evidence."""
    engine = CorpusAnswerEngine(dataset, corpus_database, index_database)
    return engine.answer(question, minimum_link_score=minimum_link_score)
