from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "BookMate AI"
    database_url: str = "sqlite:///./bookmate.db"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    booking_mode: str = "auto"
    default_timezone: str = "Asia/Karachi"
    frontend_origin: str = "http://localhost:3000"
    whatsapp_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_verify_token: str = "change-me"
    whatsapp_app_secret: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
