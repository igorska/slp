"""Application configuration settings."""
from pydantic_settings import BaseSettings
from pydantic import ConfigDict, Field, field_validator
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment variables.
    
    Settings are loaded from environment variables (case-insensitive) or from .env file.
    Environment variables take precedence over .env file values.
    """
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra environment variables
    )
    
    # Database Configuration
    postgres_host: str = Field(default="postgres", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, ge=1, le=65535, description="PostgreSQL port")
    postgres_db: str = Field(default="nhtsa_defects", description="PostgreSQL database name")
    postgres_user: str = Field(default="postgres", description="PostgreSQL username")
    postgres_password: str = Field(default="postgres", description="PostgreSQL password")
    
    # OpenAI Configuration
    openai_api_key: str = Field(description="OpenAI API key (required)")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8000, ge=1, le=65535, description="API server port")
    environment: Literal["development", "production", "test"] = Field(
        default="development",
        description="Application environment"
    )
    
    # NHTSA API Configuration
    nhtsa_api_base_url: str = Field(
        default="https://api.nhtsa.gov",
        description="NHTSA API base URL"
    )
    
    # Memory Configuration
    memory_type: Literal["buffer", "summary"] = Field(
        default="buffer",
        description="Memory type for conversation history"
    )
    max_conversation_history: int = Field(
        default=50,
        ge=1,
        description="Maximum number of messages to keep in conversation history"
    )
    
    # CORS Configuration
    allowed_origins: str = Field(
        default="*",
        description="Comma-separated list of allowed CORS origins, or '*' for all"
    )
    
    @field_validator("openai_api_key")
    @classmethod
    def validate_openai_key(cls, v: str) -> str:
        """Validate OpenAI API key is provided."""
        if not v or not v.strip():
            raise ValueError("OPENAI_API_KEY is required")
        return v.strip()
    
    @property
    def database_url(self) -> str:
        """Get PostgreSQL database URL for SQLAlchemy."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"
    
    @property
    def cors_origins(self) -> list[str]:
        """Get CORS origins as a list."""
        if self.allowed_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    def __repr__(self) -> str:
        """String representation of settings (hides sensitive data)."""
        return (
            f"Settings("
            f"postgres_host={self.postgres_host!r}, "
            f"postgres_port={self.postgres_port}, "
            f"postgres_db={self.postgres_db!r}, "
            f"postgres_user={self.postgres_user!r}, "
            f"api_host={self.api_host!r}, "
            f"api_port={self.api_port}, "
            f"environment={self.environment!r}, "
            f"memory_type={self.memory_type!r}"
            f")"
        )


# Create global settings instance
settings = Settings()
