# Custom exception hierarchy

class DBQueryError(Exception):
    """Base exception for all dbquery errors."""
    pass

class ConfigurationError(DBQueryError):
    """Raised when .env config is missing or invalid."""
    pass

class DatabaseConnectionError(DBQueryError):
    """Raised when connection to MySQL fails."""
    pass

class QueryExecutionError(DBQueryError):
    """Raised when a query fails to execute (syntax error, etc)."""
    pass

class WriteNotAllowedError(DBQueryError):
    """Raised when a write query is attempted without --allow-write."""
    pass