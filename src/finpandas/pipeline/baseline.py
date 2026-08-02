"""End-to-end deterministic retrieval baseline for one ViFinQA question."""

from __future__ import annotations

from dataclasses import dataclass

from finpandas.codegen import CompiledProgram, compile_plan
from finpandas.document_parsing import parse_inline_tables, table_search_text
from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.exceptions import InvalidProgramPlanError, ResultValidationError
from finpandas.domain.planning import ProgramPlan
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable, ReportDescriptor
from finpandas.domain.retrieval import RetrievalCandidate
from finpandas.ingestion import ViFinQADataset
from finpandas.normalization import normalize_table_cells
from finpandas.query_understanding import parse_query_intent
from finpandas.retrieval import BM25TableIndex, HierarchicalBM25Retriever, TableDocument
from finpandas.schema_linking import SchemaLinkCandidate, link_table_cells
from finpandas.storage import CorpusStore
from finpandas.submission import execute_pandas_query
from finpandas.validation import assess_table_quality


@dataclass(slots=True)
class RetrievalRun:
    question: Question
    intent: QueryIntent
    report_count: int
    table_count: int
    candidates: list[RetrievalCandidate]
    tables: dict[str, ExtractedTable]


@dataclass(slots=True)
class LookupAnswer:
    retrieval: RetrievalRun
    link: SchemaLinkCandidate
    plan: ProgramPlan
    program: CompiledProgram
    answer: float


def _candidate_reports(
    descriptors: list[ReportDescriptor], intent: QueryIntent
) -> list[ReportDescriptor]:
    requested_years = {int(year) for year in intent.periods}
    # Annual statements commonly carry a comparison column for the preceding year.
    useful_report_years = requested_years | {year + 1 for year in requested_years}
    candidates = [
        descriptor
        for descriptor in descriptors
        if (not intent.tickers or descriptor.ticker in intent.tickers)
        and (not useful_report_years or descriptor.fiscal_year in useful_report_years)
        and (
            intent.scope == ReportScope.UNKNOWN
            or descriptor.scope in {intent.scope, ReportScope.UNKNOWN}
        )
    ]
    return sorted(candidates, key=lambda item: (item.ticker, item.fiscal_year, item.report_id))


def _retrieval_query(question: Question, intent: QueryIntent) -> str:
    return intent.metrics[0] if intent.metrics else question.text


def retrieve_tables(
    dataset: ViFinQADataset,
    question: Question,
    *,
    top_k: int = 10,
    max_reports: int = 100,
) -> RetrievalRun:
    """Parse metadata-filtered reports and retrieve relevant inline tables."""
    companies = dataset.load_companies()
    intent = parse_query_intent(question, companies)
    descriptors = _candidate_reports(list(dataset.iter_descriptors()), intent)
    if len(descriptors) > max_reports:
        descriptors = descriptors[:max_reports]

    tables_by_id: dict[str, ExtractedTable] = {}
    documents: list[TableDocument] = []
    for descriptor in descriptors:
        report, _ = dataset.load_report(descriptor)
        for table in parse_inline_tables(report):
            quality = assess_table_quality(table, normalize_table_cells(table))
            table.metadata.update(
                {
                    "ticker": descriptor.ticker,
                    "fiscal_year": descriptor.fiscal_year,
                    "scope": descriptor.scope.value,
                    "quality_flags": quality.flags,
                    "retrieval_eligible": quality.retrieval_eligible,
                }
            )
            if not quality.retrieval_eligible:
                continue
            tables_by_id[table.table_id] = table
            documents.append(
                TableDocument(
                    table_id=table.table_id,
                    report_id=table.report_id,
                    text=(
                        f"{descriptor.ticker} {descriptor.fiscal_year} "
                        f"{descriptor.scope.value} {table_search_text(table)}"
                    ),
                    ticker=descriptor.ticker,
                    fiscal_year=descriptor.fiscal_year,
                    scope=descriptor.scope,
                    metadata={"path": str(descriptor.file_path)},
                )
            )

    index = BM25TableIndex(documents)
    candidates = index.search(_retrieval_query(question, intent), top_k=top_k)
    return RetrievalRun(
        question=question,
        intent=intent,
        report_count=len(descriptors),
        table_count=len(documents),
        candidates=candidates,
        tables=tables_by_id,
    )


def retrieve_tables_from_corpus(
    dataset: ViFinQADataset,
    corpus_database: str,
    index_database: str,
    question: Question,
    *,
    top_k: int = 10,
) -> RetrievalRun:
    """Retrieve through persistent report/table/row indexes without parsing TXT files."""
    intent = parse_query_intent(question, dataset.load_companies())
    requested_years = {int(year) for year in intent.periods}
    useful_years = tuple(sorted(requested_years | {year + 1 for year in requested_years}))
    retriever = HierarchicalBM25Retriever(index_database, corpus_database)
    search = retriever.search(
        _retrieval_query(question, intent),
        tickers=tuple(intent.tickers),
        years=useful_years,
        scope=intent.scope,
        final_top_k=top_k,
    )
    store = CorpusStore(corpus_database)
    tables = {
        candidate.table_id: store.load_extracted_table(candidate.table_id)
        for candidate in search.table_candidates
    }
    return RetrievalRun(
        question=question,
        intent=intent,
        report_count=search.reports_considered,
        table_count=search.tables_considered,
        candidates=list(search.table_candidates),
        tables=tables,
    )


def answer_lookup(
    dataset: ViFinQADataset,
    question: Question,
    *,
    retrieval_top_k: int = 10,
    minimum_link_score: float = 0.64,
) -> LookupAnswer:
    """Run the deterministic lookup path through linking, compilation, and replay."""
    retrieval = retrieve_tables(dataset, question, top_k=retrieval_top_k)
    if retrieval.intent.operation != OperationType.LOOKUP:
        raise InvalidProgramPlanError(
            f"answer_lookup only accepts lookup questions, got {retrieval.intent.operation.value}."
        )
    retrieved_tables = [retrieval.tables[candidate.table_id] for candidate in retrieval.candidates]
    table_scores = {candidate.table_id: candidate.score for candidate in retrieval.candidates}
    links = link_table_cells(
        question, retrieval.intent, retrieved_tables, table_scores=table_scores
    )
    if not links:
        raise ResultValidationError("No numeric cell matched the requested metric and period.")
    link = links[0]
    if link.score < minimum_link_score:
        raise ResultValidationError(
            f"Best schema link confidence {link.score:.3f} is below {minimum_link_score:.3f}."
        )
    plan = ProgramPlan(
        operation=OperationType.LOOKUP,
        inputs={"value": link.reference},
        output_unit=retrieval.intent.output_unit,
    )
    program = compile_plan(plan, {link.reference.table_id: "df1"})
    table = retrieval.tables[link.reference.table_id]
    answer = execute_pandas_query(program.code, {"df1": table.dataframe})
    return LookupAnswer(retrieval, link, plan, program, answer)
