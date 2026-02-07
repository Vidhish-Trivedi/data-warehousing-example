from pydantic import BaseModel
import os

class Settings(BaseModel):
    postgres_host: str = os.getenv("POSTGRES_HOST", "warehouse")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_db: str = os.getenv("POSTGRES_DB", "support_dw")
    postgres_user: str = os.getenv("POSTGRES_USER", "support")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "support")

    lakehouse_root: str = os.getenv("LAKEHOUSE_ROOT", "./data")

    @property
    def bronze_dir(self) -> str:
        return os.path.join(self.lakehouse_root, "bronze")

    @property
    def silver_dir(self) -> str:
        return os.path.join(self.lakehouse_root, "silver")

settings = Settings()
