# Load + validate .env config
import os
from dataclasses import dataclass
from dotenv import load_dotenv
from .exceptions import ConfigurationError

@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    database: str
    user: str
    password: str
    timeout: int = 10  # seconds

def load_config() -> 'DatabaseConfig' :
    load_dotenv()  # Load from .env file if present
    required = ['DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD']
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        raise ConfigurationError(f'Missing required config: {", ".join(missing)}')
    
    try:
        return DatabaseConfig(
            host=os.getenv('DB_HOST'),
            port=int(os.getenv('DB_PORT')),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            timeout=int(os.getenv('DB_TIMEOUT', '10'))
        )
    except ValueError as e:
        raise ConfigurationError(f'Invalid config value: {e}') from e