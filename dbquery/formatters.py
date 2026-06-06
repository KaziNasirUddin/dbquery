# Table / JSON / CSV output formatters

from abc import ABC, abstractmethod
import json, csv, io
from rich.console import Console
from rich.table import Table as RichTable
from .models import QueryResult

class Formatter(ABC):

    @abstractmethod
    def format(self, result: QueryResult, limit: int = 100) -> str: ...

class TableFormatter(Formatter):
    def format(self, result: QueryResult, limit: int = 100) -> str:
        if result.is_empty:
            return "(No rows returned.)"
        console = Console(file=io.StringIO(), width=120)
        table = RichTable(show_header=True, header_style="bold magenta")
        for col in result.columns:
            table.add_column(col)
        for row in result.rows[:limit]:
            table.add_row(*[str(row.get(c, '')) for c in result.columns])
        console.print(table)
        footer = f'\n{result.row_count} row(s) returned in {result.duration_ms:.1f} ms.'
        if result.row_count > limit:
            footer += f' (Showing first {limit} rows.)'
        console.print(footer)
        return console.file.getvalue()

class JsonFormatter(Formatter):
    def format(self, result: QueryResult, limit: int = 100) -> str:
        return json.dumps(result.rows[:limit], indent=2, default=str)
    
class CsvFormatter(Formatter):
    def format(self, result: QueryResult, limit: int = 100) -> str:
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=result.columns)
        writer.writeheader()
        writer.writerows(result.rows[:limit])
        return buf.getvalue()