# QueryResult dataclass

from dataclasses import dataclass
from typing import Any

@dataclass
class QueryResult:
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    duration_ms: float
    query: str

    @property
    def is_empty(self) -> bool:
        return self.row_count == 0 