from enum import StrEnum


class ReportType(StrEnum):
    BALANCE_SHEET = "balance_sheet"
    INCOME_STATEMENT = "income_statement"
    CASH_FLOW = "cash_flow"
    FINANCIAL_NOTES = "financial_notes"
    UNKNOWN = "unknown"


class ReportScope(StrEnum):
    CONSOLIDATED = "consolidated"
    SEPARATE = "separate"
    AGGREGATED = "aggregated"
    UNKNOWN = "unknown"


class ReportingPeriod(StrEnum):
    ANNUAL = "annual"
    QUARTERLY = "quarterly"
    SEMI_ANNUAL = "semi_annual"
    UNKNOWN = "unknown"


class OperationType(StrEnum):
    LOOKUP = "lookup"
    DIFFERENCE = "difference"
    GROWTH_RATE = "growth_rate"
    RATIO = "ratio"
    AVERAGE_OF_RATIOS = "average_of_ratios"
    SUM = "sum"
    AVERAGE = "average"
    MINIMUM = "minimum"
    MAXIMUM = "maximum"
    ARGMAX_PERIOD = "argmax_period"
    ARGMIN_PERIOD = "argmin_period"
    RANKING = "ranking"
    ROE = "roe"
    ROA = "roa"
    DEBT_TO_EQUITY = "debt_to_equity"
    PROFIT_MARGIN = "profit_margin"
    RETURN_ON_AVERAGE_EQUITY = "return_on_average_equity"
    UNKNOWN = "unknown"


class ExecutionErrorType(StrEnum):
    TABLE_NOT_FOUND = "table_not_found"
    ROW_NOT_FOUND = "row_not_found"
    COLUMN_NOT_FOUND = "column_not_found"
    NUMBER_PARSE_ERROR = "number_parse_error"
    DIVISION_BY_ZERO = "division_by_zero"
    EMPTY_RESULT = "empty_result"
    INVALID_PLAN = "invalid_plan"
    INVALID_CODE = "invalid_code"
    TIMEOUT = "timeout"
    RUNTIME_ERROR = "runtime_error"
    WRONG_OUTPUT_TYPE = "wrong_output_type"
    UNKNOWN = "unknown"
