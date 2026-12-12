from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """Configuración global de la aplicación"""

    # App
    DEBUG: bool = False
    API_TITLE: str = "Sistema de Gestión de Restaurante"
    API_VERSION: str = "1.0.0"
    ALLOWED_HOSTS: str = "localhost,127.0.0.1,192.168.1.100"

    # Database
    DATABASE_URL: str = (
        "postgresql://restaurante:restaurante123@localhost:5432/restaurante_db"
    )

    # JWT
    SECRET_KEY: str = "tu-clave-secreta-muy-larga-minimo-32-caracteres-aqui"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY: int = 3600  # 1 hora
    REFRESH_TOKEN_EXPIRY: int = 604800  # 7 días

    # Printer
    PRINTER_ENABLED: bool = False
    PRINTER_PORT: str = "/dev/ttyUSB0"
    PRINTER_TIMEOUT: int = 5

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://192.168.1.100:3000"

    # PostgreSQL (para Docker)
    POSTGRES_USER: str = "restaurante"
    POSTGRES_PASSWORD: str = "restaurante123"
    POSTGRES_DB: str = "restaurante_db"

    # IA / Ollama
    IA_PROVIDER: str = "ollama"
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OLLAMA_TIMEOUT: int = 120

    # Gemini (opcional)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.8-flash"
    GEMINI_TIMEOUT: int = 30

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    @property
    def allowed_hosts_list(self) -> List[str]:
        """Retorna lista de hosts permitidos"""
        return [host.strip() for host in self.ALLOWED_HOSTS.split(",")]

    @property
    def cors_origins_list(self) -> List[str]:
        """Retorna lista de orígenes CORS permitidos"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


@lru_cache()
def get_settings() -> Settings:
    """Carga configuración una sola vez (caché)"""
    return Settings()


# Instancia global
settings = get_settings()
