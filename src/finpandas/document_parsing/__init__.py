"""Document and table parsing."""

from finpandas.document_parsing.vifinqa import (
    MAX_HTML_SPAN,
    parse_inline_tables,
    parse_pages,
    table_search_text,
)

__all__ = ["MAX_HTML_SPAN", "parse_inline_tables", "parse_pages", "table_search_text"]
