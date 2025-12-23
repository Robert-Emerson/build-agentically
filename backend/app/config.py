from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "Research Paper App"
    debug: bool = True

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/app.db"

    # LLM API Keys (optional, users can provide their own)
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None
    openai_base_url: str | None = None

    # Paths
    prompts_dir: Path = Path(__file__).parent.parent / "prompts"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


settings = Settings()
