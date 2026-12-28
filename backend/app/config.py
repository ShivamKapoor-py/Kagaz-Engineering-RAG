
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"

    database_url: str = "sqlite:///./kagaz.db"

    cors_origins: str = "http://localhost:3000,https://kagaz-rag.vercel.app"

    top_k: int = 8
    final_k: int = 5
    max_upload_mb: int = 20

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def allowed_origins(self):
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


settings = Settings()
