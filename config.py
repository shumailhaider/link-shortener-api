from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    log_level: str = "INFO"
    database_url: str
    
    
settings = Settings()