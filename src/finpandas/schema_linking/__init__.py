"""Financial table schema linking."""

from finpandas.schema_linking.linker import SchemaLinkCandidate, link_table_cells
from finpandas.schema_linking.multi import (
    MultiTableLinkResult,
    SlotLinkResult,
    link_coverage_slots,
)

__all__ = [
    "MultiTableLinkResult",
    "SchemaLinkCandidate",
    "SlotLinkResult",
    "link_coverage_slots",
    "link_table_cells",
]
