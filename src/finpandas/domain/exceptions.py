class FinPandasError(Exception):
    """Lớp lỗi gốc của hệ thống."""


class DataIngestionError(FinPandasError):
    pass


class TableExtractionError(FinPandasError):
    pass


class TableNotFoundError(FinPandasError):
    pass


class RowNotFoundError(FinPandasError):
    pass


class ColumnNotFoundError(FinPandasError):
    pass


class NumberParseError(FinPandasError):
    pass


class InvalidProgramPlanError(FinPandasError):
    pass


class UnsafeCodeError(FinPandasError):
    pass


class ExecutionTimeoutError(FinPandasError):
    pass


class ResultValidationError(FinPandasError):
    pass


class SubmissionValidationError(FinPandasError):
    pass
