"""Application configuration."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Server
    port: int = 8000
    log_level: str = "INFO"
    cors_origins: str = "*"
    
    # Vector DB
    vector_db: str = "chroma"
    chroma_dir: str = ".chroma"
    
    # LLM Provider (default, can be overridden per assistant)
    llm_provider: str = "openai"
    openai_api_key: str = ""
    google_api_key: str = ""
    groq_api_key: str = ""
    
    # Security
    assistant_api_key: str = "dev-local-key"
    jwt_secret: str = "changeme_very_long_random_string"
    jwt_expire_minutes: int = 43200
    
    # OCR
    ocr_enable: bool = True
    ocr_langs: str = "eng"
    
    # Data
    data_dir: str = "./data"
    db_path: str = "./data/assistant.db"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


settings = Settings()
