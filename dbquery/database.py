# MySQL connection + query execution

import time
import mysql.connector

from mysql.connector import Error as MySQLError
from contextlib import contextmanager
from .models import QueryResult
from .config import DatabaseConfig
from .exceptions import (DatabaseConnectionError, QueryExecutionError, WriteNotAllowedError)

WRITE_KEYWORDS = {'INSERT', 'UPDATE', 'DELETE', 'DROP', 'TRUNCATE', 'ALTER', 'CREATE'}

class QueryRunner:
    def __init__(self, config: DatabaseConfig, allow_write: bool = False):
        self._config = config
        self._allow_write = allow_write

    @contextmanager
    def _connect(self):
        conn = None
        try:
            conn = mysql.connector.connect(
                host=self._config.host,
                port=self._config.port,
                database=self._config.database,
                user=self._config.user,
                password=self._config.password,
                connection_timeout=self._config.timeout
            )
            yield conn
        except MySQLError as e:
            raise DatabaseConnectionError(f"Failed to connect to database: {e}")
        finally:
            if conn and conn.is_connected():
                conn.close()
    
    def _check_write_allowed(self, query: str) -> None:
        first_word = query.strip().split()[0].upper() if query.strip() else ''
        if first_word in WRITE_KEYWORDS and not self._allow_write:
            raise WriteNotAllowedError(f'{first_word} requires --allow-write flag (safety guard)')
        
    def execute(self, query: str) -> QueryResult:
        self._check_write_allowed(query)
        with self._connect() as conn:
            cursor = conn.cursor(dictionary=True)
            start_time = time.perf_counter()
            try:
                cursor.execute(query)
                rows = cursor.fetchall() if cursor.description else []
                columns = [d[0] for d in cursor.description] if cursor.description else []
                conn.commit()
            except MySQLError as e:
                raise QueryExecutionError(f'Query failed: {e}') from e
            finally:
                duration = (time.perf_counter() - start_time) * 1000
                cursor.close()
        return QueryResult(
            columns=columns,
            rows=rows,
            row_count=len(rows),
            duration_ms=duration,
            query=query
        )
