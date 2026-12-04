from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: SecretStr
    jwt_expire_minutes: int = 15
    environment: str = "local"


settings = Settings(database_url="testdb", jwt_secret="secret", environment="UAT")