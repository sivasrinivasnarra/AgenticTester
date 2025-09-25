"""Configuration management for the telecom test case generator."""

import os
from pathlib import Path
from typing import Optional
try:
    from pydantic import BaseSettings, Field
except ImportError:
    # Fallback for older pydantic versions
    from pydantic_settings import BaseSettings
    from pydantic import Field


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    google_api_key: Optional[str] = Field(None, env="GOOGLE_API_KEY")
    
    # Vector Database
    vector_db_path: str = Field("./data/vector_db", env="VECTOR_DB_PATH")
    embedding_model: str = Field("sentence-transformers/all-MiniLM-L6-v2", env="EMBEDDING_MODEL")
    
    # Application
    app_host: str = Field("0.0.0.0", env="APP_HOST")
    app_port: int = Field(8000, env="APP_PORT")
    debug: bool = Field(True, env="DEBUG")
    
    # Database
    database_url: str = Field("sqlite:///./data/test_cases.db", env="DATABASE_URL")
    
    # Security
    secret_key: str = Field("your-secret-key-change-this", env="SECRET_KEY")
    max_file_size: str = Field("50MB", env="MAX_FILE_SIZE")
    
    # 3GPP Documents
    gpp_docs_path: str = Field("./data/3gpp_docs", env="GPP_DOCS_PATH")
    
    # LLM Configuration
    default_llm_provider: str = Field("openai", env="DEFAULT_LLM_PROVIDER")
    max_tokens: int = Field(4000, env="MAX_TOKENS")
    temperature: float = Field(0.1, env="TEMPERATURE")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create necessary directories
        Path(self.vector_db_path).mkdir(parents=True, exist_ok=True)
        Path(self.gpp_docs_path).mkdir(parents=True, exist_ok=True)
        Path("./data").mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
