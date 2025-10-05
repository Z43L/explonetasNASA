from dataclasses import dataclass
import os

@dataclass
class PostgreSQLConfig:
    """Configuración para PostgreSQL"""
    
    host: str = "localhost"
    port: int = 5432
    database: str = "exoplanet_dev"
    username: str = "developer"
    password: str = "dev_password"
    pool_size: int = 20
    max_overflow: int = 30
    pool_timeout: int = 30
    pool_recycle: int = 3600
    
    def __post_init__(self):
        self.host = os.getenv("POSTGRES_HOST", self.host)
        self.port = int(os.getenv("POSTGRES_PORT", self.port))
        self.database = os.getenv("POSTGRES_DB", self.database)
        self.username = os.getenv("POSTGRES_USER", self.username)
        self.password = os.getenv("POSTGRES_PASSWORD", self.password)
    
    @property
    def connection_string(self) -> str:
        """String de conexión para SQLAlchemy"""
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
    
    @property
    def async_connection_string(self) -> str:
        """String de conexión asíncrona"""
        return f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"

# Configuración global
postgres_config = PostgreSQLConfig()