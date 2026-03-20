from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.1"
OLLAMA_EMBED_MODEL = "nomic-embed-text"
SQLITE_PATH = "./data/agentforge.db"
CHROMA_PATH = "./data/chroma"
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "krishna00"
MYSQL_DB = "agentforge"
DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"


@dataclass(frozen=True)
class Settings:
    app_name: str = "AgentForge"
    debug: bool = True
    api_prefix: str = "/api/v1"
    ollama_base_url: str = OLLAMA_BASE_URL
    ollama_model: str = OLLAMA_MODEL
    ollama_embed_model: str = OLLAMA_EMBED_MODEL
    sqlite_path: str = SQLITE_PATH
    chroma_path: str = CHROMA_PATH
    mysql_host: str = MYSQL_HOST
    mysql_port: int = MYSQL_PORT
    mysql_user: str = MYSQL_USER
    mysql_password: str = MYSQL_PASSWORD
    mysql_db: str = MYSQL_DB
    database_url: str = DATABASE_URL

    @property
    def sqlite_url(self) -> str:
        return f"sqlite:///{self.sqlite_path}"

    # Backward-compatible alias for modules that still reference postgres_url.
    @property
    def postgres_url(self) -> str:
        return self.database_url


def ensure_data_dirs() -> None:
    Path("./data").mkdir(parents=True, exist_ok=True)
    Path(CHROMA_PATH).mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()
