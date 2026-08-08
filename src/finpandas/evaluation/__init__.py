"""Evaluation contracts and metrics."""

from finpandas.evaluation.answer_accuracy import (
    ANSWER_ABS_TOLERANCE,
    answers_match,
)
from finpandas.evaluation.coverage import (
    CoverageEvaluationResult,
    evaluate_coverage_planner,
    write_coverage_evaluation,
)
from finpandas.evaluation.retrieval import (
    ANNOTATION_SCHEMA_VERSION,
    AnnotationSet,
    EvaluationResult,
    RelevantRow,
    RetrievalAnnotation,
    StageMetrics,
    create_annotation_set,
    evaluate_hierarchical_retrieval,
    load_annotation_set,
    write_annotation_set,
    write_evaluation,
)
from finpandas.evaluation.workbench import (
    REVIEW_FIELDS,
    WORKBENCH_SCHEMA_VERSION,
    ReviewImportResult,
    WorkbenchBuildResult,
    apply_workbench_review,
    build_annotation_workbench,
)
from finpandas.evaluation.workbench_server import (
    ReviewStore,
    create_workbench_server,
    serve_annotation_workbench,
)

__all__ = [
    "ANSWER_ABS_TOLERANCE",
    "ANNOTATION_SCHEMA_VERSION",
    "REVIEW_FIELDS",
    "WORKBENCH_SCHEMA_VERSION",
    "AnnotationSet",
    "CoverageEvaluationResult",
    "EvaluationResult",
    "RelevantRow",
    "RetrievalAnnotation",
    "ReviewImportResult",
    "ReviewStore",
    "StageMetrics",
    "WorkbenchBuildResult",
    "apply_workbench_review",
    "answers_match",
    "build_annotation_workbench",
    "create_annotation_set",
    "create_workbench_server",
    "evaluate_coverage_planner",
    "evaluate_hierarchical_retrieval",
    "load_annotation_set",
    "serve_annotation_workbench",
    "write_annotation_set",
    "write_coverage_evaluation",
    "write_evaluation",
]
