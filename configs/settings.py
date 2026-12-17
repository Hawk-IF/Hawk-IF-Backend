from pathlib import Path
from typing import Literal

from pydantic import PostgresDsn, RedisDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE_PATH = BASE_DIR / ".env"


class Settings(BaseSettings):
    # Configurações Gerais da Aplicação
    PROJECT_NAME: str = "Hawk IF"
    PROJECT_DESCRIPTION : str = "O Hawk If é um sistema de gerenciamento de salas automatizado que funciona atraves de sensores colocados em cada sala,  ele permite ver o status de um sala e agendar seu uso junto a um gerenciamento de seus recursos"
    PROJECT_VERSION : str = "0.1.0"
    ENVIRONMENT: Literal["development", "production"]
    DEBUG: bool
    SECRET_KEY: str
    CORS_ALLOWED_ORIGINS: list[str] = []
    HOST_API : str = "127.0.0.1"

    # Autenticação JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int

    # Banco de Dados (PostgreSQL + SQLModel)
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_SERVER: str
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        return str(
            PostgresDsn.build(
                scheme="postgresql+psycopg",
                username=self.POSTGRES_USER,
                password=self.POSTGRES_PASSWORD,
                host=self.POSTGRES_SERVER,
                port=self.POSTGRES_PORT,
                path=self.POSTGRES_DB,
            )
        )

    # Redis
    REDIS_HOST: str
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str | None = None
    REDIS_DB: int = 0

    @computed_field
    @property
    def REDIS_URL(self) -> str:
        return str(
            RedisDsn.build(
                scheme="redis",
                host=self.REDIS_HOST,
                port=self.REDIS_PORT,
                password=self.REDIS_PASSWORD,
            )
        )
        
    
    # Celery
    CELERY_BROKER_URL: RedisDsn
    CELERY_RESULT_BACKEND: RedisDsn
    
    # Suap
    SUAP_CLIENT_ID : str = ""
    SUAP_CLIENT_SECRET : str = ""
    SUAP_API_KEY : str
    SUAP_API_KEY_SECRET : str
    
    # Front
    APP_URL : str = "http://hawkif.localhost:8080/"
    

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore", 
    )


settings = Settings()