# CLI entry point (Click commands)

import click
import sys
from .config import load_config
from .database import QueryRunner
from .formatters import TableFormatter, JsonFormatter, CsvFormatter
# from .history import QueryHistory
from .exceptions import (DBQueryError, ConfigurationError, DatabaseConnectionError,
QueryExecutionError, WriteNotAllowedError,)
@click.group()
@click.version_option('1.0.0')
def cli():
    """DBQuery: A safe and user-friendly MySQL query tool."""
    pass

@cli.command()
@click.argument('sql')
@click.option('--format', 'fmt', type=click.Choice(['table', 'json', 'csv']), default='table', help='Output format')
@click.option('--out', type=click.Path(), help='Output file path (optional)')
@click.option('--limit', type=int, default=100, help='Limit number of rows returned')
@click.option('--allow-write', is_flag=True, help='Allow write operations (INSERT/UPDATE/DELETE)')
def query(sql: str, fmt: str, out: str, limit: int, allow_write: bool):
    """Execute a SQL query and display results."""
    config = load_config()
    runner = QueryRunner(config, allow_write=allow_write)
    result = runner.execute(sql)

    # QueryHistory().add(sql, result.row_count, result.duration_ms)

    formatter = {
        'table': TableFormatter(),
        'json': JsonFormatter(),
        'csv': CsvFormatter()
    }[fmt]
    output = formatter.format(result, limit = limit)

    if out:
        from pathlib import Path
        Path(out).write_text(output)
        click.echo(f'Wrote {result.row_count} rows to {out}')
    else:
        click.echo(output)


@cli.command()
def tables():
    """List all tables in the database."""
    config = load_config()
    runner = QueryRunner(config)
    result = runner.execute("SHOW TABLES")
    click.echo(TableFormatter().format(result))

@cli.command()
@click.argument('table_name')
def describe(table_name: str):
    """Describe the structure of a table."""
    config = load_config()
    runner = QueryRunner(config)
    result = runner.execute(f"DESCRIBE {table_name}")
    click.echo(TableFormatter().format(result))

if __name__ == '__main__':
    cli()


def handle_errors(func):
    """Decorator: convert exceptions into clean CLI messages + exit codes."""
    import functools
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ConfigurationError as e:
            click.secho(f'Config error: {e}', fg='yellow', err=True)
            sys.exit(2)
        except DatabaseConnectionError as e:
            click.secho(f'Connection error: {e}', fg='red', err=True)
            sys.exit(3)
        except WriteNotAllowedError as e:
            click.secho(f'Write operation blocked: {e}', fg='yellow', err=True)
            sys.exit(4)
        except QueryExecutionError as e:
            click.secho(f'Query error: {e}', fg='red', err=True)
            sys.exit(1)
        except DBQueryError as e:
            click.secho(f'Error: {e}', fg='red', err=True)
            sys.exit(1)
        except KeyboardInterrupt:
            click.secho('Operation cancelled by user.', fg='yellow', err=True)
            sys.exit(130)
        
        return wrapper
