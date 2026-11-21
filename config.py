import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
    WEBHOOK_HOST: str = os.getenv("WEBHOOK_HOST", "https://your-domain.com")
    WEBHOOK_PATH: str = os.getenv("WEBHOOK_PATH", "/webhook")
    WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "super-secret-key")
    PORT: int = int(os.getenv("PORT", 8080))
    
    # MySQL settings (cPanel)
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", 3306))
    DB_NAME: str = os.getenv("DB_NAME", "your_db_name")
    DB_USER: str = os.getenv("DB_USER", "your_db_user")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "your_db_password")

    @property
    def webhook_url(self) -> str:
        return f"{self.WEBHOOK_HOST.rstrip('/')}{self.WEBHOOK_PATH}"

settings = Settings()