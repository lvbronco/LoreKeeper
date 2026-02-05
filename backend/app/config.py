"""Application settings from environment."""
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Provider: "ollama" (local) or "openai" (cloud)
    ai_provider: Literal["ollama", "openai"] = "ollama"

    # Ollama (local)
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "llama3.2"
    ollama_embed_model: str = "nomic-embed-text"

    # OpenAI (cloud) – used when ai_provider="openai"
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4o-mini"

    # RAG / storage
    chroma_persist_dir: str = "./data/chroma"

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_persist_dir)


settings = Settings()
