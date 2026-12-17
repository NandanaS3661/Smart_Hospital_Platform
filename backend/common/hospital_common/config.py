import os
from dataclasses import dataclass
@dataclass(frozen=True)
class Settings:
    service_name: str = os.getenv("SERVICE_NAME", "smart-hospital")
    environment: str = os.getenv("APP_ENV", "local")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./service.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "LOCAL-ONLY-CHANGE-ME")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
settings = Settings()
