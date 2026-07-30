# src/finpandas/domain/execution.py

from dataclasses import dataclass, field
from typing import Any

from finpandas.domain.enums import ExecutionErrorType


@dataclass(slots=True)
class ExecutionResult:
    success: bool

    value: Any = None
    pandas_code: str = ""

    error_type: ExecutionErrorType | None = None
    error_message: str | None = None
    traceback: str | None = None

    execution_time_ms: float | None = None
    repair_attempts: int = 0

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.success and self.error_type is not None:
            raise ValueError(
                "Successful execution must not contain an error type."
            )

        if not self.success and self.error_type is None:
            self.error_type = ExecutionErrorType.UNKNOWN

        if self.repair_attempts < 0:
            raise ValueError(
                "repair_attempts must be non-negative."
            )