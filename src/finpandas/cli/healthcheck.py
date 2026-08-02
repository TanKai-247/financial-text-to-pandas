"""Minimal command used to verify that the package is installed correctly."""

from __future__ import annotations

import platform
import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from finpandas import __version__
from finpandas.benchmark import (
    audit_corpus,
    profile_questions,
    write_corpus_audit,
    write_question_profile,
)
from finpandas.document_parsing import parse_inline_tables, parse_pages
from finpandas.domain.exceptions import FinPandasError
from finpandas.evaluation import (
    apply_workbench_review,
    build_annotation_workbench,
    create_annotation_set,
    evaluate_coverage_planner,
    evaluate_hierarchical_retrieval,
    load_annotation_set,
    serve_annotation_workbench,
    write_annotation_set,
    write_coverage_evaluation,
    write_evaluation,
)
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline import (
    AnswerStatus,
    answer_from_corpus,
    answer_lookup,
    build_batch_submission,
    retrieve_tables,
    retrieve_tables_from_corpus,
)
from finpandas.retrieval import (
    CorpusBM25IndexBuilder,
    CoverageAwareEvidencePlanner,
    HierarchicalBM25Retriever,
)
from finpandas.storage import CorpusBuilder, CorpusStore
from finpandas.submission import grade_submission_archive

app = typer.Typer(add_completion=False, help="Check the FinPandas environment.")
console = Console()


@app.callback()
def root() -> None:
    """FinPandas project utility commands."""


def _project_root() -> Path:
    """Return the repository root when running from a source checkout."""
    return Path(__file__).resolve().parents[3]


@app.command()
def check() -> None:
    """Print a small environment report and exit successfully."""
    root = _project_root()
    table = Table(title="FinPandas health check")
    table.add_column("Item")
    table.add_column("Value")
    table.add_row("Version", __version__)
    table.add_row("Python", sys.version.split()[0])
    table.add_row("Platform", platform.platform())
    table.add_row("Project root", str(root))
    table.add_row("Configs present", str((root / "configs").exists()))
    table.add_row("Tests present", str((root / "tests").exists()))
    console.print(table)
    console.print("[bold green]Repository scaffold is ready.[/bold green]")


@app.command()
def catalog(data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)]) -> None:
    """Validate and summarize a local ViFinQA release."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    descriptors = list(dataset.iter_descriptors())
    questions = dataset.load_questions()
    companies = dataset.load_companies()
    years = [descriptor.fiscal_year for descriptor in descriptors]
    scopes: dict[str, int] = {}
    for descriptor in descriptors:
        scopes[descriptor.scope.value] = scopes.get(descriptor.scope.value, 0) + 1

    table = Table(title="ViFinQA catalog")
    table.add_column("Item")
    table.add_column("Value")
    table.add_row("Questions", str(len(questions)))
    table.add_row("Companies", str(len(companies)))
    table.add_row("Reports", str(len(descriptors)))
    table.add_row("Years", f"{min(years)}-{max(years)}" if years else "n/a")
    for scope, count in sorted(scopes.items()):
        table.add_row(f"Scope: {scope}", str(count))
    console.print(table)


@app.command("profile-questions")
def profile_questions_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    output: Annotated[Path | None, typer.Option(dir_okay=False)] = None,
) -> None:
    """Profile question routing attributes without parsing financial reports."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    profile = profile_questions(dataset.load_questions(), dataset.load_companies())

    summary = Table(title="ViFinQA question profile")
    summary.add_column("Dimension")
    summary.add_column("Value")
    summary.add_column("Questions", justify="right")
    for dimension in (
        "company_cardinality",
        "period_cardinality",
        "operations",
        "scopes",
        "units",
        "flags",
    ):
        for value, count in profile.summary[dimension].items():
            summary.add_row(dimension, value, str(count))
    console.print(summary)
    console.print(f"[bold]Total questions:[/bold] {profile.question_count}")
    if output is not None:
        written = write_question_profile(profile, output)
        console.print(f"[green]Profile written:[/green] {written}")


@app.command("build-corpus")
def build_corpus_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    output_root: Annotated[Path, typer.Option(file_okay=False)],
    max_reports: Annotated[int | None, typer.Option(min=1)] = None,
) -> None:
    """Build or resume the linked raw, wide, and long corpus representations."""
    dataset = ViFinQADataset(data_root)
    builder = CorpusBuilder(dataset, output_root)
    result = builder.build(max_reports=max_reports)
    table = Table(title="Persistent corpus build")
    table.add_column("Item")
    table.add_column("Value", justify="right")
    table.add_row("Discovered reports", str(result.discovered_reports))
    table.add_row("Built this run", str(result.built_reports))
    table.add_row("Skipped unchanged", str(result.skipped_reports))
    table.add_row("Failed", str(result.failed_reports))
    table.add_row("Corpus reports", str(result.report_count))
    table.add_row("Corpus tables", str(result.table_count))
    table.add_row("Corpus cells", str(result.cell_count))
    console.print(table)
    console.print(f"[green]Database:[/green] {result.database_path}")
    console.print(f"[green]Manifest:[/green] {result.manifest_path}")
    if result.failed_reports:
        raise typer.Exit(code=2)


@app.command("audit-corpus")
def audit_corpus_command(
    database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output: Annotated[Path, typer.Option(dir_okay=False)],
    reference_table_count: Annotated[int | None, typer.Option(min=0)] = None,
    sample_limit: Annotated[int, typer.Option(min=1, max=100)] = 20,
) -> None:
    """Audit parser coverage, structures, values, and duplicate table content."""
    audit = audit_corpus(
        database,
        reference_table_count=reference_table_count,
        sample_limit=sample_limit,
    )
    written = write_corpus_audit(audit, output)
    table = Table(title="Persistent corpus audit")
    table.add_column("Item")
    table.add_column("Value", justify="right")
    table.add_row("Integrity", str(audit.corpus["integrity"]))
    table.add_row("Reports", str(audit.corpus["reports"]))
    table.add_row("Tables", str(audit.corpus["tables"]))
    table.add_row("Cells", str(audit.corpus["cells"]))
    table.add_row("Complete source tables", str(audit.parsing["raw_complete_tables"]))
    table.add_row("Complete not persisted", str(audit.parsing["complete_but_not_persisted"]))
    table.add_row("Numeric density", f"{audit.values['numeric_density']:.2%}")
    table.add_row("Tables without numbers", str(audit.values["tables_without_numeric_cells"]))
    table.add_row("Retrieval eligible", str(audit.quality["retrieval_eligible_tables"]))
    table.add_row("Suspicious cells", str(audit.quality["suspicious_cells"]))
    table.add_row("Duplicate excess", str(audit.duplicates["duplicate_table_excess"]))
    if reference_table_count is not None:
        table.add_row("Reference delta", str(audit.parsing["reference_delta"]))
    console.print(table)
    console.print(f"[green]Audit written:[/green] {written}")


@app.command("build-bm25-index")
def build_bm25_index_command(
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output_root: Annotated[Path, typer.Option(file_okay=False)],
) -> None:
    """Build an atomic persistent report/table/row BM25 index."""
    result = CorpusBM25IndexBuilder(corpus_database, output_root).build()
    table = Table(title="Hierarchical BM25 index")
    table.add_column("Layer")
    table.add_column("Documents", justify="right")
    table.add_row("Reports", str(result.report_documents))
    table.add_row("Tables", str(result.table_documents))
    table.add_row("Rows", str(result.row_documents))
    console.print(table)
    console.print(f"[green]Database:[/green] {result.database_path}")
    console.print(f"[green]Manifest:[/green] {result.manifest_path}")


@app.command("create-dev-set")
def create_dev_set_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    output: Annotated[Path, typer.Option(dir_okay=False)],
    sample_size: Annotated[int, typer.Option(min=1)] = 150,
    seed: Annotated[int, typer.Option()] = 17,
) -> None:
    """Create a deterministic, profile-stratified retrieval annotation template."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    annotation_set = create_annotation_set(
        dataset.load_questions(), dataset.load_companies(), sample_size=sample_size, seed=seed
    )
    written = write_annotation_set(annotation_set, output)
    strata = len({annotation.stratum for annotation in annotation_set.annotations})
    console.print(
        f"[green]Development template:[/green] {written} "
        f"({len(annotation_set.annotations)} questions, {strata} strata)"
    )


@app.command("build-annotation-workbench")
def build_annotation_workbench_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    index_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    annotations: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output_root: Annotated[Path, typer.Option(file_okay=False)],
    candidate_top_k: Annotated[int, typer.Option(min=1, max=20)] = 5,
    maximum_questions: Annotated[int | None, typer.Option(min=1)] = None,
) -> None:
    """Export ranked candidates and focused evidence for human review."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = dataset.load_questions()
    annotation_set = load_annotation_set(
        annotations, questions=questions, corpus_database=corpus_database
    )
    result = build_annotation_workbench(
        annotation_set,
        questions,
        dataset.load_companies(),
        HierarchicalBM25Retriever(index_database, corpus_database),
        corpus_database,
        output_root,
        candidate_top_k=candidate_top_k,
        maximum_questions=maximum_questions,
    )
    console.print(
        f"[green]Annotation workbench:[/green] {result.output_root} "
        f"({result.question_count} questions, {result.candidate_count} candidates, "
        f"{result.evidence_count} evidence files)"
    )
    console.print(f"[bold]Review file:[/bold] {result.review_path}")


@app.command("apply-annotation-review")
def apply_annotation_review_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    annotations: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    review: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output: Annotated[Path, typer.Option(dir_okay=False)],
) -> None:
    """Import explicit review decisions into a validated annotation file."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = dataset.load_questions()
    annotation_set = load_annotation_set(
        annotations, questions=questions, corpus_database=corpus_database
    )
    result = apply_workbench_review(
        annotation_set,
        review,
        output,
        questions=questions,
        corpus_database=corpus_database,
    )
    console.print(f"[green]Annotations written:[/green] {result.output_path}")
    console.print(
        f"annotated={result.annotated}, skipped={result.skipped}, pending={result.pending}"
    )


@app.command("serve-annotation-workbench")
def serve_annotation_workbench_command(
    bundle_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    port: Annotated[int, typer.Option(min=1, max=65535)] = 8765,
    open_browser: Annotated[bool, typer.Option("--open-browser/--no-open-browser")] = True,
) -> None:
    """Serve the evidence review UI on the local loopback interface."""
    serve_annotation_workbench(
        bundle_root,
        host="127.0.0.1",
        port=port,
        open_browser=open_browser,
    )


@app.command("validate-dev-set")
def validate_dev_set_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    annotations: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Validate annotation structure and every referenced corpus identifier."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    annotation_set = load_annotation_set(
        annotations,
        questions=dataset.load_questions(),
        corpus_database=corpus_database,
    )
    statuses: dict[str, int] = {}
    for annotation in annotation_set.annotations:
        statuses[annotation.status] = statuses.get(annotation.status, 0) + 1
    console.print(f"[bold green]Valid development set:[/bold green] {annotations}")
    for status, count in sorted(statuses.items()):
        console.print(f"  {status}: {count}")


@app.command("evaluate-retrieval")
def evaluate_retrieval_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    index_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    annotations: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output: Annotated[Path, typer.Option(dir_okay=False)],
) -> None:
    """Measure hierarchical retrieval Recall@K, MRR, and latency."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = dataset.load_questions()
    annotation_set = load_annotation_set(
        annotations, questions=questions, corpus_database=corpus_database
    )
    retriever = HierarchicalBM25Retriever(index_database, corpus_database)
    result = evaluate_hierarchical_retrieval(
        annotation_set, questions, dataset.load_companies(), retriever
    )
    written = write_evaluation(result, output)
    table = Table(title="Hierarchical retrieval evaluation")
    table.add_column("Stage")
    table.add_column("Examples", justify="right")
    table.add_column("MRR", justify="right")
    table.add_column("Recall@K")
    for name, metrics in (("Report", result.report), ("Table", result.table), ("Row", result.row)):
        recall = ", ".join(f"{key}={value:.3f}" for key, value in metrics.recall_at_k.items())
        table.add_row(name, str(metrics.evaluated), f"{metrics.mrr:.3f}", recall)
    console.print(table)
    console.print(
        f"Latency: mean={result.latency_ms['mean']:.1f} ms, "
        f"p50={result.latency_ms['p50']:.1f} ms, p95={result.latency_ms['p95']:.1f} ms"
    )
    console.print(f"[green]Evaluation written:[/green] {written}")


@app.command("evaluate-coverage")
def evaluate_coverage_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    index_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    annotations: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output: Annotated[Path, typer.Option(dir_okay=False)],
    minimum_link_score: Annotated[float, typer.Option(min=0.0, max=1.0)] = 0.55,
) -> None:
    """Evaluate full evidence coverage and direct-plan readiness."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = dataset.load_questions()
    annotation_set = load_annotation_set(
        annotations, questions=questions, corpus_database=corpus_database
    )
    corpus = CorpusStore(corpus_database)
    planner = CoverageAwareEvidencePlanner(
        HierarchicalBM25Retriever(index_database, corpus_database), corpus
    )
    result = evaluate_coverage_planner(
        annotation_set,
        questions,
        dataset.load_companies(),
        planner,
        corpus,
        minimum_link_score=minimum_link_score,
    )
    written = write_coverage_evaluation(result, output)
    console.print(
        f"[green]Coverage evaluation:[/green] reports={result.report_recall:.3f}, "
        f"tables={result.table_recall:.3f}, rows={result.row_recall:.3f}"
    )
    console.print(
        f"complete tables={result.complete_table_questions}/{result.evaluated_questions}, "
        f"plannable={result.plannable_questions}/{result.evaluated_questions}, "
        f"mean={result.mean_latency_ms:.1f} ms"
    )
    console.print(f"[green]Evaluation written:[/green] {written}")


@app.command("retrieve-corpus")
def retrieve_corpus_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    index_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    question_id: Annotated[int, typer.Option(min=1)],
    top_k: Annotated[int, typer.Option(min=1, max=100)] = 10,
) -> None:
    """Run persistent hierarchical retrieval for one question."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = {question.id: question for question in dataset.load_questions()}
    if question_id not in questions:
        raise typer.BadParameter(f"Unknown question ID: {question_id}")
    run = retrieve_tables_from_corpus(
        dataset,
        str(corpus_database),
        str(index_database),
        questions[question_id],
        top_k=top_k,
    )
    console.print(f"Searched {run.report_count} reports and {run.table_count} table candidates.")
    results = Table(title=f"Corpus retrieval for question {question_id}")
    results.add_column("Rank")
    results.add_column("Score")
    results.add_column("Table")
    results.add_column("Page")
    results.add_column("Title")
    for candidate in run.candidates:
        parsed = run.tables[candidate.table_id]
        results.add_row(
            str(candidate.rank),
            f"{candidate.score:.4f}",
            candidate.table_id,
            str(parsed.source.page_hint if parsed.source else ""),
            parsed.title or "",
        )
    console.print(results)


@app.command("parse-report")
def parse_report(
    report_path: Annotated[Path, typer.Argument(exists=True, dir_okay=False)],
) -> None:
    """Parse one report and print page/table counts without writing output."""
    reports_root = report_path.parents[3]
    dataset = ViFinQADataset(reports_root.parent)
    descriptor = dataset.describe(report_path)
    report, _ = dataset.load_report(descriptor)
    pages = parse_pages(report)
    tables = parse_inline_tables(report)
    console.print(
        f"[green]{descriptor.report_id}[/green]: {len(pages)} pages, {len(tables)} inline tables"
    )


@app.command()
def retrieve(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    question_id: Annotated[int, typer.Option(min=1)],
    top_k: Annotated[int, typer.Option(min=1, max=100)] = 10,
) -> None:
    """Run metadata filtering plus BM25 table retrieval for one question."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = {question.id: question for question in dataset.load_questions()}
    if question_id not in questions:
        raise typer.BadParameter(f"Unknown question ID: {question_id}")
    run = retrieve_tables(dataset, questions[question_id], top_k=top_k)
    console.print(f"Parsed {run.report_count} candidate reports and {run.table_count} tables.")
    result_table = Table(title=f"Retrieval results for question {question_id}")
    result_table.add_column("Rank")
    result_table.add_column("Score")
    result_table.add_column("Table")
    result_table.add_column("Page")
    result_table.add_column("Title")
    for candidate in run.candidates:
        parsed = run.tables[candidate.table_id]
        result_table.add_row(
            str(candidate.rank),
            f"{candidate.score:.4f}",
            candidate.table_id,
            str(parsed.source.page_hint if parsed.source else ""),
            parsed.title or "",
        )
    console.print(result_table)


@app.command("validate-submission")
def validate_submission(
    archive_path: Annotated[Path, typer.Argument(exists=True, dir_okay=False)],
    data_root: Annotated[Path | None, typer.Option(exists=True, file_okay=False)] = None,
    tolerance: Annotated[float, typer.Option(min=0.0)] = 0.01,
) -> None:
    """Preflight a submission ZIP and replay every declared Pandas query."""
    questions = None
    if data_root is not None:
        dataset = ViFinQADataset(data_root)
        dataset.validate()
        questions = dataset.load_questions()
    report = grade_submission_archive(
        str(archive_path), expected_questions=questions, tolerance=tolerance
    )
    status = "PASS" if report.valid else "FAIL"
    color = "green" if report.valid else "red"
    console.print(f"[{color}]{status}[/]: {report.passed}/{report.total}")
    for failure in report.failures[:20]:
        label = "archive" if failure.question_id is None else f"question {failure.question_id}"
        console.print(f"[red]{label}[/] {failure.code}: {failure.message}")
    if not report.valid:
        raise typer.Exit(code=1)


@app.command("answer-lookup")
def answer_lookup_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    question_id: Annotated[int, typer.Option(min=1)],
) -> None:
    """Answer one deterministic single-cell lookup question."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = {question.id: question for question in dataset.load_questions()}
    if question_id not in questions:
        raise typer.BadParameter(f"Unknown question ID: {question_id}")
    try:
        run = answer_lookup(dataset, questions[question_id])
    except FinPandasError as error:
        console.print(f"[red]Cannot answer lookup:[/red] {error}")
        raise typer.Exit(code=2) from error
    reference = run.link.reference
    console.print(f"[bold]Answer:[/bold] {run.answer}")
    console.print(f"[bold]Table:[/bold] {reference.table_id}")
    console.print(f"[bold]Link confidence:[/bold] {run.link.score:.4f}")
    console.print(
        f"[bold]Cell:[/bold] row={reference.row_index}, column={reference.column_index}, "
        f"label={reference.row_label!r}, period={reference.period!r}, unit={reference.unit!r}"
    )
    console.print("[bold]Pandas query:[/bold]")
    console.print(run.program.code)


@app.command("answer-planned")
def answer_planned_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    index_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    question_id: Annotated[int, typer.Option(min=1)],
    minimum_link_score: Annotated[float, typer.Option(min=0.0, max=1.0)] = 0.55,
) -> None:
    """Answer one direct calculation with coverage-aware multi-table evidence."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()
    questions = {question.id: question for question in dataset.load_questions()}
    if question_id not in questions:
        raise typer.BadParameter(f"Unknown question ID: {question_id}")
    try:
        run = answer_from_corpus(
            dataset,
            corpus_database,
            index_database,
            questions[question_id],
            minimum_link_score=minimum_link_score,
        )
    except FinPandasError as error:
        console.print(f"[red]Cannot answer planned calculation:[/red] {error}")
        raise typer.Exit(code=2) from error
    console.print(f"[bold]Answer:[/bold] {run.answer}")
    console.print(f"[bold]Operation:[/bold] {run.calculation.plan.operation.value}")
    console.print(
        f"[bold]Coverage:[/bold] {run.coverage.covered_slot_count}/{len(run.coverage.slots)}"
    )
    console.print(f"[bold]Minimum link confidence:[/bold] {run.calculation.minimum_confidence:.4f}")
    for name, reference in run.calculation.plan.inputs.items():
        console.print(
            f"  {name}: {reference.table_id} row={reference.row_index} "
            f"column={reference.column_index} period={reference.period!r}"
        )
    console.print("[bold]Pandas query:[/bold]")
    console.print(run.program.code)


@app.command("build-submission")
def build_submission_command(
    data_root: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    corpus_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    index_database: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    output_path: Annotated[Path, typer.Option()] = Path("outputs/submissions/submission.zip"),
    build_root: Annotated[Path, typer.Option()] = Path("outputs/submission_build"),
    minimum_link_score: Annotated[float, typer.Option(min=0.0, max=1.0)] = 0.55,
    resume: Annotated[bool, typer.Option("--resume/--no-resume")] = True,
) -> None:
    """Run every question with checkpoints and create a competition ZIP."""
    dataset = ViFinQADataset(data_root)
    dataset.validate()

    def show_progress(position: int, total: int, question_id: int, status: AnswerStatus) -> None:
        if position == 1 or position % 25 == 0 or position == total:
            console.print(f"[{position}/{total}] question={question_id} status={status.value}")

    result = build_batch_submission(
        dataset,
        corpus_database,
        index_database,
        build_root=build_root,
        archive_path=output_path,
        minimum_link_score=minimum_link_score,
        resume=resume,
        progress=show_progress,
    )
    console.print(f"[bold green]Created:[/bold green] {result.archive_path}")
    console.print(f"Questions: {result.total}; elapsed: {result.elapsed_seconds:.1f}s")
    console.print(
        f"Generated: {result.generated_records}; resumed: {result.resumed_records}; "
        f"saved processing: {result.processing_seconds:.1f}s"
    )
    console.print(f"Statuses: {result.status_counts}")
    console.print(f"Rejections: {result.rejection_counts}")


def main() -> None:
    """CLI entry point."""
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        reconfigure(encoding="utf-8", errors="replace")
    app()


if __name__ == "__main__":
    main()
